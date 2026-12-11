#!/usr/bin/env python3
"""Eligibility (1 < K < N) audit using the exact bag/budget contract.

Reads WAV headers and SHA-256 from a PRIVATE local cache (never inside Git) and
writes aggregate-only CSV plus a deterministic CREMA-D exclusion manifest
(filenames, hashes, reasons only; no audio, no transcripts).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import pathlib
import sys
import wave
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bag_budget import SAMPLE_RATE, budget_k, make_chunks, s_to_samples, stratum, valid_budget_bounds  # noqa: E402


def scan(root: pathlib.Path):
    rows = []
    for p in sorted(root.rglob("*.wav")):
        with wave.open(str(p), "rb") as wf:
            sr, nf = wf.getframerate(), wf.getnframes()
            raw = wf.readframes(nf)
        rows.append(
            {
                "file": p.name,
                "sr": sr,
                "frames": nf,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "silent": not any(raw),
            }
        )
    return rows


def exclusion_manifest(rows):
    by_hash = defaultdict(list)
    for r in rows:
        by_hash[r["sha256"]].append(r["file"])
    out = []
    for r in rows:
        reasons = []
        if r["silent"]:
            reasons.append("all_zero_pcm")
        if len(by_hash[r["sha256"]]) > 1:
            reasons.append("sha256_duplicate_cross_label")
        if reasons:
            out.append((r["file"], r["sha256"], "+".join(reasons)))
    return out


def audit(name, rows, out):
    total = sum(r["frames"] for r in rows)
    for wc in (1.0, 1.5, 2.0, 3.0):
        w = s_to_samples(wc)
        for ov in (0.0, 0.5):
            if ov == 0.5 and wc not in (1.0, 1.5):
                continue
            h = int(w * (1 - ov))
            for r in (0.25, 0.5, 0.75, 1.0):
                if ov == 0.5 and r != 0.5:
                    continue
                cnt = defaultdict(int)
                lo = hi = pad = 0
                sumn = sumk = 0
                for row in rows:
                    ch = make_chunks(row["frames"], w, h)
                    n = len(ch)
                    k = budget_k(n, r)
                    cnt[stratum(n, k)] += 1
                    a, b = valid_budget_bounds(ch, k)
                    lo += a
                    hi += b
                    pad += k * w
                    sumn += n
                    sumk += k
                m = len(rows)
                out.append(
                    {
                        "dataset": name,
                        "n_utt": m,
                        "chunk_s": wc,
                        "overlap": ov,
                        "r": r,
                        "pct_N1": round(100 * cnt["N1"] / m, 2),
                        "pct_K_eq_N_Ngt1": round(100 * cnt["K_eq_N"] / m, 2),
                        "pct_K1_lt_N": round(100 * cnt["K1_lt_N"] / m, 2),
                        "pct_eligible_1_lt_K_lt_N": round(100 * cnt["eligible_1_lt_K_lt_N"] / m, 2),
                        "mean_N": round(sumn / m, 3),
                        "mean_K": round(sumk / m, 3),
                        "valid_min_over_B0": round(lo / total, 4),
                        "valid_max_over_B0": round(hi / total, 4),
                        "padded_over_B0": round(pad / total, 4),
                    }
                )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emodb-dir", type=pathlib.Path, required=True)
    ap.add_argument("--cremad-dir", type=pathlib.Path, required=True)
    ap.add_argument("--out-csv", type=pathlib.Path, required=True)
    ap.add_argument("--out-manifest", type=pathlib.Path, required=True)
    a = ap.parse_args()

    emodb = scan(a.emodb_dir)
    cremad = scan(a.cremad_dir)
    man = exclusion_manifest(cremad)
    excl = {m[0] for m in man}
    clean = [r for r in cremad if r["file"] not in excl]
    assert all(r["sr"] == SAMPLE_RATE for r in emodb + cremad)

    out = []
    audit("Emo-DB", emodb, out)
    audit("CREMA-D-clean", clean, out)
    a.out_csv.parent.mkdir(parents=True, exist_ok=True)
    with a.out_csv.open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        wr.writeheader()
        wr.writerows(out)
    with a.out_manifest.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["file", "sha256", "reason"])
        wr.writerows(man)
    print(f"Emo-DB={len(emodb)} CREMA-D raw={len(cremad)} excluded={len(man)} clean={len(clean)} rows={len(out)}")


if __name__ == "__main__":
    main()
