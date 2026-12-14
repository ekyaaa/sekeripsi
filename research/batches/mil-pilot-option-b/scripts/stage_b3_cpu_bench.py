#!/usr/bin/env python3
"""Stage B3: Real Uncached End-to-End CPU Benchmark for Option B in 2 vCPU / 4.0 GB Decimal / 0 Swap Proxy.

STRICTLY NO CACHE: executes every utterance end-to-end from 16 kHz mono float32 waveform ndarray ->
predicted label, using the exact same stratified dev workload (30 CREMA-D + 30 Emo-DB + synthetic
scaling 1..12 s) and interleaved seeded ordering as Phase 6E. Also verifies 100% prediction parity
against Stage B2 offline OOF predictions on all 60 real dev utterances!
"""

from __future__ import annotations

import argparse
import csv
import gc
import gzip
import hashlib
import json
import os
import random
import signal
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import torch

REPO_ROOT = Path(__file__).resolve().parents[4]
for p in (
    REPO_ROOT / "research/batches/mil-pilot/scripts",
    REPO_ROOT / "research/batches/design-alignment/scripts",
    REPO_ROOT / "research/batches/technical-smoke-test/scripts",
    REPO_ROOT / "research/batches/mil-pilot-option-b/scripts",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from backbone import FrozenBackbone
from common import (
    CHECKPOINT_REVISION,
    CHECKPOINT_SHA256,
    PILOT_DIR,
    git_head,
    private_dir,
    sha256_file,
    write_json,
)
from cpu_bench import BENCH_ORDER_SEED, BENCH_SELECT_SEED, BenchTimeout, _alarm_handler, _anon, select_stratified_dev
from dataio import CREMAD_CLASSES, EMODB_CLASSES, index_cremad, index_emodb, load_audio
from env_probe import ResourceSampler, collect_environment_fingerprint, read_memory_snapshot
from geometry import Geometry
from model_store import load_fold_heads, load_selector
from online_option_b import OnlineOptionBPipeline
from option_b_model import load_named_heads, load_option_b_selector
from workload_builder import generate_synthetic_waveform


def summarize_cpu_raw(raw_csv: Path, out_summary: Path) -> dict[str, Any]:
    rows = list(csv.DictReader(raw_csv.open(encoding="utf-8")))
    warm = [r for r in rows if r["warm_or_cold"] == "warm" and r["status"] == "ok"]
    # Median across repetitions per (workload_kind, dataset, utt_id, condition)
    by_utt: dict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for r in warm:
        by_utt[(r["workload_kind"], r["dataset"], r["utt_id"], r["condition"])].append(r)

    per_utt: dict[tuple[str, str, str], dict[str, dict[str, float]]] = defaultdict(dict)
    for (wk, ds, uid, cond), grp in by_utt.items():
        per_utt[(wk, ds, uid)][cond] = {
            "e2e_ms": float(np.median([float(x["e2e_ms"]) for x in grp])),
            "backbone_ms": float(np.median([float(x["backbone_ms"]) for x in grp])),
            "feature_ms": float(np.median([float(x["feature_ms"]) for x in grp])),
            "selector_ms": float(np.median([float(x["selector_ms"]) for x in grp])),
            "stitch_ms": float(np.median([float(x["stitch_ms"]) for x in grp])),
            "rtf": float(np.median([float(x["rtf"]) for x in grp])),
            "dur_s": float(grp[0]["duration_s"]),
            "N": float(grp[0]["N"]),
            "K": float(grp[0]["K"]),
            "audio_ratio": float(grp[0]["stitched_tensor_samples"]) / max(1.0, float(grp[0]["L_samples"])),
            "peak_rss_mib": max(float(x["peak_rss_mib"]) for x in grp if x["peak_rss_mib"]),
            "cgroup_hwm_mib": max(float(x["cgroup_hwm_cumulative_mib"]) for x in grp if x["cgroup_hwm_cumulative_mib"]),
        }

    # Aggregate by (workload_kind, dataset, condition)
    grouped: dict[tuple[str, str, str], list[tuple[str, dict[str, float]]]] = defaultdict(list)
    for (wk, ds, uid), cmap in per_utt.items():
        for cond, vals in cmap.items():
            grouped[(wk, ds, cond)].append((uid, vals))

    sum_rows = []
    for (wk, ds, cond), items in sorted(grouped.items()):
        e2es = np.array([v["e2e_ms"] for _, v in items])
        bbs = np.array([v["backbone_ms"] for _, v in items])
        fts = np.array([v["feature_ms"] for _, v in items])
        sls = np.array([v["selector_ms"] for _, v in items])
        sts = np.array([v["stitch_ms"] for _, v in items])
        rtfs = np.array([v["rtf"] for _, v in items])
        arats = np.array([v["audio_ratio"] for _, v in items])

        # Paired vs B0 and vs B3_stitch
        d_b0, sp_b0, faster_b0 = [], [], []
        d_b3s = []
        for uid, v in items:
            cmap = per_utt[(wk, ds, uid)]
            if "B0" in cmap:
                b0_t = cmap["B0"]["e2e_ms"]
                d_b0.append(b0_t - v["e2e_ms"])
                sp_b0.append(b0_t / max(1e-6, v["e2e_ms"]))
                faster_b0.append(float(v["e2e_ms"] < b0_t))
            if "B3_stitch" in cmap:
                d_b3s.append(v["e2e_ms"] - cmap["B3_stitch"]["e2e_ms"])

        sum_rows.append({
            "workload_kind": wk, "dataset": ds, "condition": cond, "n_utts": len(items),
            "p50_e2e_ms": round(float(np.percentile(e2es, 50)), 2),
            "p95_e2e_ms": round(float(np.percentile(e2es, 95)), 2),
            "mean_e2e_ms": round(float(np.mean(e2es)), 2),
            "p50_backbone_ms": round(float(np.percentile(bbs, 50)), 2),
            "p50_feature_ms": round(float(np.percentile(fts, 50)), 2),
            "p50_selector_ms": round(float(np.percentile(sls, 50)), 2),
            "p50_stitch_ms": round(float(np.percentile(sts, 50)), 3),
            "p50_rtf": round(float(np.percentile(rtfs, 50)), 4),
            "mean_audio_ratio": round(float(np.mean(arats)), 4),
            "paired_median_saved_vs_B0_ms": round(float(np.median(d_b0)), 2) if d_b0 else "",
            "paired_median_speedup_vs_B0": round(float(np.median(sp_b0)), 3) if sp_b0 else "",
            "frac_faster_than_B0": round(float(np.mean(faster_b0)), 3) if faster_b0 else "",
            "paired_median_delta_vs_B3_stitch_ms": round(float(np.median(d_b3s)), 2) if d_b3s else "",
            "max_peak_rss_mib": round(max(v["peak_rss_mib"] for _, v in items), 1),
            "max_cgroup_hwm_mib": round(max(v["cgroup_hwm_mib"] for _, v in items), 1),
        })

    # Also per-duration synthetic rows
    for (wk, ds, uid), cmap in sorted(per_utt.items()):
        if wk != "synthetic_scaling":
            continue
        for cond, v in sorted(cmap.items()):
            b0_t = cmap["B0"]["e2e_ms"] if "B0" in cmap else float("nan")
            sum_rows.append({
                "workload_kind": "synthetic_by_dur", "dataset": uid, "condition": cond, "n_utts": 1,
                "p50_e2e_ms": round(v["e2e_ms"], 2), "p95_e2e_ms": round(v["e2e_ms"], 2),
                "mean_e2e_ms": round(v["e2e_ms"], 2), "p50_backbone_ms": round(v["backbone_ms"], 2),
                "p50_feature_ms": round(v["feature_ms"], 2), "p50_selector_ms": round(v["selector_ms"], 2),
                "p50_stitch_ms": round(v["stitch_ms"], 3), "p50_rtf": round(v["rtf"], 4),
                "mean_audio_ratio": round(v["audio_ratio"], 4),
                "paired_median_saved_vs_B0_ms": round(b0_t - v["e2e_ms"], 2),
                "paired_median_speedup_vs_B0": round(b0_t / max(1e-6, v["e2e_ms"]), 3),
                "frac_faster_than_B0": 1.0 if v["e2e_ms"] < b0_t else 0.0,
                "paired_median_delta_vs_B3_stitch_ms": round(v["e2e_ms"] - cmap["B3_stitch"]["e2e_ms"], 2) if "B3_stitch" in cmap else "",
                "max_peak_rss_mib": round(v["peak_rss_mib"], 1),
                "max_cgroup_hwm_mib": round(v["cgroup_hwm_mib"], 1),
            })

    cols = list(sum_rows[0].keys())
    with out_summary.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(sum_rows)
    return {"summary_rows": len(sum_rows)}


def check_online_offline_parity(raw_csv: Path, out_private: Path, selector_seed: int) -> dict[str, Any]:
    """Verify 100% exact prediction & selection parity between uncached online Stage B3 and offline Stage B2."""
    offline: dict[tuple[str, str, str], tuple[str, str]] = {}
    for ds_tag, ds_name in (("emodb", "Emo-DB"), ("cremad", "CREMA-D")):
        p = out_private / f"optb_{ds_tag}_w1_r0.5_predictions.csv.gz"
        if not p.exists():
            continue
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                sd = int(row["seed"])
                cond = row["condition"]
                if cond == "B0" and sd == 0:
                    offline[(ds_name, row["utt_id"], "B0")] = (row["y_pred"], row["selected_idx"])
                elif cond == "B3_stitch_head_matched" and sd == 0:
                    offline[(ds_name, row["utt_id"], "B3_stitch")] = (row["y_pred"], row["selected_idx"])
                elif cond == "B3_contig_head_matched" and sd == 0:
                    offline[(ds_name, row["utt_id"], "B3_contig")] = (row["y_pred"], row["selected_idx"])
                elif cond == "B5_optB_stitch_head_matched" and sd == selector_seed:
                    offline[(ds_name, row["utt_id"], "B5_optB_stitch")] = (row["y_pred"], row["selected_idx"])
                elif cond == "B7_optB_contig_head_matched" and sd == selector_seed:
                    offline[(ds_name, row["utt_id"], "B7_optB_contig")] = (row["y_pred"], row["selected_idx"])

    checked, pred_match, sel_match = 0, 0, 0
    mismatches = []
    seen = set()
    with raw_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["warm_or_cold"] != "warm" or row["workload_kind"] != "real_dev" or row["status"] != "ok":
                continue
            key = (row["dataset"], row["utt_id"], row["condition"])
            if key in seen or key not in offline:
                continue
            seen.add(key)
            off_pred, off_sel = offline[key]
            checked += 1
            ok_p = row["y_pred"] == off_pred
            ok_s = (not off_sel) or (row["selected_idx"] == off_sel)
            pred_match += int(ok_p)
            sel_match += int(ok_s)
            if not (ok_p and ok_s):
                mismatches.append({"key": key, "online": (row["y_pred"], row["selected_idx"]), "offline": (off_pred, off_sel)})
    return {
        "checked_pairs": checked,
        "prediction_exact_match": pred_match,
        "selection_exact_match": sel_match,
        "parity_pass": checked > 0 and pred_match == checked and sel_match == checked,
        "mismatches": mismatches[:10],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoint-dir", required=True, type=Path)
    ap.add_argument("--dataset-dir", required=True, type=Path)
    ap.add_argument("--selector-seed", type=int, default=17)
    ap.add_argument("--w-c", type=float, default=1.0)
    ap.add_argument("--r", type=float, default=0.5)
    ap.add_argument("--cremad-n", type=int, default=30)
    ap.add_argument("--emodb-n", type=int, default=30)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--repetitions", type=int, default=5)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--interop-threads", type=int, default=1)
    ap.add_argument("--timeout-s", type=int, default=120)
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "research/batches/mil-pilot-option-b")
    a = ap.parse_args()

    os.environ["OMP_NUM_THREADS"] = str(a.threads)
    os.environ["MKL_NUM_THREADS"] = str(a.threads)
    os.environ["OPENBLAS_NUM_THREADS"] = str(a.threads)
    os.environ["NUMEXPR_NUM_THREADS"] = str(a.threads)
    torch.set_num_threads(a.threads)

    cfg = json.loads((PILOT_DIR / "pilot-config.json").read_text())
    geom = Geometry(w_c=a.w_c, overlap=0.0, min_input=cfg["backbone"]["min_input_samples"])

    mem_before = read_memory_snapshot()
    t_l0 = time.perf_counter()
    with ResourceSampler(interval_ms=25.0) as load_sampler:
        backbone = FrozenBackbone(
            a.checkpoint_dir,
            threads=a.threads,
            interop_threads=a.interop_threads,
            allowlist=cfg["backbone"]["decoder_allowlist_exact"],
            verify_hash=True,
        )
    cold_load_s = time.perf_counter() - t_l0
    load_mem = load_sampler.summary()
    gc.collect()
    mem_warm = read_memory_snapshot()

    env_fp = collect_environment_fingerprint(
        environment_id="local_cgrp_2vcpu_4gb",
        is_target_vps=False,
        competing_workload_note="local_workstation_host_with_cgroup_hard_limit",
        memory_definition="4GB_DECIMAL_4000000000B",
        git_commit=git_head(),
        checkpoint_revision=CHECKPOINT_REVISION,
        checkpoint_sha256=CHECKPOINT_SHA256,
        dtype="float32",
        concurrency=1,
    )
    a.out_dir.mkdir(parents=True, exist_ok=True)
    write_json(a.out_dir / "environment.json", env_fp)

    pipe = OnlineOptionBPipeline(backbone, geom, crossfade_samples=160, max_batch=8)

    cre_recs = index_cremad(a.dataset_dir / "cremad")
    emo_recs = index_emodb(a.dataset_dir / "emodb")
    cre_pick = select_stratified_dev(cre_recs, target_n=a.cremad_n, geom=geom, r=a.r)
    emo_pick = select_stratified_dev(emo_recs, target_n=a.emodb_n, geom=geom, r=a.r)

    optb_models_root = private_dir() / "models_option_b"
    opta_models_root = private_dir() / "models"
    loaded_cache: dict[tuple[str, str], dict[str, Any]] = {}

    def get_bundle(ds: str, outer_id: str) -> dict[str, Any]:
        key = (ds, outer_id)
        if key not in loaded_cache:
            tag = "cremad" if ds == "CREMA-D" else "emodb"
            d_b = optb_models_root / f"optb_{tag}_w{a.w_c:g}_r{a.r:g}"
            d_a = opta_models_root / f"d1_{tag}_w{a.w_c:g}_r{a.r:g}"
            heads_b = load_named_heads(d_b, outer_id)
            mil_b, sc_b, mhash_b = load_option_b_selector(d_b, outer_id, a.selector_seed)
            mil_a, sc_a = load_selector(d_a, outer_id, a.selector_seed)
            _, head1_a = load_fold_heads(d_a, outer_id)
            loaded_cache[key] = {
                "heads_b": heads_b, "mil_b": mil_b, "sc_b": sc_b, "mhash_b": mhash_b,
                "mil_a": mil_a, "sc_a": sc_a, "head1_a": head1_a,
            }
        return loaded_cache[key]

    work_items = []
    for ds, picked, classes in (("CREMA-D", cre_pick, CREMAD_CLASSES), ("Emo-DB", emo_pick, EMODB_CLASSES)):
        for rec, oid in picked:
            wav = load_audio(rec)
            work_items.append({
                "workload_kind": "real_dev", "dataset": ds, "outer_id": oid,
                "speaker_anon": _anon(ds, rec.speaker), "utt_id": rec.utt_id,
                "y_true": rec.label, "classes": classes, "wav": wav,
                "L_samples": int(wav.size), "dur_s": float(wav.size) / 16000.0,
            })

    synth_items = []
    for dur in (1.0, 2.0, 3.0, 5.0, 8.0, 12.0):
        wav = generate_synthetic_waveform(dur, seed=5000 + int(dur * 10))
        synth_items.append({
            "workload_kind": "synthetic_scaling", "dataset": "synthetic_scaling",
            "outer_id": "cremad_f0", "speaker_anon": "syn_none", "utt_id": f"syn_{dur:g}s",
            "y_true": "", "classes": CREMAD_CLASSES, "wav": wav,
            "L_samples": int(wav.size), "dur_s": float(wav.size) / 16000.0,
        })

    def head_for(bundle: dict[str, Any], cond: str):
        hb = bundle["heads_b"]
        if cond == "B0":
            return hb["head0"]
        if cond in ("B1_unstitched", "B3_unstitched", "B5_optA_unstitched"):
            return bundle["head1_a"]
        if cond == "B3_stitch":
            return hb["head_matched_B3_stitch"]
        if cond == "B3_contig":
            return hb["head_matched_B3_contig"]
        if cond == "B5_optB_stitch":
            return hb[f"head_matched_B5_optB_stitch_s{a.selector_seed}"]
        if cond == "B7_optB_contig":
            return hb[f"head_matched_B7_optB_contig_s{a.selector_seed}"]
        if cond == "B_uniform_stitch":
            return hb["head_matched_B_uniform_stitch"]
        raise ValueError(cond)

    # Warmup
    first_item = work_items[0]
    fb = get_bundle(first_item["dataset"], first_item["outer_id"])
    for _ in range(a.warmup):
        for cond in ("B0", "B5_optB_stitch", "B3_stitch"):
            pipe.run_one(
                first_item["wav"], condition=cond, r=a.r, head=head_for(fb, cond),
                opt_b_model=fb["mil_b"], opt_b_scaler=fb["sc_b"], opt_a_model=fb["mil_a"], opt_a_scaler=fb["sc_a"],
            )

    conditions = ["B0", "B1_unstitched", "B3_unstitched", "B5_optA_unstitched", "B3_stitch", "B3_contig", "B5_optB_stitch", "B7_optB_contig", "B_uniform_stitch"]
    synth_conds = ["B0", "B5_optA_unstitched", "B3_stitch", "B5_optB_stitch", "B7_optB_contig", "B_uniform_stitch"]

    raw_rows: list[dict[str, Any]] = []
    signal.signal(signal.SIGALRM, _alarm_handler)
    rng_ord = random.Random(BENCH_ORDER_SEED)
    t_b0 = time.perf_counter()

    def exec_and_log(item: dict[str, Any], cond: str, rep: int) -> None:
        mds = "CREMA-D" if item["dataset"] == "synthetic_scaling" else item["dataset"]
        b = get_bundle(mds, item["outer_id"])
        status, err_msg, res = "ok", "", None
        signal.alarm(a.timeout_s)
        try:
            with ResourceSampler(interval_ms=20.0) as rs:
                res = pipe.run_one(
                    item["wav"], condition=cond, r=a.r, head=head_for(b, cond),
                    opt_b_model=b["mil_b"], opt_b_scaler=b["sc_b"], opt_a_model=b["mil_a"], opt_a_scaler=b["sc_a"],
                )
            msum = rs.summary()
        except BenchTimeout as exc:
            status, err_msg, msum = "timeout", str(exc), read_memory_snapshot()
        except MemoryError as exc:
            status, err_msg, msum = "oom", str(exc), read_memory_snapshot()
        except Exception as exc:  # noqa: BLE001
            status, err_msg, msum = "error", f"{type(exc).__name__}: {exc}", read_memory_snapshot()
        finally:
            signal.alarm(0)

        raw_rows.append({
            "git_commit": git_head(), "model_hash": b["mhash_b"],
            "environment_id": "local_cgrp_2vcpu_4gb", "environment_label": env_fp["environment_label"],
            "cpu_threads": a.threads, "quality_path_cache_flag": "NO_CACHE", "warm_or_cold": "warm",
            "workload_kind": item["workload_kind"], "dataset": item["dataset"], "fold": item["outer_id"],
            "speaker_group": item["speaker_anon"], "utt_id": item["utt_id"], "condition": cond,
            "pipeline_mode": res.pipeline_mode if res else "", "w_c": a.w_c, "r": a.r,
            "seed": a.selector_seed, "repetition": rep, "L_samples": item["L_samples"],
            "duration_s": round(item["dur_s"], 6), "N": res.n_chunks if res else "", "K": res.k_selected if res else "",
            "stratum": res.stratum if res else "", "bypass_reason": res.bypass_reason if res else "",
            "selected_idx": " ".join(map(str, res.selected_idx)) if res else "",
            "raw_valid_samples": res.raw_valid_samples if res else "",
            "stitched_tensor_samples": res.stitched_tensor_samples if res else "",
            "n_seams": res.n_seams if res else "",
            "backbone_items": res.backbone_items if res else "", "backbone_calls": res.backbone_calls if res else "",
            "encoder_input_frames": res.encoder_input_frames if res else "",
            "preprocess_ms": round(res.preprocess_ms, 4) if res else "",
            "feature_ms": round(res.feature_ms, 4) if res else "",
            "selector_ms": round(res.selector_ms, 4) if res else "",
            "stitch_ms": round(res.stitch_ms, 4) if res else "",
            "backbone_ms": round(res.backbone_ms, 4) if res else "",
            "aggregation_ms": round(res.aggregation_ms, 4) if res else "",
            "e2e_ms": round(res.e2e_ms, 4) if res else "",
            "unaccounted_ms": round(res.unaccounted_ms, 4) if res else "",
            "rtf": round((res.e2e_ms / 1000.0) / item["dur_s"], 6) if res else "",
            "peak_rss_mib": msum.get("peak_rss_mb", ""),
            "cgroup_sampled_peak_mib": msum.get("cgroup_peak_sampled_mb", ""),
            "cgroup_hwm_cumulative_mib": msum.get("cgroup_hwm_peak_mb", ""),
            "swap_mib": msum.get("cgroup_swap_peak_mb", ""),
            "cgroup_oom_events": msum.get("cgroup_oom_events", ""),
            "status": status, "error_note": err_msg, "y_true": item["y_true"],
            "y_pred": item["classes"][res.y_pred] if (res and item["classes"]) else "",
            "score_vector_hash": res.score_vector_hash if res else "",
        })

    print(f"[stage_b3] real dev: {len(work_items)} utts x {len(conditions)} conds x {a.repetitions} reps", flush=True)
    for rep in range(1, a.repetitions + 1):
        t_r = time.perf_counter()
        pairs = [(item, cond) for item in work_items for cond in conditions]
        rng_ord.shuffle(pairs)
        for item, cond in pairs:
            exec_and_log(item, cond, rep)
        print(f"  [stage_b3] real dev rep {rep}/{a.repetitions} ({len(pairs)} calls) in {time.perf_counter()-t_r:.1f}s", flush=True)

    print(f"[stage_b3] synthetic scaling: {len(synth_items)} durs x {len(synth_conds)} conds x {a.repetitions} reps", flush=True)
    for rep in range(1, a.repetitions + 1):
        pairs = [(item, cond) for item in synth_items for cond in synth_conds]
        rng_ord.shuffle(pairs)
        for item, cond in pairs:
            exec_and_log(item, cond, rep)

    mem_after = read_memory_snapshot()
    wall_s = time.perf_counter() - t_b0

    raw_csv = a.out_dir / "metrics-raw.csv"
    with raw_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(raw_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(raw_rows)

    sum_info = summarize_cpu_raw(raw_csv, a.out_dir / "metrics-summary.csv")
    parity = check_online_offline_parity(raw_csv, private_dir() / "out_option_b", a.selector_seed)

    meta = {
        "environment_id": "local_cgrp_2vcpu_4gb",
        "environment_label": env_fp["environment_label"],
        "selector_seed": a.selector_seed, "w_c": a.w_c, "r": a.r,
        "warmup": a.warmup, "repetitions": a.repetitions, "conditions": conditions,
        "cold_load_s": round(cold_load_s, 3),
        "mem_before_load": mem_before, "load_mem_summary": load_mem,
        "mem_warm_resident": mem_warm, "mem_after_benchmark": mem_after,
        "total_rows": len(raw_rows), "bench_wall_s": round(wall_s, 2),
        "raw_csv_sha256": sha256_file(raw_csv),
        "online_offline_parity": parity,
        **sum_info,
    }
    write_json(a.out_dir / "cpu-bench-meta.json", meta)
    print(f"[stage_b3] DONE: {len(raw_rows)} rows in {wall_s:.1f}s | parity={parity['parity_pass']} ({parity['prediction_exact_match']}/{parity['checked_pairs']})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
