#!/usr/bin/env python3
"""Aggregate Phase 6 quality runs and summarize uncached CPU benchmark metrics.

Key accounting invariants:
  * Utterance-median FIRST across repetitions, then p50/p95 of utterance medians.
  * Request-level p95 reported in a separate labeled column.
  * Paired speedup and latency delta computed PER UTTERANCE against B0 and B1 (never ratio of
    unrelated medians).
  * Failed rows (oom/timeout/error) are NEVER dropped silently and NEVER converted to latency.
  * Cgroup HWM is explicitly labeled cumulative.
  * Composite profile key includes overlap + feature config + batch policy (regression fix for
    Phase 5B summarize_results.py which omitted overlap).
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

QUALITY_FILES = (
    "quality-summary.csv",
    "quality-by-class.csv",
    "quality-by-stratum.csv",
    "selection-diagnostics.csv",
    "training-summary.csv",
    "paired-contrasts.csv",
    "confusion-pooled.csv",
)


def feature_profile_key(
    *,
    environment_id: str,
    workload_kind: str,
    sample_id: str,
    w_c: float,
    overlap: float,
    r: float,
    feature_cfg_hash: str,
    batch_policy: str,
) -> tuple[str, str, str, float, float, float, str, str]:
    """Full composite lookup key (fixes Phase 5B omission of overlap/feature_cfg/policy)."""
    return (
        str(environment_id),
        str(workload_kind),
        str(sample_id),
        round(float(w_c), 6),
        round(float(overlap), 6),
        round(float(r), 6),
        str(feature_cfg_hash),
        str(batch_policy),
    )


def _to_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        v = float(val)
        return v if np.isfinite(v) else None
    except (ValueError, TypeError):
        return None


def _pctl(vals: list[float], q: float) -> float | None:
    if not vals:
        return None
    return float(np.percentile(np.asarray(vals, dtype=np.float64), q))


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    cols: list[str] = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({
                k: ("" if v is None else (f"{v:.6f}" if isinstance(v, float) else v))
                for k, v in r.items()
            })


def merge_quality_tables(pilot_dir: Path) -> dict[str, int]:
    res_dir = pilot_dir / "results"
    counts: dict[str, int] = {}
    if not res_dir.exists():
        return counts
    run_dirs = sorted(p for p in res_dir.iterdir() if p.is_dir() and (p / "run-summary.json").exists())
    for fname in QUALITY_FILES:
        merged: list[dict[str, Any]] = []
        for rd in run_dirs:
            fp = rd / fname
            if not fp.exists():
                continue
            with fp.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    merged.append({"run_id": rd.name, **row})
        if merged:
            _write_csv(pilot_dir / fname, merged)
            counts[fname] = len(merged)
    return counts


def summarize_cpu_metrics(raw_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Summarize warm CPU benchmark rows with paired per-utterance B0 and B1 deltas/speedups."""
    warm = [r for r in raw_rows if r.get("warm_or_cold") == "warm"]
    if not warm:
        return []

    # Build reference utterance medians for B0 (single_full_utterance) and B1 (same batch_policy)
    ref_b0: dict[tuple[str, str, str, float, float, float, str], list[float]] = defaultdict(list)
    ref_b1: dict[tuple[str, str, str, str, float, float, float, str], list[float]] = defaultdict(list)
    for r in warm:
        if r.get("status") != "ok":
            continue
        e2e = _to_float(r.get("e2e_ms"))
        if e2e is None:
            continue
        env = str(r.get("environment_id", ""))
        wk = str(r.get("workload_kind", ""))
        ds = str(r.get("dataset", ""))
        w_c = round(float(r.get("w_c", 0.0)), 6)
        ov = round(float(r.get("overlap", 0.0)), 6)
        rat = round(float(r.get("r", 0.0)), 6)
        uid = str(r.get("utt_id", ""))
        bp = str(r.get("batch_policy", ""))
        if r.get("condition") == "B0":
            ref_b0[(env, wk, ds, w_c, ov, rat, uid)].append(e2e)
        elif r.get("condition") == "B1":
            ref_b1[(env, wk, ds, bp, w_c, ov, rat, uid)].append(e2e)

    b0_med = {k: float(np.median(v)) for k, v in ref_b0.items()}
    b1_med = {k: float(np.median(v)) for k, v in ref_b1.items()}

    # Group at two granularities: dataset-wide (scope='ALL') and per-stratum (scope=stratum)
    groups: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for r in warm:
        base_key = (
            str(r.get("environment_id", "")),
            str(r.get("environment_label", "")),
            str(r.get("workload_kind", "")),
            str(r.get("dataset", "")),
            str(r.get("condition", "")),
            str(r.get("batch_policy", "")),
            round(float(r.get("w_c", 0.0)), 6),
            round(float(r.get("overlap", 0.0)), 6),
            round(float(r.get("r", 0.0)), 6),
        )
        groups[(*base_key, "ALL")].append(r)
        st = str(r.get("stratum", ""))
        if st:
            groups[(*base_key, st)].append(r)

    summary_rows: list[dict[str, Any]] = []
    for key, rows in sorted(groups.items()):
        env, env_lbl, wk, ds, cond, bp, w_c, ov, rat, scope = key
        n_total = len(rows)
        ok_rows = [r for r in rows if r.get("status") == "ok"]
        n_ok = len(ok_rows)
        n_oom = sum(1 for r in rows if r.get("status") == "oom")
        n_to = sum(1 for r in rows if r.get("status") == "timeout")
        n_err = sum(1 for r in rows if r.get("status") == "error")
        n_failed = n_total - n_ok

        all_utts = {str(r.get("utt_id", "")) for r in rows}
        by_utt: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in ok_rows:
            by_utt[str(r.get("utt_id", ""))].append(r)

        def utt_medians(col: str) -> list[float]:
            out = []
            for uid in sorted(by_utt):
                vs = [v for v in (_to_float(x.get(col)) for x in by_utt[uid]) if v is not None]
                if vs:
                    out.append(float(np.median(vs)))
            return out

        e2e_u = utt_medians("e2e_ms")
        req_e2e = [v for v in (_to_float(x.get("e2e_ms")) for x in ok_rows) if v is not None]
        pre_u = utt_medians("preprocess_ms")
        feat_u = utt_medians("feature_ms")
        sel_u = utt_medians("selector_ms")
        bb_u = utt_medians("backbone_ms")
        agg_u = utt_medians("aggregation_ms")
        unacc_u = utt_medians("unaccounted_ms")
        rtf_u = utt_medians("rtf")
        dur_u = utt_medians("duration_s")
        items_u = utt_medians("backbone_items")
        valid_u = utt_medians("selected_valid_samples")
        tensor_u = utt_medians("selected_tensor_samples")

        # Paired per-utterance comparisons vs B0 and vs B1
        d_b0, sp_b0, d_b1, sp_b1 = [], [], [], []
        for uid in sorted(by_utt):
            vs = [v for v in (_to_float(x.get("e2e_ms")) for x in by_utt[uid]) if v is not None]
            if not vs:
                continue
            m = float(np.median(vs))
            k0 = (env, wk, ds, w_c, ov, rat, uid)
            if k0 in b0_med and b0_med[k0] > 0:
                d_b0.append(b0_med[k0] - m)  # positive = faster than B0
                sp_b0.append(b0_med[k0] / m if m > 0 else float("nan"))
            k1 = (env, wk, ds, bp, w_c, ov, rat, uid)
            if k1 in b1_med and b1_med[k1] > 0:
                d_b1.append(b1_med[k1] - m)  # positive = faster than B1
                sp_b1.append(b1_med[k1] / m if m > 0 else float("nan"))

        def _max_col(col: str) -> float | None:
            vs = [v for v in (_to_float(x.get(col)) for x in rows) if v is not None]
            return float(max(vs)) if vs else None

        mean_e2e = float(np.mean(e2e_u)) if e2e_u else None
        summary_rows.append({
            "environment_id": env,
            "environment_label": env_lbl,
            "workload_kind": wk,
            "dataset": ds,
            "condition": cond,
            "batch_policy": bp,
            "w_c": w_c,
            "overlap": ov,
            "r": rat,
            "scope": scope,
            "eligible_utts": len(all_utts),
            "ok_utts": len(by_utt),
            "coverage_frac": len(by_utt) / max(1, len(all_utts)),
            "n_requests_total": n_total,
            "n_ok": n_ok,
            "n_failed": n_failed,
            "n_oom": n_oom,
            "n_timeout": n_to,
            "n_error": n_err,
            "failure_rate": n_failed / max(1, n_total),
            "mean_duration_s": float(np.mean(dur_u)) if dur_u else None,
            "mean_backbone_items": float(np.mean(items_u)) if items_u else None,
            "mean_selected_valid_samples": float(np.mean(valid_u)) if valid_u else None,
            "mean_selected_tensor_samples": float(np.mean(tensor_u)) if tensor_u else None,
            "e2e_p50_utt_median_ms": _pctl(e2e_u, 50),
            "e2e_p95_utt_median_ms": _pctl(e2e_u, 95),
            "e2e_mean_utt_median_ms": mean_e2e,
            "e2e_p95_request_level_ms": _pctl(req_e2e, 95),
            "preprocess_p50_ms": _pctl(pre_u, 50),
            "feature_p50_ms": _pctl(feat_u, 50),
            "selector_p50_ms": _pctl(sel_u, 50),
            "backbone_p50_ms": _pctl(bb_u, 50),
            "aggregation_p50_ms": _pctl(agg_u, 50),
            "unaccounted_p50_ms": _pctl(unacc_u, 50),
            "rtf_p50": _pctl(rtf_u, 50),
            "rtf_p95": _pctl(rtf_u, 95),
            "throughput_utts_per_s": (1000.0 / mean_e2e) if (mean_e2e and mean_e2e > 0) else None,
            "paired_n_vs_b0": len(d_b0),
            "paired_delta_vs_b0_p50_ms": _pctl(d_b0, 50),
            "paired_delta_vs_b0_mean_ms": float(np.mean(d_b0)) if d_b0 else None,
            "paired_speedup_vs_b0_p50": _pctl(sp_b0, 50),
            "paired_speedup_vs_b0_mean": float(np.mean(sp_b0)) if sp_b0 else None,
            "paired_frac_faster_than_b0": float(np.mean([x > 0 for x in d_b0])) if d_b0 else None,
            "paired_n_vs_b1": len(d_b1),
            "paired_delta_vs_b1_p50_ms": _pctl(d_b1, 50),
            "paired_delta_vs_b1_mean_ms": float(np.mean(d_b1)) if d_b1 else None,
            "paired_speedup_vs_b1_p50": _pctl(sp_b1, 50),
            "paired_speedup_vs_b1_mean": float(np.mean(sp_b1)) if sp_b1 else None,
            "paired_frac_faster_than_b1": float(np.mean([x > 0 for x in d_b1])) if d_b1 else None,
            "peak_rss_mib_max": _max_col("peak_rss_mib"),
            "cgroup_sampled_peak_mib_max": _max_col("cgroup_sampled_peak_mib"),
            "cgroup_hwm_cumulative_mib_max": _max_col("cgroup_hwm_cumulative_mib"),
            "swap_mib_max": _max_col("swap_mib"),
            "cgroup_oom_events_max": _max_col("cgroup_oom_events"),
        })
    return summary_rows


def summarize_all(pilot_dir: Path) -> dict[str, Any]:
    q_counts = merge_quality_tables(pilot_dir)
    cpu_count = 0
    raw_csv = pilot_dir / "metrics-raw.csv"
    if raw_csv.exists():
        with raw_csv.open("r", encoding="utf-8", newline="") as f:
            raw_rows = list(csv.DictReader(f))
        srows = summarize_cpu_metrics(raw_rows)
        _write_csv(pilot_dir / "metrics-summary.csv", srows)
        cpu_count = len(srows)
    out = {"quality_tables_merged": q_counts, "cpu_summary_rows": cpu_count}
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot-dir", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args()
    summarize_all(args.pilot_dir)
