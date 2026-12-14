#!/usr/bin/env python3
"""Option B core library: Context-Aware Distilled MIL Selector + Context-Preserving Audio Stitching.

Development-only module (Phase 6B). Reuses Phase 4B bag/budget, Phase 5B lightweight 34-dim
acoustic features & safe Emotion2Vec+ Large loader, and Phase 6 locked splits / holdout guard.
"""

from __future__ import annotations

import hashlib
import math
import sys
import time
from dataclasses import asdict, dataclass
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
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from heads import Head
from mil_model import Scaler, masked_softmax, pad_bags


@dataclass
class OptionBMILConfig:
    d_raw: int = 34
    d_in: int = 174
    d_model: int = 64
    n_heads: int = 4
    dropout: float = 0.2
    tau: float = 0.7
    alpha_rank: float = 0.3
    alpha_ce: float = 0.0
    lr: float = 1.5e-3
    weight_decay: float = 2e-2
    max_epochs: int = 60
    patience: int = 10
    batch_size: int = 32
    threads: int = 4
    crossfade_samples: int = 160  # 10 ms at 16 kHz for non-adjacent seams only

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def enrich_bag_features_v2(feat_std: np.ndarray, valid_len: np.ndarray, w_samples: int) -> np.ndarray:
    """Enrich standardized 34-dim chunk features to 174 dims (<0.08 ms CPU, zero extra audio work).

    Layout (174 dims):
      - [0:34]    standardized chunk features x_i
      - [34:68]   bag-centered delta: x_i - mean_bag(x)
      - [68:102]  bag-zscore (clipped [-5, 5]): (x_i - mean_bag) / (std_bag + 0.1)
      - [102:106] structural cues: pos_norm, |pos_norm - 0.5|, valid_len / w_samples, log(N)
      - [106:140] left temporal delta: x_i - x_{i-1} (0 at i=0)
      - [140:174] right temporal delta: x_{i+1} - x_i (0 at i=N-1)
    """
    n, d = feat_std.shape
    mu = feat_std.mean(axis=0, keepdims=True)
    sd = feat_std.std(axis=0, keepdims=True)
    delta = feat_std - mu
    z = np.clip(delta / (sd + 0.1), -5.0, 5.0)
    pos = np.array([i / max(1, n - 1) for i in range(n)], dtype=np.float32)[:, None]
    dist_c = np.abs(pos - 0.5)
    vrat = (valid_len.astype(np.float32) / float(w_samples))[:, None]
    logn = np.full((n, 1), math.log(max(1, n)), dtype=np.float32)
    left_d = np.zeros_like(feat_std)
    right_d = np.zeros_like(feat_std)
    if n > 1:
        left_d[1:] = feat_std[1:] - feat_std[:-1]
        right_d[:-1] = feat_std[1:] - feat_std[:-1]
    return np.concatenate([feat_std, delta, z, pos, dist_c, vrat, logn, left_d, right_d], axis=1).astype(np.float32)


