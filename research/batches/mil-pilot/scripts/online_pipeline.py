#!/usr/bin/env python3
"""Uncached online inference path (Phase 6E).

STRICTLY NO CACHE: this module never imports ``cache_build`` and never reads any precomputed
feature, attention score, embedding, selection index, or prediction. Every request executes
end-to-end from a standardized 16 kHz mono float32 waveform to a class prediction.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from typing import Any

import numpy as np
import torch

import bag_budget as bb
from chunk_selectors import select
from features import FeatureConfig, LightweightFeatureExtractor  # Phase 5B
from geometry import Geometry, budget, build_bag, stratum
from heads import Head
from mil_model import MILSelector, Scaler, score_bag


@dataclass
class InferenceResult:
    condition: str
    y_pred: int
    n_chunks: int
    k_selected: int
    stratum: str
    selected_idx: list[int]
    selected_valid_samples: int
    selected_tensor_samples: int
    unique_samples: int
    backbone_items: int
    backbone_calls: int
    encoder_input_frames: int
    preprocess_ms: float
    feature_ms: float
    selector_ms: float
    backbone_ms: float
    aggregation_ms: float
    e2e_ms: float
    unaccounted_ms: float
    bypass_reason: str
    score_vector_hash: str
    batch_policy: str


class OnlineInferencePipeline:
    """Executes B0, B1, B2, B3, B4, B5, B5_bottom, B7, B_uniform uncached end-to-end."""

    def __init__(
        self,
        backbone: Any,
        geom: Geometry,
        feature_cfg: FeatureConfig | None = None,
        *,
        max_batch: int = 8,
    ) -> None:
        self.backbone = backbone
        self.geom = geom
        self.feature_cfg = feature_cfg or FeatureConfig()
        self.extractor = LightweightFeatureExtractor(self.feature_cfg)
        self.max_batch = max_batch

    def _run_backbone(self, items: list[np.ndarray], batch_policy: str) -> np.ndarray:
        if batch_policy == "same_length_bucket":
            return self.backbone.embed_bucketed(items, max_batch=self.max_batch)
        if batch_policy == "sequential_official":
            return self.backbone.embed_sequential(items)
        raise ValueError(f"unsupported batch_policy: {batch_policy}")

    def run_one(
        self,
        wav: np.ndarray,
        *,
        condition: str,
        r: float,
        head0: Head,
        head1: Head,
        mil_model: MILSelector | None = None,
        scaler: Scaler | None = None,
        batch_policy: str = "same_length_bucket",
        seed: int = 17,
        fold_id: str = "",
        utt_id: str = "",
    ) -> InferenceResult:
        """Timed boundary: starts from standardized 16 kHz mono float32 waveform ndarray -> label."""
        self.backbone.stats.reset()
        t_e2e_0 = time.perf_counter_ns()

        # 1. Preprocess (validation + chunking for chunk-based paths)
        t_pre_0 = time.perf_counter_ns()
        x = np.ascontiguousarray(wav, dtype=np.float32)
        if x.ndim != 1 or x.size == 0 or not np.all(np.isfinite(x)):
            raise ValueError("invalid 1D finite waveform required")
        L = int(x.size)

        if condition == "B0":
            # Full utterance path: no chunking, no MIL features, uses head0
            if L < self.geom.min_input:
                padded = np.zeros(self.geom.min_input, dtype=np.float32)
                padded[:L] = x
                proc_wav = padded
            else:
                proc_wav = x
            t_pre_1 = time.perf_counter_ns()

            t_bb_0 = time.perf_counter_ns()
            emb = self.backbone.embed_one(proc_wav)[None, :]
            t_bb_1 = time.perf_counter_ns()

            t_agg_0 = time.perf_counter_ns()
            y_pred = int(head0.predict(emb)[0])
            t_agg_1 = time.perf_counter_ns()
            t_e2e_1 = time.perf_counter_ns()

            pre_ms = (t_pre_1 - t_pre_0) / 1e6
            bb_ms = (t_bb_1 - t_bb_0) / 1e6
            agg_ms = (t_agg_1 - t_agg_0) / 1e6
            e2e_ms = (t_e2e_1 - t_e2e_0) / 1e6
            return InferenceResult(
                condition="B0",
                y_pred=y_pred,
                n_chunks=1,
                k_selected=1,
                stratum="full_utterance",
                selected_idx=[0],
                selected_valid_samples=L,
                selected_tensor_samples=int(proc_wav.size),
                unique_samples=L,
                backbone_items=self.backbone.stats.encoder_items,
                backbone_calls=self.backbone.stats.forward_calls,
                encoder_input_frames=self.backbone.stats.encoder_input_frames,
                preprocess_ms=pre_ms,
                feature_ms=0.0,
                selector_ms=0.0,
                backbone_ms=bb_ms,
                aggregation_ms=agg_ms,
                e2e_ms=e2e_ms,
                unaccounted_ms=e2e_ms - (pre_ms + bb_ms + agg_ms),
                bypass_reason="full_utterance",
                score_vector_hash="",
                batch_policy="single_full_utterance",
            )

        bag = build_bag(x, self.geom)
        n = bag.n
        k = n if condition == "B1" else budget(n, r)
        strat = stratum(n, k)
        t_pre_1 = time.perf_counter_ns()

        # 2. Online feature extraction + 3. Online selection
        feat_ms = 0.0
        sel_ms = 0.0
        score_hash = ""
        bypass_reason = ""

        if condition == "B1":
            sel_idx = list(range(n))
            bypass_reason = "B1_all_chunks"
        elif n == 1:
            # Explicit N=1 bypass: skip feature & ranking, still uses shared head1
            sel_idx = [0]
            bypass_reason = "N1"
        elif k == n:
            # Explicit K=N bypass on inference path: skip feature & ranking, still uses shared head1
            sel_idx = list(range(n))
            bypass_reason = "K_eq_N"
        elif condition in ("B5", "B5_bottom", "B7"):
            if mil_model is None or scaler is None:
                raise ValueError(f"{condition} requires trained mil_model and scaler")
            t_f0 = time.perf_counter_ns()
            valid_chunks = [bag.waves[i][: bag.chunks[i].valid_len] for i in range(n)]
            feats = self.extractor.extract_bag(valid_chunks)
            t_f1 = time.perf_counter_ns()

            t_s0 = time.perf_counter_ns()
            x_std = scaler.apply(feats)
            scores = score_bag(mil_model, x_std)
            sel_idx, info = select(condition, n=n, k=k, scores=scores)
            bypass_reason = info["bypass"]
            score_hash = hashlib.sha256(np.ascontiguousarray(scores, dtype=np.float64).tobytes()).hexdigest()[:16]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B3":
            t_f0 = time.perf_counter_ns()
            rms = np.array(
                [float(np.sqrt(np.mean(bag.waves[i][: bag.chunks[i].valid_len].astype(np.float64) ** 2))) for i in range(n)],
                dtype=np.float64,
            )
            t_f1 = time.perf_counter_ns()
            t_s0 = time.perf_counter_ns()
            sel_idx, info = select("B3", n=n, k=k, chunk_rms=rms)
            bypass_reason = info["bypass"]
            score_hash = hashlib.sha256(rms.tobytes()).hexdigest()[:16]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B4":
            if scaler is None:
                raise ValueError("B4 requires train-only scaler")
            t_f0 = time.perf_counter_ns()
            valid_chunks = [bag.waves[i][: bag.chunks[i].valid_len] for i in range(n)]
            feats = self.extractor.extract_bag(valid_chunks)
            t_f1 = time.perf_counter_ns()
            t_s0 = time.perf_counter_ns()
            x_std = scaler.apply(feats)
            sel_idx, info = select("B4", n=n, k=k, x_std=x_std, seed=seed, utt_id=utt_id)
            bypass_reason = info["bypass"]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B2":
            t_s0 = time.perf_counter_ns()
            sel_idx, info = select("B2", n=n, k=k, seed=seed, fold=fold_id, utt_id=utt_id)
            bypass_reason = info["bypass"]
            t_s1 = time.perf_counter_ns()
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B_uniform":
            t_s0 = time.perf_counter_ns()
            sel_idx, info = select("B_uniform", n=n, k=k)
            bypass_reason = info["bypass"]
            t_s1 = time.perf_counter_ns()
            sel_ms = (t_s1 - t_s0) / 1e6
        else:
            raise ValueError(f"unknown condition: {condition}")

        # 4. Frozen backbone ONLY on selected chunks
        t_bb_0 = time.perf_counter_ns()
        selected_waves = [bag.waves[i] for i in sel_idx]
        embs = self._run_backbone(selected_waves, batch_policy=batch_policy)
        t_bb_1 = time.perf_counter_ns()

        # Hard invariant: backbone must see EXACTLY K items
        if self.backbone.stats.encoder_items != len(sel_idx):
            raise AssertionError(
                f"backbone_items mismatch for {condition}: got {self.backbone.stats.encoder_items}, expected {len(sel_idx)}"
            )

        # 5. Aggregation + shared head B1
        t_agg_0 = time.perf_counter_ns()
        agg = embs.mean(axis=0, keepdims=True)
        y_pred = int(head1.predict(agg)[0])
        t_agg_1 = time.perf_counter_ns()
        t_e2e_1 = time.perf_counter_ns()

        acct = bb.duration_accounting(bag.chunks, sel_idx, self.geom.w)
        tensor_samples = int(sum(int(bag.proc_len[i]) for i in sel_idx))
        pre_ms = (t_pre_1 - t_pre_0) / 1e6
        bb_ms = (t_bb_1 - t_bb_0) / 1e6
        agg_ms = (t_agg_1 - t_agg_0) / 1e6
        e2e_ms = (t_e2e_1 - t_e2e_0) / 1e6
        return InferenceResult(
            condition=condition,
            y_pred=y_pred,
            n_chunks=n,
            k_selected=len(sel_idx),
            stratum=strat,
            selected_idx=sel_idx,
            selected_valid_samples=int(acct["valid_samples"]),
            selected_tensor_samples=tensor_samples,
            unique_samples=int(acct["unique_samples"]),
            backbone_items=int(self.backbone.stats.encoder_items),
            backbone_calls=int(self.backbone.stats.forward_calls),
            encoder_input_frames=int(self.backbone.stats.encoder_input_frames),
            preprocess_ms=pre_ms,
            feature_ms=feat_ms,
            selector_ms=sel_ms,
            backbone_ms=bb_ms,
            aggregation_ms=agg_ms,
            e2e_ms=e2e_ms,
            unaccounted_ms=e2e_ms - (pre_ms + feat_ms + sel_ms + bb_ms + agg_ms),
            bypass_reason=bypass_reason,
            score_vector_hash=score_hash,
            batch_policy=batch_policy,
        )
