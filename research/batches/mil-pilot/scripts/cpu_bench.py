#!/usr/bin/env python3
"""Phase 6E: Real uncached CPU end-to-end inference benchmark (Gate P2-full).

Runs strictly on CPU (2 threads, interop 1, FP32, concurrency 1) inside the hard-limited
4,000,000,000-byte zero-swap container proxy. NEVER imports or reads any embedding/feature cache.
Uses real trained MIL selectors and Mode-A heads from the outer fold that did NOT see each
benchmark utterance during training.
"""

from __future__ import annotations

import argparse
import csv
import gc
import hashlib
import json
import os
import random
import signal
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import torch

from backbone import FrozenBackbone
from common import (
    CHECKPOINT_REVISION,
    CHECKPOINT_SHA256,
    PILOT_DIR,
    SPLIT_SEED,
    git_head,
    private_dir,
    sha256_file,
    sha256_obj,
    write_json,
)
from dataio import CREMAD_CLASSES, EMODB_CLASSES, UttRecord, dev_records, index_cremad, index_emodb, load_audio, outer_folds
from env_probe import ResourceSampler, collect_environment_fingerprint, read_memory_snapshot  # Phase 5B
from geometry import Geometry, budget, n_chunks, stratum
from model_store import load_fold_heads, load_selector
from online_pipeline import OnlineInferencePipeline
from workload_builder import generate_synthetic_waveform  # Phase 5B

BENCH_SELECT_SEED = 20261211
BENCH_ORDER_SEED = 20261219


class BenchTimeout(TimeoutError):
    pass


def _alarm_handler(signum, frame):
    raise BenchTimeout("per-request timeout exceeded")


