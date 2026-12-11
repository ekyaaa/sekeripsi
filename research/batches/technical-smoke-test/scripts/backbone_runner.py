#!/usr/bin/env python3
"""Frozen Emotion2Vec+ Large CPU runner with spy forward counter and batching policies.

Enforces CPU-only, eval(), requires_grad=False, torch.inference_mode(), controlled
threads, no silent caching during timed runs, and exact accounting of forward calls,
encoder items, valid samples, padded samples, and encoder frames.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np


@dataclass
class BackboneCallStats:
    forward_calls: int = 0
    encoder_items: int = 0
    valid_samples: int = 0
    padded_samples: int = 0
    encoder_input_frames: int = 0

    def reset(self) -> None:
        self.forward_calls = 0
        self.encoder_items = 0
        self.valid_samples = 0
        self.padded_samples = 0
        self.encoder_input_frames = 0


class EmbeddingBackbone(Protocol):
    """Minimal protocol shared by real Emotion2Vec+ Large runner and mock test runner."""

    stats: BackboneCallStats
    batch_supported: bool
    batch_status_label: str

    def embed_items(
        self, items: list[np.ndarray], *, policy: str = "sequential_official"
    ) -> np.ndarray:
        """Return (len(items), D) float32 utterance embeddings for selected items ONLY."""
        ...


class MockEmbeddingBackbone:
    """Deterministic lightweight mock backbone for unit-testing harness logic only.

    Explicitly NOT a model feasibility claim.
    """

    def __init__(self, embed_dim: int = 1024, batch_supported: bool = True) -> None:
        self.embed_dim = embed_dim
        self.stats = BackboneCallStats()
        self.batch_supported = batch_supported
        self.batch_status_label = "MOCK_ONLY"
        self.seen_item_hashes: list[str] = []

    def _encode_one(self, wav: np.ndarray) -> np.ndarray:
        x = np.asarray(wav, dtype=np.float32)
        if x.ndim != 1 or x.size == 0:
            raise ValueError("Invalid 1D waveform")
        # Normalize matching F.layer_norm semantics
        mean = float(np.mean(x))
        std = float(np.sqrt(np.var(x) + 1e-5))
        xn = (x - mean) / std
        h = hashlib.sha256(xn.tobytes()).digest()
        seed = int.from_bytes(h[:4], "little")
        rng = np.random.default_rng(seed)
        return rng.normal(0.0, 0.1, size=self.embed_dim).astype(np.float32)

    def embed_items(
        self, items: list[np.ndarray], *, policy: str = "sequential_official"
    ) -> np.ndarray:
        if not items:
            raise ValueError("Cannot embed empty item list")
        if policy == "batched_validated" and not self.batch_supported:
            raise RuntimeError("BATCHING_UNSUPPORTED_OR_UNVALIDATED")

        embs = []
        if policy == "sequential_official":
            for wav in items:
                self.stats.forward_calls += 1
                self.stats.encoder_items += 1
                self.stats.valid_samples += int(len(wav))
                self.stats.padded_samples += int(len(wav))
                self.stats.encoder_input_frames += max(1, int(len(wav) // 320))
                self.seen_item_hashes.append(hashlib.sha256(wav.tobytes()).hexdigest()[:12])
                embs.append(self._encode_one(wav))
        elif policy == "batched_validated":
            max_len = max(len(w) for w in items)
            self.stats.forward_calls += 1
            self.stats.encoder_items += len(items)
            self.stats.valid_samples += sum(int(len(w)) for w in items)
            self.stats.padded_samples += int(max_len * len(items))
            self.stats.encoder_input_frames += int(len(items) * max(1, max_len // 320))
            for wav in items:
                self.seen_item_hashes.append(hashlib.sha256(wav.tobytes()).hexdigest()[:12])
                embs.append(self._encode_one(wav))
        else:
            raise ValueError(f"Unknown call policy: {policy}")
        return np.stack(embs, axis=0)


class Emotion2VecCPUBackbone:
    """Real frozen Emotion2Vec+ Large CPU backbone via pinned FunASR local checkpoint."""

    def __init__(
        self,
        checkpoint_dir: Path,
        *,
        threads: int = 2,
        interop_threads: int = 1,
        batch_tolerance: float = 1e-3,
    ) -> None:
        os.environ["OMP_NUM_THREADS"] = str(threads)
        os.environ["MKL_NUM_THREADS"] = str(threads)
        os.environ["OPENBLAS_NUM_THREADS"] = str(threads)
        os.environ["NUMEXPR_NUM_THREADS"] = str(threads)

        import torch

        torch.set_num_threads(threads)
        torch.set_num_interop_threads(interop_threads)
        if torch.cuda.is_available():
            # Explicitly stay on CPU even if a GPU exists on host
            pass

        import gc
        import yaml
        from funasr.models.emotion2vec.model import Emotion2vec

        self._torch = torch
        self.checkpoint_dir = Path(checkpoint_dir)
        self.stats = BackboneCallStats()

        # Safe non-invasive weights_only=True loader using FunASR's official Emotion2vec
        # class directly (avoids FunASR load_pretrained_model's copy.deepcopy(ori_state)
        # over 1.30 GB of dead Fairseq last_optimizer_state, which OOMs at 4 GB zero-swap).
        with (self.checkpoint_dir / "config.yaml").open("r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        tokens_path = self.checkpoint_dir / "tokens.txt"
        vocab_size = (
            len([l.strip() for l in tokens_path.read_text(encoding="utf-8").splitlines() if l.strip()])
            if tokens_path.exists()
            else 9
        )
        self.model = Emotion2vec(model_conf=cfg["model_conf"], vocab_size=vocab_size)
        ckpt = torch.load(
            str(self.checkpoint_dir / "model.pt"),
            map_location="cpu",
            weights_only=True,
        )
        raw_sd = ckpt["model"] if isinstance(ckpt, dict) and "model" in ckpt else ckpt
        del ckpt
        gc.collect()
        mapped = {
            (k[len("d2v_model.") :] if k.startswith("d2v_model.") else k): v
            for k, v in raw_sd.items()
        }
        del raw_sd
        self.missing_keys, self.unexpected_keys = self.model.load_state_dict(
            mapped, strict=False
        )
        del mapped
        gc.collect()

        self.model.eval()
        for p in self.model.parameters():
            p.requires_grad_(False)

        # Verify CPU-only & frozen
        for p in self.model.parameters():
            if p.device.type != "cpu":
                raise RuntimeError(f"Unexpected non-CPU parameter device: {p.device}")
            if p.requires_grad:
                raise RuntimeError("Parameter unexpectedly trainable")

        self.batch_tolerance = batch_tolerance
        self.batch_supported = False
        self.batch_status_label = "UNCHECKED"
        self.batch_validation_report: dict[str, Any] = {}

    def validate_batching(
        self, sample_a: np.ndarray, sample_b_same: np.ndarray, sample_c_short: np.ndarray
    ) -> dict[str, Any]:
        """Validate whether padded mini-batching matches official sequential embeddings."""
        torch = self._torch
        F = torch.nn.functional

        report: dict[str, Any] = {
            "tolerance_max_abs_diff": self.batch_tolerance,
            "same_length": None,
            "mixed_length": None,
            "same_length_supported": False,
            "mixed_length_supported": False,
        }
        try:
            with torch.inference_mode():
                seq_a = self._forward_single_official(sample_a)[0]
                seq_b = self._forward_single_official(sample_b_same)[0]
                seq_c = self._forward_single_official(sample_c_short)[0]

                # 1. Same-length batch (K=2)
                b_same, _ = self._forward_batched_core([sample_a, sample_b_same])
                diff_same = float(
                    max(np.max(np.abs(b_same[0] - seq_a)), np.max(np.abs(b_same[1] - seq_b)))
                )
                cos_same = float(
                    min(
                        np.dot(b_same[0], seq_a)
                        / (np.linalg.norm(b_same[0]) * np.linalg.norm(seq_a) + 1e-12),
                        np.dot(b_same[1], seq_b)
                        / (np.linalg.norm(b_same[1]) * np.linalg.norm(seq_b) + 1e-12),
                    )
                )
                same_ok = bool(
                    np.all(np.isfinite(b_same)) and diff_same <= self.batch_tolerance
                )
                report["same_length"] = {
                    "max_abs_diff": diff_same,
                    "min_cosine": cos_same,
                    "finite": bool(np.all(np.isfinite(b_same))),
                    "passed": same_ok,
                }
                report["same_length_supported"] = same_ok

                # 2. Mixed-length padded batch (K=2, includes short tail)
                b_mix, _ = self._forward_batched_core([sample_a, sample_c_short])
                diff_mix_long = float(np.max(np.abs(b_mix[0] - seq_a)))
                diff_mix_short = float(np.max(np.abs(b_mix[1] - seq_c)))
                diff_mix = max(diff_mix_long, diff_mix_short)
                cos_mix_short = float(
                    np.dot(b_mix[1], seq_c)
                    / (np.linalg.norm(b_mix[1]) * np.linalg.norm(seq_c) + 1e-12)
                )
                mix_ok = bool(
                    np.all(np.isfinite(b_mix)) and diff_mix <= self.batch_tolerance
                )
                report["mixed_length"] = {
                    "max_abs_diff_long": diff_mix_long,
                    "max_abs_diff_short": diff_mix_short,
                    "cosine_short": cos_mix_short,
                    "finite": bool(np.all(np.isfinite(b_mix))),
                    "passed": mix_ok,
                }
                report["mixed_length_supported"] = mix_ok

            if report["same_length_supported"] and report["mixed_length_supported"]:
                self.batch_supported = True
                self.batch_status_label = "BATCHING_VALIDATED_FULL_MASKED"
            elif report["same_length_supported"]:
                self.batch_supported = True
                self.batch_status_label = "BATCHING_SAME_LENGTH_BUCKET_ONLY"
            else:
                self.batch_supported = False
                self.batch_status_label = "BATCHING_UNSUPPORTED_OR_UNVALIDATED"
        except Exception as exc:
            self.batch_supported = False
            self.batch_status_label = "BATCHING_UNSUPPORTED_OR_UNVALIDATED"
            report["error"] = f"{type(exc).__name__}: {exc}"

        self.batch_validation_report = report
        return report

    def _forward_single_official(self, wav: np.ndarray) -> tuple[np.ndarray, int]:
        """Exact single-item forward matching FunASR Emotion2vec.inference()."""
        torch = self._torch
        F = torch.nn.functional
        x = torch.from_numpy(np.ascontiguousarray(wav, dtype=np.float32))
        x = F.layer_norm(x, x.shape)
        x = x.view(1, -1)
        feats = self.model.extract_features(x, padding_mask=None)
        frames = feats["x"]  # (1, T, 1024)
        n_frames = int(frames.shape[1])
        emb = frames.mean(dim=1).squeeze(0).cpu().numpy().astype(np.float32)
        if not np.all(np.isfinite(emb)):
            raise RuntimeError("Non-finite embedding produced by sequential forward")
        return emb, n_frames

    def _forward_batched_core(self, items: list[np.ndarray]) -> tuple[np.ndarray, int]:
        """Per-item F.layer_norm BEFORE zero-padding + explicit padding_mask."""
        torch = self._torch
        F = torch.nn.functional
        normed = []
        lengths = []
        for wav in items:
            t = torch.from_numpy(np.ascontiguousarray(wav, dtype=np.float32))
            t = F.layer_norm(t, t.shape)
            normed.append(t)
            lengths.append(int(t.shape[0]))

        max_len = max(lengths)
        bsz = len(normed)
        batch = torch.zeros((bsz, max_len), dtype=torch.float32)
        all_same = all(l == max_len for l in lengths)
        if all_same:
            for i, t in enumerate(normed):
                batch[i] = t
            pm = None
        else:
            pm = torch.ones((bsz, max_len), dtype=torch.bool)
            for i, t in enumerate(normed):
                batch[i, : lengths[i]] = t
                pm[i, : lengths[i]] = False

        res = self.model.extract_features(batch, padding_mask=pm)
        frames = res["x"]  # (B, T, 1024)
        out_pm = res.get("padding_mask")
        if out_pm is not None:
            valid = (~out_pm).unsqueeze(-1).float()
            embs = (frames * valid).sum(dim=1) / valid.sum(dim=1).clamp(min=1.0)
        else:
            embs = frames.mean(dim=1)
        embs_np = embs.cpu().numpy().astype(np.float32)
        if not np.all(np.isfinite(embs_np)):
            raise RuntimeError("Non-finite embedding produced by batched forward")
        total_frames = int(bsz * frames.shape[1])
        return embs_np, total_frames

    def embed_items(
        self, items: list[np.ndarray], *, policy: str = "sequential_official"
    ) -> np.ndarray:
        """Run frozen CPU inference on ONLY the passed selected items."""
        if not items:
            raise ValueError("Empty item list passed to backbone")
        torch = self._torch
        with torch.inference_mode():
            if policy == "sequential_official":
                embs = []
                for wav in items:
                    emb, n_frames = self._forward_single_official(wav)
                    self.stats.forward_calls += 1
                    self.stats.encoder_items += 1
                    self.stats.valid_samples += int(len(wav))
                    self.stats.padded_samples += int(len(wav))
                    self.stats.encoder_input_frames += n_frames
                    embs.append(emb)
                return np.stack(embs, axis=0)

            elif policy == "batched_validated":
                if not self.batch_supported:
                    raise RuntimeError(self.batch_status_label)
                all_same = len({len(w) for w in items}) == 1
                if (
                    not all_same
                    and self.batch_status_label == "BATCHING_SAME_LENGTH_BUCKET_ONLY"
                ):
                    # Safe bucketing by exact length: process each length bucket as its own batch
                    # while preserving original item order!
                    buckets: dict[int, list[int]] = {}
                    for idx, wav in enumerate(items):
                        buckets.setdefault(len(wav), []).append(idx)
                    out = np.empty((len(items), 1024), dtype=np.float32)
                    for blen, idxs in buckets.items():
                        sub = [items[i] for i in idxs]
                        sub_embs, n_frames = self._forward_batched_core(sub)
                        self.stats.forward_calls += 1
                        self.stats.encoder_items += len(sub)
                        self.stats.valid_samples += sum(int(len(w)) for w in sub)
                        self.stats.padded_samples += int(blen * len(sub))
                        self.stats.encoder_input_frames += n_frames
                        for pos, orig_idx in enumerate(idxs):
                            out[orig_idx] = sub_embs[pos]
                    return out

                embs_np, n_frames = self._forward_batched_core(items)
                max_len = max(int(len(w)) for w in items)
                self.stats.forward_calls += 1
                self.stats.encoder_items += len(items)
                self.stats.valid_samples += sum(int(len(w)) for w in items)
                self.stats.padded_samples += int(max_len * len(items))
                self.stats.encoder_input_frames += n_frames
                return embs_np

            else:
                raise ValueError(f"Unsupported call policy: {policy}")
