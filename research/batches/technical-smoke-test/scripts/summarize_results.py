#!/usr/bin/env python3
"""Aggregate Phase 5B metrics-raw CSVs into metrics-summary.csv with break-even & headroom analysis.

Strictly separates environments and workload kinds (never blends synthetic and real speech).
Computes:
- Per-utterance median across R warm repetitions, then p50 / p95 of medians
- Request-level p95 separately labeled (with n_requests and linear percentile estimator)
- Paired speedup_vs_B0 = T_B0 / T_cond and speedup_vs_B1 = T_B1 / T_cond
- Selector overhead headroom (proxy):
    * raw_headroom_vs_B0_ms = T_B0 - T_subset_no_feat_no_mil
    * net_headroom_vs_B0_after_feat_ms = T_B0 - (T_subset_no_feat_no_mil + feature_ms_all_N)
    * net_headroom_vs_B1_after_feat_ms = T_B1 - (T_subset_no_feat_no_mil + feature_ms_all_N)
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np


def _to_float(val: Any) -> float | None:
    if val is None or val in ("", "N/A", "NOT_MEASURED", "None"):
        return None
    try:
        return float(val)
    except ValueError:
        return None


def _pctl(vals: list[float], q: float) -> float | None:
    if not vals:
        return None
    return round(float(np.percentile(np.asarray(vals, dtype=np.float64), q, method="linear")), 4)


def merge_and_summarize(
    raw_csvs: list[Path],
    feature_csvs: list[Path],
    out_merged_raw: Path,
    out_summary_csv: Path,
    out_analysis_json: Path,
) -> dict[str, Any]:
    all_rows: list[dict[str, str]] = []
    fieldnames: list[str] = []
    for p in raw_csvs:
        with p.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if not fieldnames and reader.fieldnames:
                fieldnames = list(reader.fieldnames)
            for row in reader:
                all_rows.append(row)

    # Write combined metrics-raw.csv
    out_merged_raw.parent.mkdir(parents=True, exist_ok=True)
    with out_merged_raw.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    # Load per-sample lightweight feature extraction median_feature_ms
    # key: (environment_id, sample_id, chunk_s_str) -> median_feature_ms
    feat_lookup: dict[tuple[str, str, str], float] = {}
    for fp in feature_csvs:
        if not fp.exists():
            continue
        with fp.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                val = _to_float(row.get("median_feature_ms"))
                if val is not None:
                    feat_lookup[(row["environment_id"], row["sample_id"], str(float(row["chunk_s"])))] = val

    # Filter warm rows (exclude cold_first_forward and synthetic_edge from primary summary)
    warm_rows = [
        r for r in all_rows
        if r.get("cold_or_warm") == "warm" and r.get("workload_kind") != "synthetic_edge"
    ]

    # Step 1: Per-(env, workload, duration_bucket, sample_id, condition, chunk_s, overlap, r, call_policy) median
    # For synthetic, group by exact duration_s; for real_dev, keep both corpus-level and duration-stratum!
    sample_groups: dict[tuple, list[dict[str, str]]] = defaultdict(list)
    for r in warm_rows:
        key = (
            r["environment_id"],
            r["environment_label"],
            r["workload_kind"],
            r["sample_id"],
            r["condition"],
            r["chunk_s"],
            r["overlap"],
            r["r"],
            r["call_policy"],
        )
        sample_groups[key].append(r)

    per_sample_med: dict[tuple, dict[str, Any]] = {}
    for key, grp in sample_groups.items():
        ok_rows = [x for x in grp if x.get("status") == "ok"]
        fail_count = len(grp) - len(ok_rows)
        if not ok_rows:
            per_sample_med[key] = {
                "n_reps": len(grp),
                "n_ok": 0,
                "n_fail": fail_count,
                "status": "all_failed",
            }
            continue

        e2e = [float(x["end_to_end_ms"]) for x in ok_rows]
        no_io = [float(x["inference_no_io_ms"]) for x in ok_rows]
        bb_ms = [float(x["backbone_ms"]) for x in ok_rows]
        rtf_e2e = [float(x["rtf_e2e"]) for x in ok_rows]
        rtf_bb = [float(x["rtf_backbone"]) for x in ok_rows]
        rss = [_to_float(x["peak_rss_mb"]) for x in ok_rows]
        rss_clean = [v for v in rss if v is not None]
        cg_peak = [_to_float(x["cgroup_hwm_peak_mb"]) for x in ok_rows]
        cg_clean = [v for v in cg_peak if v is not None]
        swap = [_to_float(x["cgroup_swap_peak_mb"]) for x in ok_rows]
        swap_clean = [v for v in swap if v is not None]

        first = ok_rows[0]
        dur_s = float(first["duration_s"])
        L_samp = int(first["L_samples"])
        sel_valid = int(first["selected_valid_samples"])
        sel_pad = int(first["selected_padded_samples"])

        chunk_key = str(float(first["chunk_s"])) if _to_float(first["chunk_s"]) is not None else "N/A"
        feat_ms = feat_lookup.get((key[0], key[3], chunk_key))

        per_sample_med[key] = {
            "duration_s": dur_s,
            "L_samples": L_samp,
            "N": int(first["N"]),
            "K": int(first["K"]),
            "selected_valid_samples": sel_valid,
            "selected_padded_samples": sel_pad,
            "valid_ratio_vs_B0": sel_valid / L_samp,
            "padded_ratio_vs_B0": sel_pad / L_samp,
            "encoder_items": int(first["encoder_items"]),
            "forward_calls": int(first["forward_calls"]),
            "encoder_input_frames": int(first["encoder_input_frames"]),
            "med_e2e_ms": float(np.median(e2e)),
            "med_no_io_ms": float(np.median(no_io)),
            "med_backbone_ms": float(np.median(bb_ms)),
            "med_rtf_e2e": float(np.median(rtf_e2e)),
            "med_rtf_backbone": float(np.median(rtf_bb)),
            "feature_ms_all_N": feat_ms,
            "all_e2e_ms": e2e,
            "peak_rss_mb": max(rss_clean) if rss_clean else None,
            "cgroup_hwm_peak_mb": max(cg_clean) if cg_clean else None,
            "cgroup_swap_peak_mb": max(swap_clean) if swap_clean else None,
            "n_reps": len(grp),
            "n_ok": len(ok_rows),
            "n_fail": fail_count,
            "status": "ok",
        }

    # Build paired lookup for B0 and B1 per sample
    b0_map: dict[tuple[str, str], dict[str, Any]] = {}
    b1_map: dict[tuple[str, str, str, str, str], dict[str, Any]] = {}
    for key, val in per_sample_med.items():
        if val.get("status") != "ok":
            continue
        env_id, _, _, sid, cond, chunk_s, ov, r_val, pol = key
        if cond == "B0-tech":
            b0_map[(env_id, sid)] = val
        elif cond == "B1-tech":
            b1_map[(env_id, sid, chunk_s, ov, pol)] = val

    # Step 2: Aggregate into summary groups
    # For synthetic: group by (env_id, env_label, workload_kind, duration_bucket=exact dur, condition, chunk_s, overlap, r, call_policy)
    # For real_dev: group by (env_id, env_label, workload_kind, duration_bucket="all" AND "<=3s" / ">3s")
    agg_buckets: dict[tuple, list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    for key, val in per_sample_med.items():
        env_id, env_label, wkind, sid, cond, chunk_s, ov, r_val, pol = key
        if val.get("status") != "ok":
            bucket_label = "failed"
            agg_buckets[(env_id, env_label, wkind, bucket_label, cond, chunk_s, ov, r_val, pol)].append((sid, val))
            continue
        if wkind == "synthetic":
            dur_bucket = f"{val['duration_s']:.1f}s"
            agg_buckets[(env_id, env_label, wkind, dur_bucket, cond, chunk_s, ov, r_val, pol)].append((sid, val))
        else:
            agg_buckets[(env_id, env_label, wkind, "all_dev", cond, chunk_s, ov, r_val, pol)].append((sid, val))
            stratum_dur = "gt_3s" if val["duration_s"] > 3.0 else "le_3s"
            agg_buckets[(env_id, env_label, wkind, stratum_dur, cond, chunk_s, ov, r_val, pol)].append((sid, val))

    summary_rows: list[dict[str, Any]] = []
    for bkey, items in sorted(agg_buckets.items()):
        env_id, env_label, wkind, dur_bucket, cond, chunk_s, ov, r_val, pol = bkey
        ok_items = [(sid, v) for sid, v in items if v.get("status") == "ok"]
        n_total_reqs = sum(v["n_reps"] for _, v in items)
        n_fail_reqs = sum(v["n_fail"] for _, v in items)

        if not ok_items:
            summary_rows.append(
                {
                    "environment_id": env_id,
                    "environment_label": env_label,
                    "workload_kind": wkind,
                    "duration_regime": dur_bucket,
                    "condition": cond,
                    "chunk_s": chunk_s,
                    "overlap": ov,
                    "r": r_val,
                    "call_policy": pol,
                    "n_utterances": len(items),
                    "n_requests": n_total_reqs,
                    "error_rate": round(n_fail_reqs / max(1, n_total_reqs), 4),
                    "p50_e2e_ms": "N/A",
                }
            )
            continue

        med_e2e_list = [v["med_e2e_ms"] for _, v in ok_items]
        med_no_io_list = [v["med_no_io_ms"] for _, v in ok_items]
        med_bb_list = [v["med_backbone_ms"] for _, v in ok_items]
        all_reqs_e2e = [x for _, v in ok_items for x in v["all_e2e_ms"]]
        med_rtf_e2e = [v["med_rtf_e2e"] for _, v in ok_items]
        med_rtf_bb = [v["med_rtf_backbone"] for _, v in ok_items]
        valid_ratios = [v["valid_ratio_vs_B0"] for _, v in ok_items]
        pad_ratios = [v["padded_ratio_vs_B0"] for _, v in ok_items]
        calls_list = [v["forward_calls"] for _, v in ok_items]
        items_list = [v["encoder_items"] for _, v in ok_items]
        frames_list = [v["encoder_input_frames"] for _, v in ok_items]
        feat_list = [v["feature_ms_all_N"] for _, v in ok_items if v["feature_ms_all_N"] is not None]

        # Paired comparisons vs B0 and vs B1
        sp_b0, sp_b1 = [], []
        delta_b0, delta_b1 = [], []
        headroom_b0_raw, headroom_b0_net = [], []
        headroom_b1_raw, headroom_b1_net = [], []
        frame_ratios_b0 = []

        for sid, v in ok_items:
            b0 = b0_map.get((env_id, sid))
            if b0 is not None:
                sp_b0.append(b0["med_e2e_ms"] / v["med_e2e_ms"])
                delta_b0.append(v["med_e2e_ms"] - b0["med_e2e_ms"])
                hr_raw = b0["med_no_io_ms"] - v["med_no_io_ms"]
                headroom_b0_raw.append(hr_raw)
                if v["feature_ms_all_N"] is not None:
                    headroom_b0_net.append(hr_raw - v["feature_ms_all_N"])
                frame_ratios_b0.append(v["encoder_input_frames"] / max(1, b0["encoder_input_frames"]))

            b1 = b1_map.get((env_id, sid, chunk_s, ov, pol))
            if b1 is not None:
                sp_b1.append(b1["med_e2e_ms"] / v["med_e2e_ms"])
                delta_b1.append(v["med_e2e_ms"] - b1["med_e2e_ms"])
                hr1_raw = b1["med_no_io_ms"] - v["med_no_io_ms"]
                headroom_b1_raw.append(hr1_raw)
                if v["feature_ms_all_N"] is not None:
                    headroom_b1_net.append(hr1_raw - v["feature_ms_all_N"])

        rss_vals = [v["peak_rss_mb"] for _, v in ok_items if v["peak_rss_mb"] is not None]
        cg_vals = [v["cgroup_hwm_peak_mb"] for _, v in ok_items if v["cgroup_hwm_peak_mb"] is not None]
        sw_vals = [v["cgroup_swap_peak_mb"] for _, v in ok_items if v["cgroup_swap_peak_mb"] is not None]

        summary_rows.append(
            {
                "environment_id": env_id,
                "environment_label": env_label,
                "workload_kind": wkind,
                "duration_regime": dur_bucket,
                "condition": cond,
                "chunk_s": chunk_s,
                "overlap": ov,
                "r": r_val,
                "call_policy": pol,
                "n_utterances": len(ok_items),
                "n_requests": n_total_reqs,
                "error_rate": round(n_fail_reqs / max(1, n_total_reqs), 4),
                "mean_duration_s": round(float(np.mean([v["duration_s"] for _, v in ok_items])), 3),
                "mean_N": round(float(np.mean([v["N"] for _, v in ok_items])), 2),
                "mean_K": round(float(np.mean([v["K"] for _, v in ok_items])), 2),
                "mean_forward_calls": round(float(np.mean(calls_list)), 2),
                "mean_encoder_items": round(float(np.mean(items_list)), 2),
                "mean_valid_ratio_vs_B0": round(float(np.mean(valid_ratios)), 4),
                "mean_padded_ratio_vs_B0": round(float(np.mean(pad_ratios)), 4),
                "mean_frame_ratio_vs_B0": round(float(np.mean(frame_ratios_b0)), 4) if frame_ratios_b0 else "N/A",
                "p50_e2e_ms": _pctl(med_e2e_list, 50),
                "p95_utt_median_e2e_ms": _pctl(med_e2e_list, 95),
                "p95_request_level_e2e_ms": _pctl(all_reqs_e2e, 95),
                "p50_backbone_ms": _pctl(med_bb_list, 50),
                "p50_feature_all_N_ms": _pctl(feat_list, 50) if feat_list else "N/A",
                "p50_rtf_e2e": _pctl(med_rtf_e2e, 50),
                "p50_rtf_backbone": _pctl(med_rtf_bb, 50),
                "median_speedup_vs_B0": _pctl(sp_b0, 50) if sp_b0 else "N/A",
                "median_delta_vs_B0_ms": _pctl(delta_b0, 50) if delta_b0 else "N/A",
                "median_speedup_vs_B1": _pctl(sp_b1, 50) if sp_b1 else "N/A",
                "median_delta_vs_B1_ms": _pctl(delta_b1, 50) if delta_b1 else "N/A",
                "proxy_headroom_vs_B0_raw_ms": _pctl(headroom_b0_raw, 50) if headroom_b0_raw else "N/A",
                "proxy_headroom_vs_B0_after_feat_ms": _pctl(headroom_b0_net, 50) if headroom_b0_net else "N/A",
                "proxy_headroom_vs_B1_after_feat_ms": _pctl(headroom_b1_net, 50) if headroom_b1_net else "N/A",
                "max_peak_rss_mb": round(max(rss_vals), 2) if rss_vals else "N/A",
                "max_cgroup_hwm_mb": round(max(cg_vals), 2) if cg_vals else "N/A",
                "max_cgroup_swap_mb": round(max(sw_vals), 2) if sw_vals else "N/A",
            }
        )

    out_summary_csv.parent.mkdir(parents=True, exist_ok=True)
    if summary_rows:
        # Union all keys preserving insertion order
        cols: list[str] = []
        for r in summary_rows:
            for k in r.keys():
                if k not in cols:
                    cols.append(k)
        with out_summary_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=cols)
            writer.writeheader()
            writer.writerows(summary_rows)

    analysis = {
        "total_raw_rows": len(all_rows),
        "warm_summary_groups": len(summary_rows),
        "percentile_estimator": "numpy.percentile(..., method='linear')",
        "summary_rows": summary_rows,
    }
    out_analysis_json.write_text(json.dumps(analysis, indent=2), encoding="utf-8")
    return analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize Phase 5B metrics")
    parser.add_argument("--raw-csvs", type=Path, nargs="+", required=True)
    parser.add_argument("--feature-csvs", type=Path, nargs="*", default=[])
    parser.add_argument("--out-merged-raw", type=Path, required=True)
    parser.add_argument("--out-summary-csv", type=Path, required=True)
    parser.add_argument("--out-analysis-json", type=Path, required=True)
    args = parser.parse_args()

    res = merge_and_summarize(
        raw_csvs=args.raw_csvs,
        feature_csvs=args.feature_csvs,
        out_merged_raw=args.out_merged_raw,
        out_summary_csv=args.out_summary_csv,
        out_analysis_json=args.out_analysis_json,
    )
    print(f"Summarized {res['total_raw_rows']} raw rows into {res['warm_summary_groups']} summary groups.")


if __name__ == "__main__":
    main()
