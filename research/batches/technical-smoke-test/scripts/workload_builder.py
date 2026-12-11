#!/usr/bin/env python3
"""Deterministic synthetic workload and real development-only speech workload builder.

Reuses the Phase 4B reference bag/budget contract (`bag_budget.py`) and enforces
strict development-only speaker splits (`pilot-contract.md` Sec. 7, seed 20261211)
plus CREMA-D exclusion manifest compliance without touching held-out speakers.
"""

from __future__ import annotations

import csv
import hashlib
import os
import random
import sys
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

# Import Phase 4B reference bag_budget contract
REPO_ROOT = Path(__file__).resolve().parents[4]
DESIGN_SCRIPTS_DIR = REPO_ROOT / "research" / "batches" / "design-alignment" / "scripts"
if str(DESIGN_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(DESIGN_SCRIPTS_DIR))

import bag_budget as bb  # noqa: E402


PILOT_SPLIT_SEED = 20261211
SYNTHETIC_DURATIONS_S = [1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0]


@dataclass(frozen=True)
class WorkloadSample:
    sample_id: str
    workload_kind: str  # "synthetic" | "synthetic_edge" | "real_dev_cremad" | "real_dev_emodb"
    dataset: str
    split_role: str  # "synthetic" | "development"
    fold_or_group: str
    speaker_anon: str
    duration_s: float
    num_samples: int
    sample_rate: int
    seed: int | None
    audio_sha256: str
    source_rel_note: str
    audio_path: str | None = None  # Never written to public repo manifests
    signal_kind: str = "waveform"

    def public_manifest_row(self) -> dict[str, Any]:
        """Sanitized metadata row safe for repository commit (no private paths)."""
        return {
            "sample_id": self.sample_id,
            "workload_kind": self.workload_kind,
            "dataset": self.dataset,
            "split_role": self.split_role,
            "fold_or_group": self.fold_or_group,
            "speaker_anon": self.speaker_anon,
            "duration_s": round(self.duration_s, 6),
            "num_samples": self.num_samples,
            "sample_rate": self.sample_rate,
            "seed": self.seed,
            "audio_sha256": self.audio_sha256,
            "signal_kind": self.signal_kind,
            "source_note": self.source_rel_note,
        }