def stitch_chunks(
    bag_chunks: list,
    wav: np.ndarray,
    selected_idx: list[int],
    *,
    min_input: int = 400,
    crossfade_samples: int = 160,
) -> tuple[np.ndarray, dict[str, int]]:
    """Temporally order and stitch selected valid chunks into ONE continuous waveform.

    - Maximal contiguous runs of selected indices are sliced directly from ``wav`` with ZERO
      boundary artifacts (bit-exact original audio).
    - Non-adjacent runs are joined with a cosine crossfade of ``crossfade_samples`` (clamped to
      min(crossfade_samples, len(left)//4, len(right)//4)) when ``crossfade_samples >= 8``.
    - If total output length < ``min_input``, right zero-pad to ``min_input``.
    Returns (stitched_wav_fp32, stats_dict).
    """
    order = sorted(int(i) for i in selected_idx)
    if not order:
        raise ValueError("selected_idx must be non-empty")
    if len(set(order)) != len(order):
        raise ValueError("selected_idx must contain unique chunk indices")

    runs: list[np.ndarray] = []
    run_start = order[0]
    run_end = order[0]
    for idx in order[1:]:
        if idx == run_end + 1:
            run_end = idx
        else:
            c0, c1 = bag_chunks[run_start], bag_chunks[run_end]
            runs.append(np.ascontiguousarray(wav[c0.start : c1.start + c1.valid_len], dtype=np.float32))
            run_start = idx
            run_end = idx
    c0, c1 = bag_chunks[run_start], bag_chunks[run_end]
    runs.append(np.ascontiguousarray(wav[c0.start : c1.start + c1.valid_len], dtype=np.float32))

    raw_valid_samples = int(sum(int(r.size) for r in runs))
    n_seams = len(runs) - 1
    if len(runs) == 1 or crossfade_samples <= 0:
        out = np.concatenate(runs, axis=0) if len(runs) > 1 else runs[0].copy()
    else:
        out = runs[0].copy()
        for nxt in runs[1:]:
            cf = min(crossfade_samples, len(out) // 4, len(nxt) // 4)
            if cf >= 8:
                t = np.linspace(0.0, math.pi, cf, dtype=np.float32)
                fade_out = 0.5 * (1.0 + np.cos(t))
                fade_in = 1.0 - fade_out
                overlap = out[-cf:] * fade_out + nxt[:cf] * fade_in
                out = np.concatenate([out[:-cf], overlap, nxt[cf:]], axis=0)
            else:
                out = np.concatenate([out, nxt], axis=0)

    unpadded_len = int(out.size)
    if out.size < min_input:
        padded = np.zeros(min_input, dtype=np.float32)
        padded[: out.size] = out
        out = padded

    out = np.ascontiguousarray(out, dtype=np.float32)
    return out, {
        "n_runs": len(runs),
        "n_seams": n_seams,
        "raw_valid_samples": raw_valid_samples,
        "stitched_unpadded_samples": unpadded_len,
        "stitched_tensor_samples": int(out.size),
    }


def compute_teacher_targets(
    emb_u: np.ndarray,
    b0_u: np.ndarray,
    y_u: int,
    head1_itr: Head,
) -> dict[str, np.ndarray]:
    """Strictly train-only Emotion2Vec+ Large teacher chunk importance targets.

    Uses ONLY inner-train frozen head1_itr + train-fold cached embeddings. Zero test/val leakage.
    """
    n = emb_u.shape[0]
    e_norm = emb_u / (np.linalg.norm(emb_u, axis=1, keepdims=True) + 1e-8)
    b0_norm = b0_u / (np.linalg.norm(b0_u) + 1e-8)
    cos_b0 = (e_norm @ b0_norm).astype(np.float64)

    logits1 = head1_itr.logits(emb_u)
    logits1_s = logits1 - logits1.max(axis=1, keepdims=True)
    probs1 = np.exp(logits1_s) / np.exp(logits1_s).sum(axis=1, keepdims=True)
    logp_y = np.log(np.clip(probs1[:, y_u], 1e-12, None))

    if n == 1:
        loo_ce = np.zeros(1, dtype=np.float64)
    else:
        mean_all = emb_u.mean(axis=0, keepdims=True)
        l_all = head1_itr.logits(mean_all)[0]
        l_all -= l_all.max()
        ce_all = -math.log(max(1e-12, float(np.exp(l_all[y_u]) / np.exp(l_all).sum())))
        loo_ce = np.zeros(n, dtype=np.float64)
        s_all = emb_u.sum(axis=0)
        for i in range(n):
            m_minus = ((s_all - emb_u[i]) / (n - 1))[None, :]
            lm = head1_itr.logits(m_minus)[0]
            lm -= lm.max()
            ce_m = -math.log(max(1e-12, float(np.exp(lm[y_u]) / np.exp(lm).sum())))
            loo_ce[i] = ce_m - ce_all

    def _zn(v: np.ndarray) -> np.ndarray:
        if len(v) <= 1 or np.std(v) < 1e-8:
            return np.zeros_like(v)
        return (v - np.mean(v)) / (np.std(v) + 1e-8)

    hybrid = 0.5 * _zn(loo_ce) + 0.3 * _zn(logp_y) + 0.2 * _zn(cos_b0)
    return {"cos_b0": cos_b0, "logp_y": logp_y, "loo_ce": loo_ce, "hybrid": hybrid}


class ContextMILSelector(nn.Module):
    """Lightweight Context-Aware Self-Attention MIL Selector (~29k params, <0.5 ms CPU)."""

    def __init__(self, cfg: OptionBMILConfig, n_classes: int) -> None:
        super().__init__()
        self.cfg = cfg
        self.n_classes = n_classes
        self.proj = nn.Sequential(
            nn.Linear(cfg.d_in, cfg.d_model),
            nn.LayerNorm(cfg.d_model),
            nn.GELU(),
            nn.Dropout(cfg.dropout),
        )
        self.attn = nn.MultiheadAttention(cfg.d_model, cfg.n_heads, dropout=cfg.dropout, batch_first=True)
        self.norm1 = nn.LayerNorm(cfg.d_model)
        self.ffn = nn.Sequential(
            nn.Linear(cfg.d_model, cfg.d_model),
            nn.GELU(),
            nn.Dropout(cfg.dropout),
            nn.Linear(cfg.d_model, cfg.d_model),
        )
        self.norm2 = nn.LayerNorm(cfg.d_model)
        self.score_head = nn.Linear(cfg.d_model, 1)
        self.cls_head = nn.Linear(cfg.d_model, n_classes)

    def forward(self, x: torch.Tensor, mask: torch.Tensor) -> dict[str, torch.Tensor]:
        h = self.proj(x)
        attn_out, _ = self.attn(h, h, h, key_padding_mask=~mask, need_weights=False)
        h = self.norm1(h + attn_out)
        h = self.norm2(h + self.ffn(h))
        scores = self.score_head(h).squeeze(-1)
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
    cfg: OptionBMILConfig,
    seed: int,
) -> dict[str, Any]:
    """Train ContextMILSelector via class-balanced ListNet KL + pairwise margin ranking distillation."""
    torch.set_num_threads(cfg.threads)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = ContextMILSelector(cfg, n_classes)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)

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
            p_t = torch.softmax(t / cfg.tau, dim=1)
            log_p_s = torch.log_softmax(s, dim=1)
            kl = (p_t * (torch.log(torch.clamp(p_t, min=1e-12)) - log_p_s)).sum(dim=1)
            sw_v = sw[valid_bags]
            loss = loss + (kl * sw_v).sum() / sw_v.sum()

            if cfg.alpha_rank > 0.0:
                sv = scores[valid_bags]
                tv_ = target[valid_bags]
                mv_ = mask[valid_bags]
                diff_t = tv_.unsqueeze(2) - tv_.unsqueeze(1)
                diff_s = sv.unsqueeze(2) - sv.unsqueeze(1)
                pair_m = (mv_.unsqueeze(2) & mv_.unsqueeze(1)) & (diff_t > 0.15)
                if bool(pair_m.any()):
                    pair_w = diff_t.clamp(min=0.0, max=3.0)
                    loss = loss + cfg.alpha_rank * (F.softplus(-diff_s) * pair_w)[pair_m].mean()

        if cfg.alpha_ce > 0.0:
            loss = loss + cfg.alpha_ce * F.cross_entropy(out["logits"], y, weight=cw_t)
        return loss

    best = {"loss": float("inf"), "state": None, "epoch": -1}
    bad = 0
    hist: list[dict[str, float]] = []
    t0 = time.perf_counter()
    for ep in range(cfg.max_epochs):
        model.train()
        perm = rng.permutation(len(train_bags))
        tot, cnt = 0.0, 0
        for s in range(0, len(perm), cfg.batch_size):
            idx = torch.from_numpy(perm[s : s + cfg.batch_size])
            out = model(xt[idx], mt[idx])
            loss = _loss_fn(out, tt[idx], mt[idx], yt[idx], w_tr[idx])
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            tot += float(loss) * len(idx)
            cnt += len(idx)
        model.eval()
        with torch.no_grad():
            vloss = float(_loss_fn(model(xv, mv), tv, mv, yv, w_va))
        hist.append({"epoch": ep, "train_loss": tot / max(1, cnt), "val_loss": vloss})
        if vloss < best["loss"] - 1e-5:
            best = {"loss": vloss, "state": {k: v.detach().clone() for k, v in model.state_dict().items()}, "epoch": ep}
            bad = 0
        else:
            bad += 1
            if bad >= cfg.patience:
                break

    assert best["state"] is not None
    model.load_state_dict(best["state"])
    model.eval()
    return {
        "model": model,
        "best_epoch": best["epoch"],
        "best_val_loss": best["loss"],
        "epochs_run": len(hist),
        "final_train_loss": hist[-1]["train_loss"],
        "train_time_s": time.perf_counter() - t0,
        "n_params": int(sum(p.numel() for p in model.parameters())),
    }


