#!/usr/bin/env python3
"""Candidate lightweight CPU acoustic feature extractor (non-GeMAPS).

Extracts fast vectorized per-chunk acoustic summary features using numpy/scipy:
- 13 MFCCs (mean, std) -> 26 dims
- RMS energy (mean, std, max) -> 3 dims
- Zero-Crossing Rate (mean, std) -> 2 dims
- Autocorrelation F0 (65-500 Hz) with explicit voiced flag (voiced_frac,
  voiced_f0_mean_hz, voiced_f0_std_hz; unvoiced F0 set to 0.0) -> 3 dims
Total: 34 float32 features per valid candidate chunk.

This is a candidate lightweight feature set for Phase 5B profiling, NOT official
eGeMAPS/GeMAPS and NOT a trained MIL selector.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.fft import dct


@dataclass(frozen=True)
class FeatureConfig:
    sample_rate: int = 16_000
    n_fft: int = 512
    hop_length: int = 160  # 10 ms at 16 kHz
    win_length: int = 400  # 25 ms at 16 kHz
    n_mels: int = 40
    n_mfcc: int = 13
    fmin: float = 65.0
    fmax: float = 7600.0
    f0_min_hz: float = 65.0
    f0_max_hz: float = 500.0
    f0_voicing_threshold: float = 0.35
    f0_energy_floor: float = 1e-4

    def to_dict(self) -> dict[str, Any]:
        return {
            "feature_set_name": "lightweight_candidate_mfcc_f0_rms_zcr_v1_non_gemaps",
            "sample_rate": self.sample_rate,
            "n_fft": self.n_fft,
            "hop_length": self.hop_length,
            "win_length": self.win_length,
            "n_mels": self.n_mels,
            "n_mfcc": self.n_mfcc,
            "fmin": self.fmin,
            "fmax": self.fmax,
            "f0_min_hz": self.f0_min_hz,
            "f0_max_hz": self.f0_max_hz,
            "f0_voicing_threshold": self.f0_voicing_threshold,
            "feature_dim": 2 * self.n_mfcc + 8,
        }


def _hz_to_mel(hz: np.ndarray) -> np.ndarray:
    return 2595.0 * np.log10(1.0 + hz / 700.0)


def _mel_to_hz(mel: np.ndarray) -> np.ndarray:
    return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)


def build_mel_filterbank(
    sr: int, n_fft: int, n_mels: int, fmin: float, fmax: float
) -> np.ndarray:
    n_freqs = n_fft // 2 + 1
    mels = np.linspace(
        _hz_to_mel(np.array(fmin)), _hz_to_mel(np.array(fmax)), n_mels + 2
    )
    hz = _mel_to_hz(mels)
    bins = np.floor((n_fft + 1) * hz / sr).astype(int)
    bins = np.clip(bins, 0, n_freqs - 1)
    fb = np.zeros((n_mels, n_freqs), dtype=np.float32)
    for m in range(1, n_mels + 1):
        left, center, right = bins[m - 1], bins[m], bins[m + 1]
        if center == left:
            center = min(n_freqs - 1, left + 1)
        if right == center:
            right = min(n_freqs - 1, center + 1)
        for k in range(left, center):
            fb[m - 1, k] = (k - left) / max(1, center - left)
        for k in range(center, right):
            fb[m - 1, k] = (right - k) / max(1, right - center)
    return fb


class LightweightFeatureExtractor:
    """Fast vectorized acoustic extractor with cached Hann window & Mel filterbank."""

    def __init__(self, cfg: FeatureConfig | None = None) -> None:
        self.cfg = cfg or FeatureConfig()
        self._window = np.hanning(self.cfg.win_length).astype(np.float32)
        self._mel_fb = build_mel_filterbank(
            self.cfg.sample_rate,
            self.cfg.n_fft,
            self.cfg.n_mels,
            self.cfg.fmin,
            self.cfg.fmax,
        )
        self._lag_min = max(1, int(math.floor(self.cfg.sample_rate / self.cfg.f0_max_hz)))
        self._lag_max = max(
            self._lag_min + 1, int(math.ceil(self.cfg.sample_rate / self.cfg.f0_min_hz))
        )

    @property
    def feature_dim(self) -> int:
        return 2 * self.cfg.n_mfcc + 8

    def _frame_signal(self, wav: np.ndarray) -> np.ndarray:
        """Return (T, win_length) float32 frames; pads once if wav < win_length."""
        n = wav.shape[0]
        w = self.cfg.win_length
        h = self.cfg.hop_length
        if n < w:
            padded = np.zeros(w, dtype=np.float32)
            padded[:n] = wav
            return padded[None, :]
        num_frames = 1 + (n - w) // h
        stride = wav.strides[0]
        return np.lib.stride_tricks.as_strided(
            wav, shape=(num_frames, w), strides=(h * stride, stride)
        ).copy()

    def extract_chunk(self, wav: np.ndarray) -> np.ndarray:
        """Extract 1D float32 feature vector from valid-length mono 16 kHz audio."""
        if wav.ndim != 1:
            raise ValueError(f"Expected 1D mono waveform, got shape {wav.shape}")
        if wav.size == 0:
            raise ValueError("Empty chunk waveform is invalid")
        x = np.asarray(wav, dtype=np.float32)
        if not np.all(np.isfinite(x)):
            raise ValueError("Non-finite audio sample detected")

        frames = self._frame_signal(x)  # (T, W)
        # 1. RMS energy per frame
        rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
        rms_feats = np.array(
            [float(np.mean(rms)), float(np.std(rms)), float(np.max(rms))],
            dtype=np.float32,
        )

        # 2. Zero-Crossing Rate per frame
        signs = np.signbit(frames)
        zcr = np.mean(signs[:, 1:] != signs[:, :-1], axis=1).astype(np.float32)
        zcr_feats = np.array([float(np.mean(zcr)), float(np.std(zcr))], dtype=np.float32)

        # 3. MFCC via rFFT + Mel filterbank + DCT-II
        windowed = frames * self._window[None, :]
        spec = np.fft.rfft(windowed, n=self.cfg.n_fft, axis=1)
        power = (spec.real * spec.real + spec.imag * spec.imag).astype(np.float32)
        mel = np.maximum(power @ self._mel_fb.T, 1e-10)
        log_mel = np.log(mel)
        mfcc = dct(log_mel, type=2, axis=1, norm="ortho")[:, : self.cfg.n_mfcc]
        mfcc_mean = np.mean(mfcc, axis=0).astype(np.float32)
        mfcc_std = np.std(mfcc, axis=0).astype(np.float32)

        # 4. Autocorrelation F0 with explicit voiced flag (FFT-accelerated per frame)
        # Centered frames
        f_centered = frames - np.mean(frames, axis=1, keepdims=True)
        fft_len = 1 << int(math.ceil(math.log2(2 * self.cfg.win_length)))
        f_fft = np.fft.rfft(f_centered, n=fft_len, axis=1)
        acf = np.fft.irfft(f_fft * np.conj(f_fft), n=fft_len, axis=1)
        r0 = np.maximum(acf[:, 0], 1e-12)
        lag_hi = min(self._lag_max, self.cfg.win_length - 1)
        if lag_hi > self._lag_min:
            sub = acf[:, self._lag_min : lag_hi] / r0[:, None]
            best_idx = np.argmax(sub, axis=1)
            best_corr = sub[np.arange(sub.shape[0]), best_idx]
            best_lags = best_idx + self._lag_min
            voiced = (best_corr >= self.cfg.f0_voicing_threshold) & (
                rms >= self.cfg.f0_energy_floor
            )
            f0 = np.where(voiced, self.cfg.sample_rate / best_lags.astype(np.float32), 0.0)
        else:
            voiced = np.zeros(frames.shape[0], dtype=bool)
            f0 = np.zeros(frames.shape[0], dtype=np.float32)

        voiced_frac = float(np.mean(voiced))
        if np.any(voiced):
            voiced_vals = f0[voiced]
            f0_mean = float(np.mean(voiced_vals))
            f0_std = float(np.std(voiced_vals))
        else:
            f0_mean = 0.0
            f0_std = 0.0
        f0_feats = np.array([voiced_frac, f0_mean, f0_std], dtype=np.float32)

        vec = np.concatenate([mfcc_mean, mfcc_std, rms_feats, zcr_feats, f0_feats])
        if not np.all(np.isfinite(vec)):
            raise ValueError("Non-finite value produced by lightweight feature extractor")
        return vec

    def extract_bag(self, chunks_wav: list[np.ndarray]) -> np.ndarray:
        """Extract (N, D) float32 feature matrix for all valid candidate chunks."""
        if not chunks_wav:
            raise ValueError("Empty bag of chunks")
        feats = [self.extract_chunk(c) for c in chunks_wav]
        return np.stack(feats, axis=0)
