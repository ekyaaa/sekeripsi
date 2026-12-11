#!/usr/bin/env python3
"""Frozen-embedding heads (Mode A): train-only standardization + multinomial logistic regression.

B0 head: fit on full-utterance embeddings. Shared B1 head (used by B1..B7, B_uniform): fit on the
uniform MEAN of all chunk embeddings, weights different from B0, frozen for every subset.
L2 strength is selected on inner-validation Macro-F1, then refit on the whole outer-train set.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import torch
from torch.nn import functional as F

from metrics import macro_f1

L2_GRID = (1e-4, 1e-3, 1e-2, 1e-1)


@dataclass
class Head:
    mean: np.ndarray
    std: np.ndarray
    W: np.ndarray  # (D,C)
    b: np.ndarray  # (C,)
    l2: float

    def logits(self, x: np.ndarray) -> np.ndarray:
        z = ((x - self.mean) / self.std).astype(np.float32)
        return z @ self.W + self.b

    def predict(self, x: np.ndarray) -> np.ndarray:
        return np.argmax(self.logits(x), axis=1)


def _fit_once(x: np.ndarray, y: np.ndarray, n_classes: int, l2: float, mean=None, std=None) -> Head:
    if mean is None:
        mean = x.mean(axis=0)
        std = x.std(axis=0)
        std = np.where(std < 1e-6, 1.0, std)
    z = torch.from_numpy(((x - mean) / std).astype(np.float32))
    yt = torch.from_numpy(y.astype(np.int64))
    W = torch.zeros(x.shape[1], n_classes, requires_grad=True)
    b = torch.zeros(n_classes, requires_grad=True)
    opt = torch.optim.LBFGS([W, b], lr=1.0, max_iter=200, history_size=20, line_search_fn="strong_wolfe",
                            tolerance_grad=1e-6, tolerance_change=1e-9)

    def closure():
        opt.zero_grad()
        loss = F.cross_entropy(z @ W + b, yt) + 0.5 * l2 * (W * W).sum()
        loss.backward()
        return loss

    opt.step(closure)
    return Head(mean.astype(np.float32), std.astype(np.float32), W.detach().numpy(), b.detach().numpy(), l2)


def fit_head(
    x_tr: np.ndarray, y_tr: np.ndarray, x_val: np.ndarray, y_val: np.ndarray, n_classes: int,
    x_full: np.ndarray, y_full: np.ndarray, seed: int = 0,
) -> tuple[Head, dict[str, Any]]:
    """Choose L2 on inner (x_tr -> x_val) Macro-F1, then refit on x_full (= outer train)."""
    torch.manual_seed(seed)
    grid = {}
    for l2 in L2_GRID:
        h = _fit_once(x_tr, y_tr, n_classes, l2)
        grid[l2] = macro_f1(y_val, h.predict(x_val), n_classes)
    best_l2 = max(grid, key=lambda k: (grid[k], -k))  # ties -> smaller l2
    head = _fit_once(x_full, y_full, n_classes, best_l2)
    return head, {"inner_val_macro_f1": {str(k): v for k, v in grid.items()}, "l2": best_l2}
