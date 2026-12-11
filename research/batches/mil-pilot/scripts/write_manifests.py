#!/usr/bin/env python3
"""Generate repo-safe ``cache-manifest.json`` and ``run-manifest.json`` from actual artifacts.

No private host path, IP, credential or raw audio is ever written.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from cache_build import cache_manifest_entry
from common import PILOT_DIR, SPLIT_SEED, git_head, private_dir, sha256_file, write_json


def build_cache_manifest() -> dict[str, Any]:
    root = private_dir() / "cache"
    entries: list[dict[str, Any]] = []
    if root.exists():
        for ds_dir in sorted(p for p in root.iterdir() if p.is_dir()):
            ds_name = "CREMA-D" if ds_dir.name == "cremad" else ("Emo-DB" if ds_dir.name == "emodb" else ds_dir.name)
            for kind_dir in sorted(p for p in ds_dir.iterdir() if p.is_dir() and (p / "key.json").exists()):
                entries.append(cache_manifest_entry(ds_name, kind_dir.name))
    return {
        "privacy_note": "All cache shards (.npz), trained model weights (.pt), and per-utterance prediction archives (.csv.gz) live strictly outside Git under $MIL_PILOT_PRIVATE_DIR.",
        "entries": entries,
    }


def build_run_manifest(pilot_dir: Path) -> dict[str, Any]:
    cfg_sha = sha256_file(pilot_dir / "pilot-config.json")
    split_lock = json.loads((pilot_dir / "split-lock.json").read_text())
    runs: list[dict[str, Any]] = []

    res_dir = pilot_dir / "results"
    executed_ids: set[str] = set()
    if res_dir.exists():
        for rd in sorted(p for p in res_dir.iterdir() if p.is_dir() and (p / "run-summary.json").exists()):
            s = json.loads((rd / "run-summary.json").read_text())
            executed_ids.add(rd.name)
            runs.append({
                "stage": "D1" if rd.name.startswith("d1_") else "D2",
                "run_id": rd.name,
                "status": "EXECUTED",
                "dataset": s["dataset"],
                "w_c": s["w_c"],
                "overlap": s["overlap"],
                "r": s["r"],
                "n_utts": s["n_utts"],
                "n_speakers": s["n_speakers"],
                "sel_seeds": s["sel_seeds"],
                "rand_seeds": s["rand_seeds"],
                "wall_s": s["wall_s"],
                "cache_key_b0": s["cache_key_b0"],
                "cache_key_chunks": s["cache_key_chunks"],
                "predictions_private_sha256": s["predictions_private_sha256"],
            })

    # Record planned-but-not-run D2/optional/VPS targets transparently
    planned_optional = [
        ("D2", "d2_cremad_w1.5_r0.5", "CREMA-D", 1.5, 0.0, 0.5),
        ("D2", "d2_emodb_w1.5_r0.5", "Emo-DB", 1.5, 0.0, 0.5),
        ("D2", "d2_cremad_w1_r0.25", "CREMA-D", 1.0, 0.0, 0.25),
        ("D2", "d2_cremad_w1_r0.75", "CREMA-D", 1.0, 0.0, 0.75),
        ("D2", "d2_cremad_w1_r1", "CREMA-D", 1.0, 0.0, 1.0),
        ("D2", "d2_emodb_w1_r0.25", "Emo-DB", 1.0, 0.0, 0.25),
        ("D2", "d2_emodb_w1_r0.75", "Emo-DB", 1.0, 0.0, 0.75),
        ("D2", "d2_emodb_w1_r1", "Emo-DB", 1.0, 0.0, 1.0),
        ("D2_optional", "d2_cremad_w2_r0.5", "CREMA-D", 2.0, 0.0, 0.5),
        ("D2_optional", "d2_emodb_w2_r0.5", "Emo-DB", 2.0, 0.0, 0.5),
    ]
    for stage, rid, ds, wc, ov, rat in planned_optional:
        if rid not in executed_ids:
            runs.append({
                "stage": stage,
                "run_id": rid,
                "status": "NOT_RUN",
                "dataset": ds,
                "w_c": wc,
                "overlap": ov,
                "r": rat,
                "reason": "Deferred to local/Colab extended run (CPU compute budget prioritized D1 minimum + w=1.0 budget sweep + P2-full CPU benchmark)",
            })

    # CPU benchmarks
    cpu_meta_path = pilot_dir / "cpu-bench-meta.json"
    if cpu_meta_path.exists():
        cm = json.loads(cpu_meta_path.read_text())
        runs.append({
            "stage": "6E_P2_FULL",
            "run_id": cm["run_id"],
            "status": "EXECUTED",
            "environment_id": cm["environment_id"],
            "environment_label": cm["environment_label"],
            "real_dev_counts": cm["real_dev_counts"],
            "synthetic_durations_s": cm["synthetic_durations_s"],
            "conditions": cm["conditions"],
            "repetitions": cm["repetitions"],
            "total_rows": cm["total_rows"],
            "bench_wall_s": cm["bench_wall_s"],
            "raw_csv_sha256": cm["raw_csv_sha256"],
        })
    else:
        runs.append({"stage": "6E_P2_FULL", "run_id": "cpu_local_cgrp_2vcpu_4gb", "status": "NOT_RUN"})

    runs.append({
        "stage": "6E_VPS_ACTUAL",
        "run_id": "cpu_vps_2vcpu_4gb",
        "status": "NOT_RUN",
        "reason": "No separate Phase 6 authorization to touch shared production/EVA VPS host; proxy benchmark kept strictly separate from VPS claims.",
    })

    d0_path = pilot_dir / "d0-sanity.json"
    return {
        "git_head": git_head(),
        "split_seed": SPLIT_SEED,
        "pilot_config_sha256": cfg_sha,
        "split_manifest_sha256": split_lock["manifest_sha256"],
        "exclusion_manifest_sha256": split_lock["exclusion_manifest_sha256"],
        "d0_sanity_status": "PASS" if (d0_path.exists() and json.loads(d0_path.read_text()).get("d0_pass")) else "NOT_RUN",
        "runs": runs,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot-dir", type=Path, default=PILOT_DIR)
    a = ap.parse_args()
    write_json(a.pilot_dir / "cache-manifest.json", build_cache_manifest())
    write_json(a.pilot_dir / "run-manifest.json", build_run_manifest(a.pilot_dir))
    print("wrote cache-manifest.json and run-manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
