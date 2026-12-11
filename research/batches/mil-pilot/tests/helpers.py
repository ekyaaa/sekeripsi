"""Shared test helpers: synthetic WAV datasets (garbage content for holdout files to prove they are never opened)."""

from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import common  # noqa: E402,F401  (adds design-alignment + smoke-test script dirs to sys.path)
from dataio import cremad_speaker_folds, emodb_holdout_speakers  # noqa: E402


def write_wav(path: Path, n: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    x = (0.2 * rng.standard_normal(n)).clip(-0.99, 0.99)
    pcm = (x * 32767).astype(np.int16).tobytes()
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm)


def make_cremad(root: Path, n_speakers: int = 91, per_speaker: int = 2, valid_holdout: bool = False) -> list[str]:
    root.mkdir(parents=True, exist_ok=True)
    spk = [str(1001 + i) for i in range(n_speakers)]
    fold = cremad_speaker_folds(spk)
    emos = ["ANG", "DIS", "FEA", "HAP", "NEU", "SAD"]
    for i, s in enumerate(spk):
        for j in range(per_speaker):
            name = f"{s}_IEO_{emos[(i + j) % 6]}_XX.wav"
            if fold[s] in (3, 4) and not valid_holdout:  # holdout: garbage bytes -> any open() would fail
                (root / name).write_bytes(b"NOT A WAV FILE " * 20)
            else:
                write_wav(root / name, 16000 + 800 * ((i + j) % 5) + 7 * j, seed=i * 10 + j)
    return spk


def make_emodb(root: Path, n_speakers: int = 10, per_speaker: int = 4, valid_holdout: bool = False) -> list[str]:
    root.mkdir(parents=True, exist_ok=True)
    spk = [f"{3 + i:02d}" for i in range(n_speakers)]
    holdout, _ = emodb_holdout_speakers(spk)
    letters = "WLEAFTN"
    for i, s in enumerate(spk):
        for j in range(per_speaker):
            name = f"{s}a{j + 1:02d}{letters[(i + j) % 7]}a.wav"
            if s in holdout and not valid_holdout:
                (root / name).write_bytes(b"NOT A WAV FILE " * 20)
            else:
                write_wav(root / name, 24000 + 1000 * j, seed=i * 10 + j)
    return spk
