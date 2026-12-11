#!/usr/bin/env python3
"""Quality path (Phase 6D): cached-embedding evaluation of B0..B7 + B_uniform on DEVELOPMENT folds.

Reads ONLY the private offline cache (B0 full-utterance + B1 chunk embeddings + light features).
Outer evaluation folds are never used for scaler fit, early stopping, hyper-parameter choice, class
weights or head fitting. The selector (MIL) is trained on inner-train, early-stopped on inner-val
and NOT refit; heads are L2-selected on inner-val and refit on the outer-train partition.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch

import bag_budget as bb
from cache_build import load_stream, sorted_dev
from common import SPLIT_SEED, git_head, sha256_obj, write_json
from dataio import CREMAD_CLASSES, EMODB_CLASSES, UttRecord, outer_folds
from geometry import Geometry, budget, stratum
from heads import fit_head
from metrics import (
    confusion,
    exact_signflip_p,
    prf_from_confusion,
    speaker_bootstrap_delta,
    summary_from_confusion,
)
from mil_model import MILConfig, Scaler, pad_bags, score_bag, train_selector
from model_store import save_fold_heads, save_selector
from common import private_dir
from chunk_selectors import select

SEL_SEEDS = (17, 42, 73)
RAND_SEEDS = (11, 23, 37, 53, 71)
B4_SEED = 101
DUR_BINS = ((0.0, 2.0, "dur_lt2s"), (2.0, 3.0, "dur_2to3s"), (3.0, 1e9, "dur_ge3s"))  # fixed before results


def chunk_kind(geom: Geometry) -> str:
    return "chunks_" + geom.key()


@dataclass
class Corpus:
    dataset: str
    classes: list[str]
    utt_ids: list[str]
    speakers: np.ndarray
    y: np.ndarray
    n_chunks: np.ndarray
    offs: np.ndarray
    feat: np.ndarray
    emb: np.ndarray
    rms: np.ndarray
    valid_len: np.ndarray
    proc_len: np.ndarray
    b0: np.ndarray
    dur_s: np.ndarray
    mean_emb: np.ndarray

    def sl(self, u: int) -> slice:
        return slice(int(self.offs[u]), int(self.offs[u] + self.n_chunks[u]))


def load_corpus(dataset: str, records: list[UttRecord], geom: Geometry) -> Corpus:
    recs = sorted_dev(records)
    classes = CREMAD_CLASSES if dataset == "CREMA-D" else EMODB_CLASSES
    b0 = load_stream(dataset, "b0", recs)
    ch = load_stream(dataset, chunk_kind(geom), recs)
    n = ch["n_chunks"].astype(np.int64)
    offs = np.concatenate([[0], np.cumsum(n)[:-1]])
    emb = ch["emb"]
    mean_emb = np.stack([emb[o : o + k].mean(axis=0) for o, k in zip(offs, n)]).astype(np.float32)
    return Corpus(
        dataset=dataset,
        classes=classes,
        utt_ids=[r.utt_id for r in recs],
        speakers=np.array([r.speaker for r in recs]),
        y=np.array([classes.index(r.label) for r in recs], dtype=np.int64),
        n_chunks=n,
        offs=offs,
        feat=ch["feat"],
        emb=emb,
        rms=ch["rms"],
        valid_len=ch["valid_len"],
        proc_len=ch["proc_len"],
        b0=b0["emb"],
        dur_s=np.array([r.n_samples / 16000.0 for r in recs]),
        mean_emb=mean_emb,
    )


def _anon(ds: str, spk: str) -> str:
    return f"{ds}_spk_{hashlib.sha256(spk.encode()).hexdigest()[:8]}"


def run_quality(
    dataset: str,
    records: list[UttRecord],
    geom: Geometry,
    r: float,
    *,
    run_id: str,
    out_repo: Path,
    out_private: Path,
    mil_cfg: MILConfig,
    sel_seeds=SEL_SEEDS,
    rand_seeds=RAND_SEEDS,
    log=print,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    torch.set_num_threads(mil_cfg.threads)
    cp = load_corpus(dataset, records, geom)
    C = len(cp.classes)
    U = len(cp.utt_ids)
    folds = outer_folds(records)
    spk_to_u: dict[str, list[int]] = defaultdict(list)
    for u, s in enumerate(cp.speakers):
        spk_to_u[s].append(u)

    Ks = np.array([budget(int(n), r) for n in cp.n_chunks])
    strata = np.array([stratum(int(n), int(k)) for n, k in zip(cp.n_chunks, Ks)])

    cond_runs: dict[str, dict[int, np.ndarray]] = {}  # cond -> seed -> preds (U,)
    cond_sel: dict[str, dict[int, list[list[int]]]] = {}
    scores_store: dict[int, list[np.ndarray | None]] = {s: [None] * U for s in sel_seeds}
    bypass_store: dict[int, list[str]] = {s: [""] * U for s in sel_seeds}
    fallback_b4 = np.zeros(U, dtype=np.int64)
    fold_of = np.empty(U, dtype=object)
    train_rows: list[dict[str, Any]] = []

    def put(cond: str, seed: int, u: int, pred: int, sel: list[int] | None) -> None:
        cond_runs.setdefault(cond, {}).setdefault(seed, np.full(U, -1, dtype=np.int64))[u] = pred
        if sel is not None:
            cond_sel.setdefault(cond, {}).setdefault(seed, [None] * U)[u] = sel  # type: ignore[index]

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
        head1, info1 = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C,
                                cp.mean_emb[train_u], cp.y[train_u])
        models_dir = private_dir() / "models" / run_id
        save_fold_heads(models_dir, fd["outer_id"], head0, head1)
        # B0 / B1
        p0 = head0.predict(cp.b0[test_u])
        p1 = head1.predict(cp.mean_emb[test_u])
        for j, u in enumerate(test_u):
            put("B0", 0, u, int(p0[j]), None)
            put("B1", 0, u, int(p1[j]), list(range(int(cp.n_chunks[u]))))

        # scaler on inner-train chunk features only
        feat_itr = np.concatenate([cp.feat[cp.sl(u)] for u in itr])
        scaler = Scaler.fit(feat_itr)
        std_bag = {u: scaler.apply(cp.feat[cp.sl(u)]) for u in itr + ival + test_u}

        def subset_pred(u: int, sel: list[int]) -> int:
            e = cp.emb[cp.sl(u)][sel].mean(axis=0, keepdims=True)
            return int(head1.predict(e)[0])

        # label-free baselines (no training)
        for u in test_u:
            n, k = int(cp.n_chunks[u]), int(Ks[u])
            sel, _ = select("B_uniform", n=n, k=k)
            put("B_uniform", 0, u, subset_pred(u, sel), sel)
            sel, _ = select("B3", n=n, k=k, chunk_rms=cp.rms[cp.sl(u)])
            put("B3", 0, u, subset_pred(u, sel), sel)
            sel, info = select("B4", n=n, k=k, x_std=std_bag[u], seed=B4_SEED, utt_id=cp.utt_ids[u])
            fallback_b4[u] = info["fallback_fills"]
            put("B4", 0, u, subset_pred(u, sel), sel)
            for sd in rand_seeds:
                sel, _ = select("B2", n=n, k=k, seed=sd, fold=fd["outer_id"], utt_id=cp.utt_ids[u])
                put("B2", sd, u, subset_pred(u, sel), sel)

        # learned selector, one model per seed
        for sd in sel_seeds:
            res = train_selector(
                [std_bag[u] for u in itr], cp.y[itr], [std_bag[u] for u in ival], cp.y[ival], C, mil_cfg, sd
            )
            model = res["model"]
            model_sha = save_selector(models_dir, fd["outer_id"], sd, model, scaler, C)
            train_rows.append({
                "model_file_sha256_16": model_sha,
                "dataset": dataset, "w_c": geom.w_c, "r": r, "outer_id": fd["outer_id"], "seed": sd,
                "n_params": res["n_params"], "best_epoch": res["best_epoch"], "epochs_run": res["epochs_run"],
                "best_val_loss": round(res["best_val_loss"], 5), "final_train_loss": round(res["history"][-1]["train_loss"], 5),
                "train_time_s": round(res["train_time_s"], 2), "n_train_utts": len(itr), "n_val_utts": len(ival),
                "head0_l2": info0["l2"], "head1_l2": info1["l2"],
                "scaler_sha256": sha256_obj([scaler.mean.tolist(), scaler.std.tolist()])[:16],
            })
            soft_x, soft_m = pad_bags([std_bag[u] for u in test_u])
            with torch.no_grad():
                soft_pred = model(soft_x, soft_m)["logits"].argmax(1).numpy()
            sel_mask = torch.zeros_like(soft_m)
            for j, u in enumerate(test_u):
                n, k = int(cp.n_chunks[u]), int(Ks[u])
                sc = score_bag(model, std_bag[u])
                scores_store[sd][u] = sc
                sel, info = select("B5", n=n, k=k, scores=sc)
                bypass_store[sd][u] = info["bypass"]
                put("B5", sd, u, subset_pred(u, sel), sel)
                selb, _ = select("B5_bottom", n=n, k=k, scores=sc)
                put("B5_bottom", sd, u, subset_pred(u, selb), selb)
                sel7, _ = select("B7", n=n, k=k, scores=sc)
                put("B7", sd, u, subset_pred(u, sel7), sel7)
                sel_mask[j, sel] = True
                put("MIL_soft", sd, u, int(soft_pred[j]), None)
            with torch.no_grad():
                hard_pred = model.forward_hard(soft_x, soft_m, sel_mask).argmax(1).numpy()
            for j, u in enumerate(test_u):
                put("MIL_hard", sd, u, int(hard_pred[j]), None)
        log(f"[quality {run_id}] fold {fd['outer_id']}: test={len(test_u)} train={len(train_u)} in {time.perf_counter()-t_f:.1f}s")

    # completeness: every utterance evaluated exactly once per condition/seed
    for cond, per_seed in cond_runs.items():
        for sd, arr in per_seed.items():
            if np.any(arr < 0):
                raise RuntimeError(f"incomplete OOF predictions for {cond} seed {sd}")

    return _finalize(dataset, cp, geom, r, run_id, out_repo, out_private, cond_runs, cond_sel, scores_store,
                     bypass_store, fallback_b4, fold_of, strata, Ks, train_rows, sel_seeds, mil_cfg,
                     time.perf_counter() - t_start)


def _bins(dur: float) -> str:
    for lo, hi, name in DUR_BINS:
        if lo <= dur < hi:
            return name
    return DUR_BINS[-1][2]


def _finalize(dataset, cp: Corpus, geom: Geometry, r: float, run_id, out_repo: Path, out_private: Path,
              cond_runs, cond_sel, scores_store, bypass_store, fallback_b4, fold_of, strata, Ks,
              train_rows, sel_seeds, mil_cfg: MILConfig, wall_s: float) -> dict[str, Any]:
    C = len(cp.classes)
    U = len(cp.utt_ids)
    out_repo.mkdir(parents=True, exist_ok=True)
    out_private.mkdir(parents=True, exist_ok=True)
    base = {"dataset": dataset, "w_c": geom.w_c, "overlap": geom.overlap, "r": r}
    dur_bin = np.array([_bins(d) for d in cp.dur_s])
    folds_present = sorted(set(fold_of.tolist()))

    # ---------------- quality-summary rows
    qrows: list[dict[str, Any]] = []
    class_rows: list[dict[str, Any]] = []
    strat_rows: list[dict[str, Any]] = []
    conf_rows: list[dict[str, Any]] = []
    strata_defs = [("ALL", np.ones(U, dtype=bool))]
    for sname in ("N1", "K_eq_N", "K1_lt_N", "eligible_1_lt_K_lt_N"):
        strata_defs.append((sname, strata == sname))
    for bn in ("dur_lt2s", "dur_2to3s", "dur_ge3s"):
        strata_defs.append((bn, dur_bin == bn))

    for cond, per_seed in sorted(cond_runs.items()):
        pooled_by_seed = {}
        for sd, pred in sorted(per_seed.items()):
            c_all = confusion(cp.y, pred, C)
            m = summary_from_confusion(c_all)
            pooled_by_seed[sd] = m
            qrows.append({**base, "condition": cond, "level": "pooled_oof", "fold": "ALL", "seed": sd,
                          "n_utts": m["n"], "macro_f1": m["macro_f1"], "uar": m["uar"], "accuracy": m["accuracy"]})
            for fo in folds_present:
                mk = fold_of == fo
                mf = summary_from_confusion(confusion(cp.y[mk], pred[mk], C))
                qrows.append({**base, "condition": cond, "level": "fold", "fold": fo, "seed": sd,
                              "n_utts": mf["n"], "macro_f1": mf["macro_f1"], "uar": mf["uar"],
                              "accuracy": mf["accuracy"]})
        vals = {k: np.array([pooled_by_seed[s][k] for s in pooled_by_seed]) for k in ("macro_f1", "uar", "accuracy")}
        qrows.append({**base, "condition": cond, "level": "seed_mean_pooled_oof", "fold": "ALL",
                      "seed": f"mean_of_{len(per_seed)}", "n_utts": U,
                      "macro_f1": float(vals["macro_f1"].mean()), "uar": float(vals["uar"].mean()),
                      "accuracy": float(vals["accuracy"].mean()),
                      "macro_f1_seed_std": float(vals["macro_f1"].std(ddof=1)) if len(per_seed) > 1 else "",
                      "uar_seed_std": float(vals["uar"].std(ddof=1)) if len(per_seed) > 1 else ""})
        # per-class (seed-mean over per-seed pooled P/R/F1)
        prf = [prf_from_confusion(confusion(cp.y, p, C)) for p in per_seed.values()]
        for ci, cname in enumerate(cp.classes):
            class_rows.append({**base, "condition": cond, "class": cname,
                               "support": int(prf[0]["support"][ci]),
                               "precision": float(np.mean([x["precision"][ci] for x in prf])),
                               "recall": float(np.mean([x["recall"][ci] for x in prf])),
                               "f1": float(np.mean([x["f1"][ci] for x in prf])), "n_seeds": len(per_seed)})
        # strata
        for sname, mask in strata_defs:
            if mask.sum() == 0:
                continue
            ms = [summary_from_confusion(confusion(cp.y[mask], p[mask], C)) for p in per_seed.values()]
            strat_rows.append({**base, "condition": cond, "stratum": sname, "n_utts": int(mask.sum()),
                               "macro_f1": float(np.mean([x["macro_f1"] for x in ms])),
                               "uar": float(np.mean([x["uar"] for x in ms])),
                               "accuracy": float(np.mean([x["accuracy"] for x in ms])), "n_seeds": len(per_seed)})
        # pooled confusion (seed-summed) for sadness/neutral audit
        csum = sum(confusion(cp.y, p, C) for p in per_seed.values())
        for i, a in enumerate(cp.classes):
            for j, b in enumerate(cp.classes):
                conf_rows.append({**base, "condition": cond, "true": a, "pred": b, "count_sum_over_seeds": int(csum[i, j]),
                                  "n_seeds": len(per_seed)})

    # ---------------- selection diagnostics (B5, per seed)
    diag_rows: list[dict[str, Any]] = []
    for sd in sel_seeds:
        sel5 = cond_sel["B5"][sd]
        selb = cond_sel["B5_bottom"][sd]
        sel7 = cond_sel["B7"][sd]
        selR = cond_sel["B3"][0]
        selU = cond_sel["B_uniform"][0]
        for sname, mask in strata_defs[:5]:
            idxs = [u for u in range(U) if mask[u] and scores_store[sd][u] is not None]
            if not idxs:
                continue
            ents, nents, ties, ov, cont, same7, tail5, tail_b, tail3, tailu, v5, vb, v3, vu, p5, u5, ks_l, ns_l, r_b0 = (
                [] for _ in range(19)
            )
            ranks_rms = []
            for u in idxs:
                n = int(cp.n_chunks[u])
                k = int(Ks[u])
                sc = scores_store[sd][u]
                if n > 1:
                    a = np.exp(sc - sc.max())
                    a /= a.sum()
                    h = float(-(a * np.log(np.clip(a, 1e-30, None))).sum())
                    ents.append(h)
                    nents.append(h / math.log(n))
                    srt = np.sort(sc)[::-1]
                    ties.append(float(k < n and srt[k - 1] == srt[k]))
                    ov.append(len(set(sel5[u]) & set(selb[u])) / max(1, len(sel5[u])))
                    cont.append(float(bb.is_contiguous(sel5[u])))
                    same7.append(float(sel5[u] == sel7[u]))
                o = int(cp.offs[u])
                last = n - 1
                is_short_tail = n > 1 and cp.valid_len[o + last] < geom.w
                tail5.append(float(last in sel5[u]) if is_short_tail else np.nan)
                tail_b.append(float(last in selb[u]) if is_short_tail else np.nan)
                tail3.append(float(last in selR[u]) if is_short_tail else np.nan)
                tailu.append(float(last in selU[u]) if is_short_tail else np.nan)
                v5_u = sum(int(cp.valid_len[o + i]) for i in sel5[u])
                p5_u = sum(int(cp.proc_len[o + i]) for i in sel5[u])
                v5.append(v5_u)
                p5.append(p5_u)
                u5.append(v5_u if geom.overlap == 0.0 else v5_u)  # non-overlap unique == valid
                ks_l.append(k)
                ns_l.append(n)
                r_b0.append(v5_u / max(1.0, cp.dur_s[u] * 16000.0))
                vb.append(sum(int(cp.valid_len[o + i]) for i in selb[u]))
                v3.append(sum(int(cp.valid_len[o + i]) for i in selR[u]))
                vu.append(sum(int(cp.valid_len[o + i]) for i in selU[u]))
                rr = cp.rms[o : o + n]
                ranks_rms.append(float(np.mean(rr[sel5[u]]) / max(1e-12, np.mean(rr))))

            def nm(x):
                x = np.asarray(x, dtype=float)
                return float(np.nanmean(x)) if x.size and not np.all(np.isnan(x)) else ""

            diag_rows.append({**base, "seed": sd, "stratum": sname, "n_utts": len(idxs),
                              "mean_N": float(np.mean(ns_l)), "mean_K": float(np.mean(ks_l)),
                              "mean_K_over_N": float(np.mean(np.array(ks_l) / np.array(ns_l))),
                              "entropy_mean_N_gt1": nm(ents), "norm_entropy_mean_N_gt1": nm(nents),
                              "score_tie_rate_at_K_boundary": nm(ties), "top_bottom_overlap_frac": nm(ov),
                              "b5_contiguous_frac": nm(cont), "b5_equals_b7_frac": nm(same7),
                              "p_tail_selected_b5": nm(tail5), "p_tail_selected_bottom": nm(tail_b),
                              "p_tail_selected_b3_rms": nm(tail3), "p_tail_selected_uniform": nm(tailu),
                              "mean_valid_samples_b5": float(np.mean(v5)),
                              "mean_tensor_samples_b5": float(np.mean(p5)),
                              "mean_unique_samples_b5": float(np.mean(u5)),
                              "mean_valid_ratio_vs_b0_b5": float(np.mean(r_b0)),
                              "mean_valid_samples_bottom": float(np.mean(vb)),
                              "mean_valid_samples_b3": float(np.mean(v3)), "mean_valid_samples_uniform": float(np.mean(vu)),
                              "b5_selected_rms_over_bag_mean_rms": nm(ranks_rms)})
    # B4 fallback accounting
    diag_rows.append({**base, "seed": "B4", "stratum": "ALL", "n_utts": U, "b4_fallback_fill_total": int(fallback_b4.sum()),
                      "b4_utts_with_fallback": int((fallback_b4 > 0).sum())})

    # ---------------- paired contrasts (speaker bootstrap) + sign-flip + duration/no-tail sensitivity
    pair_rows: list[dict[str, Any]] = []
    ref_cond = "B5"
    comps = ["B0", "B1", "B2", "B3", "B4", "B7", "B_uniform", "B5_bottom"]
    A = np.stack([cond_runs[ref_cond][s] for s in sorted(cond_runs[ref_cond])])
    # Sensitivity masks: (a) no short tail selected by B5/B3/B4/B7/B_uniform; (b) equal valid samples across B5 & cmp
    has_short_tail = np.array([
        (cp.n_chunks[u] > 1) and (cp.valid_len[cp.offs[u] + cp.n_chunks[u] - 1] < geom.w) for u in range(U)
    ])
    no_tail_any = np.ones(U, dtype=bool)
    for u in range(U):
        if not has_short_tail[u]:
            continue
        last = int(cp.n_chunks[u] - 1)
        picked_tail = False
        for c_chk in ("B5", "B3", "B4", "B7", "B_uniform"):
            for sels_u in cond_sel.get(c_chk, {}).values():
                if last in sels_u[u]:
                    picked_tail = True
                    break
            if picked_tail:
                break
        if picked_tail:
            no_tail_any[u] = False

    def _valid_sum(cond_name: str, u: int) -> np.ndarray:
        o = int(cp.offs[u])
        sels_map = cond_sel.get(cond_name, {})
        return np.array([sum(int(cp.valid_len[o + i]) for i in sels_map[sd][u]) for sd in sorted(sels_map)])

    for sname, mask in (
        ("ALL", np.ones(U, dtype=bool)),
        ("eligible_1_lt_K_lt_N", strata == "eligible_1_lt_K_lt_N"),
        ("sensitivity_no_short_tail_selected", no_tail_any),
    ):
        if mask.sum() < 20:
            continue
        for cmp_ in comps:
            Bm = np.stack([cond_runs[cmp_][s] for s in sorted(cond_runs[cmp_])])
            res = speaker_bootstrap_delta(cp.speakers[mask], cp.y[mask], A[:, mask], Bm[:, mask], C)
            row = {**base, "contrast": f"{ref_cond}-{cmp_}", "stratum": sname, "n_utts": int(mask.sum()), **res}
            if dataset == "Emo-DB":
                per_spk = []
                for s in np.unique(cp.speakers[mask]):
                    mm = mask & (cp.speakers == s)
                    acc_a = np.mean([np.mean(a[mm] == cp.y[mm]) for a in A])
                    acc_b = np.mean([np.mean(b[mm] == cp.y[mm]) for b in Bm])
                    per_spk.append(acc_a - acc_b)
                sf = exact_signflip_p(np.array(per_spk))
                row["signflip_accuracy_p_exploratory"] = sf["p_two_sided"]
                row["signflip_n_assignments"] = sf["n_assignments"]
            pair_rows.append(row)
    # Exact valid-sample-matched subset per pairwise contrast (B5 vs B3/B4/B7/B_uniform/B5_bottom)
    for cmp_ in ("B3", "B4", "B7", "B_uniform", "B5_bottom"):
        eq_mask = np.zeros(U, dtype=bool)
        for u in range(U):
            v_a = _valid_sum("B5", u)
            v_b = _valid_sum(cmp_, u)
            if np.all(v_a == v_a[0]) and np.all(v_b == v_b[0]) and v_a[0] == v_b[0]:
                eq_mask[u] = True
        if eq_mask.sum() >= 20:
            Bm = np.stack([cond_runs[cmp_][s] for s in sorted(cond_runs[cmp_])])
            res = speaker_bootstrap_delta(cp.speakers[eq_mask], cp.y[eq_mask], A[:, eq_mask], Bm[:, eq_mask], C)
            pair_rows.append({
                **base,
                "contrast": f"{ref_cond}-{cmp_}",
                "stratum": "sensitivity_exact_valid_samples_matched",
                "n_utts": int(eq_mask.sum()),
                **res,
            })

    # ---------------- private per-utterance predictions
    pred_path = out_private / f"{run_id}_predictions.csv.gz"
    with gzip.open(pred_path, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["utt_id", "speaker_anon", "outer_id", "condition", "seed", "N", "K", "stratum", "dur_s", "y_true",
                    "y_pred", "selected_idx"])
        for cond, per_seed in sorted(cond_runs.items()):
            for sd, pred in sorted(per_seed.items()):
                sels = cond_sel.get(cond, {}).get(sd)
                for u in range(U):
                    w.writerow([cp.utt_ids[u], _anon(dataset, cp.speakers[u]), fold_of[u], cond, sd, int(cp.n_chunks[u]),
                                int(Ks[u]), strata[u], f"{cp.dur_s[u]:.4f}", cp.classes[cp.y[u]], cp.classes[pred[u]],
                                "" if sels is None else " ".join(map(str, sels[u]))])
    # strata census (repo-safe)
    cen = {s: int((strata == s).sum()) for s in ("N1", "K_eq_N", "K1_lt_N", "eligible_1_lt_K_lt_N")}
    summary = {
        "run_id": run_id, **base, "n_utts": U, "n_speakers": int(len(set(cp.speakers))), "folds": folds_present,
        "stratum_census": cen, "sel_seeds": list(sel_seeds), "rand_seeds": list(RAND_SEEDS),
        "b4_seed": B4_SEED, "mil_cfg": mil_cfg.to_dict(), "git_head": git_head(), "wall_s": round(wall_s, 1),
        "predictions_private_sha256": hashlib.sha256(pred_path.read_bytes()).hexdigest(),
        "cache_key_b0": str(load_stream_key(dataset, "b0")), "cache_key_chunks": str(load_stream_key(dataset, chunk_kind(geom))),
    }
    for name, rows in (("quality-summary", qrows), ("quality-by-class", class_rows), ("quality-by-stratum", strat_rows),
                       ("selection-diagnostics", diag_rows), ("training-summary", train_rows),
                       ("paired-contrasts", pair_rows), ("confusion-pooled", conf_rows)):
        write_rows(out_repo / f"{name}.csv", rows)
    write_json(out_repo / "run-summary.json", summary)
    return summary


def load_stream_key(dataset: str, kind: str) -> str:
    from cache_build import cache_dir

    return json.loads((cache_dir(dataset, kind) / "key.json").read_text())["key_hash"]


def write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    cols: list[str] = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
