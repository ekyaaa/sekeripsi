#!/usr/bin/env python3
"""Single entrypoint for the Phase 6 MIL pilot: preflight -> cache -> train/quality -> cpu -> summarize.

Examples (inside the Phase 5B image; see README.md for exact docker commands)::

    python3 cli.py cache   --checkpoint-dir /ckpt --dataset-dir /data --datasets Emo-DB CREMA-D --w-c 1.0
    python3 cli.py quality --dataset-dir /data --datasets Emo-DB CREMA-D --w-c 1.0 --r 0.5
    python3 cli.py summarize

All sub-commands are resume-safe and config driven (``pilot-config.json``). No path is hard-coded:
datasets/checkpoint are passed by argument, private output/cache by ``MIL_PILOT_PRIVATE_DIR``.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from common import PILOT_DIR, private_dir

CONFIG = PILOT_DIR / "pilot-config.json"
DS_DIRS = {"CREMA-D": "cremad", "Emo-DB": "emodb"}


def load_config() -> dict:
    return json.loads(CONFIG.read_text())


def index(dataset: str, dataset_dir: Path):
    from dataio import index_cremad, index_emodb

    root = dataset_dir / DS_DIRS[dataset]
    return index_cremad(root) if dataset == "CREMA-D" else index_emodb(root)


def cmd_cache(a: argparse.Namespace) -> int:
    from backbone import FrozenBackbone
    from cache_build import build_stream
    from geometry import Geometry

    cfg = load_config()
    bb = FrozenBackbone(Path(a.checkpoint_dir), threads=a.threads, interop_threads=1,
                        allowlist=cfg["backbone"]["decoder_allowlist_exact"])
    print("backbone loaded; load audit:", bb.load_audit["n_missing"], "allowlisted missing keys", flush=True)
    for ds in a.datasets:
        recs = index(ds, Path(a.dataset_dir))
        if not a.skip_b0:
            build_stream(ds, recs, "b0", None, bb, threads=a.threads)
        for w_c in a.w_c:
            g = Geometry(w_c=w_c, overlap=0.0, min_input=cfg["backbone"]["min_input_samples"])
            build_stream(ds, recs, "chunks_" + g.key(), g, bb, threads=a.threads)
    return 0


def cmd_quality(a: argparse.Namespace) -> int:
    from geometry import Geometry
    from mil_model import MILConfig
    from quality_run import run_quality

    cfg = load_config()
    m = cfg["mil"]
    mil_cfg = MILConfig(d_hidden=m["d_hidden"], d_attn=m["d_attn"], dropout=m["dropout"], gated=m["gated"], lr=m["lr"],
                        weight_decay=m["weight_decay"], max_epochs=m["max_epochs"], patience=m["patience"],
                        batch_size=m["batch_size"], threads=a.threads)
    for ds in a.datasets:
        recs = index(ds, Path(a.dataset_dir))
        for w_c in a.w_c:
            for r in a.r:
                g = Geometry(w_c=w_c, overlap=0.0, min_input=cfg["backbone"]["min_input_samples"])
                run_id = f"{a.tag}_{ds.lower().replace('-', '')}_w{w_c:g}_r{r:g}"
                out_repo = PILOT_DIR / "results" / run_id
                if (out_repo / "run-summary.json").exists() and not a.force:
                    print(f"[skip] {run_id} exists (use --force to rerun under a NEW --tag)")
                    continue
                t0 = time.perf_counter()
                run_quality(ds, recs, g, r, run_id=run_id, out_repo=out_repo, out_private=private_dir() / "out",
                            mil_cfg=mil_cfg)
                print(f"[done] {run_id} in {time.perf_counter() - t0:.1f}s", flush=True)
    return 0


def cmd_preflight(a: argparse.Namespace) -> int:
    import subprocess

    cmd = [sys.executable, str(Path(__file__).parent / "preflight.py"),
           "--cremad-dir", str(Path(a.dataset_dir) / "cremad"),
           "--emodb-dir", str(Path(a.dataset_dir) / "emodb"),
           "--out-dir", str(PILOT_DIR)]
    if a.cremad_official_dir:
        cmd += ["--cremad-official-dir", a.cremad_official_dir]
    return subprocess.call(cmd)


def cmd_d0(a: argparse.Namespace) -> int:
    import subprocess

    cmd = [sys.executable, str(Path(__file__).parent / "sanity_d0.py"),
           "--checkpoint-dir", a.checkpoint_dir,
           "--dataset-dir", a.dataset_dir,
           "--allowlist-json", str(CONFIG),
           "--out", str(PILOT_DIR / "d0-sanity.json"),
           "--threads", str(a.threads)]
    return subprocess.call(cmd)


def cmd_cpu(a: argparse.Namespace) -> int:
    import subprocess

    cmd = [sys.executable, str(Path(__file__).parent / "cpu_bench.py"),
           "--checkpoint-dir", a.checkpoint_dir,
           "--dataset-dir", a.dataset_dir,
           "--cremad-model-run", a.cremad_model_run,
           "--emodb-model-run", a.emodb_model_run,
           "--selector-seed", str(a.selector_seed),
           "--w-c", str(a.w_c), "--r", str(a.r),
           "--cremad-n", str(a.cremad_n), "--emodb-n", str(a.emodb_n),
           "--warmup", str(a.warmup), "--repetitions", str(a.repetitions),
           "--threads", str(a.threads), "--interop-threads", str(a.interop_threads),
           "--environment-id", a.environment_id]
    if a.is_target_vps:
        cmd.append("--is-target-vps")
    return subprocess.call(cmd)


def cmd_summarize(a: argparse.Namespace) -> int:
    from summarize import summarize_all

    summarize_all(PILOT_DIR)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("preflight", help="Phase 6A dataset provenance, locked splits, and support audit")
    pp.add_argument("--dataset-dir", required=True, help="dir containing cremad/ and emodb/")
    pp.add_argument("--cremad-official-dir", default=None)
    pp.set_defaults(fn=cmd_preflight)

    pc = sub.add_parser("cache", help="build offline B0/B1 embedding+feature caches (dev only, private)")
    pc.add_argument("--checkpoint-dir", required=True)
    pc.add_argument("--dataset-dir", required=True, help="dir containing cremad/ and emodb/")
    pc.add_argument("--datasets", nargs="+", default=["Emo-DB", "CREMA-D"], choices=list(DS_DIRS))
    pc.add_argument("--w-c", nargs="+", type=float, default=[1.0])
    pc.add_argument("--threads", type=int, default=6)
    pc.add_argument("--skip-b0", action="store_true")
    pc.set_defaults(fn=cmd_cache)

    pd0 = sub.add_parser("d0", help="Stage D0 small real end-to-end sanity check")
    pd0.add_argument("--checkpoint-dir", required=True)
    pd0.add_argument("--dataset-dir", required=True)
    pd0.add_argument("--threads", type=int, default=2)
    pd0.set_defaults(fn=cmd_d0)

    pq = sub.add_parser("quality", help="train selectors/heads and evaluate on dev folds from cache")
    pq.add_argument("--dataset-dir", required=True)
    pq.add_argument("--datasets", nargs="+", default=["Emo-DB", "CREMA-D"], choices=list(DS_DIRS))
    pq.add_argument("--w-c", nargs="+", type=float, default=[1.0])
    pq.add_argument("--r", nargs="+", type=float, default=[0.5])
    pq.add_argument("--threads", type=int, default=2)
    pq.add_argument("--tag", default="d1")
    pq.add_argument("--force", action="store_true")
    pq.set_defaults(fn=cmd_quality)

    pcpu = sub.add_parser("cpu", help="Phase 6E uncached CPU end-to-end benchmark (P2-full)")
    pcpu.add_argument("--checkpoint-dir", required=True)
    pcpu.add_argument("--dataset-dir", required=True)
    pcpu.add_argument("--cremad-model-run", default="d1_cremad_w1_r0.5")
    pcpu.add_argument("--emodb-model-run", default="d1_emodb_w1_r0.5")
    pcpu.add_argument("--selector-seed", type=int, default=17)
    pcpu.add_argument("--w-c", type=float, default=1.0)
    pcpu.add_argument("--r", type=float, default=0.5)
    pcpu.add_argument("--cremad-n", type=int, default=30)
    pcpu.add_argument("--emodb-n", type=int, default=30)
    pcpu.add_argument("--warmup", type=int, default=2)
    pcpu.add_argument("--repetitions", type=int, default=5)
    pcpu.add_argument("--threads", type=int, default=2)
    pcpu.add_argument("--interop-threads", type=int, default=1)
    pcpu.add_argument("--environment-id", default="local_cgrp_2vcpu_4gb")
    pcpu.add_argument("--is-target-vps", action="store_true")
    pcpu.set_defaults(fn=cmd_cpu)

    ps = sub.add_parser("summarize", help="aggregate per-run result dirs and raw CPU logs into top-level CSVs")
    ps.set_defaults(fn=cmd_summarize)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
