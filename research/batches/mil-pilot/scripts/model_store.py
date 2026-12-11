#!/usr/bin/env python3
"""Private persistence of trained heads / selectors (per outer fold) for the uncached CPU benchmark."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch

from common import sha256_file
from heads import Head
from mil_model import MILConfig, MILSelector, Scaler


def _head_to_t(h: Head) -> dict[str, torch.Tensor]:
    return {k: torch.from_numpy(np.ascontiguousarray(getattr(h, k))) for k in ("mean", "std", "W", "b")} | {
        "l2": torch.tensor(h.l2)
    }


def save_fold_heads(d: Path, outer_id: str, head0: Head, head1: Head) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{outer_id}_heads.pt"
    torch.save({"head0": _head_to_t(head0), "head1": _head_to_t(head1)}, p)
    return p


def load_fold_heads(d: Path, outer_id: str) -> tuple[Head, Head]:
    z = torch.load(d / f"{outer_id}_heads.pt", map_location="cpu", weights_only=True)

    def mk(t):
        return Head(t["mean"].numpy(), t["std"].numpy(), t["W"].numpy(), t["b"].numpy(), float(t["l2"]))

    return mk(z["head0"]), mk(z["head1"])


def save_selector(d: Path, outer_id: str, seed: int, model: MILSelector, scaler: Scaler, n_classes: int) -> str:
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{outer_id}_sel{seed}.pt"
    cfg = model.cfg.to_dict()
    torch.save(
        {
            "state": model.state_dict(),
            "scaler_mean": torch.from_numpy(scaler.mean),
            "scaler_std": torch.from_numpy(scaler.std),
            "cfg_numeric": torch.tensor([cfg["d_in"], cfg["d_hidden"], cfg["d_attn"], int(cfg["gated"]), n_classes]),
            "dropout": torch.tensor(cfg["dropout"]),
        },
        p,
    )
    return sha256_file(p)[:16]


def load_selector(d: Path, outer_id: str, seed: int) -> tuple[MILSelector, Scaler]:
    z = torch.load(d / f"{outer_id}_sel{seed}.pt", map_location="cpu", weights_only=True)
    d_in, d_h, d_a, gated, ncls = (int(v) for v in z["cfg_numeric"])
    cfg = MILConfig(d_in=d_in, d_hidden=d_h, d_attn=d_a, gated=bool(gated), dropout=float(z["dropout"]))
    m = MILSelector(cfg, ncls)
    m.load_state_dict(z["state"])
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    return m, Scaler(z["scaler_mean"].numpy(), z["scaler_std"].numpy())
