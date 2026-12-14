#!/usr/bin/env python3
"""Automated unit & contract tests for Phase 6B (Option B: ContextMIL + Stitched Single-Forward)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

REPO_ROOT = Path(__file__).resolve().parents[4]
for p in (
    REPO_ROOT / "research/batches/mil-pilot/scripts",
    REPO_ROOT / "research/batches/design-alignment/scripts",
    REPO_ROOT / "research/batches/technical-smoke-test/scripts",
    REPO_ROOT / "research/batches/mil-pilot-option-b/scripts",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from geometry import Geometry, build_bag
from heads import Head
from mil_model import Scaler
from online_option_b import OnlineOptionBPipeline
from option_b_model import (
    ContextMILSelector,
    OptionBMILConfig,
    compute_teacher_targets,
    enrich_bag_features_v2,
    load_named_heads,
    load_option_b_selector,
    save_named_heads,
    save_option_b_selector,
    score_context_bag,
    stitch_chunks,
    train_context_selector,
)


class _SpyStats:
    def __init__(self):
        self.reset()

    def reset(self):
        self.forward_calls = 0
        self.encoder_items = 0
        self.encoder_input_frames = 0


class _SpyBackbone:
    def __init__(self):
        self.stats = _SpyStats()
        self.seen_lengths = []

    def embed_one(self, wav: np.ndarray) -> np.ndarray:
        self.stats.forward_calls += 1
        self.stats.encoder_items += 1
        self.stats.encoder_input_frames += max(1, len(wav) // 320)
        self.seen_lengths.append(len(wav))
        v = np.zeros(1024, dtype=np.float32)
        v[0] = float(np.mean(wav))
        v[1] = float(np.std(wav))
        return v

    def embed_bucketed(self, items: list[np.ndarray], max_batch: int = 8) -> np.ndarray:
        return np.stack([self.embed_one(w) for w in items], axis=0)


class OptionBTests(unittest.TestCase):
    def test_stitch_contiguous_is_bit_exact_and_zero_seams(self):
        rng = np.random.default_rng(7)
        wav = rng.standard_normal(40_000).astype(np.float32)
        bag = build_bag(wav, Geometry(w_c=1.0, overlap=0.0, min_input=400))
        sw, st = stitch_chunks(bag.chunks, wav, [0, 1], min_input=400, crossfade_samples=160)
        self.assertEqual(st["n_runs"], 1)
        self.assertEqual(st["n_seams"], 0)
        self.assertTrue(np.array_equal(sw, wav[:32_000]))

    def test_stitch_non_adjacent_applies_crossfade_and_orders_temporally(self):
        rng = np.random.default_rng(8)
        wav = rng.standard_normal(48_000).astype(np.float32)
        bag = build_bag(wav, Geometry(w_c=1.0, overlap=0.0, min_input=400))
        sw1, st1 = stitch_chunks(bag.chunks, wav, [2, 0], min_input=400, crossfade_samples=160)
        sw2, st2 = stitch_chunks(bag.chunks, wav, [0, 2], min_input=400, crossfade_samples=160)
        self.assertTrue(np.array_equal(sw1, sw2))
        self.assertEqual(st1["n_runs"], 2)
        self.assertEqual(st1["n_seams"], 1)
        self.assertEqual(len(sw1), 32_000 - 160)
        self.assertTrue(np.all(np.isfinite(sw1)))

    def test_stitch_min_input_padding_for_tiny_tail(self):
        wav = np.ones(16_005, dtype=np.float32) * 0.25
        bag = build_bag(wav, Geometry(w_c=1.0, overlap=0.0, min_input=400))
        sw, st = stitch_chunks(bag.chunks, wav, [1], min_input=400, crossfade_samples=160)
        self.assertEqual(len(sw), 400)
        self.assertEqual(st["raw_valid_samples"], 5)
        self.assertEqual(st["stitched_tensor_samples"], 400)
        self.assertTrue(np.allclose(sw[:5], 0.25))
        self.assertTrue(np.allclose(sw[5:], 0.0))

    def test_enrich_features_v2_shape_and_finiteness(self):
        x = np.random.default_rng(1).standard_normal((4, 34)).astype(np.float32)
        vlen = np.array([16000, 16000, 16000, 4000], dtype=np.int64)
        enr = enrich_bag_features_v2(x, vlen, 16000)
        self.assertEqual(enr.shape, (4, 174))
        self.assertTrue(np.all(np.isfinite(enr)))
        # Temporal left diff at i=0 and right diff at i=N-1 must be 0
        self.assertTrue(np.allclose(enr[0, 106:140], 0.0))
        self.assertTrue(np.allclose(enr[-1, 140:174], 0.0))

    def test_teacher_targets_and_context_mil_determinism_and_serialization(self):
        rng = np.random.default_rng(12)
        head = Head(
            mean=np.zeros(1024, dtype=np.float32),
            std=np.ones(1024, dtype=np.float32),
            W=rng.standard_normal((1024, 4)).astype(np.float32) * 0.05,
            b=np.zeros(4, dtype=np.float32),
            l2=1e-2,
        )
        bags, targets, ys = [], [], []
        for i in range(12):
            n = 3
            e = rng.standard_normal((n, 1024)).astype(np.float32)
            b0 = e.mean(axis=0)
            y = i % 4
            tg = compute_teacher_targets(e, b0, y, head)
            self.assertEqual(tg["hybrid"].shape, (n,))
            self.assertTrue(np.all(np.isfinite(tg["hybrid"])))
            bags.append(rng.standard_normal((n, 174)).astype(np.float32))
            targets.append(tg["hybrid"])
            ys.append(y)

        cfg = OptionBMILConfig(max_epochs=6, patience=4, threads=1)
        r1 = train_context_selector(bags[:8], targets[:8], np.array(ys[:8]), bags[8:], targets[8:], np.array(ys[8:]), 4, cfg, seed=17)
        r2 = train_context_selector(bags[:8], targets[:8], np.array(ys[:8]), bags[8:], targets[8:], np.array(ys[8:]), 4, cfg, seed=17)
        s1 = score_context_bag(r1["model"], bags[9])
        s2 = score_context_bag(r2["model"], bags[9])
        self.assertTrue(np.allclose(s1, s2, atol=1e-6))

        with tempfile.TemporaryDirectory() as td:
            sc = Scaler(mean=np.zeros(34, dtype=np.float32), std=np.ones(34, dtype=np.float32))
            save_option_b_selector(Path(td), "f0", 17, r1["model"], sc, 4)
            m_ld, sc_ld, _ = load_option_b_selector(Path(td), "f0", 17)
            s_ld = score_context_bag(m_ld, bags[9])
            self.assertTrue(np.allclose(s1, s_ld, atol=1e-6))
            self.assertTrue(np.allclose(sc.mean, sc_ld.mean))
            save_named_heads(Path(td), "f0", {"head0": head})
            h_ld = load_named_heads(Path(td), "f0")["head0"]
            self.assertTrue(np.allclose(head.W, h_ld.W))

    def test_online_stitched_pipeline_calls_backbone_exactly_once_and_bypasses_N1(self):
        spy = _SpyBackbone()
        pipe = OnlineOptionBPipeline(spy, Geometry(w_c=1.0, overlap=0.0, min_input=400))
        cfg = OptionBMILConfig(threads=1)
        model = ContextMILSelector(cfg, 6).eval()
        scaler = Scaler(mean=np.zeros(34, dtype=np.float32), std=np.ones(34, dtype=np.float32))
        head = Head(
            mean=np.zeros(1024, dtype=np.float32),
            std=np.ones(1024, dtype=np.float32),
            W=np.ones((1024, 6), dtype=np.float32) * 0.01,
            b=np.zeros(6, dtype=np.float32),
            l2=1e-2,
        )
        rng = np.random.default_rng(42)
        wav_multi = rng.standard_normal(50_000).astype(np.float32) * 0.1  # N=4, K=2
        res = pipe.run_one(wav_multi, condition="B5_optB_stitch", r=0.5, head=head, opt_b_model=model, opt_b_scaler=scaler)
        self.assertEqual(res.backbone_calls, 1)
        self.assertEqual(res.backbone_items, 1)
        self.assertEqual(res.k_selected, 2)
        self.assertLess(res.stitched_tensor_samples, len(wav_multi))
        self.assertGreater(res.feature_ms, 0.0)
        self.assertGreater(res.selector_ms, 0.0)

        # N=1 bypass: must skip feature & selector!
        wav_n1 = rng.standard_normal(12_000).astype(np.float32) * 0.1
        res_n1 = pipe.run_one(wav_n1, condition="B5_optB_stitch", r=0.5, head=head, opt_b_model=model, opt_b_scaler=scaler)
        self.assertEqual(res_n1.bypass_reason, "N1")
        self.assertEqual(res_n1.feature_ms, 0.0)
        self.assertEqual(res_n1.selector_ms, 0.0)
        self.assertEqual(res_n1.backbone_calls, 1)
        self.assertEqual(res_n1.stitched_tensor_samples, 12_000)


if __name__ == "__main__":
    unittest.main()
