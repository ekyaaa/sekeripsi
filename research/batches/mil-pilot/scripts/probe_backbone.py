#!/usr/bin/env python3
"""Probe the real frozen backbone: allowlist derivation and minimum viable input length.

Writes ``backbone-probe.json`` (small, repo-safe). Run inside the Phase 5B image::

    docker run --rm --cpus=2 --memory=6g -v "$PWD:/workspace:rw" -v "$CKPT_DIR:/ckpt:ro" \
      ser-smoke-5b:latest python3 /workspace/research/batches/mil-pilot/scripts/probe_backbone.py \
      --checkpoint-dir /ckpt --out /workspace/research/batches/mil-pilot/backbone-probe.json
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np

from backbone import FrozenBackbone
from common import CHECKPOINT_SHA256, write_json


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoint-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--threads", type=int, default=2)
    args = ap.parse_args()

    t0 = time.perf_counter()
    bb = FrozenBackbone(args.checkpoint_dir, threads=args.threads, allowlist=None)
    load_s = time.perf_counter() - t0

    rng = np.random.default_rng(7)
    lengths = [1, 2, 8, 80, 160, 240, 319, 320, 321, 399, 400, 401, 480, 640, 800, 960, 1600, 4000, 16000]
    rows = []
    for n in lengths:
        wav = (0.1 * rng.standard_normal(n)).astype(np.float32)
        try:
            emb = bb.embed_one(wav)
            rows.append({"n_samples": n, "ok": True, "finite": bool(np.all(np.isfinite(emb))), "error": ""})
        except Exception as exc:  # noqa: BLE001 - original error is the evidence
            rows.append({"n_samples": n, "ok": False, "finite": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}"})
    ok_lengths = [r["n_samples"] for r in rows if r["ok"] and r["finite"]]
    # First length from which every probed length is OK
    min_viable = None
    for r in rows:
        if all(x["ok"] and x["finite"] for x in rows if x["n_samples"] >= r["n_samples"]):
            min_viable = r["n_samples"]
            break
    write_json(
        args.out,
        {
            "checkpoint_sha256": CHECKPOINT_SHA256,
            "load_s": round(load_s, 2),
            "load_audit": bb.load_audit,
            "probe": rows,
            "smallest_length_with_all_larger_probes_ok": min_viable,
            "n_ok_lengths": len(ok_lengths),
        },
    )
    print("min viable (probed grid):", min_viable)
    for r in rows:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