def generate_synthetic_waveform(
    duration_s: float,
    *,
    seed: int,
    sr: int = bb.SAMPLE_RATE,
    num_samples_override: int | None = None,
    mode: str = "chirp_harmonic_noise",
) -> np.ndarray:
    """Generate deterministic non-silent (or explicit edge-case) 16 kHz mono float32 waveform."""
    n = num_samples_override if num_samples_override is not None else bb.s_to_samples(duration_s, sr)
    if n <= 0:
        raise ValueError("num_samples must be positive")
    if mode == "silence":
        return np.zeros(n, dtype=np.float32)
    if mode == "impulse":
        x = np.zeros(n, dtype=np.float32)
        x[n // 2] = 0.5
        return x

    rng = np.random.default_rng(seed)
    t = np.arange(n, dtype=np.float64) / float(sr)
    f0_start = float(rng.uniform(110.0, 220.0))
    f0_end = float(rng.uniform(160.0, 340.0))
    # Linear chirp + 2nd/3rd harmonics + slow amplitude modulation + low noise
    phase = 2.0 * np.pi * (f0_start * t + 0.5 * (f0_end - f0_start) * (t * t) / max(duration_s, 1e-3))
    env = 0.65 + 0.35 * np.sin(2.0 * np.pi * float(rng.uniform(1.5, 4.0)) * t)
    sig = (
        0.55 * np.sin(phase)
        + 0.25 * np.sin(2.0 * phase + 0.3)
        + 0.12 * np.sin(3.0 * phase + 0.7)
    ) * env
    noise = rng.normal(0.0, 0.03, size=n)
    wav = (sig + noise).astype(np.float32)
    peak = float(np.max(np.abs(wav)))
    if peak > 0:
        wav = wav * (0.4 / peak)
    return wav.astype(np.float32)


def sha256_array(wav: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(wav, dtype=np.float32).tobytes()).hexdigest()


def build_synthetic_workload(
    durations_s: list[float] | None = None,
    samples_per_duration: int = 2,
    base_seed: int = 5000,
    include_edge_cases: bool = True,
) -> tuple[list[WorkloadSample], dict[str, np.ndarray]]:
    """Build deterministic synthetic workload + separate edge-case robustness samples."""
    durs = durations_s or list(SYNTHETIC_DURATIONS_S)
    samples: list[WorkloadSample] = []
    audio_map: dict[str, np.ndarray] = {}

    for d_idx, dur in enumerate(durs):
        for v_idx in range(samples_per_duration):
            seed = base_seed + d_idx * 100 + v_idx
            wav = generate_synthetic_waveform(dur, seed=seed)
            sid = f"syn_d{str(dur).replace('.', 'p')}s_v{v_idx}"
            audio_map[sid] = wav
            samples.append(
                WorkloadSample(
                    sample_id=sid,
                    workload_kind="synthetic",
                    dataset="synthetic_technical",
                    split_role="synthetic",
                    fold_or_group="synthetic",
                    speaker_anon="syn_none",
                    duration_s=len(wav) / float(bb.SAMPLE_RATE),
                    num_samples=len(wav),
                    sample_rate=bb.SAMPLE_RATE,
                    seed=seed,
                    audio_sha256=sha256_array(wav),
                    source_rel_note="deterministic_chirp_harmonic_noise",
                    signal_kind="chirp_harmonic_noise",
                )
            )

    if include_edge_cases:
        edge_specs = [
            ("syn_edge_short_0p5s", 0.5, None, "chirp_harmonic_noise", 9001),
            ("syn_edge_tail_2p05s", 2.05, None, "chirp_harmonic_noise", 9002),
            ("syn_edge_silence_2p0s", 2.0, None, "silence", 9003),
            ("syn_edge_impulse_2p0s", 2.0, None, "impulse", 9004),
        ]
        for sid, dur, n_ovr, mode, seed in edge_specs:
            wav = generate_synthetic_waveform(
                dur, seed=seed, num_samples_override=n_ovr, mode=mode
            )
            audio_map[sid] = wav
            samples.append(
                WorkloadSample(
                    sample_id=sid,
                    workload_kind="synthetic_edge",
                    dataset="synthetic_edge_robustness",
                    split_role="synthetic",
                    fold_or_group="edge",
                    speaker_anon="syn_none",
                    duration_s=len(wav) / float(bb.SAMPLE_RATE),
                    num_samples=len(wav),
                    sample_rate=bb.SAMPLE_RATE,
                    seed=seed,
                    audio_sha256=sha256_array(wav),
                    source_rel_note=f"edge_case_{mode}",
                    signal_kind=mode,
                )
            )

    return samples, audio_map


def read_wav_16k_mono_pcm(path: Path) -> tuple[np.ndarray, int, str]:
    """Read 16-bit PCM WAV strictly validating 16 kHz mono, return float32 [-1, 1] and file SHA-256."""
    raw_bytes = path.read_bytes()
    file_sha = hashlib.sha256(raw_bytes).hexdigest()
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        sw = wf.getsampwidth()
        nframes = wf.getnframes()
        if ch != 1 or sr != bb.SAMPLE_RATE or sw != 2 or nframes <= 0:
            raise ValueError(
                f"Invalid WAV format for {path.name}: ch={ch} sr={sr} sw={sw} nframes={nframes}"
            )
        pcm = wf.readframes(nframes)
    arr = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    if float(np.max(np.abs(arr))) == 0.0:
        raise ValueError(f"Silent all-zero WAV rejected: {path.name}")
    return arr, sr, file_sha


def _load_cremad_exclusions(manifest_csv: Path) -> set[str]:
    excluded: set[str] = set()
    if not manifest_csv.exists():
        return excluded
    with manifest_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            fname = row.get("filename") or row.get("file") or ""
            if fname:
                excluded.add(fname.strip())
    return excluded


def build_real_dev_workload(
    *,
    cremad_dir: Path | None,
    emodb_dir: Path | None,
    cremad_exclusion_csv: Path | None = None,
    cremad_target_n: int = 16,
    emodb_target_n: int = 12,
    split_seed: int = PILOT_SPLIT_SEED,
) -> tuple[list[WorkloadSample], dict[str, np.ndarray], dict[str, Any]]:
    """Build stratified real speech development-only subset per pilot-contract Sec. 7.

    Held-out folds/speakers are locked and never loaded into audio_map.
    Returns (samples, audio_map, audit_summary).
    """
    samples: list[WorkloadSample] = []
    audio_map: dict[str, np.ndarray] = {}
    audit: dict[str, Any] = {
        "split_seed": split_seed,
        "cremad": {"available": False},
        "emodb": {"available": False},
    }

    # --- CREMA-D (91 speakers -> 5 speaker folds; folds 0..2 development, 3..4 holdout locked) ---
    if cremad_dir and cremad_dir.exists():
        wav_files = sorted(cremad_dir.rglob("*.wav"))
        exclusions = _load_cremad_exclusions(cremad_exclusion_csv) if cremad_exclusion_csv else set()
        records = []
        excluded_found = []
        silent_detected = []
        sha_to_files: dict[str, list[str]] = {}

        for p in wav_files:
            if p.name in exclusions:
                excluded_found.append(p.name)
                continue
            spk = p.name.split("_")[0]
            try:
                with wave.open(str(p), "rb") as wf:
                    nframes = wf.getnframes()
                    sr = wf.getframerate()
                    ch = wf.getnchannels()
                    sw = wf.getsampwidth()
                if ch != 1 or sr != bb.SAMPLE_RATE or sw != 2 or nframes <= 0:
                    continue
                records.append((p, spk, nframes / float(sr), nframes))
            except Exception:
                continue

        speakers = sorted({r[1] for r in records})
        rng_split = random.Random(split_seed)
        shuffled_spks = list(speakers)
        rng_split.shuffle(shuffled_spks)
        spk_to_fold = {spk: idx % 5 for idx, spk in enumerate(shuffled_spks)}
        dev_spks = {spk for spk, f in spk_to_fold.items() if f in (0, 1, 2)}
        holdout_spks = {spk for spk, f in spk_to_fold.items() if f in (3, 4)}

        dev_records = [r for r in records if r[1] in dev_spks]
        dev_records.sort(key=lambda r: (r[2], r[0].name))  # sort by duration ascending

        # Stratified quantile selection across duration spectrum, maximizing distinct dev speakers
        chosen: list[tuple[Path, str, float, int]] = []
        used_spks: set[str] = set()
        if dev_records:
            n_dev = len(dev_records)
            bins = min(cremad_target_n, n_dev)
            for b in range(bins):
                lo = (b * n_dev) // bins
                hi = max(lo + 1, ((b + 1) * n_dev) // bins)
                bucket = dev_records[lo:hi]
                # Prefer unused speaker in the middle of the duration bucket
                mid = len(bucket) // 2
                ordered = sorted(
                    range(len(bucket)),
                    key=lambda i: (bucket[i][1] in used_spks, abs(i - mid)),
                )
                picked = None
                for i in ordered:
                    cand = bucket[i]
                    try:
                        wav, sr, fsha = read_wav_16k_mono_pcm(cand[0])
                    except ValueError as e:
                        if "Silent" in str(e):
                            silent_detected.append(cand[0].name)
                        continue
                    if fsha in sha_to_files:
                        sha_to_files[fsha].append(cand[0].name)
                        continue
                    sha_to_files[fsha] = [cand[0].name]
                    picked = (cand, wav, sr, fsha)
                    break
                if picked is not None:
                    cand, wav, sr, fsha = picked
                    chosen.append(cand)
                    used_spks.add(cand[1])
                    sid = f"cremad_dev_{len(chosen):03d}"
                    fold_id = spk_to_fold[cand[1]]
                    spk_anon = f"cremad_spk_{hashlib.sha256(cand[1].encode()).hexdigest()[:8]}"
                    audio_map[sid] = wav
                    samples.append(
                        WorkloadSample(
                            sample_id=sid,
                            workload_kind="real_dev_cremad",
                            dataset="CREMA-D",
                            split_role="development",
                            fold_or_group=f"fold_{fold_id}",
                            speaker_anon=spk_anon,
                            duration_s=len(wav) / float(sr),
                            num_samples=len(wav),
                            sample_rate=sr,
                            seed=split_seed,
                            audio_sha256=fsha,
                            source_rel_note="CREMA-D_development_folds_0_2_stratified",
                            audio_path=str(cand[0]),
                            signal_kind="real_speech",
                        )
                    )

        audit["cremad"] = {
            "available": True,
            "total_wav_found": len(wav_files),
            "excluded_by_manifest_count": len(excluded_found),
            "clean_candidate_count": len(records),
            "total_speakers": len(speakers),
            "dev_speakers_count": len(dev_spks),
            "holdout_locked_speakers_count": len(holdout_spks),
            "dev_utterances_pool": len(dev_records),
            "selected_dev_count": len(chosen),
            "selected_distinct_speakers": len(used_spks),
            "selected_duration_min_s": round(min(c[2] for c in chosen), 3) if chosen else None,
            "selected_duration_max_s": round(max(c[2] for c in chosen), 3) if chosen else None,
            "silent_skipped_during_pick": silent_detected,
        }

    # --- Emo-DB (10 speakers -> 2 holdout locked, 8 development per pilot-contract Sec. 7) ---
    if emodb_dir and emodb_dir.exists():
        wav_files = sorted(emodb_dir.rglob("*.wav"))
        records = []
        for p in wav_files:
            spk = p.name[:2]  # Emo-DB speaker code is first 2 digits
            try:
                with wave.open(str(p), "rb") as wf:
                    nframes = wf.getnframes()
                    sr = wf.getframerate()
                    ch = wf.getnchannels()
                    sw = wf.getsampwidth()
                if ch != 1 or sr != bb.SAMPLE_RATE or sw != 2 or nframes <= 0:
                    continue
                records.append((p, spk, nframes / float(sr), nframes))
            except Exception:
                continue

        speakers = sorted({r[1] for r in records})
        rng_split = random.Random(split_seed)
        shuffled_spks = list(speakers)
        rng_split.shuffle(shuffled_spks)
        holdout_spks = set(shuffled_spks[:2])
        dev_spks = set(shuffled_spks[2:])

        dev_records = [r for r in records if r[1] in dev_spks]
        dev_records.sort(key=lambda r: (r[2], r[0].name))

        chosen = []
        used_spks = set()
        sha_seen: set[str] = set()
        if dev_records:
            n_dev = len(dev_records)
            bins = min(emodb_target_n, n_dev)
            for b in range(bins):
                lo = (b * n_dev) // bins
                hi = max(lo + 1, ((b + 1) * n_dev) // bins)
                bucket = dev_records[lo:hi]
                mid = len(bucket) // 2
                ordered = sorted(
                    range(len(bucket)),
                    key=lambda i: (bucket[i][1] in used_spks, abs(i - mid)),
                )
                for i in ordered:
                    cand = bucket[i]
                    try:
                        wav, sr, fsha = read_wav_16k_mono_pcm(cand[0])
                    except ValueError:
                        continue
                    if fsha in sha_seen:
                        continue
                    sha_seen.add(fsha)
                    chosen.append(cand)
                    used_spks.add(cand[1])
                    sid = f"emodb_dev_{len(chosen):03d}"
                    spk_anon = f"emodb_spk_{hashlib.sha256(cand[1].encode()).hexdigest()[:8]}"
                    audio_map[sid] = wav
                    samples.append(
                        WorkloadSample(
                            sample_id=sid,
                            workload_kind="real_dev_emodb",
                            dataset="Emo-DB",
                            split_role="development",
                            fold_or_group="dev_8spk",
                            speaker_anon=spk_anon,
                            duration_s=len(wav) / float(sr),
                            num_samples=len(wav),
                            sample_rate=sr,
                            seed=split_seed,
                            audio_sha256=fsha,
                            source_rel_note="Emo-DB_development_8spk_stratified",
                            audio_path=str(cand[0]),
                            signal_kind="real_speech",
                        )
                    )
                    break

        audit["emodb"] = {
            "available": True,
            "total_wav_found": len(wav_files),
            "clean_candidate_count": len(records),
            "total_speakers": len(speakers),
            "dev_speakers_count": len(dev_spks),
            "holdout_locked_speakers_count": len(holdout_spks),
            "dev_utterances_pool": len(dev_records),
            "selected_dev_count": len(chosen),
            "selected_distinct_speakers": len(used_spks),
            "selected_duration_min_s": round(min(c[2] for c in chosen), 3) if chosen else None,
            "selected_duration_max_s": round(max(c[2] for c in chosen), 3) if chosen else None,
        }

    return samples, audio_map, audit
