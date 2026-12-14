#!/usr/bin/env python3
"""Stage B1 Probe: Context-preserving stitched audio (single forward pass) vs unstitched Phase 6.

Tests on:
  - FULL Emo-DB dev (429 utts, 8-speaker LOSO) at w_c=1.0s (r=0.50) AND w_c=0.5s (r=0.50)
  - Stratified CREMA-D dev (360 utts = 120/outer-fold, speaker-balanced) at w_c=1.0s (r=0.50) AND w_c=0.5s (r=0.50)

Strictly development-only (holdout never opened; uses outer-fold train-only head0 and train-only
B5-Distill selectors). Compares:
  1. Unstitched B1 / B3 / B5_distill (Phase 6 multi-chunk mean)
  2. Stitched non-contiguous (raw concat vs 10ms cosine crossfade at non-adjacent seams) -> 1 forward -> head0
  3. Contiguous crop (B7-style contiguous K chunks, zero seams!) -> 1 forward -> head0
  4. Both w_c=1.0s and w_c=0.5s (finer granularity = true ~50% audio reduction!).
"""

from __future__ import annotations

import hashlib
import json
import math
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

import bag_budget as bb
from backbone import FrozenBackbone
from cache_build import sorted_dev
from chunk_selectors import select
from common import PILOT_DIR, write_json
from dataio import CREMAD_CLASSES, EMODB_CLASSES, index_cremad, index_emodb, load_audio, outer_folds
from features import FeatureConfig, LightweightFeatureExtractor
from geometry import Geometry, budget, build_bag
from heads import fit_head
from metrics import confusion, prf_from_confusion, summary_from_confusion
from mil_model import Scaler
from quality_run import load_corpus
from stage_b0_diagnostic import compute_teacher_targets, enrich_bag_features, train_distill_selector


