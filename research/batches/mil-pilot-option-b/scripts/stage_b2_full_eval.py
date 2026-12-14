#!/usr/bin/env python3
"""Stage B2: Full Development-Only Evaluation of Option B (CtxMIL-Distill + Stitched Single-Forward).

Runs on ALL 429 Emo-DB dev utts (8-speaker LOSO) and ALL 4,491 CREMA-D dev utts (3 outer speaker
folds) at w_c=1.0 s, ov=0%, r=0.50. Holdout splits remain strictly locked (dataio.HoldoutAccessError).

Evaluates:
  - Phase 6 references (exact cache parity): B0, B1_unstitched, B3_unstitched, B5_optB_unstitched
  - Option B Stitched single-forward conditions under THREE leak-free frozen Mode-A head protocols:
      * head0:        zero-retraining full-utterance B0 head (drop-in compatibility)
      * head_aug:     ONE shared selector-agnostic head trained on outer-train [B0 + B_uniform_stitch]
      * head_matched: Mode-A matched head trained on each method's own outer-train stitched embeddings
  - Stitched conditions: B3_stitch, B3_contig, B5_optB_stitch (3 seeds), B7_optB_contig (3 seeds),
    B5_optB_bottom_stitch (negative control), B_uniform_stitch, B2_stitch.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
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
from cache_build import sorted_dev
from chunk_selectors import select
from common import PILOT_DIR, git_head, private_dir, sha256_obj, write_json
from dataio import index_cremad, index_emodb, load_audio, outer_folds
from geometry import Geometry, budget, build_bag, stratum
from heads import fit_head
from metrics import (
    confusion,
    exact_signflip_p,
    prf_from_confusion,
    speaker_bootstrap_delta,
    summary_from_confusion,
)
from mil_model import Scaler
from option_b_model import (
    OptionBMILConfig,
    compute_teacher_targets,
    enrich_bag_features_v2,
    save_named_heads,
    save_option_b_selector,
    score_context_bag,
    stitch_chunks,
    train_context_selector,
)
from quality_run import DUR_BINS, _anon, _bins, load_corpus, write_rows

SEL_SEEDS = (17, 42, 73)
RAND_SEED_STITCH = 11


def _canonical_wav_key(u: int, sel_idx: list[int], xfade: int) -> tuple[int, tuple[int, ...], int]:
    """Canonical key: contiguous runs have 0 seams, so xfade>0 is identical to xfade=0!"""
    order = tuple(sorted(int(i) for i in sel_idx))
    is_contig = all(order[j + 1] == order[j] + 1 for j in range(len(order) - 1))
    eff_xfade = 0 if is_contig else int(xfade)
    return (int(u), order, eff_xfade)


def run_dataset_option_b(
    dataset: str,
    records: list,
    backbone: FrozenBackbone,
    *,
    w_c: float = 1.0,
    r: float = 0.5,
    threads: int = 6,
    out_root: Path,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    geom = Geometry(w_c=w_c, overlap=0.0, min_input=400)
    run_id = f"optb_{dataset.lower().replace('-', '')}_w{w_c:g}_r{r:g}"
    cp = load_corpus(dataset, records, geom)
    recs = sorted_dev(records)
    C = len(cp.classes)
    U = len(cp.utt_ids)
    folds = outer_folds(records)
    spk_to_u: dict[str, list[int]] = defaultdict(list)
    for u, s in enumerate(cp.speakers):
        spk_to_u[s].append(u)

    Ks = np.array([budget(int(n), r) for n in cp.n_chunks])
    strata = np.array([stratum(int(n), int(k)) for n, k in zip(cp.n_chunks, Ks)])
    dur_bin = np.array([_bins(d) for d in cp.dur_s])

    cfg = OptionBMILConfig(threads=threads)
    models_dir = private_dir() / "models_option_b" / run_id
    cache_dir = private_dir() / "cache_option_b"
    cache_dir.mkdir(parents=True, exist_ok=True)
    out_private = private_dir() / "out_option_b"
    out_private.mkdir(parents=True, exist_ok=True)
    out_repo = out_root / "results" / run_id
    out_repo.mkdir(parents=True, exist_ok=True)

    # ---------------- Step 1: Train all fold selectors (leak-free!) & gather all requested stitched keys
    print(f"\n[{run_id}] Step 1: Training leak-free ContextMIL selectors across {len(folds)} folds...", flush=True)
    fold_info: list[dict[str, Any]] = []
    train_rows: list[dict[str, Any]] = []
    fold_of = np.empty(U, dtype=object)

    # Deterministic selections independent of fold
    sel_b3 = [select("B3", n=int(cp.n_chunks[u]), k=int(Ks[u]), chunk_rms=cp.rms[cp.sl(u)])[0] for u in range(U)]
    sel_b3c = [select("B7", n=int(cp.n_chunks[u]), k=int(Ks[u]), scores=cp.rms[cp.sl(u)])[0] for u in range(U)]
    sel_unif = [select("B_uniform", n=int(cp.n_chunks[u]), k=int(Ks[u]))[0] for u in range(U)]
    sel_b2 = [select("B2", n=int(cp.n_chunks[u]), k=int(Ks[u]), seed=RAND_SEED_STITCH, fold="dev", utt_id=cp.utt_ids[u])[0] for u in range(U)]

    needed_keys: set[tuple[int, tuple[int, ...], int]] = set()
    for u in range(U):
        needed_keys.add(_canonical_wav_key(u, sel_b3[u], cfg.crossfade_samples))
        needed_keys.add(_canonical_wav_key(u, sel_b3c[u], 0))
        needed_keys.add(_canonical_wav_key(u, sel_unif[u], cfg.crossfade_samples))
        needed_keys.add(_canonical_wav_key(u, sel_b2[u], cfg.crossfade_samples))

    for fd in folds:
        t_f = time.perf_counter()
        test_u = sorted(u for s in fd["test_speakers"] for u in spk_to_u[s])
        train_u = sorted(u for s in fd["train_speakers"] for u in spk_to_u[s])
        itr = sorted(u for s in fd["inner_train_speakers"] for u in spk_to_u[s])
        ival = sorted(u for s in fd["inner_val_speakers"] for u in spk_to_u[s])
        assert not (set(test_u) & set(train_u))
        for u in test_u:
            fold_of[u] = fd["outer_id"]

        head0, info0 = fit_head(cp.b0[itr], cp.y[itr], cp.b0[ival], cp.y[ival], C, cp.b0[train_u], cp.y[train_u])
        head1, info1 = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[train_u], cp.y[train_u])
        # Strictly inner-train teacher head (zero val/test leakage!)
        head1_itr, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[itr], cp.y[itr])

        scaler = Scaler.fit(np.concatenate([cp.feat[cp.sl(u)] for u in itr]))
        enr = {u: enrich_bag_features_v2(scaler.apply(cp.feat[cp.sl(u)]), cp.valid_len[cp.sl(u)], geom.w) for u in itr + ival + test_u}

        t_tr = [compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr)["hybrid"] for u in itr]
        t_va = [compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr)["hybrid"] for u in ival]

        fold_sels: dict[str, dict[int, dict[int, list[int]]]] = {
            "B5_optB_stitch": {},
            "B7_optB_contig": {},
            "B5_optB_bottom_stitch": {},
        }
        fold_scores_test: dict[int, dict[int, np.ndarray]] = {}

        for sd in SEL_SEEDS:
            res = train_context_selector(
                [enr[u] for u in itr], t_tr, cp.y[itr], [enr[u] for u in ival], t_va, cp.y[ival], C, cfg, sd
            )
            model = res["model"]
            msha = save_option_b_selector(models_dir, fd["outer_id"], sd, model, scaler, C)
            train_rows.append({
                "run_id": run_id, "dataset": dataset, "w_c": w_c, "r": r, "outer_id": fd["outer_id"],
                "seed": sd, "n_params": res["n_params"], "best_epoch": res["best_epoch"],
                "epochs_run": res["epochs_run"], "best_val_loss": round(res["best_val_loss"], 5),
                "final_train_loss": round(res["final_train_loss"], 5), "train_time_s": round(res["train_time_s"], 2),
                "n_train_utts": len(itr), "n_val_utts": len(ival), "head0_l2": info0["l2"], "head1_l2": info1["l2"],
                "model_file_sha256_16": msha,
            })

            s5_map, s7_map, sb_map = {}, {}, {}
            fold_scores_test[sd] = {}
            for u in train_u + test_u:
                n, k = int(cp.n_chunks[u]), int(Ks[u])
                sc = score_context_bag(model, enr[u])
                if u in set(test_u):
                    fold_scores_test[sd][u] = sc
                s5, _ = select("B5", n=n, k=k, scores=sc)
                s7, _ = select("B7", n=n, k=k, scores=sc)
                s5_map[u] = s5
                s7_map[u] = s7
                needed_keys.add(_canonical_wav_key(u, s5, cfg.crossfade_samples))
                needed_keys.add(_canonical_wav_key(u, s7, 0))
                if sd == SEL_SEEDS[0]:
                    sb, _ = select("B5_bottom", n=n, k=k, scores=sc)
                    sb_map[u] = sb
                    needed_keys.add(_canonical_wav_key(u, sb, cfg.crossfade_samples))

            fold_sels["B5_optB_stitch"][sd] = s5_map
            fold_sels["B7_optB_contig"][sd] = s7_map
            if sd == SEL_SEEDS[0]:
                fold_sels["B5_optB_bottom_stitch"][sd] = sb_map

        fold_info.append({
            "outer_id": fd["outer_id"],
            "test_u": test_u, "train_u": train_u, "itr": itr, "ival": ival,
            "head0": head0, "head1": head1, "sels": fold_sels, "scores_test": fold_scores_test,
        })
        print(f"  [{run_id}] fold {fd['outer_id']} selectors trained in {time.perf_counter()-t_f:.1f}s", flush=True)

    # ---------------- Step 2: Deduplicated stitched embedding extraction with checkpointing
    cache_path = cache_dir / f"{run_id}_stitched_embs.npz"
    key_str = lambda k: f"{k[0]}|{'_'.join(map(str, k[1]))}|{k[2]}"
    emb_dict: dict[str, np.ndarray] = {}
    len_dict: dict[str, int] = {}
    seam_dict: dict[str, int] = {}

    if cache_path.exists():
        z = np.load(cache_path, allow_pickle=False)
        for ks, ev, lv, sv in zip(z["keys"].tolist(), z["embs"], z["stitched_lens"].tolist(), z["n_seams"].tolist()):
            emb_dict[ks] = ev
            len_dict[ks] = int(lv)
            seam_dict[ks] = int(sv)
        print(f"[{run_id}] Loaded {len(emb_dict)} cached stitched embeddings from {cache_path}", flush=True)

    sorted_keys = sorted(needed_keys)
    missing = [k for k in sorted_keys if key_str(k) not in emb_dict]
    print(f"[{run_id}] Step 2: Total unique stitched waveforms = {len(sorted_keys)}, missing = {len(missing)}", flush=True)

    if missing:
        t_ex = time.perf_counter()
        by_u: dict[int, list[tuple[tuple[int, ...], int]]] = defaultdict(list)
        for u, sel_t, xf in missing:
            by_u[u].append((sel_t, xf))

        done_cnt = 0
        for u in sorted(by_u):
            wav = load_audio(recs[u])
            bag = build_bag(wav, geom)
            for sel_t, xf in by_u[u]:
                sw, st = stitch_chunks(bag.chunks, wav, list(sel_t), min_input=400, crossfade_samples=xf)
                emb = backbone.embed_one(sw)
                ks = key_str((u, sel_t, xf))
                emb_dict[ks] = emb.astype(np.float32)
                len_dict[ks] = int(st["stitched_tensor_samples"])
                seam_dict[ks] = int(st["n_seams"])
                done_cnt += 1
                if done_cnt % 500 == 0:
                    el = time.perf_counter() - t_ex
                    rate = done_cnt / max(1e-3, el)
                    eta = (len(missing) - done_cnt) / max(1e-3, rate)
                    print(f"  [{run_id}] extracted {done_cnt}/{len(missing)} ({rate:.1f}/s, ETA {eta/60:.1f}m)", flush=True)
                if done_cnt % 2000 == 0:
                    _save_emb_cache(cache_path, emb_dict, len_dict, seam_dict)
        _save_emb_cache(cache_path, emb_dict, len_dict, seam_dict)
        print(f"  [{run_id}] Step 2 extraction finished ({done_cnt} waveforms) in {(time.perf_counter()-t_ex)/60:.1f}m", flush=True)

    def get_emb(u: int, sel_idx: list[int], xfade: int) -> np.ndarray:
        return emb_dict[key_str(_canonical_wav_key(u, sel_idx, xfade))]

    def get_stitched_len(u: int, sel_idx: list[int], xfade: int) -> int:
        return len_dict[key_str(_canonical_wav_key(u, sel_idx, xfade))]

    def get_seams(u: int, sel_idx: list[int], xfade: int) -> int:
        return seam_dict[key_str(_canonical_wav_key(u, sel_idx, xfade))]

    # ---------------- Step 3: Fit heads (head0, head_aug, head_matched) strictly per outer fold & evaluate OOF
    print(f"[{run_id}] Step 3: Fitting leak-free heads & computing OOF predictions...", flush=True)
    cond_runs: dict[str, dict[int, np.ndarray]] = {}
    cond_sel_oof: dict[str, dict[int, list[list[int]]]] = {}
    cond_xfade: dict[str, int] = {}

    def put(cond: str, seed: int, u: int, pred: int, sel: list[int] | None = None, xf: int = 0) -> None:
        cond_runs.setdefault(cond, {}).setdefault(seed, np.full(U, -1, dtype=np.int64))[u] = pred
        if sel is not None:
            cond_sel_oof.setdefault(cond, {}).setdefault(seed, [None] * U)[u] = sel  # type: ignore[index]
            cond_xfade[cond] = xf

    for fi in fold_info:
        oid = fi["outer_id"]
        test_u, train_u, itr, ival = fi["test_u"], fi["train_u"], fi["itr"], fi["ival"]
        head0, head1 = fi["head0"], fi["head1"]

        # Shared selector-agnostic head_aug: fit on outer-train [B0_full, B_uniform_stitch]
        E_unif_itr = np.stack([get_emb(u, sel_unif[u], cfg.crossfade_samples) for u in itr])
        E_unif_iva = np.stack([get_emb(u, sel_unif[u], cfg.crossfade_samples) for u in ival])
        E_unif_tr = np.stack([get_emb(u, sel_unif[u], cfg.crossfade_samples) for u in train_u])
        head_aug, _ = fit_head(
            np.concatenate([cp.b0[itr], E_unif_itr], axis=0),
            np.concatenate([cp.y[itr], cp.y[itr]], axis=0),
            np.concatenate([cp.b0[ival], E_unif_iva], axis=0),
            np.concatenate([cp.y[ival], cp.y[ival]], axis=0),
            C,
            np.concatenate([cp.b0[train_u], E_unif_tr], axis=0),
            np.concatenate([cp.y[train_u], cp.y[train_u]], axis=0),
        )

        # Baselines on test_u: B0, B1_unstitched, B3_unstitched
        p0 = head0.predict(cp.b0[test_u])
        p0_aug = head_aug.predict(cp.b0[test_u])
        p1 = head1.predict(cp.mean_emb[test_u])
        for j, u in enumerate(test_u):
            put("B0", 0, u, int(p0[j]))
            put("B0_head_aug", 0, u, int(p0_aug[j]))
            put("B1_unstitched", 0, u, int(p1[j]))
            e3_un = cp.emb[cp.sl(u)][sel_b3[u]].mean(axis=0, keepdims=True)
            put("B3_unstitched", 0, u, int(head1.predict(e3_un)[0]), sel_b3[u])

        # Helper to evaluate any stitched condition under head0, head_aug, AND head_matched
        saved_heads: dict[str, Any] = {"head0": head0, "head1": head1, "head_aug": head_aug}

        def eval_stitched_cond(base_name: str, seed: int, sel_map_all: dict[int, list[int]], xfade: int, save_key: str | None = None):
            E_itr = np.stack([get_emb(u, sel_map_all[u], xfade) for u in itr])
            E_iva = np.stack([get_emb(u, sel_map_all[u], xfade) for u in ival])
            E_tr = np.stack([get_emb(u, sel_map_all[u], xfade) for u in train_u])
            E_te = np.stack([get_emb(u, sel_map_all[u], xfade) for u in test_u])
            hm, _ = fit_head(E_itr, cp.y[itr], E_iva, cp.y[ival], C, E_tr, cp.y[train_u])
            if save_key is not None:
                saved_heads[save_key] = hm
            pr_h0 = head0.predict(E_te)
            pr_ha = head_aug.predict(E_te)
            pr_hm = hm.predict(E_te)
            for j, u in enumerate(test_u):
                su = sel_map_all[u]
                put(f"{base_name}_head0", seed, u, int(pr_h0[j]), su, xfade)
                put(f"{base_name}_head_aug", seed, u, int(pr_ha[j]), su, xfade)
                put(f"{base_name}_head_matched", seed, u, int(pr_hm[j]), su, xfade)

        # Deterministic stitched baselines
        eval_stitched_cond("B3_stitch", 0, {u: sel_b3[u] for u in range(U)}, cfg.crossfade_samples, save_key="head_matched_B3_stitch")
        eval_stitched_cond("B3_contig", 0, {u: sel_b3c[u] for u in range(U)}, 0, save_key="head_matched_B3_contig")
        eval_stitched_cond("B_uniform_stitch", 0, {u: sel_unif[u] for u in range(U)}, cfg.crossfade_samples, save_key="head_matched_B_uniform_stitch")
        eval_stitched_cond("B2_stitch", RAND_SEED_STITCH, {u: sel_b2[u] for u in range(U)}, cfg.crossfade_samples)

        # Option B learned selectors (3 seeds) + unstitched isolation + negative control
        for sd in SEL_SEEDS:
            s5_map = fi["sels"]["B5_optB_stitch"][sd]
            s7_map = fi["sels"]["B7_optB_contig"][sd]
            for u in test_u:
                e5_un = cp.emb[cp.sl(u)][s5_map[u]].mean(axis=0, keepdims=True)
                put("B5_optB_unstitched", sd, u, int(head1.predict(e5_un)[0]), s5_map[u])
            eval_stitched_cond(
                "B5_optB_stitch", sd, s5_map, cfg.crossfade_samples,
                save_key=f"head_matched_B5_optB_stitch_s{sd}",
            )
            eval_stitched_cond(
                "B7_optB_contig", sd, s7_map, 0,
                save_key=f"head_matched_B7_optB_contig_s{sd}",
            )
            if sd == SEL_SEEDS[0]:
                sb_map = fi["sels"]["B5_optB_bottom_stitch"][sd]
                eval_stitched_cond("B5_optB_bottom_stitch", sd, sb_map, cfg.crossfade_samples)

        save_named_heads(models_dir, oid, saved_heads)

    # Verify OOF completeness
    for cond, per_seed in cond_runs.items():
        for sd, arr in per_seed.items():
            if np.any(arr < 0):
                raise RuntimeError(f"incomplete OOF predictions for {cond} seed {sd}")

    # ---------------- Step 4: Aggregate CSV tables & paired contrasts
    base = {"dataset": dataset, "w_c": w_c, "overlap": 0.0, "r": r}
    folds_present = sorted(set(fold_of.tolist()))
    strata_defs = [("ALL", np.ones(U, dtype=bool))]
    for sname in ("N1", "K_eq_N", "K1_lt_N", "eligible_1_lt_K_lt_N"):
        strata_defs.append((sname, strata == sname))
    for bn in ("dur_lt2s", "dur_2to3s", "dur_ge3s"):
        strata_defs.append((bn, dur_bin == bn))

    qrows, class_rows, strat_rows = [], [], []
    for cond, per_seed in sorted(cond_runs.items()):
        pooled_by_seed = {}
        for sd, pred in sorted(per_seed.items()):
            cm = confusion(cp.y, pred, C)
            m = summary_from_confusion(cm)
            pooled_by_seed[sd] = m
            qrows.append({**base, "condition": cond, "level": "pooled_oof", "fold": "ALL", "seed": sd,
                          "n_utts": m["n"], "macro_f1": m["macro_f1"], "uar": m["uar"], "accuracy": m["accuracy"]})
            for fo in folds_present:
                mk = fold_of == fo
                mf = summary_from_confusion(confusion(cp.y[mk], pred[mk], C))
                qrows.append({**base, "condition": cond, "level": "fold", "fold": fo, "seed": sd,
                              "n_utts": mf["n"], "macro_f1": mf["macro_f1"], "uar": mf["uar"], "accuracy": mf["accuracy"]})
        vals = {k: np.array([pooled_by_seed[s][k] for s in pooled_by_seed]) for k in ("macro_f1", "uar", "accuracy")}
        qrows.append({
            **base, "condition": cond, "level": "seed_mean_pooled_oof", "fold": "ALL",
            "seed": f"mean_of_{len(per_seed)}", "n_utts": U,
            "macro_f1": float(vals["macro_f1"].mean()), "uar": float(vals["uar"].mean()),
            "accuracy": float(vals["accuracy"].mean()),
            "macro_f1_seed_std": float(vals["macro_f1"].std(ddof=1)) if len(per_seed) > 1 else "",
            "uar_seed_std": float(vals["uar"].std(ddof=1)) if len(per_seed) > 1 else "",
        })
        prf = [prf_from_confusion(confusion(cp.y, p, C)) for p in per_seed.values()]
        for ci, cname in enumerate(cp.classes):
            class_rows.append({
                **base, "condition": cond, "class": cname, "support": int(prf[0]["support"][ci]),
                "precision": float(np.mean([x["precision"][ci] for x in prf])),
                "recall": float(np.mean([x["recall"][ci] for x in prf])),
                "f1": float(np.mean([x["f1"][ci] for x in prf])), "n_seeds": len(per_seed),
            })
        for sname, mask in strata_defs:
            if mask.sum() == 0:
                continue
            ms = [summary_from_confusion(confusion(cp.y[mask], p[mask], C)) for p in per_seed.values()]
            strat_rows.append({
                **base, "condition": cond, "stratum": sname, "n_utts": int(mask.sum()),
                "macro_f1": float(np.mean([x["macro_f1"] for x in ms])),
                "uar": float(np.mean([x["uar"] for x in ms])),
                "accuracy": float(np.mean([x["accuracy"] for x in ms])), "n_seeds": len(per_seed),
            })

    # Selection diagnostics
    diag_rows = []
    for base_c, xfade in (
        ("B3_stitch_head0", cfg.crossfade_samples),
        ("B3_contig_head0", 0),
        ("B5_optB_stitch_head0", cfg.crossfade_samples),
        ("B7_optB_contig_head0", 0),
        ("B_uniform_stitch_head0", cfg.crossfade_samples),
        ("B5_optB_bottom_stitch_head0", cfg.crossfade_samples),
    ):
        for sd, sels_u in sorted(cond_sel_oof[base_c].items()):
            jacc, exm, contig_f, arat, seams_l, valid_r = [], [], [], [], [], []
            for u in range(U):
                s = sels_u[u]
                if cp.n_chunks[u] > 1 and Ks[u] < cp.n_chunks[u]:
                    s3 = set(sel_b3[u])
                    ss = set(s)
                    jacc.append(len(ss & s3) / max(1, len(ss | s3)))
                    exm.append(float(ss == s3))
                ord_s = sorted(s)
                contig_f.append(float(all(ord_s[j + 1] == ord_s[j] + 1 for j in range(len(ord_s) - 1))))
                st_len = get_stitched_len(u, s, xfade)
                arat.append(st_len / max(1.0, cp.dur_s[u] * 16000.0))
                seams_l.append(get_seams(u, s, xfade))
                o = int(cp.offs[u])
                valid_r.append(sum(int(cp.valid_len[o + i]) for i in s) / max(1.0, cp.dur_s[u] * 16000.0))
            diag_rows.append({
                **base, "selector": base_c.replace("_head0", ""), "seed": sd, "n_utts": U,
                "mean_stitched_audio_ratio_vs_B0": float(np.mean(arat)),
                "mean_valid_audio_ratio_vs_B0": float(np.mean(valid_r)),
                "contiguous_frac": float(np.mean(contig_f)),
                "mean_non_adjacent_seams": float(np.mean(seams_l)),
                "jaccard_vs_B3_non_trivial": float(np.mean(jacc)) if jacc else "",
                "exact_match_vs_B3_non_trivial": float(np.mean(exm)) if exm else "",
            })

    # Key paired contrasts (ALL & eligible_1_lt_K_lt_N)
    contrast_pairs = [
        ("B5_optB_unstitched", "B3_unstitched"),
        ("B5_optB_stitch_head0", "B3_stitch_head0"),
        ("B5_optB_stitch_head_aug", "B3_stitch_head_aug"),
        ("B5_optB_stitch_head_matched", "B3_stitch_head_matched"),
        ("B7_optB_contig_head0", "B3_contig_head0"),
        ("B7_optB_contig_head_aug", "B3_contig_head_aug"),
        ("B7_optB_contig_head_matched", "B3_contig_head_matched"),
        ("B5_optB_stitch_head_matched", "B0"),
        ("B5_optB_stitch_head_aug", "B0"),
        ("B7_optB_contig_head_matched", "B0"),
        ("B3_stitch_head_matched", "B0"),
        ("B5_optB_stitch_head_matched", "B1_unstitched"),
        ("B5_optB_stitch_head_aug", "B1_unstitched"),
        ("B5_optB_stitch_head_matched", "B5_optB_unstitched"),
        ("B3_stitch_head_matched", "B3_unstitched"),
        ("B5_optB_stitch_head_matched", "B_uniform_stitch_head_matched"),
        ("B5_optB_stitch_head_matched", "B2_stitch_head_matched"),
        ("B5_optB_stitch_head_matched", "B5_optB_bottom_stitch_head_matched"),
        ("B5_optB_stitch_head_aug", "B5_optB_bottom_stitch_head_aug"),
        ("B5_optB_stitch_head_aug", "B_uniform_stitch_head_aug"),
        ("B5_optB_stitch_head_aug", "B2_stitch_head_aug"),
    ]
    pair_rows = []
    for sname, mask in (("ALL", np.ones(U, dtype=bool)), ("eligible_1_lt_K_lt_N", strata == "eligible_1_lt_K_lt_N")):
        if mask.sum() < 20:
            continue
        for c_a, c_b in contrast_pairs:
            A = np.stack([cond_runs[c_a][s] for s in sorted(cond_runs[c_a])])
            B = np.stack([cond_runs[c_b][s] for s in sorted(cond_runs[c_b])])
            rf1 = speaker_bootstrap_delta(cp.speakers[mask], cp.y[mask], A[:, mask], B[:, mask], C, metric="macro_f1")
            ruar = speaker_bootstrap_delta(cp.speakers[mask], cp.y[mask], A[:, mask], B[:, mask], C, metric="uar")
            row = {
                **base, "contrast": f"{c_a} - {c_b}", "stratum": sname, "n_utts": int(mask.sum()),
                "delta_macro_f1": rf1["delta"], "ci95_lo": rf1["ci95_lo"], "ci95_hi": rf1["ci95_hi"],
                "delta_uar": ruar["delta"], "uar_ci95_lo": ruar["ci95_lo"], "uar_ci95_hi": ruar["ci95_hi"],
                "n_speakers": rf1["n_speakers"], "n_boot": rf1["n_boot"],
            }
            if dataset == "Emo-DB":
                per_spk = []
                for s in np.unique(cp.speakers[mask]):
                    mm = mask & (cp.speakers == s)
                    acc_a = np.mean([np.mean(a[mm] == cp.y[mm]) for a in A])
                    acc_b = np.mean([np.mean(b[mm] == cp.y[mm]) for b in B])
                    per_spk.append(acc_a - acc_b)
                sf = exact_signflip_p(np.array(per_spk))
                row["signflip_accuracy_p"] = sf["p_two_sided"]
            pair_rows.append(row)

    # Save private per-utterance predictions (for Stage B3 online-vs-offline 100% parity check!)
    pred_path = out_private / f"{run_id}_predictions.csv.gz"
    with gzip.open(pred_path, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["utt_id", "speaker_anon", "outer_id", "condition", "seed", "N", "K", "stratum", "y_true", "y_pred", "selected_idx"])
        for cond, per_seed in sorted(cond_runs.items()):
            for sd, pred in sorted(per_seed.items()):
                sels = cond_sel_oof.get(cond, {}).get(sd)
                for u in range(U):
                    w.writerow([
                        cp.utt_ids[u], _anon(dataset, cp.speakers[u]), fold_of[u], cond, sd,
                        int(cp.n_chunks[u]), int(Ks[u]), strata[u], cp.classes[cp.y[u]], cp.classes[pred[u]],
                        "" if sels is None else " ".join(map(str, sels[u])),
                    ])

    for name, rows in (
        ("quality-summary", qrows),
        ("quality-by-class", class_rows),
        ("quality-by-stratum", strat_rows),
        ("selection-diagnostics", diag_rows),
        ("training-summary", train_rows),
        ("paired-contrasts", pair_rows),
    ):
        write_rows(out_repo / f"{name}.csv", rows)

    summary = {
        "run_id": run_id, **base, "n_utts": U, "n_speakers": int(len(set(cp.speakers))),
        "unique_stitched_waveforms": len(sorted_keys), "wall_s": round(time.perf_counter() - t0, 1),
        "cfg": cfg.to_dict(), "git_head": git_head(),
        "predictions_private_sha256": hashlib.sha256(pred_path.read_bytes()).hexdigest(),
    }
    write_json(out_repo / "run-summary.json", summary)

    # Console summary table
    print(f"\n=== [{run_id}] COMPLETE in {summary['wall_s']}s (N={U}, unique_wavs={len(sorted_keys)}) ===", flush=True)
    for r_ in qrows:
        if r_["level"] == "seed_mean_pooled_oof":
            print(f"  {r_['condition']:38s} F1={r_['macro_f1']:.4f} UAR={r_['uar']:.4f} Acc={r_['accuracy']:.4f}", flush=True)
    print("  --- Key Paired Contrasts (ALL) ---", flush=True)
    for pr in pair_rows:
        if pr["stratum"] == "ALL":
            print(f"  {pr['contrast']:62s} dF1={pr['delta_macro_f1']:+.4f} [{pr['ci95_lo']:+.4f}, {pr['ci95_hi']:+.4f}]", flush=True)
    return summary


def _save_emb_cache(path: Path, emb_dict: dict[str, np.ndarray], len_dict: dict[str, int], seam_dict: dict[str, int]) -> None:
    keys = sorted(emb_dict.keys())
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(
        tmp,
        keys=np.array(keys),
        embs=np.stack([emb_dict[k] for k in keys]).astype(np.float32),
        stitched_lens=np.array([len_dict[k] for k in keys], dtype=np.int64),
        n_seams=np.array([seam_dict[k] for k in keys], dtype=np.int64),
    )
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--datasets", nargs="+", default=["Emo-DB", "CREMA-D"])
    ap.add_argument("--w-c", type=float, default=1.0)
    ap.add_argument("--r", type=float, default=0.5)
    ap.add_argument("--threads", type=int, default=6)
    a = ap.parse_args()

    torch.set_num_threads(a.threads)
    cfg_p6 = json.loads((PILOT_DIR / "pilot-config.json").read_text())
    backbone = FrozenBackbone(
        Path("/ckpt"),
        threads=a.threads,
        interop_threads=1,
        allowlist=cfg_p6["backbone"]["decoder_allowlist_exact"],
        verify_hash=True,
    )
    out_root = REPO_ROOT / "research/batches/mil-pilot-option-b"
    for ds in a.datasets:
        recs = index_emodb(Path("/data/emodb")) if ds == "Emo-DB" else index_cremad(Path("/data/cremad"))
        run_dataset_option_b(ds, recs, backbone, w_c=a.w_c, r=a.r, threads=a.threads, out_root=out_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
