#!/usr/bin/env python3
"""Fail-closed safe loader + same-length-bucket embedding for frozen Emotion2Vec+ Large.

Reuses the Phase 5B ``Emotion2VecCPUBackbone`` (local ``torch.load(weights_only=True)`` +
official ``Emotion2vec`` class, no ``copy.deepcopy`` of the checkpoint). On top of it this
module adds:

* SHA-256 verification of ``model.pt`` / ``config.yaml`` / ``tokens.txt`` against the pins;
* an EXACT allowlist for the unused decoder keys reported by ``load_state_dict(strict=False)``;
* bounded same-length bucket batching with original-order restoration, and explicit rejection
  of mixed-length padded batches.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from common import CHECKPOINT_SHA256, CONFIG_YAML_SHA256, TOKENS_SHA256, sha256_file

# Exact 10 decoder keys (4 conv blocks x {weight,bias} + proj {weight,bias}) that the audit
# (checkpoint-audit.md Sec. 2) reports as missing on load and never executed with
# ``features_only=True``. Verified against the real model by tests/test_backbone_real.py and by
# ``allowlist_audit`` below; names are NOT invented: they are asserted equal to the actual
# ``missing_keys`` set at load time (fail-closed on any other missing/unexpected key).
DECODER_PREFIX = "modality_encoders.AUDIO.decoder."
EXPECTED_MISSING_COUNT = 10


class AllowlistViolation(RuntimeError):
    pass


def audit_load_keys(missing: list[str], unexpected: list[str], allowlist: list[str] | None) -> dict[str, Any]:
    """Fail-closed audit of ``load_state_dict(strict=False)`` output.

    ``allowlist=None`` means "derive": accepted only if exactly 10 missing keys, all under the
    decoder prefix and no unexpected keys (used once to freeze the list in config).
    With a frozen allowlist the missing set must be EXACTLY that list.
    """
    if unexpected:
        raise AllowlistViolation(f"unexpected keys present: {sorted(unexpected)[:5]}")
    miss = sorted(missing)
    if allowlist is None:
        if len(miss) != EXPECTED_MISSING_COUNT or not all(k.startswith(DECODER_PREFIX) for k in miss):
            raise AllowlistViolation(f"missing keys do not match audit expectation: {miss}")
    elif miss != sorted(allowlist):
        raise AllowlistViolation(f"missing keys differ from frozen allowlist: {sorted(set(miss) ^ set(allowlist))}")
    return {"missing": miss, "n_missing": len(miss), "n_unexpected": 0}


class FrozenBackbone:
    """Frozen CPU FP32 Emotion2Vec+ Large with allowlist-audited load and bucketed batching."""

    def __init__(
        self,
        checkpoint_dir: Path,
        *,
        threads: int = 2,
        interop_threads: int = 1,
        allowlist: list[str] | None = None,
        verify_hash: bool = True,
    ) -> None:
        checkpoint_dir = Path(checkpoint_dir)
        if verify_hash:
            got = sha256_file(checkpoint_dir / "model.pt")
            if got != CHECKPOINT_SHA256:
                raise RuntimeError(f"model.pt SHA-256 mismatch: {got}")
            if sha256_file(checkpoint_dir / "config.yaml") != CONFIG_YAML_SHA256:
                raise RuntimeError("config.yaml SHA-256 mismatch")
            if sha256_file(checkpoint_dir / "tokens.txt") != TOKENS_SHA256:
                raise RuntimeError("tokens.txt SHA-256 mismatch")
        from backbone_runner import Emotion2VecCPUBackbone  # Phase 5B (reused, unmodified)

        self._inner = Emotion2VecCPUBackbone(checkpoint_dir, threads=threads, interop_threads=interop_threads)
        self.load_audit = audit_load_keys(list(self._inner.missing_keys), list(self._inner.unexpected_keys), allowlist)
        self.stats = self._inner.stats
        self._torch = self._inner._torch
        self.threads = threads

    # -------------------------------------------------------------- embeddings
    def embed_one(self, wav: np.ndarray) -> np.ndarray:
        with self._torch.inference_mode():
            emb, n_frames = self._inner._forward_single_official(wav)
        s = self.stats
        s.forward_calls += 1
        s.encoder_items += 1
        s.valid_samples += int(len(wav))
        s.padded_samples += int(len(wav))
        s.encoder_input_frames += n_frames
        return emb

    def embed_same_length(self, items: list[np.ndarray]) -> np.ndarray:
        """One true batched forward. All items must have identical length (no padding)."""
        if not items:
            raise ValueError("empty batch")
        n0 = len(items[0])
        if any(len(w) != n0 for w in items):
            raise ValueError("MIXED_LENGTH_PADDED_BATCH_REJECTED: batch items must have identical length")
        if len(items) == 1:
            return self.embed_one(items[0])[None, :]
        with self._torch.inference_mode():
            embs, n_frames = self._inner._forward_batched_core(items)
        s = self.stats
        s.forward_calls += 1
        s.encoder_items += len(items)
        s.valid_samples += n0 * len(items)
        s.padded_samples += n0 * len(items)
        s.encoder_input_frames += n_frames
        return embs

    def embed_bucketed(self, items: list[np.ndarray], max_batch: int = 8) -> np.ndarray:
        """Same-length buckets (<= ``max_batch``) executed separately; output in original order."""
        if not items:
            raise ValueError("empty item list")
        if max_batch < 1:
            raise ValueError("max_batch must be >= 1")
        buckets: dict[int, list[int]] = {}
        for i, w in enumerate(items):
            buckets.setdefault(len(w), []).append(i)
        out = np.empty((len(items), 1024), dtype=np.float32)
        for _, idxs in sorted(buckets.items()):
            for s in range(0, len(idxs), max_batch):
                sub = idxs[s : s + max_batch]
                embs = self.embed_same_length([items[i] for i in sub])
                for pos, i in enumerate(sub):
                    out[i] = embs[pos]
        return out

    def embed_sequential(self, items: list[np.ndarray]) -> np.ndarray:
        return np.stack([self.embed_one(w) for w in items], axis=0)
