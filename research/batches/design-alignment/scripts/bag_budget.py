#!/usr/bin/env python3
"""Reference bag/budget contract for the PROPOSED SER pilot (integer samples only).

Pure-stdlib. Defines chunk geometry, budget K, deterministic selectors and
duration accounting. Not a training or model script.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

SAMPLE_RATE = 16_000


def s_to_samples(seconds: float, sr: int = SAMPLE_RATE) -> int:
    """Round a duration to an integer number of samples (half away from zero)."""
    if seconds <= 0:
        raise ValueError("duration must be positive")
    return int(seconds * sr + 0.5)


def _ceil_div(a: int, b: int) -> int:
    return -(-a // b)


@dataclass(frozen=True)
class Chunk:
    index: int
    start: int
    valid_len: int  # samples of real audio; remainder up to w is zero padding


def make_chunks(length: int, w: int, h: int) -> list[Chunk]:
    """N = 1 if L <= w else 1 + ceil((L - w) / h). Tail is kept (no silent drop)."""
    if length <= 0:
        raise ValueError("length must be positive")
    if w <= 0 or h <= 0 or h > w:
        raise ValueError("require 0 < h <= w")
    if length <= w:
        return [Chunk(0, 0, length)]
    n = 1 + _ceil_div(length - w, h)
    chunks = []
    for j in range(n):
        start = j * h
        chunks.append(Chunk(j, start, min(w, length - start)))
    return chunks


def budget_k(n: int, r: float) -> int:
    """K = min(N, max(1, ceil(r * N))). Uses exact rational for common r."""
    if n < 1:
        raise ValueError("N must be >= 1")
    if not (0.0 < r <= 1.0):
        raise ValueError("r must be in (0, 1]")
    k = ceil(round(r * n, 9))
    return min(n, max(1, k))


def stratum(n: int, k: int) -> str:
    """Pre-test stratum from (N, K) only, never from selector outcome."""
    if n == 1:
        return "N1"
    if k == n:
        return "K_eq_N"
    if k == 1:
        return "K1_lt_N"
    return "eligible_1_lt_K_lt_N"


def topk(scores: list[float], k: int, valid: list[bool] | None = None) -> list[int]:
    """Top-K by score desc, tie-break lower index first, padding never selected.
    Returned indices are chronological."""
    n = len(scores)
    valid = valid or [True] * n
    cand = [i for i in range(n) if valid[i]]
    if not 1 <= k <= len(cand):
        raise ValueError("K out of range for valid instances")
    for s in scores:
        if s != s or s in (float("inf"), float("-inf")):
            raise ValueError("non-finite score")
    order = sorted(cand, key=lambda i: (-scores[i], i))
    return sorted(order[:k])


def bottom_k(scores: list[float], k: int) -> list[int]:
    order = sorted(range(len(scores)), key=lambda i: (scores[i], i))
    return sorted(order[:k])


def contiguous_best(scores: list[float], k: int) -> list[int]:
    """Same-scorer contiguous constraint: window of K consecutive indices with the
    max score sum; ties resolved to the earliest start."""
    n = len(scores)
    if not 1 <= k <= n:
        raise ValueError("K out of range")
    best_s, best_sum = 0, sum(scores[:k])
    cur = best_sum
    for s in range(1, n - k + 1):
        cur += scores[s + k - 1] - scores[s - 1]
        if cur > best_sum + 1e-12:
            best_s, best_sum = s, cur
    return list(range(best_s, best_s + k))


def uniform_k(n: int, k: int) -> list[int]:
    """Deterministic evenly spaced indices: floor((2j+1)*N / (2K)), j=0..K-1."""
    if not 1 <= k <= n:
        raise ValueError("K out of range")
    return [((2 * j + 1) * n) // (2 * k) for j in range(k)]


def is_contiguous(idx: list[int]) -> bool:
    s = sorted(idx)
    return all(b - a == 1 for a, b in zip(s, s[1:]))


def duration_accounting(chunks: list[Chunk], sel: list[int], w: int) -> dict:
    """Valid samples, padded samples, and union of selected audio intervals."""
    picked = [chunks[i] for i in sel]
    valid = sum(c.valid_len for c in picked)
    padded = len(picked) * w
    ivs = sorted((c.start, c.start + c.valid_len) for c in picked)
    union, cur_s, cur_e = 0, None, None
    for a, b in ivs:
        if cur_e is None or a > cur_e:
            if cur_e is not None:
                union += cur_e - cur_s
            cur_s, cur_e = a, b
        else:
            cur_e = max(cur_e, b)
    if cur_e is not None:
        union += cur_e - cur_s
    return {
        "items": len(picked),
        "valid_samples": valid,
        "padded_samples": padded,
        "unique_samples": union,
    }


def valid_budget_bounds(chunks: list[Chunk], k: int) -> tuple[int, int]:
    """(min, max) total valid samples achievable by ANY K-subset.
    Bounds from actual chunk lengths, not an estimate of what a selector picks."""
    lens = sorted(c.valid_len for c in chunks)
    return sum(lens[:k]), sum(lens[-k:])
