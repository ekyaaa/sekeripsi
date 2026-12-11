#!/usr/bin/env python3
"""Bag geometry for the pilot: Phase 4B contract + explicit, uniform minimum-input policy.

``bag_budget.py`` (reused, unmodified) fixes N, tail and K. The backbone CNN has a real minimum
input (see ``backbone-probe.json``); every chunk whose valid length is below ``min_input`` is
zero-padded LOCALLY on the right to exactly ``min_input`` samples. The same processed chunk is
used by features, B1, and every selector, so no selector is advantaged. ``valid_len`` (real audio)
and ``proc_len`` (samples actually fed to the backbone) are both recorded.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import bag_budget as bb


@dataclass(frozen=True)
class Geometry:
    w_c: float = 1.0
    overlap: float = 0.0
    min_input: int = 400  # frozen from backbone-probe.json; asserted by tests

    @property
    def w(self) -> int:
        return bb.s_to_samples(self.w_c)

    @property
    def h(self) -> int:
        return int(self.w * (1.0 - self.overlap))

    def key(self) -> str:
        return f"w{self.w_c:g}_ov{self.overlap:g}_min{self.min_input}"


@dataclass
class Bag:
    chunks: list  # list[bb.Chunk]
    waves: list  # processed float32 chunk waveforms (len == proc_len)
    proc_len: np.ndarray  # (N,) samples actually fed to backbone
    valid_len: np.ndarray  # (N,)

    @property
    def n(self) -> int:
        return len(self.chunks)


def build_bag(wav: np.ndarray, geom: Geometry) -> Bag:
    if wav.ndim != 1 or wav.size == 0:
        raise ValueError("waveform must be non-empty 1D")
    if not np.all(np.isfinite(wav)):
        raise ValueError("non-finite waveform")
    chunks = bb.make_chunks(int(wav.size), geom.w, geom.h)
    waves, proc, valid = [], [], []
    for c in chunks:
        seg = np.ascontiguousarray(wav[c.start : c.start + c.valid_len], dtype=np.float32)
        if seg.size < geom.min_input:
            padded = np.zeros(geom.min_input, dtype=np.float32)
            padded[: seg.size] = seg
            seg = padded
        waves.append(seg)
        proc.append(seg.size)
        valid.append(c.valid_len)
    return Bag(chunks, waves, np.asarray(proc, dtype=np.int64), np.asarray(valid, dtype=np.int64))


def n_chunks(length: int, geom: Geometry) -> int:
    return len(bb.make_chunks(length, geom.w, geom.h))


def budget(n: int, r: float) -> int:
    return bb.budget_k(n, r)


def stratum(n: int, k: int) -> str:
    return bb.stratum(n, k)
