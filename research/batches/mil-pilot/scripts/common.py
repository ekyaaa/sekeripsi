#!/usr/bin/env python3
"""Shared helpers for the Phase 6 MIL pilot (paths, hashing, deterministic seeds).

No private path, IP or credential is ever written into repo artefacts; the private
working directory is resolved from ``MIL_PILOT_PRIVATE_DIR`` (default: ``~/ser-pilot-private``).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
PILOT_DIR = SCRIPTS_DIR.parent
REPO_ROOT = PILOT_DIR.parents[2]

# Reuse (never copy) the Phase 4B contract and the Phase 5B harness modules.
_DESIGN = REPO_ROOT / "research" / "batches" / "design-alignment" / "scripts"
_SMOKE = REPO_ROOT / "research" / "batches" / "technical-smoke-test" / "scripts"
for _p in (_DESIGN, _SMOKE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

SPLIT_SEED = 20261211
SAMPLE_RATE = 16_000
EXCLUSION_CSV = REPO_ROOT / "research" / "batches" / "design-alignment" / "crema-d-exclusion-manifest.csv"

CHECKPOINT_SHA256 = "be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4"
CHECKPOINT_REVISION = "6c303ba987b86b93193de93e34bb2b077a6bedc4"
CONFIG_YAML_SHA256 = "f4fa0eb82cc78bfebb43c56d68791afb01788085a18897d20999af7bc45d51d3"
TOKENS_SHA256 = "866121e470057b847d7a50e9923509141fb2924392f53385a186482a1ec0fb7f"


def private_dir() -> Path:
    base = os.environ.get("MIL_PILOT_PRIVATE_DIR") or str(Path.home() / "ser-pilot-private")
    p = Path(base)
    p.mkdir(parents=True, exist_ok=True)
    return p


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def sha256_obj(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def stable_int(*parts: Any, bits: int = 32) -> int:
    """Deterministic integer from arbitrary parts (independent of PYTHONHASHSEED)."""
    h = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    return int.from_bytes(h[: bits // 8], "little")


def git_head() -> str:
    import subprocess

    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return os.environ.get("MIL_PILOT_GIT_HEAD", "unknown")


def write_json(path: Path, obj: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
