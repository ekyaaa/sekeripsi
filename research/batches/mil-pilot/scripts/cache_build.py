#!/usr/bin/env python3
"""Quality-path offline cache (Phase 6D): B0 full-utterance + B1 per-chunk embeddings and light features.

Development records only (``dataio.load_audio`` refuses holdout). Resume-safe: work is split in
shards; every shard stores its own cache-key hash and is skipped when already valid. The cache is
PRIVATE (outside Git). It is read ONLY by the quality path, never by the efficiency benchmark.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import numpy as np

from common import CHECKPOINT_SHA256, SCRIPTS_DIR, private_dir, sha256_obj
from dataio import UttRecord, dev_records, load_audio
from geometry import Geometry, build_bag

SHARD = 200
EMB_BATCH = 8


def code_hash() -> str:
    h = hashlib.sha256()
    for name in ("backbone.py", "geometry.py", "cache_build.py", "common.py"):
        h.update((SCRIPTS_DIR / name).read_bytes())
    return h.hexdigest()[:16]


def _feature_extractor():
    from features import FeatureConfig, LightweightFeatureExtractor  # Phase 5B module

    ext = LightweightFeatureExtractor(FeatureConfig())
    return ext, FeatureConfig().to_dict()


def cache_key(dataset: str, kind: str, recs: list[UttRecord], geom: Geometry | None, threads: int) -> dict[str, Any]:
    _, fcfg = _feature_extractor()
    return {
        "checkpoint_sha256": CHECKPOINT_SHA256,
        "dataset": dataset,
        "kind": kind,
        "audio_set_sha256": sha256_obj(sorted((r.utt_id, r.file_sha256) for r in recs)),
        "geometry": None if geom is None else {"w_c": geom.w_c, "overlap": geom.overlap, "min_input": geom.min_input},
        "feature_cfg": fcfg,
        "normalization": "F.layer_norm per input (official, applied inside backbone)",
        "batch_policy": f"same_length_buckets_max{EMB_BATCH}",
        "precision": "fp32",
        "code_hash": code_hash(),
        "threads": threads,
    }


def cache_dir(dataset: str, kind: str) -> Path:
    d = private_dir() / "cache" / dataset.lower().replace("-", "") / kind
    d.mkdir(parents=True, exist_ok=True)
    return d


def _shard_path(d: Path, i: int) -> Path:
    return d / f"shard_{i:04d}.npz"


def sorted_dev(records: list[UttRecord]) -> list[UttRecord]:
    return sorted(dev_records(records), key=lambda r: r.utt_id)


def build_stream(
    dataset: str,
    records: list[UttRecord],
    kind: str,
    geom: Geometry | None,
    backbone,
    *,
    threads: int,
    log=print,
) -> Path:
    """kind == 'b0' -> full-utterance embeddings; otherwise chunk embeddings+features for ``geom``."""
    recs = sorted_dev(records)
    d = cache_dir(dataset, kind)
    key = cache_key(dataset, kind, recs, geom, threads)
    key_hash = sha256_obj(key)
    (d / "key.json").write_text(json.dumps({"key_hash": key_hash, "key": key}, indent=1, sort_keys=True))
    ext, _ = _feature_extractor()
    n_shards = (len(recs) + SHARD - 1) // SHARD
    t_all = time.perf_counter()
    for si in range(n_shards):
        sp = _shard_path(d, si)
        if sp.exists():
            try:
                with np.load(sp, allow_pickle=False) as z:
                    if str(z["key_hash"]) == key_hash:
                        continue
            except Exception:
                pass
        part = recs[si * SHARD : (si + 1) * SHARD]
        t0 = time.perf_counter()
        waves = [load_audio(r) for r in part]
        if kind == "b0":
            emb = backbone.embed_bucketed(waves, max_batch=EMB_BATCH)
            np.savez(sp, key_hash=key_hash, utt_ids=np.array([r.utt_id for r in part]), emb=emb.astype(np.float32))
        else:
            assert geom is not None
            bags = [build_bag(w, geom) for w in waves]
            flat_waves = [cw for b in bags for cw in b.waves]
            emb = backbone.embed_bucketed(flat_waves, max_batch=EMB_BATCH)
            feats, rms, vl, pl, st, nch = [], [], [], [], [], []
            for b in bags:
                nch.append(b.n)
                for i, c in enumerate(b.chunks):
                    valid = b.waves[i][: c.valid_len]
                    feats.append(ext.extract_chunk(valid))
                    rms.append(float(np.sqrt(np.mean(valid.astype(np.float64) ** 2))))
                    vl.append(c.valid_len)
                    pl.append(int(b.proc_len[i]))
                    st.append(c.start)
            np.savez(
                sp,
                key_hash=key_hash,
                utt_ids=np.array([r.utt_id for r in part]),
                n_chunks=np.asarray(nch, dtype=np.int64),
                emb=emb.astype(np.float32),
                feat=np.stack(feats).astype(np.float32),
                rms=np.asarray(rms, dtype=np.float64),
                valid_len=np.asarray(vl, dtype=np.int64),
                proc_len=np.asarray(pl, dtype=np.int64),
                start=np.asarray(st, dtype=np.int64),
            )
        log(f"[cache {dataset}/{kind}] shard {si + 1}/{n_shards} {len(part)} utts in {time.perf_counter() - t0:.1f}s")
    log(f"[cache {dataset}/{kind}] done in {time.perf_counter() - t_all:.1f}s")
    return d


def load_stream(dataset: str, kind: str, records: list[UttRecord]) -> dict[str, np.ndarray]:
    """Concatenate shards in sorted-dev order; verify key hash + utterance order."""
    recs = sorted_dev(records)
    d = cache_dir(dataset, kind)
    kj = json.loads((d / "key.json").read_text())
    n_shards = (len(recs) + SHARD - 1) // SHARD
    parts: dict[str, list[np.ndarray]] = {}
    for si in range(n_shards):
        with np.load(_shard_path(d, si), allow_pickle=False) as z:
            if str(z["key_hash"]) != kj["key_hash"]:
                raise RuntimeError(f"stale cache shard {si} in {kind}")
            for name in z.files:
                if name != "key_hash":
                    parts.setdefault(name, []).append(z[name])
    out = {k: np.concatenate(v, axis=0) for k, v in parts.items()}
    expect = np.array([r.utt_id for r in recs])
    if not np.array_equal(out["utt_ids"], expect):
        raise RuntimeError("cache utterance order mismatch")
    out["key_hash"] = np.array(kj["key_hash"])
    return out


def cache_manifest_entry(dataset: str, kind: str) -> dict[str, Any]:
    d = cache_dir(dataset, kind)
    kj = json.loads((d / "key.json").read_text())
    shards = sorted(d.glob("shard_*.npz"))
    return {
        "dataset": dataset,
        "kind": kind,
        "key_hash": kj["key_hash"],
        "n_shards": len(shards),
        "total_bytes": int(sum(s.stat().st_size for s in shards)),
        "location": "PRIVATE (outside Git): $MIL_PILOT_PRIVATE_DIR/cache/<dataset>/<kind>/",
        "key": kj["key"],
    }
