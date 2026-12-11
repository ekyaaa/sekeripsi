#!/usr/bin/env python3
"""Lightweight attention MIL selector (Option A) with masked softmax, CPU FP32.

    x_i -> phi(x_i)=h_i ; s_i = w^T tanh(V h_i) [optionally * sigmoid(U h_i) if gated]
    a = masked_softmax(s) ; z = sum_i a_i h_i ; logits = classifier(z) ; loss = CE(logits, y_utt)

No chunk-level emotion labels exist anywhere. ``a_i`` is NOT a chunk emotion probability and
not causal evidence. Scaler / epochs / early stopping are fit on the outer-train partition only.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

NEG_INF = float("-inf")


@dataclass
class MILConfig:
    d_in: int = 34
    d_hidden: int = 64
    d_attn: int = 32
    dropout: float = 0.1
    gated: bool = False
    lr: float = 1e-3
    weight_decay: float = 1e-2
    max_epochs: int = 50
    patience: int = 8
    batch_size: int = 32
    threads: int = 2

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def masked_softmax(scores: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """softmax over valid instances only; padding gets exactly 0. Rows need >=1 valid."""
    if not bool(mask.any(dim=1).all()):
        raise ValueError("empty bag: every bag needs at least one valid instance")
    if not bool(torch.isfinite(scores[mask]).all()):
        raise ValueError("non-finite score on valid instance")
    s = scores.masked_fill(~mask, NEG_INF)
    return torch.softmax(s, dim=1)


class MILSelector(nn.Module):
    def __init__(self, cfg: MILConfig, n_classes: int) -> None:
        super().__init__()
        self.cfg = cfg
        self.phi = nn.Sequential(nn.Linear(cfg.d_in, cfg.d_hidden), nn.ReLU(), nn.Dropout(cfg.dropout))
        self.V = nn.Linear(cfg.d_hidden, cfg.d_attn)
        self.U = nn.Linear(cfg.d_hidden, cfg.d_attn) if cfg.gated else None
        self.w = nn.Linear(cfg.d_attn, 1, bias=False)
        self.cls = nn.Linear(cfg.d_hidden, n_classes)

    def scores(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h = self.phi(x)  # (B,N,H)
        a = torch.tanh(self.V(h))
        if self.U is not None:
            a = a * torch.sigmoid(self.U(h))
        return self.w(a).squeeze(-1), h  # (B,N), (B,N,H)

    def forward(self, x: torch.Tensor, mask: torch.Tensor) -> dict[str, torch.Tensor]:
        s, h = self.scores(x)
        att = masked_softmax(s, mask)
        z = (att.unsqueeze(-1) * h).sum(dim=1)
        return {"logits": self.cls(z), "scores": s, "attn": att}

    def forward_hard(self, x: torch.Tensor, mask: torch.Tensor, sel_mask: torch.Tensor) -> torch.Tensor:
        """Internal hard top-K pooling: renormalise attention on the selected subset only."""
        s, h = self.scores(x)
        att = masked_softmax(s, mask & sel_mask)
        z = (att.unsqueeze(-1) * h).sum(dim=1)
        return self.cls(z)


@dataclass
class Scaler:
    mean: np.ndarray
    std: np.ndarray

    @staticmethod
    def fit(x: np.ndarray) -> "Scaler":
        std = x.std(axis=0)
        std = np.where(std < 1e-6, 1.0, std)
        return Scaler(x.mean(axis=0).astype(np.float32), std.astype(np.float32))

    def apply(self, x: np.ndarray) -> np.ndarray:
        return ((x - self.mean) / self.std).astype(np.float32)


def pad_bags(bags: list[np.ndarray]) -> tuple[torch.Tensor, torch.Tensor]:
    n_max = max(b.shape[0] for b in bags)
    d = bags[0].shape[1]
    x = np.zeros((len(bags), n_max, d), dtype=np.float32)
    m = np.zeros((len(bags), n_max), dtype=bool)
    for i, b in enumerate(bags):
        x[i, : b.shape[0]] = b
        m[i, : b.shape[0]] = True
    return torch.from_numpy(x), torch.from_numpy(m)


def train_selector(
    train_bags: list[np.ndarray],
    train_y: np.ndarray,
    val_bags: list[np.ndarray],
    val_y: np.ndarray,
    n_classes: int,
    cfg: MILConfig,
    seed: int,
) -> dict[str, Any]:
    """Train on (already standardized) bags; early stopping on inner-validation CE loss."""
    torch.set_num_threads(cfg.threads)
    torch.manual_seed(seed)
    np_rng = np.random.default_rng(seed)
    model = MILSelector(cfg, n_classes)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    xt, mt = pad_bags(train_bags)
    yt = torch.from_numpy(train_y.astype(np.int64))
    xv, mv = pad_bags(val_bags)
    yv = torch.from_numpy(val_y.astype(np.int64))
    best = {"loss": float("inf"), "epoch": -1, "state": None}
    bad = 0
    hist: list[dict[str, float]] = []
    t0 = time.perf_counter()
    for ep in range(cfg.max_epochs):
        model.train()
        perm = np_rng.permutation(len(train_bags))
        tot, cnt = 0.0, 0
        for s in range(0, len(perm), cfg.batch_size):
            idx = torch.from_numpy(perm[s : s + cfg.batch_size])
            out = model(xt[idx], mt[idx])
            loss = F.cross_entropy(out["logits"], yt[idx])  # logits, no double softmax
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss) * len(idx)
            cnt += len(idx)
        model.eval()
        with torch.no_grad():
            vout = model(xv, mv)
            vloss = float(F.cross_entropy(vout["logits"], yv))
            vacc = float((vout["logits"].argmax(1) == yv).float().mean())
        hist.append({"epoch": ep, "train_loss": tot / cnt, "val_loss": vloss, "val_acc": vacc})
        if vloss < best["loss"] - 1e-5:
            best = {"loss": vloss, "epoch": ep, "state": {k: v.detach().clone() for k, v in model.state_dict().items()}}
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
        "history": hist,
        "train_time_s": time.perf_counter() - t0,
        "n_params": int(sum(p.numel() for p in model.parameters())),
    }


@torch.no_grad()
def score_bag(model: MILSelector, x_std: np.ndarray) -> np.ndarray:
    """Pre-softmax scalar scores for ONE bag (N,D) -> (N,). Eval mode, FP32 CPU."""
    model.eval()
    s, _ = model.scores(torch.from_numpy(x_std.astype(np.float32))[None])
    return s[0].numpy().astype(np.float64)