@torch.no_grad()
def score_context_bag(model: ContextMILSelector, x_enr: np.ndarray) -> np.ndarray:
    """Pre-softmax scores for ONE enriched bag (N, 174) -> (N,). Eval mode, FP32 CPU."""
    model.eval()
    n = x_enr.shape[0]
    x_t = torch.from_numpy(x_enr.astype(np.float32))[None]
    m_t = torch.ones((1, n), dtype=torch.bool)
    return model(x_t, m_t)["scores"][0].numpy().astype(np.float64)


def save_option_b_selector(
    out_dir: Path, outer_id: str, seed: int, model: ContextMILSelector, scaler: Scaler, n_classes: int
) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{outer_id}_ctxmil_seed{seed}.pt"
    torch.save(
        {
            "cfg": model.cfg.to_dict(),
            "n_classes": int(n_classes),
            "state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
            "scaler_mean": torch.from_numpy(scaler.mean.astype(np.float32)),
            "scaler_std": torch.from_numpy(scaler.std.astype(np.float32)),
        },
        path,
    )
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def load_option_b_selector(out_dir: Path, outer_id: str, seed: int) -> tuple[ContextMILSelector, Scaler, str]:
    path = out_dir / f"{outer_id}_ctxmil_seed{seed}.pt"
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    cfg = OptionBMILConfig(**ckpt["cfg"])
    model = ContextMILSelector(cfg, int(ckpt["n_classes"]))
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    scaler = Scaler(mean=ckpt["scaler_mean"].numpy(), std=ckpt["scaler_std"].numpy())
    return model, scaler, hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def save_named_heads(out_dir: Path, outer_id: str, heads: dict[str, Head]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        k: {
            "mean": torch.from_numpy(h.mean.astype(np.float32)),
            "std": torch.from_numpy(h.std.astype(np.float32)),
            "W": torch.from_numpy(h.W.astype(np.float32)),
            "b": torch.from_numpy(h.b.astype(np.float32)),
            "l2": float(h.l2),
        }
        for k, h in heads.items()
    }
    torch.save(payload, out_dir / f"{outer_id}_heads.pt")


def load_named_heads(out_dir: Path, outer_id: str) -> dict[str, Head]:
    ckpt = torch.load(out_dir / f"{outer_id}_heads.pt", map_location="cpu", weights_only=True)
    return {
        k: Head(
            mean=v["mean"].numpy(),
            std=v["std"].numpy(),
            W=v["W"].numpy(),
            b=v["b"].numpy(),
            l2=float(v["l2"]),
        )
        for k, v in ckpt.items()
    }
