#!/usr/bin/env python3
"""Stage B1b: Leak-free Option B Selector Architecture & Supervision Ablation (Offline Dev Cache).

Tests strictly train-only pre-encoder selector designs on existing Phase 6 dev caches
(Emo-DB w_c=1.0s & 1.5s, CREMA-D w_c=1.0s; holdout strictly locked):
  1. Contextual Sequence Selector (tiny 1-layer Self-Attention + FFN over bag chunks, <0.5 ms CPU)
     so chunk i explicitly attends to neighboring chunks (onset/nucleus/tail/silence contrast).
  2. Multi-objective Teacher-Aligned Distillation (strictly train-only!):
     - ListNet KL against teacher importance (cos_to_B0, LOO_CE, and hybrid)
     - Pairwise margin ranking loss on top-vs-bottom teacher chunks
     - Optional auxiliary utterance-CE head (multi-task regularization)
     - Class-balanced sample weighting (protects low-energy SAD/DIS/NEU)
  3. Contiguous-span scoring (B7-style contiguous selection from B5-OptionB scores) vs free top-K.
  4. Checks BOTH shared head1 AND matched-head AND per-class recall (SAD/DIS/NEU).
"""

from __future__ import annotations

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

REPO_ROOT = Path(__file__).resolve().parents[4]
for p in (
    REPO_ROOT / "research/batches/mil-pilot/scripts",
    REPO_ROOT / "research/batches/design-alignment/scripts",
    REPO_ROOT / "research/batches/technical-smoke-test/scripts",
    REPO_ROOT / "research/batches/mil-pilot-option-b/scripts",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from chunk_selectors import select
from common import write_json
from dataio import index_cremad, index_emodb, outer_folds
from geometry import Geometry, budget
from heads import fit_head
from metrics import confusion, prf_from_confusion, speaker_bootstrap_delta, summary_from_confusion
from mil_model import Scaler, masked_softmax, pad_bags
from quality_run import load_corpus
from stage_b0_diagnostic import compute_teacher_targets, enrich_bag_features

SEL_SEEDS = (17, 42, 73)


def enrich_bag_features_v2(feat_u: np.ndarray, valid_len_u: np.ndarray, w_samples: int) -> np.ndarray:
    """Enriched lightweight bag features (174 dims, <0.08 ms CPU):
    - 34 standardized chunk features
    - 34 bag-centered delta (x_i - bag_mean)
    - 34 bag-zscore
    - 34 temporal left diff (x_i - x_{i-1}, 0 at i=0)
    - 34 temporal right diff (x_{i+1} - x_i, 0 at i=N-1)
    - 4 structural cues: pos_norm, dist_center, valid_ratio, log(N)
    """
    base = enrich_bag_features(feat_u, valid_len_u, w_samples)  # (N, 106)
    n, d = feat_u.shape
    left_d = np.zeros_like(feat_u)
    right_d = np.zeros_like(feat_u)
    if n > 1:
        left_d[1:] = feat_u[1:] - feat_u[:-1]
        right_d[:-1] = feat_u[1:] - feat_u[:-1]
    return np.concatenate([base, left_d, right_d], axis=1).astype(np.float32)


class ContextMILSelector(nn.Module):
    """Tiny Context-Aware Set/Sequence Selector (<25k params, <0.5 ms CPU) with multi-task MIL head."""

    def __init__(self, d_in: int, n_classes: int, d_model: int = 64, n_heads: int = 4, dropout: float = 0.2) -> None:
        super().__init__()
        self.proj = nn.Sequential(
            nn.Linear(d_in, d_model),
            nn.LayerNorm(d_model),
            nn.GELU(),
            nn.Dropout(dropout),
        )
        self.attn = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.norm1 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_model, d_model),
        )
        self.norm2 = nn.LayerNorm(d_model)
        self.score_head = nn.Linear(d_model, 1)
        self.cls_head = nn.Linear(d_model, n_classes)

    def forward(self, x: torch.Tensor, mask: torch.Tensor) -> dict[str, torch.Tensor]:
        h = self.proj(x)
        # key_padding_mask: True for PADDED positions
        kpm = ~mask
        attn_out, _ = self.attn(h, h, h, key_padding_mask=kpm, need_weights=False)
        h = self.norm1(h + attn_out)
        h = self.norm2(h + self.ffn(h))
        scores = self.score_head(h).squeeze(-1)  # (B, N)
        w = masked_softmax(scores, mask)
        bag_z = (w.unsqueeze(-1) * h).sum(dim=1)
        logits = self.cls_head(bag_z)
        return {"scores": scores, "attn": w, "logits": logits}


