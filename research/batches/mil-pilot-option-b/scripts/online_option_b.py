#!/usr/bin/env python3
"""Uncached online inference pipeline for Option B (Phase 6B / Stage B3).

STRICTLY NO CACHE: never imports cache_build and never reads any precomputed features,
attention scores, embeddings, selection indices, or predictions. Every request executes
end-to-end from a 16 kHz mono float32 waveform ndarray to a predicted class.
"""

from __future__ import annotations

import hashlib
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
for p in (
    REPO_ROOT / "research/batches/mil-pilot/scripts",
    REPO_ROOT / "research/batches/design-alignment/scripts",
    REPO_ROOT / "research/batches/technical-smoke-test/scripts",
    REPO_ROOT / "research/batches/mil-pilot-option-b/scripts",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from chunk_selectors import select
from features import FeatureConfig, LightweightFeatureExtractor
from geometry import Geometry, budget, build_bag, stratum
from heads import Head
from mil_model import MILSelector, Scaler, score_bag
from option_b_model import ContextMILSelector, enrich_bag_features_v2, score_context_bag, stitch_chunks


@dataclass
class OptionBInferenceResult:
    condition: str
    y_pred: int
    n_chunks: int
    k_selected: int
    stratum: str
    selected_idx: list[int]
    raw_valid_samples: int
    stitched_tensor_samples: int
    n_seams: int
    backbone_items: int
    backbone_calls: int
    encoder_input_frames: int
    preprocess_ms: float
    feature_ms: float
    selector_ms: float
    stitch_ms: float
    backbone_ms: float
    aggregation_ms: float
    e2e_ms: float
    unaccounted_ms: float
    bypass_reason: str
    score_vector_hash: str
    pipeline_mode: str


class OnlineOptionBPipeline:
    """Uncached end-to-end CPU pipeline supporting both Phase 6 unstitched and Option B stitched paths."""

    def __init__(
        self,
        backbone: Any,
        geom: Geometry,
        *,
        crossfade_samples: int = 160,
        max_batch: int = 8,
        feature_cfg: FeatureConfig | None = None,
    ) -> None:
        self.backbone = backbone
        self.geom = geom
        self.crossfade_samples = crossfade_samples
        self.max_batch = max_batch
        self.extractor = LightweightFeatureExtractor(feature_cfg or FeatureConfig())

    def run_one(
        self,
        wav: np.ndarray,
        *,
        condition: str,
        r: float,
        head: Head,
        opt_b_model: ContextMILSelector | None = None,
        opt_b_scaler: Scaler | None = None,
        opt_a_model: MILSelector | None = None,
        opt_a_scaler: Scaler | None = None,
    ) -> OptionBInferenceResult:
        self.backbone.stats.reset()
        t_e2e_0 = time.perf_counter_ns()

        t_pre_0 = time.perf_counter_ns()
        x = np.ascontiguousarray(wav, dtype=np.float32)
        if x.ndim != 1 or x.size == 0 or not np.all(np.isfinite(x)):
            raise ValueError("invalid 1D finite waveform required")
        L = int(x.size)

        if condition == "B0":
            proc_wav = x if L >= self.geom.min_input else np.pad(x, (0, self.geom.min_input - L))
            t_pre_1 = time.perf_counter_ns()
            t_bb_0 = time.perf_counter_ns()
            emb = self.backbone.embed_one(proc_wav)[None, :]
            t_bb_1 = time.perf_counter_ns()
            t_agg_0 = time.perf_counter_ns()
            y_pred = int(head.predict(emb)[0])
            t_agg_1 = time.perf_counter_ns()
            t_e2e_1 = time.perf_counter_ns()
            pre_ms = (t_pre_1 - t_pre_0) / 1e6
            bb_ms = (t_bb_1 - t_bb_0) / 1e6
            agg_ms = (t_agg_1 - t_agg_0) / 1e6
            e2e_ms = (t_e2e_1 - t_e2e_0) / 1e6
            return OptionBInferenceResult(
                condition="B0", y_pred=y_pred, n_chunks=1, k_selected=1, stratum="full_utterance",
                selected_idx=[0], raw_valid_samples=L, stitched_tensor_samples=int(proc_wav.size), n_seams=0,
                backbone_items=int(self.backbone.stats.encoder_items),
                backbone_calls=int(self.backbone.stats.forward_calls),
                encoder_input_frames=int(self.backbone.stats.encoder_input_frames),
                preprocess_ms=pre_ms, feature_ms=0.0, selector_ms=0.0, stitch_ms=0.0,
                backbone_ms=bb_ms, aggregation_ms=agg_ms, e2e_ms=e2e_ms,
                unaccounted_ms=e2e_ms - (pre_ms + bb_ms + agg_ms),
                bypass_reason="full_utterance", score_vector_hash="", pipeline_mode="full_utterance",
            )

        bag = build_bag(x, self.geom)
        n = bag.n
        k = n if condition == "B1_unstitched" else budget(n, r)
        strat = stratum(n, k)
        t_pre_1 = time.perf_counter_ns()

        feat_ms = 0.0
        sel_ms = 0.0
        stitch_ms = 0.0
        score_hash = ""
        bypass_reason = ""
        is_stitched = condition in ("B3_stitch", "B3_contig", "B5_optB_stitch", "B7_optB_contig", "B_uniform_stitch")

        if condition == "B1_unstitched":
            sel_idx = list(range(n))
            bypass_reason = "B1_all_chunks"
        elif n == 1:
            sel_idx = [0]
            bypass_reason = "N1"
        elif k == n:
            sel_idx = list(range(n))
            bypass_reason = "K_eq_N"
        elif condition in ("B5_optB_stitch", "B7_optB_contig"):
            if opt_b_model is None or opt_b_scaler is None:
                raise ValueError(f"{condition} requires opt_b_model and opt_b_scaler")
            t_f0 = time.perf_counter_ns()
            valid_chunks = [bag.waves[i][: bag.chunks[i].valid_len] for i in range(n)]
            raw_feats = self.extractor.extract_bag(valid_chunks)
            t_f1 = time.perf_counter_ns()

            t_s0 = time.perf_counter_ns()
            x_std = opt_b_scaler.apply(raw_feats)
            x_enr = enrich_bag_features_v2(x_std, bag.valid_len, self.geom.w)
            scores = score_context_bag(opt_b_model, x_enr)
            sel_mode = "B5" if condition == "B5_optB_stitch" else "B7"
            sel_idx, info = select(sel_mode, n=n, k=k, scores=scores)
            bypass_reason = info["bypass"]
            score_hash = hashlib.sha256(np.ascontiguousarray(scores, dtype=np.float64).tobytes()).hexdigest()[:16]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B5_optA_unstitched":
            if opt_a_model is None or opt_a_scaler is None:
                raise ValueError("B5_optA_unstitched requires opt_a_model and opt_a_scaler")
            t_f0 = time.perf_counter_ns()
            valid_chunks = [bag.waves[i][: bag.chunks[i].valid_len] for i in range(n)]
            raw_feats = self.extractor.extract_bag(valid_chunks)
            t_f1 = time.perf_counter_ns()
            t_s0 = time.perf_counter_ns()
            scores = score_bag(opt_a_model, opt_a_scaler.apply(raw_feats))
            sel_idx, info = select("B5", n=n, k=k, scores=scores)
            bypass_reason = info["bypass"]
            score_hash = hashlib.sha256(np.ascontiguousarray(scores, dtype=np.float64).tobytes()).hexdigest()[:16]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition in ("B3_unstitched", "B3_stitch", "B3_contig"):
            t_f0 = time.perf_counter_ns()
            rms = np.array(
                [float(np.sqrt(np.mean(bag.waves[i][: bag.chunks[i].valid_len].astype(np.float64) ** 2))) for i in range(n)],
                dtype=np.float64,
            )
            t_f1 = time.perf_counter_ns()
            t_s0 = time.perf_counter_ns()
            if condition == "B3_contig":
                sel_idx, info = select("B7", n=n, k=k, scores=rms)
            else:
                sel_idx, info = select("B3", n=n, k=k, chunk_rms=rms)
            bypass_reason = info["bypass"]
            score_hash = hashlib.sha256(rms.tobytes()).hexdigest()[:16]
            t_s1 = time.perf_counter_ns()
            feat_ms = (t_f1 - t_f0) / 1e6
            sel_ms = (t_s1 - t_s0) / 1e6
        elif condition == "B_uniform_stitch":
            t_s0 = time.perf_counter_ns()
            sel_idx, info = select("B_uniform", n=n, k=k)
            bypass_reason = info["bypass"]
            t_s1 = time.perf_counter_ns()
            sel_ms = (t_s1 - t_s0) / 1e6
        else:
            raise ValueError(f"unsupported condition: {condition}")

        if is_stitched:
            t_st_0 = time.perf_counter_ns()
            xfade = 0 if condition in ("B3_contig", "B7_optB_contig") else self.crossfade_samples
            if bypass_reason in ("N1", "K_eq_N"):
                # Bypass stitching: exact original utterance!
                sw = x if L >= self.geom.min_input else np.pad(x, (0, self.geom.min_input - L))
                st = {"n_seams": 0, "raw_valid_samples": L, "stitched_tensor_samples": int(sw.size)}
            else:
                sw, st = stitch_chunks(bag.chunks, x, sel_idx, min_input=self.geom.min_input, crossfade_samples=xfade)
            t_st_1 = time.perf_counter_ns()
            stitch_ms = (t_st_1 - t_st_0) / 1e6

            t_bb_0 = time.perf_counter_ns()
            emb = self.backbone.embed_one(sw)[None, :]
            t_bb_1 = time.perf_counter_ns()

            if self.backbone.stats.encoder_items != 1 or self.backbone.stats.forward_calls != 1:
                raise AssertionError(f"stitched path must execute exactly 1 backbone forward, got {self.backbone.stats}")

            t_agg_0 = time.perf_counter_ns()
            y_pred = int(head.predict(emb)[0])
            t_agg_1 = time.perf_counter_ns()
            t_e2e_1 = time.perf_counter_ns()

            pre_ms = (t_pre_1 - t_pre_0) / 1e6
            bb_ms = (t_bb_1 - t_bb_0) / 1e6
            agg_ms = (t_agg_1 - t_agg_0) / 1e6
            e2e_ms = (t_e2e_1 - t_e2e_0) / 1e6
            return OptionBInferenceResult(
                condition=condition, y_pred=y_pred, n_chunks=n, k_selected=len(sel_idx), stratum=strat,
                selected_idx=sel_idx, raw_valid_samples=int(st["raw_valid_samples"]),
                stitched_tensor_samples=int(st["stitched_tensor_samples"]), n_seams=int(st["n_seams"]),
                backbone_items=int(self.backbone.stats.encoder_items),
                backbone_calls=int(self.backbone.stats.forward_calls),
                encoder_input_frames=int(self.backbone.stats.encoder_input_frames),
                preprocess_ms=pre_ms, feature_ms=feat_ms, selector_ms=sel_ms, stitch_ms=stitch_ms,
                backbone_ms=bb_ms, aggregation_ms=agg_ms, e2e_ms=e2e_ms,
                unaccounted_ms=e2e_ms - (pre_ms + feat_ms + sel_ms + stitch_ms + bb_ms + agg_ms),
                bypass_reason=bypass_reason, score_vector_hash=score_hash, pipeline_mode="stitched_single_forward",
            )

        # Unstitched path (Phase 6 reference)
        t_bb_0 = time.perf_counter_ns()
        selected_waves = [bag.waves[i] for i in sel_idx]
        embs = self.backbone.embed_bucketed(selected_waves, max_batch=self.max_batch)
        t_bb_1 = time.perf_counter_ns()
        if self.backbone.stats.encoder_items != len(sel_idx):
            raise AssertionError("unstitched backbone_items mismatch")
        t_agg_0 = time.perf_counter_ns()
        agg = embs.mean(axis=0, keepdims=True)
        y_pred = int(head.predict(agg)[0])
        t_agg_1 = time.perf_counter_ns()
        t_e2e_1 = time.perf_counter_ns()

        pre_ms = (t_pre_1 - t_pre_0) / 1e6
        bb_ms = (t_bb_1 - t_bb_0) / 1e6
        agg_ms = (t_agg_1 - t_agg_0) / 1e6
        e2e_ms = (t_e2e_1 - t_e2e_0) / 1e6
        return OptionBInferenceResult(
            condition=condition, y_pred=y_pred, n_chunks=n, k_selected=len(sel_idx), stratum=strat,
            selected_idx=sel_idx,
            raw_valid_samples=int(sum(int(bag.valid_len[i]) for i in sel_idx)),
            stitched_tensor_samples=int(sum(int(bag.proc_len[i]) for i in sel_idx)),
            n_seams=0,
            backbone_items=int(self.backbone.stats.encoder_items),
            backbone_calls=int(self.backbone.stats.forward_calls),
            encoder_input_frames=int(self.backbone.stats.encoder_input_frames),
            preprocess_ms=pre_ms, feature_ms=feat_ms, selector_ms=sel_ms, stitch_ms=0.0,
            backbone_ms=bb_ms, aggregation_ms=agg_ms, e2e_ms=e2e_ms,
            unaccounted_ms=e2e_ms - (pre_ms + feat_ms + sel_ms + bb_ms + agg_ms),
            bypass_reason=bypass_reason, score_vector_hash=score_hash, pipeline_mode="unstitched_same_length_bucket",
        )