def select_stratified_dev(
    records: list[UttRecord],
    *,
    target_n: int,
    geom: Geometry,
    r: float,
    seed: int = BENCH_SELECT_SEED,
) -> list[tuple[UttRecord, str]]:
    """Pre-selected stratified dev sample across duration quantiles, speakers, classes, and N/K strata."""
    dev = sorted(dev_records(records), key=lambda x: (x.n_samples or 0, x.utt_id))
    folds = outer_folds(records)
    spk_to_outer: dict[str, str] = {}
    for fd in folds:
        for s in fd["test_speakers"]:
            spk_to_outer[s] = fd["outer_id"]

    # Deterministic quantile bins across duration, preferring unused speaker & class diversity
    chosen: list[tuple[UttRecord, str]] = []
    used_ids: set[str] = set()
    used_spks: dict[str, int] = defaultdict(int)
    used_cls: dict[str, int] = defaultdict(int)
    n_dev = len(dev)
    bins = min(target_n, n_dev)
    rng = random.Random(seed)
    for b in range(bins):
        lo = (b * n_dev) // bins
        hi = max(lo + 1, ((b + 1) * n_dev) // bins)
        bucket = [rec for rec in dev[lo:hi] if rec.utt_id not in used_ids]
        if not bucket:
            continue
        rng.shuffle(bucket)
        bucket.sort(key=lambda rec: (used_spks[rec.speaker], used_cls[rec.label], rec.utt_id))
        pick = bucket[0]
        used_ids.add(pick.utt_id)
        used_spks[pick.speaker] += 1
        used_cls[pick.label] += 1
        chosen.append((pick, spk_to_outer[pick.speaker]))
    return chosen


def _anon(ds: str, spk: str) -> str:
    return f"{ds}_spk_{hashlib.sha256(spk.encode()).hexdigest()[:8]}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoint-dir", required=True, type=Path)
    ap.add_argument("--dataset-dir", required=True, type=Path)
    ap.add_argument("--cremad-model-run", default="d1_cremad_w1_r0.5")
    ap.add_argument("--emodb-model-run", default="d1_emodb_w1_r0.5")
    ap.add_argument("--selector-seed", type=int, default=17)
    ap.add_argument("--w-c", type=float, default=1.0)
    ap.add_argument("--r", type=float, default=0.5)
    ap.add_argument("--cremad-n", type=int, default=30)
    ap.add_argument("--emodb-n", type=int, default=30)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--repetitions", type=int, default=5)
    ap.add_argument("--conditions", nargs="+", default=["B0", "B1", "B5", "B3", "B4", "B7", "B_uniform", "B2"])
    ap.add_argument("--seq-ablation-n", type=int, default=10, help="paired sequential vs bucketed ablation count (0=skip)")
    ap.add_argument("--include-synthetic", action="store_true", default=True)
    ap.add_argument("--no-synthetic", dest="include_synthetic", action="store_false")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--interop-threads", type=int, default=1)
    ap.add_argument("--timeout-s", type=int, default=120)
    ap.add_argument("--environment-id", default="local_cgrp_2vcpu_4gb")
    ap.add_argument("--memory-definition", default="4GB_DECIMAL_4000000000B")
    ap.add_argument("--is-target-vps", action="store_true")
    ap.add_argument("--out-dir", type=Path, default=PILOT_DIR)
    a = ap.parse_args()

    os.environ["OMP_NUM_THREADS"] = str(a.threads)
    os.environ["MKL_NUM_THREADS"] = str(a.threads)
    os.environ["OPENBLAS_NUM_THREADS"] = str(a.threads)
    os.environ["NUMEXPR_NUM_THREADS"] = str(a.threads)
    torch.set_num_threads(a.threads)
    # Note: torch.set_num_interop_threads(a.interop_threads) is called once inside FrozenBackbone.

    cfg = json.loads((PILOT_DIR / "pilot-config.json").read_text())
    config_hash = sha256_file(PILOT_DIR / "pilot-config.json")[:16]
    split_lock = json.loads((PILOT_DIR / "split-lock.json").read_text())
    manifest_hash = split_lock["manifest_sha256"][:16]
    geom = Geometry(w_c=a.w_c, overlap=0.0, min_input=cfg["backbone"]["min_input_samples"])

    # Baseline memory before loading backbone
    mem_before_load = read_memory_snapshot()

    # Cold load timing + memory spike measurement
    t_load0 = time.perf_counter()
    with ResourceSampler(interval_ms=25.0) as load_sampler:
        backbone = FrozenBackbone(
            a.checkpoint_dir,
            threads=a.threads,
            interop_threads=a.interop_threads,
            allowlist=cfg["backbone"]["decoder_allowlist_exact"],
            verify_hash=True,
        )
    cold_load_s = time.perf_counter() - t_load0
    load_mem_summary = load_sampler.summary()
    gc.collect()
    mem_warm_resident = read_memory_snapshot()

    env_fp = collect_environment_fingerprint(
        environment_id=a.environment_id,
        is_target_vps=a.is_target_vps,
        competing_workload_note="local_workstation_host_with_cgroup_hard_limit" if not a.is_target_vps else "shared_vps",
        memory_definition=a.memory_definition,
        git_commit=git_head(),
        checkpoint_revision=CHECKPOINT_REVISION,
        checkpoint_sha256=CHECKPOINT_SHA256,
        dtype="float32",
        concurrency=1,
    )
    write_json(a.out_dir / "environment.json", env_fp)

    pipe = OnlineInferencePipeline(backbone, geom, max_batch=8)

    # Load real dev stratified utterances & corresponding outer-fold models (NEVER seen during training!)
    cre_recs = index_cremad(a.dataset_dir / "cremad")
    emo_recs = index_emodb(a.dataset_dir / "emodb")
    cre_pick = select_stratified_dev(cre_recs, target_n=a.cremad_n, geom=geom, r=a.r)
    emo_pick = select_stratified_dev(emo_recs, target_n=a.emodb_n, geom=geom, r=a.r)

    models_root = private_dir() / "models"
    loaded_models: dict[tuple[str, str], tuple[Any, Any, Any, Any, str]] = {}

    def get_models(ds: str, outer_id: str):
        key = (ds, outer_id)
        if key not in loaded_models:
            run_name = a.cremad_model_run if ds == "CREMA-D" else a.emodb_model_run
            d = models_root / run_name
            h0, h1 = load_fold_heads(d, outer_id)
            mil, sc = load_selector(d, outer_id, a.selector_seed)
            mhash = sha256_file(d / f"{outer_id}_sel{a.selector_seed}.pt")[:16]
            loaded_models[key] = (h0, h1, mil, sc, mhash)
        return loaded_models[key]

    # Pre-decode waveforms into memory (WAV I/O explicitly outside timing boundary, logged consistently)
    work_items: list[dict[str, Any]] = []
    for ds, picked, classes in (
        ("CREMA-D", cre_pick, CREMAD_CLASSES),
        ("Emo-DB", emo_pick, EMODB_CLASSES),
    ):
        for rec, outer_id in picked:
            wav = load_audio(rec)
            work_items.append({
                "workload_kind": "real_dev",
                "dataset": ds,
                "outer_id": outer_id,
                "speaker_anon": _anon(ds, rec.speaker),
                "utt_id": rec.utt_id,
                "y_true": rec.label,
                "classes": classes,
                "wav": wav,
                "L_samples": int(wav.size),
                "dur_s": float(wav.size) / 16000.0,
            })

    synth_items: list[dict[str, Any]] = []
    if a.include_synthetic:
        for dur in (1.0, 2.0, 3.0, 5.0, 8.0, 12.0):
            wav = generate_synthetic_waveform(dur, seed=5000 + int(dur * 10))
            synth_items.append({
                "workload_kind": "synthetic_scaling",
                "dataset": "synthetic_scaling",
                "outer_id": "cremad_f0",  # uses real trained model weights for realistic selector timing
                "speaker_anon": "syn_none",
                "utt_id": f"syn_{dur:g}s",
                "y_true": "",
                "classes": CREMAD_CLASSES,
                "wav": wav,
                "L_samples": int(wav.size),
                "dur_s": float(wav.size) / 16000.0,
            })

    # Cold first forward measurement (separately labeled)
    first_item = work_items[0]
    h0, h1, mil, sc, mhash = get_models(first_item["dataset"], first_item["outer_id"])
    with ResourceSampler(interval_ms=20.0) as rs_cold:
        cold_res = pipe.run_one(
            first_item["wav"], condition="B5", r=a.r, head0=h0, head1=h1, mil_model=mil, scaler=sc,
            batch_policy="same_length_bucket", seed=a.selector_seed, fold_id=first_item["outer_id"],
            utt_id=first_item["utt_id"],
        )
    cold_first_mem = rs_cold.summary()

    # Warmup passes
    for wi in range(a.warmup):
        for cond in ("B0", "B1", "B5"):
            _ = pipe.run_one(
                first_item["wav"], condition=cond, r=a.r, head0=h0, head1=h1, mil_model=mil, scaler=sc,
                batch_policy="same_length_bucket", seed=a.selector_seed, fold_id=first_item["outer_id"],
                utt_id=first_item["utt_id"],
            )

    run_id = f"cpu_{a.environment_id}_w{a.w_c:g}_r{a.r:g}"
    raw_rows: list[dict[str, Any]] = []
    signal.signal(signal.SIGALRM, _alarm_handler)

    def exec_and_log(item: dict[str, Any], cond: str, rep: int, warm_or_cold: str, batch_policy: str) -> None:
        model_ds = "CREMA-D" if item["dataset"] == "synthetic_scaling" else item["dataset"]
        h0, h1, mil, sc, mhash = get_models(model_ds, item["outer_id"])
        status = "ok"
        res = None
        err_msg = ""
        signal.alarm(a.timeout_s)
        try:
            with ResourceSampler(interval_ms=20.0) as rs:
                res = pipe.run_one(
                    item["wav"], condition=cond, r=a.r, head0=h0, head1=h1, mil_model=mil, scaler=sc,
                    batch_policy=batch_policy, seed=a.selector_seed, fold_id=item["outer_id"],
                    utt_id=item["utt_id"],
                )
            msum = rs.summary()
        except BenchTimeout as exc:
            status = "timeout"
            err_msg = str(exc)
            msum = read_memory_snapshot()
        except MemoryError as exc:
            status = "oom"
            err_msg = str(exc)
            msum = read_memory_snapshot()
        except Exception as exc:  # noqa: BLE001
            status = "error"
            err_msg = f"{type(exc).__name__}: {exc}"
            msum = read_memory_snapshot()
        finally:
            signal.alarm(0)

        y_pred_lbl = item["classes"][res.y_pred] if (res is not None and item["classes"]) else ""
        raw_rows.append({
            "run_id": run_id,
            "git_commit": git_head(),
            "config_hash": config_hash,
            "manifest_hash": manifest_hash,
            "model_hash": mhash,
            "environment_id": a.environment_id,
            "environment_label": env_fp["environment_label"],
            "cpu_threads": a.threads,
            "quality_path_cache_flag": "NO_CACHE",
            "warm_or_cold": warm_or_cold,
            "workload_kind": item["workload_kind"],
            "dataset": item["dataset"],
            "fold": item["outer_id"],
            "speaker_group": item["speaker_anon"],
            "utt_id": item["utt_id"],
            "condition": cond,
            "batch_policy": res.batch_policy if res else batch_policy,
            "w_c": a.w_c,
            "overlap": 0.0,
            "r": a.r,
            "seed": a.selector_seed,
            "repetition": rep,
            "L_samples": item["L_samples"],
            "duration_s": round(item["dur_s"], 6),
            "N": res.n_chunks if res else "",
            "K": res.k_selected if res else "",
            "stratum": res.stratum if res else "",
            "bypass_reason": res.bypass_reason if res else "",
            "selected_idx": " ".join(map(str, res.selected_idx)) if res else "",
            "selected_valid_samples": res.selected_valid_samples if res else "",
            "selected_tensor_samples": res.selected_tensor_samples if res else "",
            "unique_samples": res.unique_samples if res else "",
            "backbone_items": res.backbone_items if res else "",
            "backbone_calls": res.backbone_calls if res else "",
            "encoder_input_frames": res.encoder_input_frames if res else "",
            "preprocess_ms": round(res.preprocess_ms, 4) if res else "",
            "feature_ms": round(res.feature_ms, 4) if res else "",
            "selector_ms": round(res.selector_ms, 4) if res else "",
            "backbone_ms": round(res.backbone_ms, 4) if res else "",
            "aggregation_ms": round(res.aggregation_ms, 4) if res else "",
            "e2e_ms": round(res.e2e_ms, 4) if res else "",
            "unaccounted_ms": round(res.unaccounted_ms, 4) if res else "",
            "rtf": round((res.e2e_ms / 1000.0) / item["dur_s"], 6) if res else "",
            "peak_rss_mib": msum.get("peak_rss_mb", msum.get("process_rss_mb", "")),
            "cgroup_sampled_peak_mib": msum.get("cgroup_peak_sampled_mb", msum.get("cgroup_current_mb", "")),
            "cgroup_hwm_cumulative_mib": msum.get("cgroup_hwm_peak_mb", msum.get("cgroup_peak_mb", "")),
            "swap_mib": msum.get("cgroup_swap_peak_mb", msum.get("cgroup_swap_current_mb", "")),
            "cgroup_oom_events": msum.get("cgroup_oom_events", ""),
            "status": status,
            "error_note": err_msg,
            "y_true": item["y_true"],
            "y_pred": y_pred_lbl,
            "score_vector_hash": res.score_vector_hash if res else "",
        })

    # Log the cold first forward row explicitly
    raw_rows.append({
        "run_id": run_id, "git_commit": git_head(), "config_hash": config_hash, "manifest_hash": manifest_hash,
        "model_hash": mhash, "environment_id": a.environment_id, "environment_label": env_fp["environment_label"],
        "cpu_threads": a.threads, "quality_path_cache_flag": "NO_CACHE", "warm_or_cold": "cold_first_forward",
        "workload_kind": first_item["workload_kind"], "dataset": first_item["dataset"], "fold": first_item["outer_id"],
        "speaker_group": first_item["speaker_anon"], "utt_id": first_item["utt_id"], "condition": "B5",
        "batch_policy": cold_res.batch_policy, "w_c": a.w_c, "overlap": 0.0, "r": a.r, "seed": a.selector_seed,
        "repetition": 0, "L_samples": first_item["L_samples"], "duration_s": round(first_item["dur_s"], 6),
        "N": cold_res.n_chunks, "K": cold_res.k_selected, "stratum": cold_res.stratum,
        "bypass_reason": cold_res.bypass_reason, "selected_idx": " ".join(map(str, cold_res.selected_idx)),
        "selected_valid_samples": cold_res.selected_valid_samples,
        "selected_tensor_samples": cold_res.selected_tensor_samples, "unique_samples": cold_res.unique_samples,
        "backbone_items": cold_res.backbone_items, "backbone_calls": cold_res.backbone_calls,
        "encoder_input_frames": cold_res.encoder_input_frames, "preprocess_ms": round(cold_res.preprocess_ms, 4),
        "feature_ms": round(cold_res.feature_ms, 4), "selector_ms": round(cold_res.selector_ms, 4),
        "backbone_ms": round(cold_res.backbone_ms, 4), "aggregation_ms": round(cold_res.aggregation_ms, 4),
        "e2e_ms": round(cold_res.e2e_ms, 4), "unaccounted_ms": round(cold_res.unaccounted_ms, 4),
        "rtf": round((cold_res.e2e_ms / 1000.0) / first_item["dur_s"], 6),
        "peak_rss_mib": cold_first_mem.get("peak_rss_mb", ""),
        "cgroup_sampled_peak_mib": cold_first_mem.get("cgroup_peak_sampled_mb", ""),
        "cgroup_hwm_cumulative_mib": cold_first_mem.get("cgroup_hwm_peak_mb", ""),
        "swap_mib": cold_first_mem.get("cgroup_swap_peak_mb", ""),
        "cgroup_oom_events": cold_first_mem.get("cgroup_oom_events", ""),
        "status": "ok", "error_note": "", "y_true": first_item["y_true"],
        "y_pred": first_item["classes"][cold_res.y_pred], "score_vector_hash": cold_res.score_vector_hash,
    })

    # Build interleaved schedule (randomized per repetition with logged seed to reduce thermal/load drift)
    rng_ord = random.Random(BENCH_ORDER_SEED)
    t_bench0 = time.perf_counter()

    # 1. Real dev speech benchmark (same_length_bucket)
    print(f"[cpu_bench] real dev: {len(work_items)} utts x {len(a.conditions)} conds x {a.repetitions} reps", flush=True)
    for rep in range(1, a.repetitions + 1):
        t_r = time.perf_counter()
        pairs = [(item, cond) for item in work_items for cond in a.conditions]
        rng_ord.shuffle(pairs)
        for item, cond in pairs:
            exec_and_log(item, cond, rep, "warm", "same_length_bucket")
        print(f"[cpu_bench] real dev rep {rep}/{a.repetitions} ({len(pairs)} calls) in {time.perf_counter()-t_r:.1f}s", flush=True)

    # 2. Paired sequential vs same_length_bucket ablation on a deterministic subset (half CREMA-D, half Emo-DB)
    if a.seq_ablation_n > 0:
        half = max(1, a.seq_ablation_n // 2)
        cre_sub = [x for x in work_items if x["dataset"] == "CREMA-D"]
        emo_sub = [x for x in work_items if x["dataset"] == "Emo-DB"]
        step_c = max(1, len(cre_sub) // half)
        step_e = max(1, len(emo_sub) // half)
        ab_items = cre_sub[::step_c][:half] + emo_sub[::step_e][:half]
        print(f"[cpu_bench] sequential ablation: {len(ab_items)} utts x (B1, B5) x {a.repetitions} reps", flush=True)
        for rep in range(1, a.repetitions + 1):
            pairs = [(item, cond) for item in ab_items for cond in ("B1", "B5")]
            rng_ord.shuffle(pairs)
            for item, cond in pairs:
                exec_and_log(item, cond, rep, "warm", "sequential_official")

    # 3. Synthetic scaling 1..12 s (separate workload_kind, NOT SER quality)
    if synth_items:
        print(f"[cpu_bench] synthetic scaling: {len(synth_items)} durs x (B0, B1, B5, B_uniform) x {a.repetitions} reps", flush=True)
        for rep in range(1, a.repetitions + 1):
            pairs = [(item, cond) for item in synth_items for cond in ("B0", "B1", "B5", "B_uniform")]
            rng_ord.shuffle(pairs)
            for item, cond in pairs:
                exec_and_log(item, cond, rep, "warm", "same_length_bucket")

    mem_after = read_memory_snapshot()
    bench_wall_s = time.perf_counter() - t_bench0

    # Write raw CSV
    raw_csv = a.out_dir / "metrics-raw.csv"
    cols = list(raw_rows[0].keys())
    with raw_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(raw_rows)

    meta = {
        "run_id": run_id,
        "environment_id": a.environment_id,
        "environment_label": env_fp["environment_label"],
        "bench_select_seed": BENCH_SELECT_SEED,
        "bench_order_seed": BENCH_ORDER_SEED,
        "selector_seed": a.selector_seed,
        "w_c": a.w_c,
        "r": a.r,
        "warmup": a.warmup,
        "repetitions": a.repetitions,
        "conditions": a.conditions,
        "real_dev_counts": {
            "CREMA-D": sum(1 for x in work_items if x["dataset"] == "CREMA-D"),
            "Emo-DB": sum(1 for x in work_items if x["dataset"] == "Emo-DB"),
        },
        "synthetic_durations_s": [x["dur_s"] for x in synth_items],
        "cold_load_s": round(cold_load_s, 3),
        "mem_before_load": mem_before_load,
        "load_mem_summary": load_mem_summary,
        "mem_warm_resident": mem_warm_resident,
        "mem_after_benchmark": mem_after,
        "total_rows": len(raw_rows),
        "bench_wall_s": round(bench_wall_s, 2),
        "raw_csv_sha256": sha256_file(raw_csv),
    }
    write_json(a.out_dir / "cpu-bench-meta.json", meta)
    print(f"[cpu_bench] DONE: {len(raw_rows)} rows in {bench_wall_s:.1f}s -> {raw_csv}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
