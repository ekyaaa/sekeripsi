#!/usr/bin/env python3
"""Deterministic chunk selectors B2/B3/B4/B5/B5-bottom/B7/B_uniform (numpy only, no backbone).

Every selector returns exactly K UNIQUE valid indices in chronological order. Ranking ties:
score descending, index ascending. N=1 and K=N bypass ranking (explicit ``bypass`` label).
"""

from __future__ import annotations

import random
from typing import Any

import numpy as np

import bag_budget as bb
from common import stable_int

METHODS = ("B2", "B3", "B4", "B5", "B5_bottom", "B7", "B_uniform")


def _check_scores(scores: np.ndarray) -> None:
    if scores.ndim != 1 or scores.size == 0:
        raise ValueError("empty or non-1D score vector")
    if not np.all(np.isfinite(scores)):
        raise ValueError("non-finite score")


def bypass_label(n: int, k: int) -> str:
    if n == 1:
        return "N1"
    if k == n:
        return "K_eq_N"
    return ""


def select_random(n: int, k: int, seed: int, fold: str, utt_id: str) -> list[int]:
    """Uniform subset without replacement, deterministic per (seed, fold, utterance)."""
    if not 1 <= k <= n:
        raise ValueError("K out of range")
    rng = random.Random(stable_int(seed, fold, utt_id, "B2"))
    return sorted(rng.sample(range(n), k))


def select_rms(chunk_rms: np.ndarray, k: int) -> list[int]:
    _check_scores(chunk_rms)
    return bb.topk([float(v) for v in chunk_rms], k)


def select_topk(scores: np.ndarray, k: int) -> list[int]:
    _check_scores(scores)
    return bb.topk([float(v) for v in scores], k)


def select_bottom(scores: np.ndarray, k: int) -> list[int]:
    _check_scores(scores)
    return bb.bottom_k([float(v) for v in scores], k)


def select_contiguous(scores: np.ndarray, k: int) -> list[int]:
    _check_scores(scores)
    return bb.contiguous_best([float(v) for v in scores], k)


def select_uniform(n: int, k: int) -> list[int]:
    return bb.uniform_k(n, k)


def select_cluster(x_std: np.ndarray, k: int, seed: int, utt_id: str) -> tuple[list[int], dict[str, Any]]:
    """B4: label-free K-means adaptation on standardized light features of ONE bag.

    Farthest-first init (first centre drawn from a per-utterance seeded RNG), <=15 Lloyd
    iterations, empty clusters re-seeded with the farthest point; one representative
    (member nearest to its centroid, lower index on ties) per cluster. If fewer than K unique
    representatives result (degenerate/duplicate points) the remainder is filled with the
    point farthest from the selection (deterministic) and ``fallback`` counts the fills.
    """
    n = x_std.shape[0]
    if not 1 <= k <= n:
        raise ValueError("K out of range")
    if not np.all(np.isfinite(x_std)):
        raise ValueError("non-finite features")
    rng = np.random.default_rng(stable_int(seed, utt_id, "B4"))
    x = x_std.astype(np.float64)
    first = int(rng.integers(0, n))
    centers = [first]
    d = np.sum((x - x[first]) ** 2, axis=1)
    while len(centers) < k:
        d_masked = d.copy()
        d_masked[centers] = -1.0
        nxt = int(np.argmax(d_masked))  # argmax ties -> lowest index
        centers.append(nxt)
        d = np.minimum(d, np.sum((x - x[nxt]) ** 2, axis=1))
    cent = x[centers].copy()
    assign = np.zeros(n, dtype=np.int64)
    for _ in range(15):
        dist = ((x[:, None, :] - cent[None, :, :]) ** 2).sum(axis=2)  # (n,k)
        new_assign = np.argmin(dist, axis=1)
        for c in range(k):
            if not np.any(new_assign == c):  # empty cluster -> take farthest point of its centroid owner
                far = int(np.argmax(dist[np.arange(n), new_assign]))
                new_assign[far] = c
        changed = bool(np.any(new_assign != assign))
        assign = new_assign
        for c in range(k):
            if np.any(assign == c):
                cent[c] = x[assign == c].mean(axis=0)
        if not changed:
            break
    sel: list[int] = []
    for c in range(k):
        members = np.flatnonzero(assign == c)
        if members.size == 0:
            continue
        dm = ((x[members] - cent[c]) ** 2).sum(axis=1)
        best = int(members[int(np.argmin(dm))])
        if best not in sel:
            sel.append(best)
    fallback = 0
    while len(sel) < k:
        rest = [i for i in range(n) if i not in sel]
        dist_sel = np.array([min(((x[i] - x[j]) ** 2).sum() for j in sel) for i in rest])
        sel.append(rest[int(np.argmax(dist_sel))])
        fallback += 1
    return sorted(sel), {"fallback_fills": fallback}


def select(
    method: str,
    *,
    n: int,
    k: int,
    scores: np.ndarray | None = None,
    chunk_rms: np.ndarray | None = None,
    x_std: np.ndarray | None = None,
    seed: int = 0,
    fold: str = "",
    utt_id: str = "",
) -> tuple[list[int], dict[str, Any]]:
    """Dispatch. Returns (indices, info). ``info['bypass']`` set for N=1 / K=N."""
    if not 1 <= k <= n:
        raise ValueError(f"K={k} out of range for N={n}")
    byp = bypass_label(n, k)
    if byp:
        return list(range(n)), {"bypass": byp, "fallback_fills": 0}
    info: dict[str, Any] = {"bypass": "", "fallback_fills": 0}
    if method == "B2":
        idx = select_random(n, k, seed, fold, utt_id)
    elif method == "B3":
        assert chunk_rms is not None
        idx = select_rms(chunk_rms, k)
    elif method == "B4":
        assert x_std is not None
        idx, extra = select_cluster(x_std, k, seed, utt_id)
        info.update(extra)
    elif method == "B5":
        assert scores is not None
        idx = select_topk(scores, k)
    elif method == "B5_bottom":
        assert scores is not None
        idx = select_bottom(scores, k)
    elif method == "B7":
        assert scores is not None
        idx = select_contiguous(scores, k)
    elif method == "B_uniform":
        idx = select_uniform(n, k)
    else:
        raise ValueError(f"unknown selector {method}")
    if len(idx) != k or len(set(idx)) != k or idx != sorted(idx) or not all(0 <= i < n for i in idx):
        raise AssertionError(f"selector {method} violated K-unique-chronological contract: {idx}")
    return idx, info