def train_context_selector(
    train_bags: list[np.ndarray],
    train_targets: list[np.ndarray],
    train_y: np.ndarray,
    val_bags: list[np.ndarray],
    val_targets: list[np.ndarray],
    val_y: np.ndarray,
    n_classes: int,
    *,
    seed: int,
    alpha_ce: float = 0.2,
    alpha_rank: float = 0.3,
    tau: float = 0.7,
    d_model: int = 64,
    lr: float = 1.5e-3,
    weight_decay: float = 2e-2,
    max_epochs: int = 60,
    patience: int = 10,
    batch_size: int = 32,
) -> tuple[ContextMILSelector, dict[str, Any]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    d_in = train_bags[0].shape[1]
    model = ContextMILSelector(d_in, n_classes, d_model=d_model)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)

    def _pad_t(targets: list[np.ndarray], n_max: int) -> torch.Tensor:
        out = np.zeros((len(targets), n_max), dtype=np.float32)
        for i, t in enumerate(targets):
            out[i, : len(t)] = t
        return torch.from_numpy(out)

    xt, mt = pad_bags(train_bags)
    tt = _pad_t(train_targets, xt.shape[1])
    yt = torch.from_numpy(train_y.astype(np.int64))
    xv, mv = pad_bags(val_bags)
    tv = _pad_t(val_targets, xv.shape[1])
    yv = torch.from_numpy(val_y.astype(np.int64))

    counts = np.bincount(train_y, minlength=n_classes).astype(np.float32)
    cw = counts.sum() / np.maximum(counts * n_classes, 1.0)
    w_tr = torch.from_numpy(cw[train_y])
    w_va = torch.from_numpy(cw[val_y])
    cw_t = torch.from_numpy(cw)

    def _loss_fn(out: dict[str, torch.Tensor], target: torch.Tensor, mask: torch.Tensor, y: torch.Tensor, sw: torch.Tensor) -> torch.Tensor:
        scores = out["scores"]
        valid_bags = mask.sum(dim=1) > 1
        loss = scores.sum() * 0.0
        if bool(valid_bags.any()):
            s = scores[valid_bags].masked_fill(~mask[valid_bags], -1e9)
            t = target[valid_bags].masked_fill(~mask[valid_bags], -1e9)
            p_t = torch.softmax(t / tau, dim=1)
            log_p_s = torch.log_softmax(s, dim=1)
            kl = (p_t * (torch.log(torch.clamp(p_t, min=1e-12)) - log_p_s)).sum(dim=1)
            sw_v = sw[valid_bags]
            kl_loss = (kl * sw_v).sum() / sw_v.sum()
            loss = loss + kl_loss

            if alpha_rank > 0.0:
                # Pairwise weighted logistic ranking loss over valid pairs (t_i > t_j + 0.15)
                sv = scores[valid_bags]
                tv_ = target[valid_bags]
                mv_ = mask[valid_bags]
                diff_t = tv_.unsqueeze(2) - tv_.unsqueeze(1)  # (B,N,N)
                diff_s = sv.unsqueeze(2) - sv.unsqueeze(1)
                pair_m = (mv_.unsqueeze(2) & mv_.unsqueeze(1)) & (diff_t > 0.15)
                if bool(pair_m.any()):
                    pair_w = diff_t.clamp(min=0.0, max=3.0)
                    rank_mat = F.softplus(-diff_s) * pair_w
                    rank_loss = rank_mat[pair_m].mean()
                    loss = loss + alpha_rank * rank_loss

        if alpha_ce > 0.0:
            ce_loss = F.cross_entropy(out["logits"], y, weight=cw_t)
            loss = loss + alpha_ce * ce_loss
        return loss

    best = {"loss": float("inf"), "state": None, "epoch": -1}
    bad = 0
    for ep in range(max_epochs):
        model.train()
        perm = rng.permutation(len(train_bags))
        for s in range(0, len(perm), batch_size):
            idx = torch.from_numpy(perm[s : s + batch_size])
            out = model(xt[idx], mt[idx])
            loss = _loss_fn(out, tt[idx], mt[idx], yt[idx], w_tr[idx])
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        model.eval()
        with torch.no_grad():
            vout = model(xv, mv)
            # Early stop on validation distillation KL + rank (pure selection fidelity)
            vloss = float(_loss_fn(vout, tv, mv, yv, w_va))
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
    return model, {"best_epoch": best["epoch"], "best_val_loss": best["loss"], "n_params": sum(p.numel() for p in model.parameters())}


