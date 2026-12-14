#!/usr/bin/env python3
"""Stage B0: Fast offline diagnostic & Teacher Oracle (B6) ceiling analysis on Phase 6 dev caches.

Strictly development-only (reads only existing Phase 6 dev caches; holdout is never touched).
Answers three foundational questions before any new backbone extraction:
1. On unstitched chunks (w_c=1.0s CREMA-D & Emo-DB; w_c=1.5s Emo-DB), what is the ceiling of
   chunk selection (B6_cos, B6_conf, B6_LOO, B6_exact_subset) vs B0, B1, and B3 (RMS)?
2. Why did Option A B5 collapse to B3 and drop low-energy class recall (SAD/DIS)? Does
   subset-matched head training (Mode A) recover SAD recall for B3/B5?
3. Can a lightweight pre-encoder selector distilled from train-only Emotion2Vec+ Large teacher
   signals (B5-Distill) beat B3 (RMS) on unstitched chunks — using 34-dim vs enriched bag-context
   lightweight features (zero backbone calls at selection time)?
"""

from __future__ import annotations

import itertools
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

# Ensure Phase 6 & Phase 5B & Phase 4B modules are importable
REPO_ROOT = Path(__file__).resolve().parents[4]
for p in (
    REPO_ROOT / "research/batches/mil-pilot/scripts",
    REPO_ROOT / "research/batches/design-alignment/scripts",
    REPO_ROOT / "research/batches/technical-smoke-test/scripts",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from common import write_json
from dataio import index_cremad, index_emodb, outer_folds
from geometry import Geometry, budget, stratum
from heads import fit_head
from metrics import confusion, exact_signflip_p, prf_from_confusion, speaker_bootstrap_delta, summary_from_confusion
from mil_model import Scaler, pad_bags
from quality_run import load_corpus
from chunk_selectors import select

SEL_SEEDS = (17, 42, 73)


def enrich_bag_features(feat_u: np.ndarray, valid_len_u: np.ndarray, w_samples: int) -> np.ndarray:
    """Enrich 34-dim chunk features with zero-extra-audio-cost bag-relative & structural features.

    For each chunk i in bag of size N:
    - raw 34-dim standardized features (passed in after train-only Scaler) -> 34 dims
    - bag-centered delta: x_i - mean_bag(x) -> 34 dims
    - bag-zscore (clipped [-5,5]): (x_i - mean_bag(x)) / (std_bag(x) + 0.1) -> 34 dims
    - structural/position cues (4 dims):
        * pos_norm = i / max(1, N - 1)
        * dist_from_center = |pos_norm - 0.5|
        * valid_ratio = valid_len_i / w_samples
        * log_N = log(N)
    Total: 106 dims, computed in <0.05 ms on CPU from already-extracted 34-dim features!
    """
    n, d = feat_u.shape
    mu = feat_u.mean(axis=0, keepdims=True)
    sd = feat_u.std(axis=0, keepdims=True)
    delta = feat_u - mu
    z = np.clip(delta / (sd + 0.1), -5.0, 5.0)
    pos = np.array([i / max(1, n - 1) for i in range(n)], dtype=np.float32)[:, None]
    dist_c = np.abs(pos - 0.5)
    vrat = (valid_len_u.astype(np.float32) / float(w_samples))[:, None]
    logn = np.full((n, 1), math.log(max(1, n)), dtype=np.float32)
    return np.concatenate([feat_u, delta, z, pos, dist_c, vrat, logn], axis=1).astype(np.float32)


def compute_teacher_targets(
    emb_u: np.ndarray,
    b0_u: np.ndarray,
    y_u: int,
    head1,
    head0,
) -> dict[str, np.ndarray]:
    """Compute per-chunk teacher importance signals using ONLY train-fold frozen heads."""
    n = emb_u.shape[0]
    # 1. Cosine similarity to full-utterance B0 embedding (label-free!)
    e_norm = emb_u / (np.linalg.norm(emb_u, axis=1, keepdims=True) + 1e-8)
    b0_norm = b0_u / (np.linalg.norm(b0_u) + 1e-8)
    cos_b0 = (e_norm @ b0_norm).astype(np.float64)

    # 2. Single-chunk teacher logits/probs from head1 and head0
    logits1 = head1.logits(emb_u)  # (N, C)
    logits1_s = logits1 - logits1.max(axis=1, keepdims=True)
    probs1 = np.exp(logits1_s) / np.exp(logits1_s).sum(axis=1, keepdims=True)
    ent1 = -(probs1 * np.log(np.clip(probs1, 1e-12, None))).sum(axis=1)
    neg_ent1 = -ent1  # label-free confidence
    logp_y = np.log(np.clip(probs1[:, y_u], 1e-12, None))

    # 3. Leave-One-Out (LOO) marginal contribution to bag CE & cosine-to-B0
    if n == 1:
        loo_ce = np.zeros(1, dtype=np.float64)
        loo_cos = np.zeros(1, dtype=np.float64)
    else:
        mean_all = emb_u.mean(axis=0, keepdims=True)
        l_all = head1.logits(mean_all)[0]
        l_all -= l_all.max()
        ce_all = -math.log(max(1e-12, float(np.exp(l_all[y_u]) / np.exp(l_all).sum())))
        c_all = float((mean_all[0] @ b0_norm) / (np.linalg.norm(mean_all[0]) + 1e-8))
        loo_ce = np.zeros(n, dtype=np.float64)
        loo_cos = np.zeros(n, dtype=np.float64)
        s_all = emb_u.sum(axis=0)
        for i in range(n):
            m_minus = ((s_all - emb_u[i]) / (n - 1))[None, :]
            lm = head1.logits(m_minus)[0]
            lm -= lm.max()
            ce_m = -math.log(max(1e-12, float(np.exp(lm[y_u]) / np.exp(lm).sum())))
            loo_ce[i] = ce_m - ce_all  # positive = removing chunk i HURTS true-class CE
            cm = float((m_minus[0] @ b0_norm) / (np.linalg.norm(m_minus[0]) + 1e-8))
            loo_cos[i] = c_all - cm    # positive = removing chunk i HURTS alignment to B0

    # 4. Combined teacher target (z-normalized within bag when N>1)
    def _zn(v: np.ndarray) -> np.ndarray:
        if len(v) <= 1 or np.std(v) < 1e-8:
            return np.zeros_like(v)
        return (v - np.mean(v)) / (np.std(v) + 1e-8)

    hybrid = 0.5 * _zn(loo_ce) + 0.3 * _zn(logp_y) + 0.2 * _zn(cos_b0)
    return {
        "cos_b0": cos_b0,
        "neg_ent1": neg_ent1,
        "logp_y": logp_y,
        "loo_ce": loo_ce,
        "loo_cos": loo_cos,
        "hybrid": hybrid,
    }


def exact_subset_oracle(emb_u: np.ndarray, y_u: int, k: int, head1) -> list[int]:
    n = emb_u.shape[0]
    if k >= n:
        return list(range(n))
    if math.comb(n, k) > 256:
        # fallback to greedy
        t = compute_teacher_targets(emb_u, emb_u.mean(0), y_u, head1, head1)["logp_y"]
        return sorted(np.argsort(-t)[:k].tolist())
    best_ce = float("inf")
    best_s = list(range(k))
    for comb in itertools.combinations(range(n), k):
        m = emb_u[list(comb)].mean(axis=0, keepdims=True)
        l = head1.logits(m)[0]
        l -= l.max()
        ce = -math.log(max(1e-12, float(np.exp(l[y_u]) / np.exp(l).sum())))
        if ce < best_ce:
            best_ce = ce
            best_s = list(comb)
    return best_s


class DistillSelector(nn.Module):
    """Lightweight context-aware selector trained via teacher-aligned ListNet/KL distillation."""

    def __init__(self, d_in: int, d_hidden: int = 64, dropout: float = 0.15) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, d_hidden),
            nn.LayerNorm(d_hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_hidden, d_hidden // 2),
            nn.GELU(),
            nn.Linear(d_hidden // 2, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)  # (B, N)


def train_distill_selector(
    train_bags: list[np.ndarray],
    train_targets: list[np.ndarray],
    train_y: np.ndarray,
    val_bags: list[np.ndarray],
    val_targets: list[np.ndarray],
    val_y: np.ndarray,
    n_classes: int,
    *,
    seed: int,
    tau: float = 0.7,
    class_balanced: bool = True,
    d_hidden: int = 64,
    lr: float = 2e-3,
    weight_decay: float = 1e-2,
    max_epochs: int = 60,
    patience: int = 10,
    batch_size: int = 32,
) -> tuple[DistillSelector, dict[str, Any]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    d_in = train_bags[0].shape[1]
    model = DistillSelector(d_in, d_hidden=d_hidden)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)

    def _pad_t(targets: list[np.ndarray], n_max: int) -> torch.Tensor:
        out = np.zeros((len(targets), n_max), dtype=np.float32)
        for i, t in enumerate(targets):
            out[i, : len(t)] = t
        return torch.from_numpy(out)

    xt, mt = pad_bags(train_bags)
    tt = _pad_t(train_targets, xt.shape[1])
    xv, mv = pad_bags(val_bags)
    tv = _pad_t(val_targets, xv.shape[1])

    # Inverse-frequency class weights on inner-train only
    if class_balanced:
        counts = np.bincount(train_y, minlength=n_classes).astype(np.float32)
        cw = counts.sum() / np.maximum(counts * n_classes, 1.0)
        w_tr = torch.from_numpy(cw[train_y])
        w_va = torch.from_numpy(cw[val_y])
    else:
        w_tr = torch.ones(len(train_y), dtype=torch.float32)
        w_va = torch.ones(len(val_y), dtype=torch.float32)

    def _listnet_loss(scores: torch.Tensor, target: torch.Tensor, mask: torch.Tensor, sample_w: torch.Tensor) -> torch.Tensor:
        # Only bags with N > 1 contribute gradient
        valid_bags = mask.sum(dim=1) > 1
        if not bool(valid_bags.any()):
            return scores.sum() * 0.0
        s = scores[valid_bags].masked_fill(~mask[valid_bags], -1e9)
        t = target[valid_bags].masked_fill(~mask[valid_bags], -1e9)
        p_t = torch.softmax(t / tau, dim=1)
        log_p_s = torch.log_softmax(s, dim=1)
        # Cross-entropy H(p_t, p_s) - H(p_t) = KL(p_t || p_s)
        kl = (p_t * (torch.log(torch.clamp(p_t, min=1e-12)) - log_p_s)).sum(dim=1)
        sw = sample_w[valid_bags]
        return (kl * sw).sum() / sw.sum()

    best = {"loss": float("inf"), "state": None, "epoch": -1}
    bad = 0
    for ep in range(max_epochs):
        model.train()
        perm = rng.permutation(len(train_bags))
        for s in range(0, len(perm), batch_size):
            idx = torch.from_numpy(perm[s : s + batch_size])
            sc = model(xt[idx])
            loss = _listnet_loss(sc, tt[idx], mt[idx], w_tr[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            vloss = float(_listnet_loss(model(xv), tv, mv, w_va))
        if vloss < best["loss"] - 1e-5:
            best = {"loss": vloss, "state": {k: v.detach().clone() for k, v in model.state_dict().items()}, "epoch": ep}
            bad = 0
        else:
            bad += 1
            if bad >= patience:
                break
    assert best["state"] is not None
    model.load_state_dict(best["state"])
    model.eval()
    return model, {"best_epoch": best["epoch"], "best_val_kl": best["loss"], "n_params": sum(p.numel() for p in model.parameters())}


def run_diagnostic(dataset: str, records: list, geom: Geometry, r: float = 0.5) -> dict[str, Any]:
    t0 = time.perf_counter()
    cp = load_corpus(dataset, records, geom)
    C = len(cp.classes)
    U = len(cp.utt_ids)
    folds = outer_folds(records)
    spk_to_u: dict[str, list[int]] = defaultdict(list)
    for u, s in enumerate(cp.speakers):
        spk_to_u[s].append(u)
    Ks = np.array([budget(int(n), r) for n in cp.n_chunks])
    strata = np.array([stratum(int(n), int(k)) for n, k in zip(cp.n_chunks, Ks)])

    preds: dict[str, dict[int, np.ndarray]] = {}
    sels: dict[str, dict[int, list[list[int]]]] = {}

    def put(cond: str, seed: int, u: int, pred: int, sel: list[int] | None = None):
        preds.setdefault(cond, {}).setdefault(seed, np.full(U, -1, dtype=np.int64))[u] = pred
        if sel is not None:
            sels.setdefault(cond, {}).setdefault(seed, [None] * U)[u] = sel  # type: ignore[index]

    for fd in folds:
        test_u = sorted(u for s in fd["test_speakers"] for u in spk_to_u[s])
        train_u = sorted(u for s in fd["train_speakers"] for u in spk_to_u[s])
        itr = sorted(u for s in fd["inner_train_speakers"] for u in spk_to_u[s])
        ival = sorted(u for s in fd["inner_val_speakers"] for u in spk_to_u[s])

        # Outer-train frozen heads (B0 and shared B1)
        head0, _ = fit_head(cp.b0[itr], cp.y[itr], cp.b0[ival], cp.y[ival], C, cp.b0[train_u], cp.y[train_u])
        head1, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[train_u], cp.y[train_u])
        # Strictly inner-train teacher head (used ONLY to compute teacher targets on itr/ival -> zero leakage!)
        head1_itr, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[itr], cp.y[itr])

        # Subset-matched head for B3 (check if head distribution shift explains SAD drop!)
        def _b3_emb_mat(uids: list[int]) -> np.ndarray:
            arr = []
            for u in uids:
                sel, _ = select("B3", n=int(cp.n_chunks[u]), k=int(Ks[u]), chunk_rms=cp.rms[cp.sl(u)])
                arr.append(cp.emb[cp.sl(u)][sel].mean(axis=0))
            return np.stack(arr).astype(np.float32)

        head_b3, _ = fit_head(_b3_emb_mat(itr), cp.y[itr], _b3_emb_mat(ival), cp.y[ival], C, _b3_emb_mat(train_u), cp.y[train_u])

        # Standardize 34-dim on inner-train only
        scaler = Scaler.fit(np.concatenate([cp.feat[cp.sl(u)] for u in itr]))
        std34 = {u: scaler.apply(cp.feat[cp.sl(u)]) for u in itr + ival + test_u}
        enr = {u: enrich_bag_features(std34[u], cp.valid_len[cp.sl(u)], geom.w) for u in itr + ival + test_u}

        # Precompute teacher targets on itr + ival (using head1_itr for itr/ival; head1 for oracle inspection on test)
        t_tr_hybrid, t_tr_cos, t_tr_loo = [], [], []
        for u in itr:
            tg = compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)
            t_tr_hybrid.append(tg["hybrid"])
            t_tr_cos.append(tg["cos_b0"])
            t_tr_loo.append(tg["loo_ce"])
        t_va_hybrid, t_va_cos, t_va_loo = [], [], []
        for u in ival:
            tg = compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)
            t_va_hybrid.append(tg["hybrid"])
            t_va_cos.append(tg["cos_b0"])
            t_va_loo.append(tg["loo_ce"])

        # Evaluate B0, B1, B3, B3_matched_head, and Oracles on test_u
        p0 = head0.predict(cp.b0[test_u])
        p1 = head1.predict(cp.mean_emb[test_u])
        for j, u in enumerate(test_u):
            n, k = int(cp.n_chunks[u]), int(Ks[u])
            e_u = cp.emb[cp.sl(u)]
            put("B0", 0, u, int(p0[j]))
            put("B1", 0, u, int(p1[j]))
            sel3, _ = select("B3", n=n, k=k, chunk_rms=cp.rms[cp.sl(u)])
            e3 = e_u[sel3].mean(axis=0, keepdims=True)
            put("B3", 0, u, int(head1.predict(e3)[0]), sel3)
            put("B3_matched_head", 0, u, int(head_b3.predict(e3)[0]), sel3)

            # Oracles (test-time diagnostic ceiling ONLY, never used in training)
            tg_te = compute_teacher_targets(e_u, cp.b0[u], int(cp.y[u]), head1, head0)
            for oname, tkey in (
                ("B6_oracle_cosB0", "cos_b0"),
                ("B6_oracle_conf", "neg_ent1"),
                ("B6_oracle_logpY", "logp_y"),
                ("B6_oracle_LOO", "loo_ce"),
                ("B6_oracle_hybrid", "hybrid"),
            ):
                osel, _ = select("B5", n=n, k=k, scores=tg_te[tkey])
                put(oname, 0, u, int(head1.predict(e_u[osel].mean(0, keepdims=True))[0]), osel)
            ex_sel = exact_subset_oracle(e_u, int(cp.y[u]), k, head1)
            put("B6_oracle_exact_subset", 0, u, int(head1.predict(e_u[ex_sel].mean(0, keepdims=True))[0]), ex_sel)

        # Train B5-Distill variants across 3 seeds
        variants = [
            ("B5_distill_34d_hybrid", std34, t_tr_hybrid, t_va_hybrid),
            ("B5_distill_enr_cosB0", enr, t_tr_cos, t_va_cos),
            ("B5_distill_enr_LOO", enr, t_tr_loo, t_va_loo),
            ("B5_distill_enr_hybrid", enr, t_tr_hybrid, t_va_hybrid),
        ]
        for vname, feat_map, y_t_tr, y_t_va in variants:
            for sd in SEL_SEEDS:
                model, _ = train_distill_selector(
                    [feat_map[u] for u in itr],
                    y_t_tr,
                    cp.y[itr],
                    [feat_map[u] for u in ival],
                    y_t_va,
                    cp.y[ival],
                    C,
                    seed=sd,
                    class_balanced=True,
                )
                # Also test matched head for the best candidate (enr_hybrid)
                def _sel_u(u_idx: int) -> list[int]:
                    with torch.no_grad():
                        sc = model(torch.from_numpy(feat_map[u_idx])[None])[0].numpy().astype(np.float64)
                    s_idx, _ = select("B5", n=int(cp.n_chunks[u_idx]), k=int(Ks[u_idx]), scores=sc)
                    return s_idx

                head_v = None
                if vname == "B5_distill_enr_hybrid":
                    def _v_mat(uids: list[int]) -> np.ndarray:
                        return np.stack([cp.emb[cp.sl(u)][_sel_u(u)].mean(axis=0) for u in uids]).astype(np.float32)
                    head_v, _ = fit_head(_v_mat(itr), cp.y[itr], _v_mat(ival), cp.y[ival], C, _v_mat(train_u), cp.y[train_u])

                for u in test_u:
                    sel_u = _sel_u(u)
                    e_sel = cp.emb[cp.sl(u)][sel_u].mean(axis=0, keepdims=True)
                    put(vname, sd, u, int(head1.predict(e_sel)[0]), sel_u)
                    if head_v is not None:
                        put(f"{vname}_matched_head", sd, u, int(head_v.predict(e_sel)[0]), sel_u)

    # Summarize results
    out: dict[str, Any] = {"dataset": dataset, "w_c": geom.w_c, "r": r, "n_utts": U, "wall_s": round(time.perf_counter() - t0, 1), "conditions": {}, "contrasts_vs_B3": {}}
    B3_arr = np.stack([preds["B3"][0]])
    B3_mh_arr = np.stack([preds["B3_matched_head"][0]])
    for cond, per_seed in sorted(preds.items()):
        f1s, uars, sad_recs, dis_recs = [], [], [], []
        for sd, p in sorted(per_seed.items()):
            cm = confusion(cp.y, p, C)
            ms = summary_from_confusion(cm)
            prf = prf_from_confusion(cm)
            f1s.append(ms["macro_f1"])
            uars.append(ms["uar"])
            if "SAD" in cp.classes:
                sad_recs.append(prf["recall"][cp.classes.index("SAD")])
                dis_recs.append(prf["recall"][cp.classes.index("DIS")])
            elif "sadness" in cp.classes:
                sad_recs.append(prf["recall"][cp.classes.index("sadness")])
                dis_recs.append(prf["recall"][cp.classes.index("boredom")])
        # Jaccard & exact match vs B3
        jacc, exm = [], []
        if cond in sels and "B3" in sels:
            for sd, sl in sels[cond].items():
                for u in range(U):
                    if cp.n_chunks[u] > 1 and Ks[u] < cp.n_chunks[u]:
                        s1, s2 = set(sl[u]), set(sels["B3"][0][u])
                        jacc.append(len(s1 & s2) / max(1, len(s1 | s2)))
                        exm.append(float(s1 == s2))
        out["conditions"][cond] = {
            "macro_f1": round(float(np.mean(f1s)), 4),
            "uar": round(float(np.mean(uars)), 4),
            "sad_recall": round(float(np.mean(sad_recs)), 4) if sad_recs else None,
            "dis_or_bor_recall": round(float(np.mean(dis_recs)), 4) if dis_recs else None,
            "jaccard_vs_B3": round(float(np.mean(jacc)), 4) if jacc else None,
            "exact_match_vs_B3": round(float(np.mean(exm)), 4) if exm else None,
        }
        if cond not in ("B0", "B1", "B3"):
            A = np.stack([per_seed[s] for s in sorted(per_seed)])
            ref_arr = B3_mh_arr if cond.endswith("matched_head") else B3_arr
            ref_lbl = "B3_matched_head" if cond.endswith("matched_head") else "B3"
            boot_f1 = speaker_bootstrap_delta(cp.speakers, cp.y, A, ref_arr, C, metric="macro_f1")
            boot_uar = speaker_bootstrap_delta(cp.speakers, cp.y, A, ref_arr, C, metric="uar")
            out["contrasts_vs_B3"][f"{cond} - {ref_lbl}"] = {
                "delta_f1": round(boot_f1["delta"], 4),
                "ci95": [round(boot_f1["ci95_lo"], 4), round(boot_f1["ci95_hi"], 4)],
                "delta_uar": round(boot_uar["delta"], 4),
            }
    return out


