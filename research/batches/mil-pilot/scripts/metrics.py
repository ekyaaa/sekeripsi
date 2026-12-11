#!/usr/bin/env python3
"""Metrics: Macro-F1 (primary), UAR, accuracy, per-class PRF, confusion, speaker-cluster bootstrap."""

from __future__ import annotations

import itertools
from typing import Any

import numpy as np


def confusion(y_true: np.ndarray, y_pred: np.ndarray, n_classes: int) -> np.ndarray:
    idx = np.asarray(y_true, dtype=np.int64) * n_classes + np.asarray(y_pred, dtype=np.int64)
    return np.bincount(idx, minlength=n_classes * n_classes).reshape(n_classes, n_classes).astype(np.int64)


def prf_from_confusion(c: np.ndarray) -> dict[str, np.ndarray]:
    tp = np.diag(c).astype(np.float64)
    support = c.sum(axis=1).astype(np.float64)
    pred = c.sum(axis=0).astype(np.float64)
    rec = np.divide(tp, support, out=np.zeros_like(tp), where=support > 0)
    prec = np.divide(tp, pred, out=np.zeros_like(tp), where=pred > 0)
    f1 = np.divide(2 * prec * rec, prec + rec, out=np.zeros_like(tp), where=(prec + rec) > 0)
    return {"precision": prec, "recall": rec, "f1": f1, "support": support}


def summary_from_confusion(c: np.ndarray) -> dict[str, float]:
    """Macro-F1 and UAR over classes WITH support in y_true (unsupported classes are not averaged)."""
    m = prf_from_confusion(c)
    sup = m["support"] > 0
    total = float(c.sum())
    return {
        "macro_f1": float(m["f1"][sup].mean()) if sup.any() else float("nan"),
        "uar": float(m["recall"][sup].mean()) if sup.any() else float("nan"),
        "accuracy": float(np.trace(c) / total) if total else float("nan"),
        "n": int(total),
        "n_classes_with_support": int(sup.sum()),
    }


def macro_f1(y_true: np.ndarray, y_pred: np.ndarray, n_classes: int) -> float:
    return summary_from_confusion(confusion(y_true, y_pred, n_classes))["macro_f1"]


def speaker_bootstrap_delta(
    speakers: np.ndarray,
    y_true: np.ndarray,
    pred_a: np.ndarray,
    pred_b: np.ndarray,
    n_classes: int,
    n_boot: int = 1000,
    seed: int = 20261211,
    metric: str = "macro_f1",
) -> dict[str, float]:
    """Paired speaker-cluster bootstrap of metric(A) - metric(B).

    ``pred_a``/``pred_b`` are (S, n) prediction matrices (S seeds, S may be 1); the metric is
    averaged over seeds inside every resample (seeds are NOT independent samples). CIs are
    conditional on the trained models (training variance is not captured).
    """
    spk = np.asarray(speakers)
    uniq = np.unique(spk)
    idx_by = {s: np.flatnonzero(spk == s) for s in uniq}
    rng = np.random.default_rng(seed)

    def metric_of(preds: np.ndarray, idx: np.ndarray) -> float:
        vals = [summary_from_confusion(confusion(y_true[idx], p[idx], n_classes))[metric] for p in preds]
        return float(np.mean(vals))

    all_idx = np.arange(len(spk))
    point = metric_of(pred_a, all_idx) - metric_of(pred_b, all_idx)
    deltas = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([idx_by[s] for s in pick])
        deltas[b] = metric_of(pred_a, idx) - metric_of(pred_b, idx)
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return {"delta": point, "ci95_lo": float(lo), "ci95_hi": float(hi), "n_speakers": int(len(uniq)),
            "n_boot": n_boot}


def exact_signflip_p(per_speaker_delta: np.ndarray) -> dict[str, Any]:
    """Exact two-sided sign-flip test over G speakers (2^G assignments; G=8 -> 256)."""
    d = np.asarray(per_speaker_delta, dtype=np.float64)
    g = len(d)
    obs = abs(d.mean())
    cnt = 0
    tot = 0
    for signs in itertools.product((1.0, -1.0), repeat=g):
        tot += 1
        if abs(float(np.dot(signs, d)) / g) >= obs - 1e-15:
            cnt += 1
    return {"p_two_sided": cnt / tot, "n_assignments": tot, "mean_delta": float(d.mean()), "G": g}
