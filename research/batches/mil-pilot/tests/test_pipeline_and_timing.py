"""Pipeline acceptance, spy-backbone, cache-guard, loader allowlist, batching, metrics & timing tests."""

from __future__ import annotations

import hashlib
import sys
import unittest

import numpy as np
import torch

import helpers  # noqa: F401

from backbone import AllowlistViolation, audit_load_keys
from backbone_runner import BackboneCallStats
from geometry import Geometry, build_bag
from heads import Head
from metrics import confusion, exact_signflip_p, macro_f1, speaker_bootstrap_delta, summary_from_confusion
from mil_model import MILConfig, MILSelector, Scaler
import online_pipeline
from online_pipeline import OnlineInferencePipeline
from summarize import feature_profile_key, summarize_cpu_metrics


class SpyBackbone:
    """Deterministic spy backbone recording every waveform seen and enforcing same-length batches."""

    def __init__(self, embed_dim: int = 1024) -> None:
        self.embed_dim = embed_dim
        self.stats = BackboneCallStats()
        self.seen_hashes: list[str] = []
        self.seen_lengths: list[int] = []

    def _encode_one(self, wav: np.ndarray) -> np.ndarray:
        x = np.asarray(wav, dtype=np.float32)
        h = hashlib.sha256(x.tobytes()).digest()
        rng = np.random.default_rng(int.from_bytes(h[:4], "little"))
        return rng.normal(0.0, 0.1, size=self.embed_dim).astype(np.float32)

    def embed_one(self, wav: np.ndarray) -> np.ndarray:
        self.stats.forward_calls += 1
        self.stats.encoder_items += 1
        self.stats.valid_samples += int(len(wav))
        self.stats.padded_samples += int(len(wav))
        self.stats.encoder_input_frames += max(1, int(len(wav) // 320))
        self.seen_hashes.append(hashlib.sha256(np.ascontiguousarray(wav, dtype=np.float32).tobytes()).hexdigest())
        self.seen_lengths.append(int(len(wav)))
        return self._encode_one(wav)

    def embed_same_length(self, items: list[np.ndarray]) -> np.ndarray:
        if not items:
            raise ValueError("empty")
        n0 = len(items[0])
        if any(len(w) != n0 for w in items):
            raise ValueError("MIXED_LENGTH_PADDED_BATCH_REJECTED")
        self.stats.forward_calls += 1
        self.stats.encoder_items += len(items)
        self.stats.valid_samples += n0 * len(items)
        self.stats.padded_samples += n0 * len(items)
        self.stats.encoder_input_frames += len(items) * max(1, n0 // 320)
        embs = []
        for w in items:
            self.seen_hashes.append(hashlib.sha256(np.ascontiguousarray(w, dtype=np.float32).tobytes()).hexdigest())
            self.seen_lengths.append(int(len(w)))
            embs.append(self._encode_one(w))
        return np.stack(embs, axis=0)

    def embed_bucketed(self, items: list[np.ndarray], max_batch: int = 8) -> np.ndarray:
        buckets: dict[int, list[int]] = {}
        for i, w in enumerate(items):
            buckets.setdefault(len(w), []).append(i)
        out = np.empty((len(items), self.embed_dim), dtype=np.float32)
        for _, idxs in sorted(buckets.items()):
            for s in range(0, len(idxs), max_batch):
                sub = idxs[s : s + max_batch]
                embs = self.embed_same_length([items[i] for i in sub])
                for pos, i in enumerate(sub):
                    out[i] = embs[pos]
        return out

    def embed_sequential(self, items: list[np.ndarray]) -> np.ndarray:
        return np.stack([self.embed_one(w) for w in items], axis=0)


def _dummy_heads() -> tuple[Head, Head]:
    rng = np.random.default_rng(99)
    h0 = Head(np.zeros(1024, np.float32), np.ones(1024, np.float32),
              rng.standard_normal((1024, 6)).astype(np.float32), np.zeros(6, np.float32), 0.01)
    h1 = Head(np.zeros(1024, np.float32), np.ones(1024, np.float32),
              rng.standard_normal((1024, 6)).astype(np.float32), np.ones(6, np.float32) * 0.2, 0.01)
    return h0, h1


class PipelineAcceptanceTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(42)
        self.mil = MILSelector(MILConfig(), 6).eval()
        self.scaler = Scaler(np.zeros(34, np.float32), np.ones(34, np.float32))
        self.h0, self.h1 = _dummy_heads()
        self.geom = Geometry(1.0, 0.0, 400)
        rng = np.random.default_rng(7)
        self.wav_multi = (0.2 * rng.standard_normal(int(4.3 * 16000))).astype(np.float32)  # N=5, K=3 at r=0.5
        self.wav_n1 = (0.2 * rng.standard_normal(int(0.8 * 16000))).astype(np.float32)  # N=1

    def test_b5_spy_sees_only_k_selected_waveforms_and_no_cache(self):
        self.assertNotIn("cache_build", online_pipeline.__dict__)
        spy = SpyBackbone()
        pipe = OnlineInferencePipeline(spy, self.geom, max_batch=8)
        res = pipe.run_one(self.wav_multi, condition="B5", r=0.5, head0=self.h0, head1=self.h1,
                           mil_model=self.mil, scaler=self.scaler)
        self.assertEqual(res.n_chunks, 5)
        self.assertEqual(res.k_selected, 3)
        self.assertEqual(res.backbone_items, 3)
        self.assertEqual(len(spy.seen_hashes), 3)
        bag = build_bag(self.wav_multi, self.geom)
        expected_hashes = {
            hashlib.sha256(np.ascontiguousarray(bag.waves[i], dtype=np.float32).tobytes()).hexdigest()
            for i in res.selected_idx
        }
        self.assertEqual(set(spy.seen_hashes), expected_hashes)

    def test_k_eq_n_and_n1_head_contract_parity(self):
        spy = SpyBackbone()
        pipe = OnlineInferencePipeline(spy, self.geom)
        # K=N (r=1.0): B5 and B1 must produce identical predictions under shared head B1
        r_b1 = pipe.run_one(self.wav_multi, condition="B1", r=1.0, head0=self.h0, head1=self.h1)
        r_b5 = pipe.run_one(self.wav_multi, condition="B5", r=1.0, head0=self.h0, head1=self.h1,
                            mil_model=self.mil, scaler=self.scaler)
        self.assertEqual(r_b5.bypass_reason, "K_eq_N")
        self.assertEqual(r_b5.selected_idx, r_b1.selected_idx)
        self.assertEqual(r_b5.y_pred, r_b1.y_pred)
        # N=1: B5 uses shared head B1 (identical to B1), NOT silently head B0
        r_n1_b1 = pipe.run_one(self.wav_n1, condition="B1", r=0.5, head0=self.h0, head1=self.h1)
        r_n1_b5 = pipe.run_one(self.wav_n1, condition="B5", r=0.5, head0=self.h0, head1=self.h1,
                               mil_model=self.mil, scaler=self.scaler)
        self.assertEqual(r_n1_b5.bypass_reason, "N1")
        self.assertEqual(r_n1_b5.backbone_items, 1)
        self.assertEqual(r_n1_b5.y_pred, r_n1_b1.y_pred)

    def test_online_vs_offline_cache_parity(self):
        spy = SpyBackbone()
        pipe = OnlineInferencePipeline(spy, self.geom)
        bag = build_bag(self.wav_multi, self.geom)
        # Offline cache path: precompute all chunk embeddings once, then subset mean + head1
        all_embs = spy.embed_bucketed(bag.waves, max_batch=8)
        spy.stats.reset()
        res_online = pipe.run_one(self.wav_multi, condition="B5", r=0.5, head0=self.h0, head1=self.h1,
                                  mil_model=self.mil, scaler=self.scaler)
        offline_pred = int(self.h1.predict(all_embs[res_online.selected_idx].mean(axis=0, keepdims=True))[0])
        self.assertEqual(res_online.y_pred, offline_pred)

    def test_bucket_order_restoration_and_mixed_length_rejected(self):
        spy = SpyBackbone()
        rng = np.random.default_rng(3)
        w16a = rng.standard_normal(16000).astype(np.float32)
        w5 = rng.standard_normal(5000).astype(np.float32)
        w16b = rng.standard_normal(16000).astype(np.float32)
        with self.assertRaises(ValueError):
            spy.embed_same_length([w16a, w5])
        eb = spy.embed_bucketed([w16a, w5, w16b], max_batch=8)
        es = spy.embed_sequential([w16a, w5, w16b])
        self.assertTrue(np.allclose(eb, es, atol=1e-7))


class AllowlistTests(unittest.TestCase):
    def _ten_keys(self) -> list[str]:
        return [
            f"modality_encoders.AUDIO.decoder.blocks.{i}.0.{p}"
            for i in range(4)
            for p in ("weight", "bias")
        ] + [
            "modality_encoders.AUDIO.decoder.proj.weight",
            "modality_encoders.AUDIO.decoder.proj.bias",
        ]

    def test_exact_allowlist_passes_and_deviations_fail_closed(self):
        keys = self._ten_keys()
        rep = audit_load_keys(keys, [], keys)
        self.assertEqual(rep["n_missing"], 10)
        with self.assertRaises(AllowlistViolation):
            audit_load_keys(keys + ["blocks.0.attn.weight"], [], keys)
        with self.assertRaises(AllowlistViolation):
            audit_load_keys(keys[:-1], [], keys)
        with self.assertRaises(AllowlistViolation):
            audit_load_keys(keys, ["unexpected.weight"], keys)


class MetricsAndTimingTests(unittest.TestCase):
    def test_metrics_and_unsupported_class(self):
        # Class 2 has zero support in y_true -> Macro-F1 / UAR averaged over classes {0, 1} only
        yt = np.array([0, 0, 1, 1])
        yp = np.array([0, 1, 1, 1])
        c = confusion(yt, yp, 3)
        s = summary_from_confusion(c)
        self.assertEqual(s["n_classes_with_support"], 2)
        self.assertAlmostEqual(s["uar"], (0.5 + 1.0) / 2.0, places=6)
        self.assertAlmostEqual(s["accuracy"], 0.75, places=6)
        self.assertAlmostEqual(macro_f1(yt, yp, 3), s["macro_f1"], places=6)

    def test_bootstrap_and_exact_signflip(self):
        spk = np.repeat(np.arange(8), 10)
        yt = np.tile([0, 1], 40)
        pa = np.stack([yt, yt])  # perfect
        pb = np.stack([1 - yt])  # all wrong
        res = speaker_bootstrap_delta(spk, yt, pa, pb, 2, n_boot=50, seed=1)
        self.assertAlmostEqual(res["delta"], 1.0, places=6)
        sf = exact_signflip_p(np.ones(8) * 0.1)
        self.assertEqual(sf["n_assignments"], 256)
        self.assertAlmostEqual(sf["p_two_sided"], 2 / 256, places=6)

    def test_paired_timing_aggregation_and_failed_rows(self):
        base = dict(environment_id="env", environment_label="HARD_LIMITED_CONTAINER_PROXY",
                    workload_kind="real_dev", dataset="CREMA-D", w_c=1.0, overlap=0.0, r=0.5,
                    warm_or_cold="warm", duration_s=2.5, stratum="eligible_1_lt_K_lt_N",
                    preprocess_ms=1.0, feature_ms=2.0, selector_ms=0.5, aggregation_ms=0.2,
                    unaccounted_ms=0.1, backbone_items=2, selected_valid_samples=32000,
                    selected_tensor_samples=32000, peak_rss_mib=1200.0,
                    cgroup_sampled_peak_mib=1300.0, cgroup_hwm_cumulative_mib=3100.0,
                    swap_mib=0.0, cgroup_oom_events=0)
        rows = [
            # B0: u1 median=200, u2 median=400
            {**base, "utt_id": "u1", "condition": "B0", "batch_policy": "single_full_utterance", "e2e_ms": 190.0, "backbone_ms": 188.0, "rtf": 0.076, "status": "ok"},
            {**base, "utt_id": "u1", "condition": "B0", "batch_policy": "single_full_utterance", "e2e_ms": 200.0, "backbone_ms": 198.0, "rtf": 0.080, "status": "ok"},
            {**base, "utt_id": "u1", "condition": "B0", "batch_policy": "single_full_utterance", "e2e_ms": 500.0, "backbone_ms": 498.0, "rtf": 0.200, "status": "ok"},
            {**base, "utt_id": "u2", "condition": "B0", "batch_policy": "single_full_utterance", "e2e_ms": 400.0, "backbone_ms": 398.0, "rtf": 0.160, "status": "ok"},
            # B5: u1 median=100 (2.0x faster), u2 fails (oom -> excluded from latency, counted in failures!)
            {**base, "utt_id": "u1", "condition": "B5", "batch_policy": "same_length_bucket", "e2e_ms": 100.0, "backbone_ms": 96.0, "rtf": 0.040, "status": "ok"},
            {**base, "utt_id": "u2", "condition": "B5", "batch_policy": "same_length_bucket", "e2e_ms": "", "backbone_ms": "", "rtf": "", "status": "oom"},
        ]
        s = summarize_cpu_metrics(rows)
        b5_all = [x for x in s if x["condition"] == "B5" and x["scope"] == "ALL"][0]
        self.assertEqual(b5_all["n_requests_total"], 2)
        self.assertEqual(b5_all["n_ok"], 1)
        self.assertEqual(b5_all["n_oom"], 1)
        self.assertAlmostEqual(b5_all["coverage_frac"], 0.5, places=6)
        self.assertAlmostEqual(b5_all["e2e_p50_utt_median_ms"], 100.0, places=6)
        self.assertAlmostEqual(b5_all["paired_speedup_vs_b0_p50"], 2.0, places=6)
        self.assertAlmostEqual(b5_all["paired_delta_vs_b0_p50_ms"], 100.0, places=6)

    def test_overlap_composite_key_regression(self):
        k0 = feature_profile_key(environment_id="e", workload_kind="real", sample_id="u1", w_c=1.0,
                                 overlap=0.0, r=0.5, feature_cfg_hash="h1", batch_policy="bucket")
        k5 = feature_profile_key(environment_id="e", workload_kind="real", sample_id="u1", w_c=1.0,
                                 overlap=0.5, r=0.5, feature_cfg_hash="h1", batch_policy="bucket")
        self.assertNotEqual(k0, k5)


if __name__ == "__main__":
    unittest.main()