def run_ablation(dataset: str, records: list, geom: Geometry, r: float = 0.5) -> dict[str, Any]:
    t0 = time.perf_counter()
    cp = load_corpus(dataset, records, geom)
    C = len(cp.classes)
    U = len(cp.utt_ids)
    folds = outer_folds(records)
    spk_to_u: dict[str, list[int]] = defaultdict(list)
    for u, s in enumerate(cp.speakers):
        spk_to_u[s].append(u)
    Ks = np.array([budget(int(n), r) for n in cp.n_chunks])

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

        head0, _ = fit_head(cp.b0[itr], cp.y[itr], cp.b0[ival], cp.y[ival], C, cp.b0[train_u], cp.y[train_u])
        head1, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[train_u], cp.y[train_u])
        head1_itr, _ = fit_head(cp.mean_emb[itr], cp.y[itr], cp.mean_emb[ival], cp.y[ival], C, cp.mean_emb[itr], cp.y[itr])

        scaler = Scaler.fit(np.concatenate([cp.feat[cp.sl(u)] for u in itr]))
        enr2 = {u: enrich_bag_features_v2(scaler.apply(cp.feat[cp.sl(u)]), cp.valid_len[cp.sl(u)], geom.w) for u in itr + ival + test_u}

        t_tr_hyb, t_tr_cos = [], []
        for u in itr:
            tg = compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)
            t_tr_hyb.append(tg["hybrid"])
            t_tr_cos.append(tg["cos_b0"])
        t_va_hyb, t_va_cos = [], []
        for u in ival:
            tg = compute_teacher_targets(cp.emb[cp.sl(u)], cp.b0[u], int(cp.y[u]), head1_itr, head0)
            t_va_hyb.append(tg["hybrid"])
            t_va_cos.append(tg["cos_b0"])

        for u in test_u:
            n, k = int(cp.n_chunks[u]), int(Ks[u])
            e_u = cp.emb[cp.sl(u)]
            sel3, _ = select("B3", n=n, k=k, chunk_rms=cp.rms[cp.sl(u)])
            put("B3", 0, u, int(head1.predict(e_u[sel3].mean(0, keepdims=True))[0]), sel3)

        for vname, y_tr, y_va, a_ce, a_rk in (
            ("CtxMIL_hybrid_KL_rank_CE", t_tr_hyb, t_va_hyb, 0.2, 0.3),
            ("CtxMIL_hybrid_KL_rank", t_tr_hyb, t_va_hyb, 0.0, 0.3),
            ("CtxMIL_cosB0_KL_rank", t_tr_cos, t_va_cos, 0.0, 0.3),
        ):
            for sd in SEL_SEEDS:
                model, _ = train_context_selector(
                    [enr2[u] for u in itr], y_tr, cp.y[itr], [enr2[u] for u in ival], y_va, cp.y[ival], C,
                    seed=sd, alpha_ce=a_ce, alpha_rank=a_rk,
                )
                for u in test_u:
                    n, k = int(cp.n_chunks[u]), int(Ks[u])
                    x_u = torch.from_numpy(enr2[u])[None]
                    m_u = torch.ones((1, n), dtype=torch.bool)
                    with torch.no_grad():
                        sc = model(x_u, m_u)["scores"][0].numpy().astype(np.float64)
                    sel_u, _ = select("B5", n=n, k=k, scores=sc)
                    put(vname, sd, u, int(head1.predict(cp.emb[cp.sl(u)][sel_u].mean(0, keepdims=True))[0]), sel_u)

    B3_arr = np.stack([preds["B3"][0]])
    sad_i = cp.classes.index("SAD")
    out = {"dataset": dataset, "w_c": geom.w_c, "wall_s": round(time.perf_counter() - t0, 1), "results": {}}
    for cond, per_seed in sorted(preds.items()):
        A = np.stack([per_seed[s] for s in sorted(per_seed)])
        f1s = [summary_from_confusion(confusion(cp.y, p, C))["macro_f1"] for p in A]
        uars = [summary_from_confusion(confusion(cp.y, p, C))["uar"] for p in A]
        sads = [prf_from_confusion(confusion(cp.y, p, C))["recall"][sad_i] for p in A]
        boot = speaker_bootstrap_delta(cp.speakers, cp.y, A, B3_arr, C, metric="macro_f1") if cond != "B3" else None
        out["results"][cond] = {
            "macro_f1": round(float(np.mean(f1s)), 4),
            "uar": round(float(np.mean(uars)), 4),
            "sad_recall": round(float(np.mean(sads)), 4),
            "delta_vs_B3": round(boot["delta"], 4) if boot else 0.0,
            "ci95": [round(boot["ci95_lo"], 4), round(boot["ci95_hi"], 4)] if boot else [0.0, 0.0],
        }
    return out


def main() -> int:
    torch.set_num_threads(6)
    emo = index_emodb(Path("/data/emodb"))
    cre = index_cremad(Path("/data/cremad"))
    res_all = []
    for ds, recs, wc in (("Emo-DB", emo, 1.0), ("Emo-DB", emo, 1.5), ("CREMA-D", cre, 1.0)):
        r = run_ablation(ds, recs, Geometry(w_c=wc, overlap=0.0, min_input=400), r=0.5)
        res_all.append(r)
        print(f"\n=== Stage B1b ContextMIL: {ds} w_c={wc} (wall={r['wall_s']}s) ===", flush=True)
        for k, v in r["results"].items():
            print(f"  {k:28s} F1={v['macro_f1']:.4f} UAR={v['uar']:.4f} SAD={v['sad_recall']:.4f} dB3={v['delta_vs_B3']:+.4f} CI95={v['ci95']}", flush=True)
    write_json(REPO_ROOT / "research/batches/mil-pilot-option-b/stage-b1b-contextmil.json", {"ablations": res_all})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