def main() -> int:
    data_dir = Path("/data")
    cre = index_cremad(data_dir / "cremad")
    emo = index_emodb(data_dir / "emodb")
    torch.set_num_threads(4)

    reports = []
    for ds, recs, wc in (
        ("Emo-DB", emo, 1.0),
        ("Emo-DB", emo, 1.5),
        ("CREMA-D", cre, 1.0),
    ):
        print(f"\n=== Stage B0 Diagnostic: {ds} w_c={wc} r=0.50 ===", flush=True)
        res = run_diagnostic(ds, recs, Geometry(w_c=wc, overlap=0.0, min_input=400), r=0.5)
        reports.append(res)
        print(f"Wall: {res['wall_s']}s | N={res['n_utts']}", flush=True)
        for c, v in res["conditions"].items():
            print(f"  {c:32s} F1={v['macro_f1']:.4f} UAR={v['uar']:.4f} SAD={v['sad_recall']} DIS/BOR={v['dis_or_bor_recall']} JacB3={v['jaccard_vs_B3']} ExB3={v['exact_match_vs_B3']}", flush=True)
        print("  --- Contrasts vs B3 ---", flush=True)
        for k, v in res["contrasts_vs_B3"].items():
            print(f"  {k:48s} dF1={v['delta_f1']:+.4f} CI95={v['ci95']} dUAR={v['delta_uar']:+.4f}", flush=True)

    out_path = REPO_ROOT / "research/batches/mil-pilot-option-b/stage-b0-diagnostic.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(out_path, {"reports": reports})
    print(f"\nSaved -> {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