def stitch_chunks(
    bag_chunks: list,
    wav: np.ndarray,
    selected_idx: list[int],
    *,
    min_input: int = 400,
    crossfade_samples: int = 0,
) -> np.ndarray:
    """Concatenate selected valid-length audio segments in temporal order into 1 waveform.

    Adjacent chunks (idx[j+1] == idx[j] + 1) are already contiguous in the original waveform,
    so they are joined seamlessly without crossfade (exact original audio). Crossfade (Hann/cosine
    ramp) is applied ONLY at non-adjacent seams when crossfade_samples > 0.
    If total length < min_input, right zero-pad to min_input.
    """
    order = sorted(int(i) for i in selected_idx)
    if not order:
        raise ValueError("selected_idx must be non-empty")

    # Group into maximal contiguous runs to preserve exact sample continuity within runs
    runs: list[np.ndarray] = []
    run_start_idx = order[0]
    run_end_idx = order[0]
    for idx in order[1:]:
        if idx == run_end_idx + 1:
            run_end_idx = idx
        else:
            c0, c1 = bag_chunks[run_start_idx], bag_chunks[run_end_idx]
            runs.append(np.ascontiguousarray(wav[c0.start : c1.start + c1.valid_len], dtype=np.float32))
            run_start_idx = idx
            run_end_idx = idx
    c0, c1 = bag_chunks[run_start_idx], bag_chunks[run_end_idx]
    runs.append(np.ascontiguousarray(wav[c0.start : c1.start + c1.valid_len], dtype=np.float32))

    if len(runs) == 1 or crossfade_samples <= 0:
        out = np.concatenate(runs, axis=0) if len(runs) > 1 else runs[0]
    else:
        out = runs[0].copy()
        for nxt in runs[1:]:
            cf = min(crossfade_samples, len(out) // 4, len(nxt) // 4)
            if cf >= 8:
                t = np.linspace(0.0, math.pi, cf, dtype=np.float32)
                fade_out = 0.5 * (1.0 + np.cos(t))
                fade_in = 1.0 - fade_out
                overlap_seg = out[-cf:] * fade_out + nxt[:cf] * fade_in
                out = np.concatenate([out[:-cf], overlap_seg, nxt[cf:]], axis=0)
            else:
                out = np.concatenate([out, nxt], axis=0)

    if out.size < min_input:
        padded = np.zeros(min_input, dtype=np.float32)
        padded[: out.size] = out
        out = padded
    return np.ascontiguousarray(out, dtype=np.float32)


def run_probe_for_dataset(
    dataset: str,
    records: list,
    backbone: FrozenBackbone,
    *,
    max_per_fold: int | None,
    r: float = 0.5,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    geom1 = Geometry(w_c=1.0, overlap=0.0, min_input=400)
    geom05 = Geometry(w_c=0.5, overlap=0.0, min_input=400)
    cp = load_corpus(dataset, records, geom1)
    recs = sorted_dev(records)
    C = len(cp.classes)
    folds = outer_folds(records)
    spk_to_u: dict[str, list[int]] = defaultdict(list)
    for u, s in enumerate(cp.speakers):
        spk_to_u[s].append(u)

    # First: get outer-fold head0, head1, and train-only B5-Distill (seed=17) on w_c=1.0s
    fold_heads0 = {}
    fold_heads1 = {}
    fold_b5_sel1: dict[int, list[int]] = {}
    fold_b7_sel1: dict[int, list[int]] = {}
    eval_u_all: list[int] = []
    u_to_fold: dict[int, str] = {}

    for fd in folds:
        test_u = sorted(u for s in fd["test_speakers"] for u in spk_to_u[s])
        train_u = sorted(u for s in fd["train_speakers"] for u in spk_to_u[s])
        itr = sorted(u for s in fd["inner_train_speakers"] for u in spk_to_u[s])
        ival = sorted(u for s in fd["inner_val_speakers"] for u in spk_to_u[s])

        head0, _ = fit_head(cp.b0[itr], cp.y[itr], cp.b0[ival], cp.y[ival], C, cp.b0[train_u], cp.y[train_u])
        head1, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[train_u], cp.y[train_u])
        head1_itr, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[itr], cp.y[itr])
        fold_heads0[fd["outer_id"]] = head0
        fold_heads1[fd["outer_id"]] = head1

        scaler = Scaler.fit(np.concatenate([cp.feat[cp.sl(u)] for u in itr]))
        enr = {u: enrich_bag_features(scaler.apply(cp.feat[cp.sl(u)]), cp.valid_len[cp.sl(u)], geom1.w) for u in itr + ival + test_u}
        t_tr = [compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)["hybrid"] for u in itr]
        t_va = [compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)["hybrid"] for u in ival]
        model, _ = train_distill_selector(
            [enr[u] for u in itr], t_tr, cp.y[itr], [enr[u] for u in ival], t_va, cp.y[ival], C, seed=17, class_balanced=True
        )

        # Pick subset of test_u if max_per_fold is set (deterministic stratified by class & duration)
        if max_per_fold is not None and len(test_u) > max_per_fold:
            by_cls: dict[int, list[int]] = defaultdict(list)
            for u in test_u:
                by_cls[int(cp.y[u])].append(u)
            picked = []
            per_c = max(1, max_per_fold // C)
            for c_idx in range(C):
                arr = sorted(by_cls[c_idx], key=lambda u: (cp.dur_s[u], u))
                step = max(1, len(arr) / per_c)
                for k_i in range(min(per_c, len(arr))):
                    picked.append(arr[int(k_i * step)])
            sub_u = sorted(set(picked))[:max_per_fold]
        else:
            sub_u = test_u

        for u in sub_u:
            eval_u_all.append(u)
            u_to_fold[u] = fd["outer_id"]
            n = int(cp.n_chunks[u])
            k = budget(n, r)
            with torch.no_grad():
                sc = model(torch.from_numpy(enr[u])[None])[0].numpy().astype(np.float64)
            s5, _ = select("B5", n=n, k=k, scores=sc)
            s7, _ = select("B7", n=n, k=k, scores=sc)
            fold_b5_sel1[u] = s5
            fold_b7_sel1[u] = s7

    eval_u_all = sorted(eval_u_all)
    y_true = np.array([int(cp.y[u]) for u in eval_u_all], dtype=np.int64)
    preds: dict[str, list[int]] = defaultdict(list)
    audio_ratios: dict[str, list[float]] = defaultdict(list)
    emb_store: dict[str, list[np.ndarray]] = defaultdict(list)

    print(f"[{dataset}] Evaluating {len(eval_u_all)} dev utts (stitched vs unstitched)...", flush=True)
    for idx_i, u in enumerate(eval_u_all):
        fid = u_to_fold[u]
        h0 = fold_heads0[fid]
        h1 = fold_heads1[fid]
        wav = load_audio(recs[u])
        L = len(wav)

        # Baselines from cache (exact parity with Phase 6)
        preds["B0"].append(int(h0.predict(cp.b0[u : u + 1])[0]))
        preds["B1_unstitched_w1"].append(int(h1.predict(cp.mean_emb[u : u + 1])[0]))
        audio_ratios["B0"].append(1.0)

        bag1 = build_bag(wav, geom1)
        n1, k1 = bag1.n, budget(bag1.n, r)
        rms1 = cp.rms[cp.sl(u)]
        sel3_1, _ = select("B3", n=n1, k=k1, chunk_rms=rms1)
        sel3c_1, _ = select("B7", n=n1, k=k1, scores=rms1)
        selu_1, _ = select("B_uniform", n=n1, k=k1)
        sel5_1 = fold_b5_sel1[u]
        sel7_1 = fold_b7_sel1[u]

        # Unstitched w=1.0s
        e_u = cp.emb[cp.sl(u)]
        preds["B3_unstitched_w1"].append(int(h1.predict(e_u[sel3_1].mean(0, keepdims=True))[0]))
        preds["B5_distill_unstitched_w1"].append(int(h1.predict(e_u[sel5_1].mean(0, keepdims=True))[0]))

        # Per-utterance exact-waveform memoization (bitwise identical sw -> exact same embed_one)
        sw_memo: dict[bytes, np.ndarray] = {}

        def _embed_dedup(sw_arr: np.ndarray) -> np.ndarray:
            key = hashlib.blake2b(sw_arr.tobytes(), digest_size=16).digest()
            emb_v = sw_memo.get(key)
            if emb_v is None:
                emb_v = backbone.embed_one(sw_arr)
                sw_memo[key] = emb_v
            return emb_v

        # Stitched w=1.0s -> 1 forward pass -> head0!
        for name, sel_idx, xfade in (
            ("B3_stitch_raw_w1", sel3_1, 0),
            ("B3_stitch_xfade_w1", sel3_1, 160),
            ("B3_contig_w1", sel3c_1, 0),
            ("B_uniform_stitch_xfade_w1", selu_1, 160),
            ("B5_distill_stitch_raw_w1", sel5_1, 0),
            ("B5_distill_stitch_xfade_w1", sel5_1, 160),
            ("B5_distill_contig_w1", sel7_1, 0),
        ):
            sw = stitch_chunks(bag1.chunks, wav, sel_idx, min_input=400, crossfade_samples=xfade)
            emb = _embed_dedup(sw)
            emb_store[name].append(emb)
            preds[name].append(int(h0.predict(emb[None, :])[0]))
            audio_ratios[name].append(len(sw) / float(L))

        # Stitched w=0.5s (finer granularity!) -> RMS, RMS-contiguous, Uniform -> 1 forward -> head0
        bag05 = build_bag(wav, geom05)
        n05, k05 = bag05.n, budget(bag05.n, r)
        rms05 = np.array(
            [float(np.sqrt(np.mean(bag05.waves[i][: bag05.chunks[i].valid_len].astype(np.float64) ** 2))) for i in range(n05)],
            dtype=np.float64,
        )
        sel3_05, _ = select("B3", n=n05, k=k05, chunk_rms=rms05)
        sel3c_05, _ = select("B7", n=n05, k=k05, scores=rms05)
        selu_05, _ = select("B_uniform", n=n05, k=k05)
        for name, sel_idx, xfade in (
            ("B3_stitch_xfade_w0.5", sel3_05, 160),
            ("B3_contig_w0.5", sel3c_05, 0),
            ("B_uniform_stitch_xfade_w0.5", selu_05, 160),
        ):
            sw = stitch_chunks(bag05.chunks, wav, sel_idx, min_input=400, crossfade_samples=xfade)
            emb = _embed_dedup(sw)
            emb_store[name].append(emb)
            preds[name].append(int(h0.predict(emb[None, :])[0]))
            audio_ratios[name].append(len(sw) / float(L))

        if (idx_i + 1) % 100 == 0:
            print(f"  [{dataset}] {idx_i+1}/{len(eval_u_all)} done in {time.perf_counter()-t0:.1f}s", flush=True)

    # Also evaluate matched-head (re-fit on stitched embeddings via outer-fold CV!) on Emo-DB where we have ALL dev utts
    matched_summary = {}
    if max_per_fold is None:
        u_pos = {u: i for i, u in enumerate(eval_u_all)}
        for name in ("B3_stitch_xfade_w1", "B5_distill_stitch_xfade_w1", "B3_stitch_xfade_w0.5", "B3_contig_w0.5"):
            E = np.stack(emb_store[name]).astype(np.float32)
            p_m = np.full(len(eval_u_all), -1, dtype=np.int64)
            for fd in folds:
                te = [u_pos[u] for s in fd["test_speakers"] for u in spk_to_u[s]]
                tr = [u_pos[u] for s in fd["train_speakers"] for u in spk_to_u[s]]
                itr = [u_pos[u] for s in fd["inner_train_speakers"] for u in spk_to_u[s]]
                iva = [u_pos[u] for s in fd["inner_val_speakers"] for u in spk_to_u[s]]
                hm, _ = fit_head(E[itr], y_true[itr], E[iva], y_true[iva], C, E[tr], y_true[tr])
                p_m[te] = hm.predict(E[te])
            cm = confusion(y_true, p_m, C)
            ms = summary_from_confusion(cm)
            prf = prf_from_confusion(cm)
            sad_i = cp.classes.index("SAD")
            matched_summary[f"{name}_matched_head"] = {
                "macro_f1": round(ms["macro_f1"], 4),
                "uar": round(ms["uar"], 4),
                "sad_recall": round(float(prf["recall"][sad_i]), 4),
                "mean_audio_ratio": round(float(np.mean(audio_ratios[name])), 4),
            }

    res_summary = {}
    sad_i = cp.classes.index("SAD")
    for name, p_list in preds.items():
        cm = confusion(y_true, np.array(p_list, dtype=np.int64), C)
        ms = summary_from_confusion(cm)
        prf = prf_from_confusion(cm)
        res_summary[name] = {
            "macro_f1": round(ms["macro_f1"], 4),
            "uar": round(ms["uar"], 4),
            "sad_recall": round(float(prf["recall"][sad_i]), 4),
            "mean_audio_ratio": round(float(np.mean(audio_ratios[name])), 4) if name in audio_ratios else None,
        }
    res_summary.update(matched_summary)
    # Save stitched embeddings to private cache for reuse/analysis (outside Git!)
    priv_dir = Path("/private/cache_option_b")
    priv_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        priv_dir / f"stage_b1_{dataset.lower().replace('-', '')}.npz",
        eval_u=np.array(eval_u_all, dtype=np.int64),
        y_true=y_true,
        **{f"emb_{k}": np.stack(v).astype(np.float32) for k, v in emb_store.items()},
    )
    return {"dataset": dataset, "n_utts": len(eval_u_all), "wall_s": round(time.perf_counter() - t0, 1), "results": res_summary}


