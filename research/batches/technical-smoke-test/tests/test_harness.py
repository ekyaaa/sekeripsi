#!/usr/bin/env python3
"""Unit tests for Phase 5B technical smoke test harness.

NOTE: Mocked tests verify harness logic, accounting, spy counters, timer schema,
failure retention, feature sanity, and environment classification ONLY. They do
NOT prove real Emotion2Vec+ Large checkpoint or CPU feasibility.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
DESIGN_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "design-alignment" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(DESIGN_SCRIPTS_DIR))

import bag_budget as bb  # noqa: E402
from backbone_runner import BackboneCallStats, MockEmbeddingBackbone  # noqa: E402
from env_probe import (  # noqa: E402
    BYTES_4GB_DECIMAL,
    ResourceSampler,
    classify_environment_label,
    detect_cgroup_limits,
)
from features import FeatureConfig, LightweightFeatureExtractor  # noqa: E402
from run_benchmark import (  # noqa: E402
    RAW_CSV_COLUMNS,
    execute_single_run,
    select_indices_for_condition,
)
from summarize_results import merge_and_summarize  # noqa: E402
from workload_builder import (  # noqa: E402
    WorkloadSample,
    build_synthetic_workload,
    generate_synthetic_waveform,
    sha256_array,
)


class FailingMockBackbone(MockEmbeddingBackbone):
    def __init__(self, exc: Exception) -> None:
        super().__init__()
        self._exc = exc

    def embed_items(self, items: list[np.ndarray], *, policy: str = "sequential_official") -> np.ndarray:
        raise self._exc


class ChunkAndSelectorTests(unittest.TestCase):
    def test_chunk_coverage_and_bounds(self):
        w = bb.s_to_samples(1.0)
        # L < w
        ch_short = bb.make_chunks(w // 2, w, w)
        self.assertEqual(len(ch_short), 1)
        self.assertEqual(ch_short[0].valid_len, w // 2)
        # Exact multiple
        ch_exact = bb.make_chunks(3 * w, w, w)
        self.assertEqual(len(ch_exact), 3)
        self.assertTrue(all(c.valid_len == w for c in ch_exact))
        # Short tail preserved
        ch_tail = bb.make_chunks(2 * w + 37, w, w)
        self.assertEqual(len(ch_tail), 3)
        self.assertEqual(ch_tail[-1].valid_len, 37)
        self.assertEqual(sum(c.valid_len for c in ch_tail), 2 * w + 37)
        # Invalid
        with self.assertRaises(ValueError):
            bb.make_chunks(0, w, w)

    def test_eligibility_and_no_padding_leakage(self):
        self.assertEqual(bb.stratum(3, bb.budget_k(3, 0.5)), "eligible_1_lt_K_lt_N")
        self.assertEqual(bb.stratum(3, bb.budget_k(3, 0.25)), "K1_lt_N")
        sel = bb.topk([0.2, 0.2, 99.0], 2, valid=[True, True, False])
        self.assertEqual(sel, [0, 1])

    def test_tail_vs_full_deterministic_selection(self):
        w = bb.s_to_samples(1.0)
        ch = bb.make_chunks(2 * w + 4000, w, w)  # N=3, K=2
        sel_full = select_indices_for_condition("P-K-full", ch, 2)
        sel_tail = select_indices_for_condition("P-K-tail", ch, 2)
        self.assertEqual(sel_full, [0, 1])
        self.assertEqual(sel_tail, [0, 2])
        acc_full = bb.duration_accounting(ch, sel_full, w)
        acc_tail = bb.duration_accounting(ch, sel_tail, w)
        self.assertEqual(acc_full["items"], acc_tail["items"])
        self.assertGreater(acc_full["valid_samples"], acc_tail["valid_samples"])


class SpyCounterAndZeroSkipLeakTests(unittest.TestCase):
    def _make_sample(self, dur_s: float = 5.0) -> tuple[WorkloadSample, np.ndarray]:
        wav = generate_synthetic_waveform(dur_s, seed=1234)
        s = WorkloadSample(
            sample_id="test_syn_5s",
            workload_kind="synthetic",
            dataset="synthetic_technical",
            split_role="synthetic",
            fold_or_group="synthetic",
            speaker_anon="syn_none",
            duration_s=len(wav) / 16000.0,
            num_samples=len(wav),
            sample_rate=16000,
            seed=1234,
            audio_sha256=sha256_array(wav),
            source_rel_note="unit_test",
        )
        return s, wav

    def test_skipped_chunks_never_enter_backbone(self):
        sample, wav = self._make_sample(5.0)  # N=5 at w=1s, K=3 at r=0.50
        w = bb.s_to_samples(1.0)
        chunks = bb.make_chunks(len(wav), w, w)
        all_hashes = [
            sha256_array(wav[c.start : c.start + c.valid_len])[:12] for c in chunks
        ]
        #Wait: backbone hashes raw bytes directly (same float32 contiguous)
        import hashlib
        chunk_hashes = [
            hashlib.sha256(wav[c.start : c.start + c.valid_len].tobytes()).hexdigest()[:12]
            for c in chunks
        ]
        mock_bb = MockEmbeddingBackbone()
        row = execute_single_run(
            backbone=mock_bb,
            feat_extractor=None,
            wav=wav,
            sample=sample,
            condition="P-K-det",
            chunk_s=1.0,
            overlap=0.0,
            r=0.50,
            call_policy="sequential_official",
            cold_or_warm="warm",
            repetition=0,
            run_id="ut_run",
            environment_id="ut_env",
            environment_label="UNCONSTRAINED_HOST",
        )
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["N"], 5)
        self.assertEqual(row["K"], 3)
        self.assertEqual(row["encoder_items"], 3)
        self.assertEqual(row["forward_calls"], 3)
        sel_idx = [0, 2, 4]  # uniform_k(5, 3) -> [0, 2, 4]
        self.assertEqual(bb.uniform_k(5, 3), sel_idx)
        expected_seen = [chunk_hashes[i] for i in sel_idx]
        skipped_hashes = {chunk_hashes[i] for i in range(5) if i not in sel_idx}
        self.assertEqual(mock_bb.seen_item_hashes, expected_seen)
        for sh in skipped_hashes:
            self.assertNotIn(sh, mock_bb.seen_item_hashes)

    def test_batched_vs_sequential_call_count_distinct_from_K(self):
        sample, wav = self._make_sample(5.0)
        mock_bb = MockEmbeddingBackbone(batch_supported=True)
        row_seq = execute_single_run(
            backbone=mock_bb,
            feat_extractor=None,
            wav=wav,
            sample=sample,
            condition="P-K-det",
            chunk_s=1.0,
            overlap=0.0,
            r=0.50,
            call_policy="sequential_official",
            cold_or_warm="warm",
            repetition=0,
            run_id="ut",
            environment_id="ut",
            environment_label="UNCONSTRAINED_HOST",
        )
        row_bat = execute_single_run(
            backbone=mock_bb,
            feat_extractor=None,
            wav=wav,
            sample=sample,
            condition="P-K-det",
            chunk_s=1.0,
            overlap=0.0,
            r=0.50,
            call_policy="batched_validated",
            cold_or_warm="warm",
            repetition=0,
            run_id="ut",
            environment_id="ut",
            environment_label="UNCONSTRAINED_HOST",
        )
        self.assertEqual(row_seq["encoder_items"], 3)
        self.assertEqual(row_seq["forward_calls"], 3)
        self.assertEqual(row_bat["encoder_items"], 3)
        self.assertEqual(row_bat["forward_calls"], 1)

    def test_timer_schema_missing_semantics_and_failure_retention(self):
        sample, wav = self._make_sample(2.0)
        mock_bb = MockEmbeddingBackbone()
        row = execute_single_run(
            backbone=mock_bb,
            feat_extractor=None,
            wav=wav,
            sample=sample,
            condition="B0-tech",
            chunk_s=None,
            overlap=None,
            r=None,
            call_policy="sequential_official",
            cold_or_warm="cold_first_forward",
            repetition=0,
            run_id="ut",
            environment_id="ut",
            environment_label="UNCONSTRAINED_HOST",
        )
        # Verify exact schema and missing value semantics (never fake 0 for MIL!)
        for col in RAW_CSV_COLUMNS:
            self.assertIn(col, row)
        self.assertEqual(row["mil_selector_ms"], "NOT_MEASURED")
        self.assertEqual(row["feature_ms"], "N/A")
        self.assertEqual(row["selector_det_ms"], "N/A")
        self.assertEqual(row["cold_or_warm"], "cold_first_forward")
        self.assertGreaterEqual(row["end_to_end_ms"], row["backbone_ms"])

        # Failure retention (OOM / MemoryError)
        fail_bb = FailingMockBackbone(MemoryError("simulated OOM"))
        fail_row = execute_single_run(
            backbone=fail_bb,
            feat_extractor=None,
            wav=wav,
            sample=sample,
            condition="B0-tech",
            chunk_s=None,
            overlap=None,
            r=None,
            call_policy="sequential_official",
            cold_or_warm="warm",
            repetition=1,
            run_id="ut",
            environment_id="ut",
            environment_label="UNCONSTRAINED_HOST",
        )
        self.assertEqual(fail_row["status"], "oom")
        self.assertIn("MemoryError", fail_row["error"])
        self.assertIsNone(fail_row["end_to_end_ms"])


class LightweightFeatureTests(unittest.TestCase):
    def test_feature_extractor_finite_and_edge_cases(self):
        ext = LightweightFeatureExtractor(FeatureConfig())
        wav = generate_synthetic_waveform(1.0, seed=42)
        vec = ext.extract_chunk(wav)
        self.assertEqual(vec.shape, (ext.feature_dim,))
        self.assertEqual(vec.dtype, np.float32)
        self.assertTrue(np.all(np.isfinite(vec)))

        # Silence: voiced_frac and voiced_f0 must be 0.0, finite
        sil = np.zeros(16000, dtype=np.float32)
        vec_sil = ext.extract_chunk(sil)
        self.assertTrue(np.all(np.isfinite(vec_sil)))
        self.assertEqual(vec_sil[-3], 0.0)  # voiced_frac
        self.assertEqual(vec_sil[-2], 0.0)  # f0_mean

        # Ultra-short tail (< win_length = 400 samples)
        tiny = np.full(17, 0.1, dtype=np.float32)
        vec_tiny = ext.extract_chunk(tiny)
        self.assertEqual(vec_tiny.shape, (ext.feature_dim,))
        self.assertTrue(np.all(np.isfinite(vec_tiny)))

        # NaN/inf must be rejected
        bad = wav.copy()
        bad[10] = np.nan
        with self.assertRaises(ValueError):
            ext.extract_chunk(bad)


class EnvironmentDetectionAndSamplerTests(unittest.TestCase):
    def test_environment_label_classification(self):
        hard_cg = {"hard_cpu_limited": True, "hard_memory_limited": True}
        soft_cg = {"hard_cpu_limited": False, "hard_memory_limited": False}
        self.assertEqual(
            classify_environment_label(hard_cg, is_target_vps=False, thread_limit_applied=True),
            "HARD_LIMITED_CONTAINER_PROXY",
        )
        self.assertEqual(
            classify_environment_label(
                soft_cg,
                is_target_vps=True,
                host_cpu_count=2,
                host_mem_total_bytes=4_056_002_560,
            ),
            "ACTUAL_TARGET_VPS",
        )
        # Claiming target VPS on an 8-CPU 16GB laptop must NOT produce ACTUAL_TARGET_VPS
        self.assertNotEqual(
            classify_environment_label(
                soft_cg,
                is_target_vps=True,
                thread_limit_applied=True,
                host_cpu_count=8,
                host_mem_total_bytes=16_000_000_000,
            ),
            "ACTUAL_TARGET_VPS",
        )
        self.assertEqual(
            classify_environment_label(soft_cg, thread_limit_applied=True),
            "THREAD_LIMITED_HOST",
        )
        self.assertEqual(
            classify_environment_label(soft_cg, thread_limit_applied=False),
            "UNCONSTRAINED_HOST",
        )

    def test_resource_sampler_and_cgroup_probe(self):
        cg = detect_cgroup_limits()
        self.assertIn("cgroup_version", cg)
        with ResourceSampler(interval_ms=10.0) as smp:
            _ = np.zeros(10000, dtype=np.float32)
        summary = smp.summary()
        self.assertGreaterEqual(summary["sample_count"], 2)
        self.assertGreater(summary["peak_rss_mb"], 0.0)


class SummarizerSeparationTests(unittest.TestCase):
    def test_synthetic_and_real_never_blended(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            raw_p = td_path / "raw.csv"
            feat_p = td_path / "feat.csv"
            # Build minimal mock rows for 1 synthetic + 1 real_dev sample
            syn_samples, syn_audio = build_synthetic_workload(
                durations_s=[2.0], samples_per_duration=1, include_edge_cases=False
            )
            mock_bb = MockEmbeddingBackbone()
            real_s = WorkloadSample(
                sample_id="emodb_dev_001",
                workload_kind="real_dev_emodb",
                dataset="Emo-DB",
                split_role="development",
                fold_or_group="dev_8spk",
                speaker_anon="emodb_spk_test",
                duration_s=2.0,
                num_samples=32000,
                sample_rate=16000,
                seed=20261211,
                audio_sha256="abc",
                source_rel_note="ut",
            )
            rows = []
            for s, w in [(syn_samples[0], syn_audio[syn_samples[0].sample_id]), (real_s, syn_audio[syn_samples[0].sample_id])]:
                for cond, wc, ov, rv in [("B0-tech", None, None, None), ("B1-tech", 1.0, 0.0, 1.0), ("P-K-det", 1.0, 0.0, 0.5)]:
                    rows.append(
                        execute_single_run(
                            backbone=mock_bb,
                            feat_extractor=None,
                            wav=w,
                            sample=s,
                            condition=cond,
                            chunk_s=wc,
                            overlap=ov,
                            r=rv,
                            call_policy="sequential_official",
                            cold_or_warm="warm",
                            repetition=0,
                            run_id="ut",
                            environment_id="ut",
                            environment_label="HARD_LIMITED_CONTAINER_PROXY",
                        )
                    )
            import csv
            with raw_p.open("w", encoding="utf-8", newline="") as f:
                wr = csv.DictWriter(f, fieldnames=RAW_CSV_COLUMNS)
                wr.writeheader()
                wr.writerows(rows)
            res = merge_and_summarize(
                [raw_p],
                [feat_p],
                td_path / "merged.csv",
                td_path / "summary.csv",
                td_path / "analysis.json",
            )
            wkinds = {r["workload_kind"] for r in res["summary_rows"]}
            self.assertEqual(wkinds, {"synthetic", "real_dev_emodb"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
