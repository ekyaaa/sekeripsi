#!/usr/bin/env python3
"""Dataset indexing, locked speaker splits and holdout guard (Phase 6A).

Split assignment reproduces ``workload_builder.build_real_dev_workload`` exactly
(Phase 5B, seed 20261211): speakers sorted -> ``random.Random(seed).shuffle`` ->
CREMA-D ``index % 5`` (folds 0,1,2 development; 3,4 locked holdout); Emo-DB first two
shuffled speakers holdout, remaining eight development.

Holdout records are never opened: ``load_audio`` raises ``HoldoutAccessError`` and the
indexer only calls ``stat`` (file size) on them, never ``open``.
"""

from __future__ import annotations

import csv
import random
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from common import EXCLUSION_CSV, SAMPLE_RATE, SPLIT_SEED, sha256_file, sha256_obj, stable_int

CREMAD_CLASSES = ["ANG", "DIS", "FEA", "HAP", "NEU", "SAD"]
# Emo-DB letter codes (German): W=Aerger/anger, L=Langeweile/boredom, E=Ekel/disgust,
# A=Angst/fear, F=Freude/happiness, T=Trauer/sadness, N=neutral
EMODB_LETTER = {"W": "ANG", "L": "BOR", "E": "DIS", "A": "FEA", "F": "HAP", "T": "SAD", "N": "NEU"}
EMODB_CLASSES = ["ANG", "BOR", "DIS", "FEA", "HAP", "NEU", "SAD"]


class HoldoutAccessError(RuntimeError):
    """Raised on any attempt to read the content of a locked holdout/excluded record."""


@dataclass
class UttRecord:
    dataset: str
    utt_id: str
    speaker: str
    label: str
    role: str  # "dev" | "holdout" | "excluded"
    fold: int  # CREMA-D speaker fold 0..4; Emo-DB -1
    file_size: int
    path: str = field(default="", repr=False)  # private, never serialised
    n_samples: int | None = None  # only for dev
    file_sha256: str | None = None  # only for dev
    exclusion_reason: str = ""

    def public_row(self) -> dict[str, Any]:
        import hashlib

        return {
            "dataset": self.dataset,
            "utt_id": self.utt_id,
            "speaker_anon": f"{self.dataset}_spk_{hashlib.sha256(self.speaker.encode()).hexdigest()[:8]}",
            "label": self.label,
            "role": self.role,
            "fold": self.fold,
            "n_samples": self.n_samples if self.n_samples is not None else "",
            "file_size": self.file_size,
            "file_sha256": self.file_sha256 or "",
            "exclusion_reason": self.exclusion_reason,
        }


def load_exclusions(csv_path: Path = EXCLUSION_CSV) -> dict[str, str]:
    out: dict[str, str] = {}
    with Path(csv_path).open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name = (row.get("file") or row.get("filename") or "").strip()
            if name:
                out[name] = (row.get("reason") or "").strip()
    return out


# ---------------------------------------------------------------- split primitives


def shuffled_speakers(speakers: list[str], seed: int = SPLIT_SEED) -> list[str]:
    spk = sorted(set(speakers))
    random.Random(seed).shuffle(spk)
    return spk


def cremad_speaker_folds(speakers: list[str], seed: int = SPLIT_SEED) -> dict[str, int]:
    return {s: i % 5 for i, s in enumerate(shuffled_speakers(speakers, seed))}


def emodb_holdout_speakers(speakers: list[str], seed: int = SPLIT_SEED) -> tuple[set[str], set[str]]:
    sh = shuffled_speakers(speakers, seed)
    return set(sh[:2]), set(sh[2:])


def parse_cremad(name: str) -> tuple[str, str]:
    stem = Path(name).stem
    parts = stem.split("_")
    if len(parts) < 4 or parts[2] not in CREMAD_CLASSES:
        raise ValueError(f"unparseable CREMA-D filename: {name}")
    return parts[0], parts[2]


def parse_emodb(name: str) -> tuple[str, str]:
    stem = Path(name).stem
    if len(stem) < 7 or stem[-2] not in EMODB_LETTER:
        raise ValueError(f"unparseable Emo-DB filename: {name}")
    return stem[:2], EMODB_LETTER[stem[-2]]


def _wav_samples_header(path: Path) -> tuple[int, int, int, int]:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes(), wf.getframerate(), wf.getnchannels(), wf.getsampwidth()


def index_cremad(root: Path, exclusion_csv: Path = EXCLUSION_CSV, seed: int = SPLIT_SEED) -> list[UttRecord]:
    """Index CREMA-D. Dev files are opened for header + SHA-256; holdout files only ``stat``-ed."""
    exclusions = load_exclusions(exclusion_csv)
    files = sorted(Path(root).rglob("*.wav"))
    parsed = []
    for p in files:
        spk, lab = parse_cremad(p.name)
        parsed.append((p, spk, lab))
    # Phase 5B computed the speaker universe from non-excluded, valid-format files; all 91 actors
    # keep >=75 clips after exclusion, so the universe equals the filename-derived set. Assert it.
    kept_spk = [s for p, s, _ in parsed if p.name not in exclusions]
    all_spk = [s for _, s, _ in parsed]
    if set(kept_spk) != set(all_spk):
        raise RuntimeError("speaker universe changed by exclusions; split would deviate from Phase 5B")
    spk_fold = cremad_speaker_folds(kept_spk, seed)
    records: list[UttRecord] = []
    for p, spk, lab in parsed:
        fold = spk_fold[spk]
        size = p.stat().st_size
        if p.name in exclusions:
            records.append(UttRecord("CREMA-D", p.stem, spk, lab, "excluded", fold, size, str(p),
                                     exclusion_reason=exclusions[p.name]))
            continue
        if fold in (3, 4):
            records.append(UttRecord("CREMA-D", p.stem, spk, lab, "holdout", fold, size, str(p)))
            continue
        n, sr, ch, sw = _wav_samples_header(p)
        if sr != SAMPLE_RATE or ch != 1 or sw != 2 or n <= 0:
            raise RuntimeError(f"unexpected WAV format in dev file {p.name}: sr={sr} ch={ch} sw={sw} n={n}")
        records.append(UttRecord("CREMA-D", p.stem, spk, lab, "dev", fold, size, str(p), n, sha256_file(p)))
    return records