def main() -> int:
    torch.set_num_threads(6)
    cfg = json.loads((PILOT_DIR / "pilot-config.json").read_text())
    backbone = FrozenBackbone(
        Path("/ckpt"),
        threads=6,
        interop_threads=1,
        allowlist=cfg["backbone"]["decoder_allowlist_exact"],
        verify_hash=True,
    )
    emo = index_emodb(Path("/data/emodb"))
    cre = index_cremad(Path("/data/cremad"))

    out = []
    for ds, recs, max_pf in (("Emo-DB", emo, None), ("CREMA-D", cre, 120)):
        r = run_probe_for_dataset(ds, recs, backbone, max_per_fold=max_pf, r=0.5)
        out.append(r)
        print(f"\n=== Stage B1 Stitch Probe: {ds} (n={r['n_utts']}, wall={r['wall_s']}s) ===", flush=True)
        for k, v in r["results"].items():
            print(f"  {k:36s} F1={v['macro_f1']:.4f} UAR={v['uar']:.4f} SAD={v['sad_recall']:.4f} audio_ratio={v['mean_audio_ratio']}", flush=True)

    out_path = REPO_ROOT / "research/batches/mil-pilot-option-b/stage-b1-stitch-probe.json"
    write_json(out_path, {"probes": out})
    print(f"\nSaved -> {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
