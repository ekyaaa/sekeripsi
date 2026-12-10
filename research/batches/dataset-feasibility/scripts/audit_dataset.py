#!/usr/bin/env python3
"""Reproducible physical audio audit & chunk/budget simulation for SER datasets.

Reads actual WAV headers/files on local disk (outside Git repo) using Python
standard library `wave` + `numpy`. Produces:
1. Structured JSON summary (durations, percentiles, sample rates, channels,
   corrupt/empty files, duplicate hashes, per-class and per-speaker stats).
2. `chunk-budget-simulation.csv` with exact derived chunk counts, N=1 / N>=2 /
   N>=4 / K<N proportions, per-utterance & global chunk reduction, sequential
   backbone call counts, and unique audio vs backbone input duration.

No synthetic or literature-estimated rows are ever generated.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import pathlib
import sys
import wave
from collections import Counter, defaultdict
from typing import Any

import numpy as np

EMODB_LABEL_MAP = {
    "W": "anger",
    "L": "boredom",
    "E": "disgust",
    "A": "fear",
    "F": "happiness",
    "T": "sadness",
    "N": "neutral",
}

CREMAD_LABEL_MAP = {
    "ANG": "anger",
    "DIS": "disgust",
    "FEA": "fear",
    "HAP": "happiness",
    "NEU": "neutral",
    "SAD": "sadness",
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_emodb_meta(path: pathlib.Path) -> tuple[str, str, str]:
    stem = path.stem
    speaker = stem[:2] if len(stem) >= 2 else "unknown"
    code = stem[5] if len(stem) >= 6 else "?"
    label = EMODB_LABEL_MAP.get(code, f"unknown_{code}")
    sentence = stem[2:5] if len(stem) >= 5 else "unknown"
    return speaker, label, sentence


def parse_cremad_meta(path: pathlib.Path) -> tuple[str, str, str]:
    parts = path.stem.split("_")
    if len(parts) >= 3:
        speaker = parts[0]
        sentence = parts[1]
        label = CREMAD_LABEL_MAP.get(parts[2], f"unknown_{parts[2]}")
        return speaker, label, sentence
    return "unknown", "unknown", "unknown"


def inspect_wav_corpus(
    name: str,
    root: pathlib.Path,
    parser_kind: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    wav_files = sorted(root.rglob("*.wav"))
    records: list[dict[str, Any]] = []
    invalid_files: list[dict[str, Any]] = []
    sr_counts: Counter[int] = Counter()
    ch_counts: Counter[int] = Counter()
    sw_counts: Counter[int] = Counter()
    hash_to_files: dict[str, list[str]] = defaultdict(list)

    for p in wav_files:
        if parser_kind == "emodb":
            speaker, label, sentence = parse_emodb_meta(p)
        elif parser_kind == "cremad":
            speaker, label, sentence = parse_cremad_meta(p)
        else:
            raise ValueError(f"Unsupported parser_kind: {parser_kind}")

        size_bytes = p.stat().st_size
        fhash = sha256_file(p)
        hash_to_files[fhash].append(p.name)

        try:
            with wave.open(str(p), "rb") as wf:
                sr = wf.getframerate()
                nframes = wf.getnframes()
                nch = wf.getnchannels()
                sw = wf.getsampwidth()
        except Exception as exc:
            invalid_files.append(
                {"file": p.name, "bytes": size_bytes, "reason": f"wave_error: {exc}"}
            )
            continue

        if sr <= 0 or nframes <= 0:
            invalid_files.append(
                {
                    "file": p.name,
                    "bytes": size_bytes,
                    "reason": f"empty_audio (sr={sr}, nframes={nframes})",
                }
            )
            continue

        dur = nframes / float(sr)
        sr_counts[sr] += 1
        ch_counts[nch] += 1
        sw_counts[sw] += 1
        records.append(
            {
                "file": p.name,
                "speaker": speaker,
                "label": label,
                "sentence": sentence,
                "sr": sr,
                "channels": nch,
                "sampwidth_bytes": sw,
                "nframes": nframes,
                "duration_s": dur,
                "bytes": size_bytes,
                "sha256": fhash,
            }
        )

    durs = np.array([r["duration_s"] for r in records], dtype=np.float64)
    dup_groups = {h: fs for h, fs in hash_to_files.items() if len(fs) > 1}

    by_class: dict[str, Any] = {}
    for lbl in sorted({r["label"] for r in records}):
        cd = np.array([r["duration_s"] for r in records if r["label"] == lbl])
        by_class[lbl] = {
            "count": int(len(cd)),
            "mean_s": round(float(cd.mean()), 4),
            "median_s": round(float(np.median(cd)), 4),
            "p90_s": round(float(np.percentile(cd, 90)), 4),
            "max_s": round(float(cd.max()), 4),
            "pct_le_3s": round(float((cd <= 3.0).mean() * 100.0), 2),
        }

    spk_counts = Counter(r["speaker"] for r in records)
    spk_vals = np.array(list(spk_counts.values()), dtype=np.int64) if spk_counts else np.array([0])

    # Histogram buckets (seconds)
    edges = [0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0, 999.0]
    hist_labels = [
        "(0,1]", "(1,1.5]", "(1.5,2]", "(2,2.5]", "(2.5,3]",
        "(3,4]", "(4,5]", "(5,7]", "(7,10]", ">10",
    ]
    hist_counts = {}
    for lo, hi, lbl in zip(edges[:-1], edges[1:], hist_labels):
        c = int(((durs > lo) & (durs <= hi)).sum())
        hist_counts[lbl] = c

    summary = {
        "dataset": name,
        "total_wav_files": len(wav_files),
        "valid_files": len(records),
        "invalid_or_empty_files": len(invalid_files),
        "invalid_details": invalid_files,
        "duplicate_sha256_groups": len(dup_groups),
        "duplicate_examples": list(dup_groups.values())[:5],
        "sample_rates_hz": dict(sr_counts),
        "channels": dict(ch_counts),
        "sample_width_bytes": dict(sw_counts),
        "unique_speakers": len(spk_counts),
        "utts_per_speaker": {
            "min": int(spk_vals.min()),
            "median": float(np.median(spk_vals)),
            "max": int(spk_vals.max()),
        },
        "total_duration_s": round(float(durs.sum()), 2),
        "total_duration_h": round(float(durs.sum() / 3600.0), 4),
        "duration_stats_s": {
            "min": round(float(durs.min()), 4),
            "p10": round(float(np.percentile(durs, 10)), 4),
            "p25": round(float(np.percentile(durs, 25)), 4),
            "median": round(float(np.percentile(durs, 50)), 4),
            "mean": round(float(durs.mean()), 4),
            "std": round(float(durs.std(ddof=1)), 4),
            "p75": round(float(np.percentile(durs, 75)), 4),
            "p90": round(float(np.percentile(durs, 90)), 4),
            "p95": round(float(np.percentile(durs, 95)), 4),
            "max": round(float(durs.max()), 4),
        },
        "cumulative_pct": {
            "le_1s": round(float((durs <= 1.0).mean() * 100.0), 2),
            "le_2s": round(float((durs <= 2.0).mean() * 100.0), 2),
            "le_3s": round(float((durs <= 3.0).mean() * 100.0), 2),
            "le_5s": round(float((durs <= 5.0).mean() * 100.0), 2),
            "gt_3s": round(float((durs > 3.0).mean() * 100.0), 2),
            "gt_4s": round(float((durs > 4.0).mean() * 100.0), 2),
        },
        "histogram_bins_s": hist_counts,
        "by_class": by_class,
    }
    return summary, records


def simulate_chunk_budget(
    dataset_name: str,
    subset_name: str,
    durs: np.ndarray,
    chunk_sizes: list[float],
    overlaps: list[float],
    ratios: list[float],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    n_utts = int(len(durs))
    if n_utts == 0:
        return rows
    total_unique_s = float(durs.sum())

    for wc in chunk_sizes:
        for ov in overlaps:
            hop = wc * (1.0 - ov)
            # Full-coverage tail rule: zero audio silently dropped.
            # If D <= wc -> N = 1 (tail padded to wc when fixed-size batching).
            # If D > wc -> starts at j*hop until last window covers D:
            # N = 1 + ceil((D - wc) / hop), with small eps to avoid float drift.
            ns = np.empty(n_utts, dtype=np.int64)
            tail_lens = np.empty(n_utts, dtype=np.float64)
            for idx, d in enumerate(durs):
                if d <= wc + 1e-9:
                    ns[idx] = 1
                    tail_lens[idx] = d
                else:
                    steps = math.ceil((d - wc - 1e-9) / hop)
                    ns[idx] = 1 + steps
                    last_start = steps * hop
                    tail_lens[idx] = max(0.0, min(wc, d - last_start))

            sum_n = int(ns.sum())
            pct_n1 = float((ns == 1).mean() * 100.0)
            pct_n_ge_2 = float((ns >= 2).mean() * 100.0)
            pct_n_ge_4 = float((ns >= 4).mean() * 100.0)
            mean_n = float(ns.mean())

            for r in ratios:
                ks = np.minimum(ns, np.maximum(1, np.ceil(r * ns).astype(np.int64)))
                sum_k = int(ks.sum())
                pct_k_lt_n = float((ks < ns).mean() * 100.0)
                avg_utt_red = float(((1.0 - (ks / ns)) * 100.0).mean())
                global_red = float((1.0 - (sum_k / float(sum_n))) * 100.0)
                # Padded input assumes each selected chunk is padded to wc
                backbone_input_padded_s = float(sum_k * wc)
                # Unpadded lower bound: if N==1 (so K==1) raw duration d is passed;
                # if N>=2, at least (K-1) full wc + min(wc, d) upper-bounded conservatively
                # by min(K*wc, ...) — exact unpadded when selecting full interior chunks
                # is K*wc for interior chunks; for N==1 it equals d.
                unpadded_s = float(
                    np.where(ns == 1, durs, np.minimum(ks * wc, durs if ov == 0.0 else ks * wc)).sum()
                )
                ratio_vs_b0_padded = backbone_input_padded_s / total_unique_s
                ratio_vs_b0_unpadded = unpadded_s / total_unique_s

                rows.append(
                    {
                        "dataset": dataset_name,
                        "subset": subset_name,
                        "n_utterances": n_utts,
                        "chunk_s": wc,
                        "overlap_ratio": ov,
                        "hop_s": round(hop, 4),
                        "budget_ratio": r,
                        "mean_N": round(mean_n, 4),
                        "mean_K": round(float(ks.mean()), 4),
                        "pct_N_eq_1": round(pct_n1, 2),
                        "pct_N_ge_2": round(pct_n_ge_2, 2),
                        "pct_N_ge_4": round(pct_n_ge_4, 2),
                        "pct_K_lt_N": round(pct_k_lt_n, 2),
                        "avg_utt_chunk_reduction_pct": round(avg_utt_red, 2),
                        "global_chunk_reduction_pct": round(global_red, 2),
                        "total_N_chunks_B1": sum_n,
                        "total_K_calls_seq": sum_k,
                        "total_unique_audio_s": round(total_unique_s, 2),
                        "backbone_input_padded_s": round(backbone_input_padded_s, 2),
                        "backbone_input_unpadded_s": round(unpadded_s, 2),
                        "input_vs_B0_padded_ratio": round(ratio_vs_b0_padded, 4),
                        "input_vs_B0_unpadded_ratio": round(ratio_vs_b0_unpadded, 4),
                    }
                )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Physical SER dataset audit & chunk/budget simulation.")
    parser.add_argument("--emodb-dir", type=pathlib.Path, help="Directory containing Emo-DB WAV files")
    parser.add_argument("--cremad-dir", type=pathlib.Path, help="Directory containing CREMA-D AudioWAV files")
    parser.add_argument("--out-csv", type=pathlib.Path, required=True, help="Output path for chunk-budget-simulation.csv")
    parser.add_argument("--out-json", type=pathlib.Path, required=True, help="Output path for summary JSON")
    args = parser.parse_args()

    chunk_sizes = [1.0, 1.5, 2.0, 3.0, 5.0]
    overlaps = [0.0, 0.5]
    ratios = [0.25, 0.50, 0.75, 1.00]

    summaries: dict[str, Any] = {}
    all_rows: list[dict[str, Any]] = []

    datasets = []
    if args.emodb_dir and args.emodb_dir.exists():
        datasets.append(("Emo-DB", args.emodb_dir, "emodb"))
    if args.cremad_dir and args.cremad_dir.exists():
        datasets.append(("CREMA-D", args.cremad_dir, "cremad"))

    if not datasets:
        print("ERROR: No existing dataset directories provided.", file=sys.stderr)
        return 1

    for name, dpath, kind in datasets:
        summary, records = inspect_wav_corpus(name, dpath, kind)
        summaries[name] = summary
        durs = np.array([r["duration_s"] for r in records], dtype=np.float64)
        all_rows.extend(simulate_chunk_budget(name, "full", durs, chunk_sizes, overlaps, ratios))
        long3 = durs[durs >= 3.0]
        if len(long3) > 0:
            all_rows.extend(simulate_chunk_budget(name, "long_ge_3s", long3, chunk_sizes, overlaps, ratios))
        # Class-duration bias at w_c = 1.5s & 3.0s (0% overlap)
        cls_bias = {}
        for lbl in sorted({r["label"] for r in records}):
            cd = np.array([r["duration_s"] for r in records if r["label"] == lbl])
            cls_bias[lbl] = {
                "n": int(len(cd)),
                "pct_N_ge_2_at_1.5s_0ov": round(float((cd > 1.5 + 1e-9).mean() * 100.0), 2),
                "pct_N_ge_2_at_2.0s_0ov": round(float((cd > 2.0 + 1e-9).mean() * 100.0), 2),
                "pct_N_ge_2_at_3.0s_0ov": round(float((cd > 3.0 + 1e-9).mean() * 100.0), 2),
            }
        summaries[name]["class_chunkability_0ov"] = cls_bias

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    if all_rows:
        with args.out_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            writer.writeheader()
            writer.writerows(all_rows)

    args.out_json.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    print(f"Wrote {len(all_rows)} simulation rows to {args.out_csv}")
    print(f"Wrote summaries for {list(summaries.keys())} to {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