def index_emodb(root: Path, seed: int = SPLIT_SEED) -> list[UttRecord]:
    files = sorted(Path(root).rglob("*.wav"))
    parsed = [(p, *parse_emodb(p.name)) for p in files]
    speakers = [s for _, s, _ in parsed]
    holdout, dev = emodb_holdout_speakers(speakers, seed)
    records: list[UttRecord] = []
    for p, spk, lab in parsed:
        size = p.stat().st_size
        if spk in holdout:
            records.append(UttRecord("Emo-DB", p.stem, spk, lab, "holdout", -1, size, str(p)))
            continue
        n, sr, ch, sw = _wav_samples_header(p)
        if sr != SAMPLE_RATE or ch != 1 or sw != 2 or n <= 0:
            raise RuntimeError(f"unexpected WAV format in dev file {p.name}: sr={sr} ch={ch} sw={sw} n={n}")
        records.append(UttRecord("Emo-DB", p.stem, spk, lab, "dev", -1, size, str(p), n, sha256_file(p)))
    return records


def dev_records(records: list[UttRecord]) -> list[UttRecord]:
    return [r for r in records if r.role == "dev"]


def load_audio(rec: UttRecord) -> np.ndarray:
    """float32 [-1,1) mono 16 kHz waveform of a DEV record. Holdout/excluded raise."""
    if rec.role != "dev":
        raise HoldoutAccessError(f"refusing to read {rec.role} record {rec.dataset}:{rec.utt_id}")
    with wave.open(rec.path, "rb") as wf:
        if wf.getframerate() != SAMPLE_RATE or wf.getnchannels() != 1 or wf.getsampwidth() != 2:
            raise ValueError(f"bad WAV format {rec.utt_id}")
        pcm = wf.readframes(wf.getnframes())
    arr = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    if arr.size != rec.n_samples:
        raise ValueError(f"sample count mismatch for {rec.utt_id}")
    if not np.all(np.isfinite(arr)) or float(np.max(np.abs(arr))) == 0.0:
        raise ValueError(f"silent/non-finite waveform {rec.utt_id}")
    return arr


# ---------------------------------------------------------------- outer / inner folds


def outer_folds(records: list[UttRecord]) -> list[dict[str, Any]]:
    """Development outer folds. CREMA-D: 3 speaker folds (0,1,2). Emo-DB: LOSO over dev speakers."""
    dev = dev_records(records)
    ds = dev[0].dataset
    folds: list[dict[str, Any]] = []
    if ds == "CREMA-D":
        for f in (0, 1, 2):
            test = sorted({r.speaker for r in dev if r.fold == f})
            train = sorted({r.speaker for r in dev if r.fold != f})
            folds.append({"outer_id": f"cremad_f{f}", "test_speakers": test, "train_speakers": train})
    else:
        spk = sorted({r.speaker for r in dev})
        for s in spk:
            folds.append({"outer_id": f"emodb_loso_{s}", "test_speakers": [s],
                          "train_speakers": [x for x in spk if x != s]})
    for fd in folds:
        n_val = max(1, round(0.25 * len(fd["train_speakers"]))) if ds == "Emo-DB" else max(
            1, round(0.2 * len(fd["train_speakers"]))
        )
        sp = sorted(fd["train_speakers"])
        random.Random(stable_int(SPLIT_SEED, "inner", fd["outer_id"])).shuffle(sp)
        fd["inner_val_speakers"] = sorted(sp[:n_val])
        fd["inner_train_speakers"] = sorted(sp[n_val:])
        assert not set(fd["test_speakers"]) & set(fd["train_speakers"])
        assert not set(fd["inner_val_speakers"]) & set(fd["inner_train_speakers"])
    return folds


def split_manifest(records_by_ds: dict[str, list[UttRecord]]) -> dict[str, Any]:
    """Anonymised, hashable manifest used for the freeze (no private paths)."""
    rows = []
    for ds, recs in sorted(records_by_ds.items()):
        for r in sorted(recs, key=lambda x: x.utt_id):
            rows.append(r.public_row())
    return {"seed": SPLIT_SEED, "rows": rows, "manifest_sha256": sha256_obj(rows)}


def guard_disjoint(records: list[UttRecord]) -> dict[str, Any]:
    """Speaker-disjointness proof between dev and holdout (fail-closed)."""
    dev_s = {r.speaker for r in records if r.role == "dev"}
    ho_s = {r.speaker for r in records if r.role == "holdout"}
    inter = dev_s & ho_s
    if inter:
        raise RuntimeError(f"BLOCKED_SPLIT: speakers in both dev and holdout: {sorted(inter)}")
    return {"dev_speakers": len(dev_s), "holdout_speakers": len(ho_s), "intersection": 0}
