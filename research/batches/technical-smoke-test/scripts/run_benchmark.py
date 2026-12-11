#!/usr/bin/env python3
"""Phase 5B Reproducible CPU Smoke Test & Feasibility Benchmark CLI.

Executes Gate P1 & P2-technical measurements:
- B0-tech (full utterance, 1 item / 1 call)
- B1-tech (all N chunks)
- P-K-det (deterministic K-chunk proxy via uniform_k; NOT trained MIL / NOT B5)
- P-K-tail vs P-K-full (sensitivity to valid tail length vs full chunks)
- Candidate lightweight acoustic feature extraction profiling (MFCC+F0+RMS+ZCR)
- Sequential official vs validated true batching (when proven equivalent)

Strictly separates cold load vs warm inference, records every repetition including
failures/timeouts/OOMs, never claims trained MIL latency (mil_selector_ms=null),
and emits sanitized CSV/JSON artifacts without private paths or hostnames.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import signal
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
DESIGN_SCRIPTS_DIR = REPO_ROOT / "research" / "batches" / "design-alignment" / "scripts"
if str(DESIGN_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(DESIGN_SCRIPTS_DIR))

import bag_budget as bb  # noqa: E402
from backbone_runner import EmbeddingBackbone, Emotion2VecCPUBackbone, MockEmbeddingBackbone  # noqa: E402
from env_probe import ResourceSampler, collect_environment_fingerprint, read_memory_snapshot  # noqa: E402
from features import FeatureConfig, LightweightFeatureExtractor  # noqa: E402
from workload_builder import (  # noqa: E402
    WorkloadSample,
    build_real_dev_workload,
    build_synthetic_workload,
    generate_synthetic_waveform,
)


RAW_CSV_COLUMNS = [
    "run_id",
    "environment_id",
    "environment_label",
    "workload_kind",
    "dataset",
    "split_role",
    "sample_id",
    "speaker_anon",
    "duration_s",
    "L_samples",
    "condition",
    "chunk_s",
    "overlap",
    "r",
    "N",
    "K",
    "stratum",
    "selected_idx",
    "selected_valid_samples",
    "selected_padded_samples",
    "unique_samples",
    "encoder_items",
    "forward_calls",
    "encoder_input_frames",
    "call_policy",
    "cold_or_warm",
    "repetition",
    "preprocess_ms",
    "feature_ms",
    "selector_det_ms",
    "mil_selector_ms",
    "backbone_ms",
    "aggregation_proxy_ms",
    "stage_sum_ms",
    "residual_ms",
    "inference_no_io_ms",
    "end_to_end_ms",
    "rtf_e2e",
    "rtf_backbone",
    "peak_rss_mb",
    "end_rss_mb",
    "ru_maxrss_mb",
    "peak_tree_rss_mb",
    "cgroup_peak_sampled_mb",
    "cgroup_hwm_peak_mb",
    "cgroup_swap_peak_mb",
    "host_swap_peak_mb",
    "status",
    "error",
]


class RunTimeoutError(TimeoutError):
    pass


def _timeout_handler(signum, frame):
    raise RunTimeoutError("Condition execution exceeded per-run timeout")


def select_indices_for_condition(
    condition: str, chunks: list[bb.Chunk], k: int
) -> list[int]:
    """Deterministic index selection for technical proxy conditions."""
    n = len(chunks)
    if condition == "B0-tech":
        return [0]
    if condition == "B1-tech":
        return list(range(n))
    if condition == "P-K-det":
        return bb.uniform_k(n, k)
    if condition == "P-K-full":
        return list(range(k))
    if condition == "P-K-tail":
        if k == 1:
            return [n - 1]
        return list(range(k - 1)) + [n - 1]
    raise ValueError(f"Unknown technical condition: {condition}")


def execute_single_run(
    *,
    backbone: EmbeddingBackbone,
    feat_extractor: LightweightFeatureExtractor | None,
    wav: np.ndarray,
    sample: WorkloadSample,
    condition: str,
    chunk_s: float | None,
    overlap: float | None,
    r: float | None,
    call_policy: str,
    cold_or_warm: str,
    repetition: int,
    run_id: str,
    environment_id: str,
    environment_label: str,
    profile_features: bool = False,
    decode_io_overhead_ms: float = 0.0,
    timeout_s: int = 120,
    sampler_interval_ms: float = 20.0,
) -> dict[str, Any]:
    """Execute one timed condition run with strict stage & memory instrumentation."""
    L = int(len(wav))
    backbone.stats.reset()

    base_row: dict[str, Any] = {
        "run_id": run_id,
        "environment_id": environment_id,
        "environment_label": environment_label,
        "workload_kind": sample.workload_kind,
        "dataset": sample.dataset,
        "split_role": sample.split_role,
        "sample_id": sample.sample_id,
        "speaker_anon": sample.speaker_anon,
        "duration_s": round(sample.duration_s, 6),
        "L_samples": L,
        "condition": condition,
        "chunk_s": chunk_s if chunk_s is not None else "N/A",
        "overlap": overlap if overlap is not None else "N/A",
        "r": r if r is not None else "N/A",
        "N": None,
        "K": None,
        "stratum": "N/A",
        "selected_idx": "N/A",
        "selected_valid_samples": None,
        "selected_padded_samples": None,
        "unique_samples": None,
        "encoder_items": None,
        "forward_calls": None,
        "encoder_input_frames": None,
        "call_policy": call_policy,
        "cold_or_warm": cold_or_warm,
        "repetition": repetition,
        "preprocess_ms": None,
        "feature_ms": "N/A",
        "selector_det_ms": "N/A",
        "mil_selector_ms": "NOT_MEASURED",
        "backbone_ms": None,
        "aggregation_proxy_ms": None,
        "stage_sum_ms": None,
        "residual_ms": None,
        "inference_no_io_ms": None,
        "end_to_end_ms": None,
        "rtf_e2e": None,
        "rtf_backbone": None,
        "peak_rss_mb": None,
        "end_rss_mb": None,
        "ru_maxrss_mb": None,
        "peak_tree_rss_mb": None,
        "cgroup_peak_sampled_mb": None,
        "cgroup_hwm_peak_mb": None,
        "cgroup_swap_peak_mb": None,
        "host_swap_peak_mb": None,
        "status": "error",
        "error": "",
    }

    old_handler = None
    has_sigalrm = hasattr(signal, "SIGALRM")
    if has_sigalrm and timeout_s > 0:
        old_handler = signal.signal(signal.SIGALRM, _timeout_handler)
        signal.alarm(timeout_s)

    try:
        with ResourceSampler(interval_ms=sampler_interval_ms) as sampler:
            t_total_start = time.perf_counter_ns()

            # Stage 1: Preprocess & candidate chunking
            t0 = time.perf_counter_ns()
            wav_clean = np.ascontiguousarray(wav, dtype=np.float32)
            if condition == "B0-tech":
                chunks = [bb.Chunk(index=0, start=0, valid_len=L)]
                w_samp = L
                n_chunks = 1
                k_sel = 1
                strat = "B0_full"
                candidate_wavs = [wav_clean]
            else:
                assert chunk_s is not None and overlap is not None and r is not None
                w_samp = bb.s_to_samples(chunk_s, bb.SAMPLE_RATE)
                h_samp = int(w_samp * (1.0 - overlap))
                chunks = bb.make_chunks(L, w_samp, h_samp)
                n_chunks = len(chunks)
                k_sel = n_chunks if condition == "B1-tech" else bb.budget_k(n_chunks, r)
                strat = bb.stratum(n_chunks, k_sel)
                candidate_wavs = [wav_clean[c.start : c.start + c.valid_len] for c in chunks]
            t1 = time.perf_counter_ns()
            preprocess_ms = (t1 - t0) / 1e6

            # Stage 2: Optional lightweight acoustic feature extraction on ALL N candidates
            feature_ms_val: float | str = "N/A"
            if profile_features and feat_extractor is not None and condition != "B0-tech":
                tf0 = time.perf_counter_ns()
                feat_mat = feat_extractor.extract_bag(candidate_wavs)
                if feat_mat.shape[0] != n_chunks or not np.all(np.isfinite(feat_mat)):
                    raise RuntimeError("Invalid lightweight feature matrix")
                tf1 = time.perf_counter_ns()
                feature_ms_val = round((tf1 - tf0) / 1e6, 4)

            # Stage 3: Deterministic proxy index selection (NOT trained MIL)
            selector_det_ms_val: float | str = "N/A"
            if condition == "B0-tech":
                sel_idx = [0]
                selected_wavs = candidate_wavs
            else:
                ts0 = time.perf_counter_ns()
                sel_idx = select_indices_for_condition(condition, chunks, k_sel)
                selected_wavs = [candidate_wavs[i] for i in sel_idx]
                ts1 = time.perf_counter_ns()
                selector_det_ms_val = round((ts1 - ts0) / 1e6, 4)

            acc = bb.duration_accounting(chunks, sel_idx, w_samp)

            # Stage 4: Frozen backbone inference on ONLY selected chunks
            tb0 = time.perf_counter_ns()
            embs = backbone.embed_items(selected_wavs, policy=call_policy)
            tb1 = time.perf_counter_ns()
            backbone_ms = (tb1 - tb0) / 1e6

            # Verify zero skipped chunks entered the backbone
            if backbone.stats.encoder_items != len(sel_idx):
                raise RuntimeError(
                    f"Backbone item count mismatch: processed {backbone.stats.encoder_items} != selected {len(sel_idx)}"
                )

            # Stage 5: Proxy aggregation (uniform mean pooling over selected chunk embeddings)
            ta0 = time.perf_counter_ns()
            utt_emb = np.mean(embs, axis=0)
            if not np.all(np.isfinite(utt_emb)):
                raise RuntimeError("Non-finite aggregated utterance embedding")
            ta1 = time.perf_counter_ns()
            agg_ms = (ta1 - ta0) / 1e6

            t_total_end = time.perf_counter_ns()
            inference_no_io_ms = (t_total_end - t_total_start) / 1e6
            end_to_end_ms = inference_no_io_ms + decode_io_overhead_ms

        mem_sum = sampler.summary()

        stage_sum = preprocess_ms + backbone_ms + agg_ms
        if isinstance(feature_ms_val, float):
            stage_sum += feature_ms_val
        if isinstance(selector_det_ms_val, float):
            stage_sum += selector_det_ms_val
        residual_ms = inference_no_io_ms - stage_sum

        base_row.update(
            {
                "N": n_chunks,
                "K": k_sel,
                "stratum": strat,
                "selected_idx": json.dumps(sel_idx),
                "selected_valid_samples": acc["valid_samples"],
                "selected_padded_samples": backbone.stats.padded_samples,
                "unique_samples": acc["unique_samples"],
                "encoder_items": backbone.stats.encoder_items,
                "forward_calls": backbone.stats.forward_calls,
                "encoder_input_frames": backbone.stats.encoder_input_frames,
                "preprocess_ms": round(preprocess_ms, 4),
                "feature_ms": feature_ms_val,
                "selector_det_ms": selector_det_ms_val,
                "mil_selector_ms": "NOT_MEASURED",
                "backbone_ms": round(backbone_ms, 4),
                "aggregation_proxy_ms": round(agg_ms, 4),
                "stage_sum_ms": round(stage_sum, 4),
                "residual_ms": round(residual_ms, 4),
                "inference_no_io_ms": round(inference_no_io_ms, 4),
                "end_to_end_ms": round(end_to_end_ms, 4),
                "rtf_e2e": round((end_to_end_ms / 1000.0) / sample.duration_s, 6),
                "rtf_backbone": round((backbone_ms / 1000.0) / sample.duration_s, 6),
                "peak_rss_mb": mem_sum.get("peak_rss_mb"),
                "end_rss_mb": mem_sum.get("end_rss_mb"),
                "ru_maxrss_mb": mem_sum.get("ru_maxrss_mb"),
                "peak_tree_rss_mb": mem_sum.get("peak_tree_rss_mb"),
                "cgroup_peak_sampled_mb": mem_sum.get("cgroup_peak_sampled_mb"),
                "cgroup_hwm_peak_mb": mem_sum.get("cgroup_hwm_peak_mb"),
                "cgroup_swap_peak_mb": mem_sum.get("cgroup_swap_peak_mb"),
                "host_swap_peak_mb": mem_sum.get("host_swap_peak_mb"),
                "status": "ok",
                "error": "",
            }
        )
    except RunTimeoutError as exc:
        base_row["status"] = "timeout"
        base_row["error"] = str(exc)
    except MemoryError as exc:
        base_row["status"] = "oom"
        base_row["error"] = f"MemoryError: {exc}"
    except Exception as exc:
        base_row["status"] = "error"
        base_row["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        if has_sigalrm and timeout_s > 0:
            signal.alarm(0)
            if old_handler is not None:
                signal.signal(signal.SIGALRM, old_handler)

    return base_row


def build_condition_grid(
    sample: WorkloadSample,
    *,
    include_extended_grid: bool = True,
    policies: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Build disciplined P2-technical condition grid without Cartesian explosion."""
    pols = policies or ["sequential_official"]
    specs: list[dict[str, Any]] = []

    # B0-tech: full utterance (1 item, 1 call; sequential_official only since B=1)
    specs.append(
        {
            "condition": "B0-tech",
            "chunk_s": None,
            "overlap": None,
            "r": None,
            "call_policy": "sequential_official",
            "profile_features": False,
        }
    )

    # Primary non-overlap grid: 1.0s and 1.5s across policies; 2.0s candidate (sequential + batched for r=0.50)
    for w_c in (1.0, 1.5):
        for pol in pols:
            # B1-tech: all N chunks (r=1.0 control)
            specs.append(
                {
                    "condition": "B1-tech",
                    "chunk_s": w_c,
                    "overlap": 0.0,
                    "r": 1.0,
                    "call_policy": pol,
                    "profile_features": False,
                }
            )
            # P-K-det r=0.50 (primary)
            specs.append(
                {
                    "condition": "P-K-det",
                    "chunk_s": w_c,
                    "overlap": 0.0,
                    "r": 0.50,
                    "call_policy": pol,
                    "profile_features": False,
                }
            )
        # P-K-det r=0.25 stress case on 1.0s & 1.5s (sequential + batched on 1.0s)
        specs.append(
            {
                "condition": "P-K-det",
                "chunk_s": w_c,
                "overlap": 0.0,
                "r": 0.25,
                "call_policy": "sequential_official",
                "profile_features": False,
            }
        )
        if w_c == 1.0 and len(pols) > 1:
            specs.append(
                {
                    "condition": "P-K-det",
                    "chunk_s": w_c,
                    "overlap": 0.0,
                    "r": 0.25,
                    "call_policy": pols[-1],
                    "profile_features": False,
                }
            )

    if include_extended_grid:
        # 2.0s candidate (non-overlap, r=1.0 B1 and r=0.50 P-K-det)
        specs.append(
            {
                "condition": "B1-tech",
                "chunk_s": 2.0,
                "overlap": 0.0,
                "r": 1.0,
                "call_policy": "sequential_official",
                "profile_features": False,
            }
        )
        specs.append(
            {
                "condition": "P-K-det",
                "chunk_s": 2.0,
                "overlap": 0.0,
                "r": 0.50,
                "call_policy": "sequential_official",
                "profile_features": False,
            }
        )
        if len(pols) > 1:
            specs.append(
                {
                    "condition": "P-K-det",
                    "chunk_s": 2.0,
                    "overlap": 0.0,
                    "r": 0.50,
                    "call_policy": pols[-1],
                    "profile_features": False,
                }
            )

    # Tail sensitivity check (P-K-full vs P-K-tail) when last chunk is strictly shorter than w
    w_1s = bb.s_to_samples(1.0)
    chunks_1s = bb.make_chunks(sample.num_samples, w_1s, w_1s)
    k_1s = bb.budget_k(len(chunks_1s), 0.50)
    if len(chunks_1s) >= 2 and k_1s < len(chunks_1s) and chunks_1s[-1].valid_len < w_1s:
        for pol in pols:
            for cond in ("P-K-full", "P-K-tail"):
                specs.append(
                    {
                        "condition": cond,
                        "chunk_s": 1.0,
                        "overlap": 0.0,
                        "r": 0.50,
                        "call_policy": pol,
                        "profile_features": False,
                    }
                )

    # Small technical sanity check for historical 3.0s and 50% overlap (only on selected durations)
    if include_extended_grid and sample.workload_kind == "synthetic" and sample.duration_s in (3.0, 5.0, 8.0):
        # Historical 3.0s non-overlap r=0.50
        specs.append(
            {
                "condition": "P-K-det",
                "chunk_s": 3.0,
                "overlap": 0.0,
                "r": 0.50,
                "call_policy": "sequential_official",
                "profile_features": False,
            }
        )
        # 50% overlap sanity check at 1.0s, r=0.50
        specs.append(
            {
                "condition": "P-K-det",
                "chunk_s": 1.0,
                "overlap": 0.5,
                "r": 0.50,
                "call_policy": "sequential_official",
                "profile_features": False,
            }
        )

    return specs


def measure_wav_decode_overhead_ms(path: Path) -> float:
    """Measure real WAV file read + PCM int16->float32 decode wall time."""
    import wave

    t0 = time.perf_counter_ns()
    with wave.open(str(path), "rb") as wf:
        pcm = wf.readframes(wf.getnframes())
    _ = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    t1 = time.perf_counter_ns()
    return (t1 - t0) / 1e6


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 5B Emotion2Vec+ Large CPU Benchmark")
    parser.add_argument("--checkpoint-dir", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--environment-id", type=str, required=True)
    parser.add_argument("--is-target-vps", action="store_true")
    parser.add_argument("--competing-workload", type=str, default="none_observed")
    parser.add_argument("--memory-definition", type=str, default="4GB_DECIMAL_4000000000B")
    parser.add_argument("--git-commit", type=str, default="d57d648b33c963125446a4da431326ab1926d673")
    parser.add_argument("--cremad-dir", type=Path, default=None)
    parser.add_argument("--emodb-dir", type=Path, default=None)
    parser.add_argument(
        "--cremad-exclusion-csv",
        type=Path,
        default=REPO_ROOT / "research" / "batches" / "design-alignment" / "crema-d-exclusion-manifest.csv",
    )
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--interop-threads", type=int, default=1)
    parser.add_argument("--seed", type=int, default=20261211)
    parser.add_argument("--warmup", type=int, default=2)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--synthetic-per-dur", type=int, default=2)
    parser.add_argument("--cremad-n", type=int, default=16)
    parser.add_argument("--emodb-n", type=int, default=12)
    parser.add_argument("--timeout-s", type=int, default=180)
    parser.add_argument("--sampler-interval-ms", type=float, default=20.0)
    parser.add_argument("--skip-real-audio", action="store_true")
    parser.add_argument("--compact-vps-suite", action="store_true", help="Smaller targeted matrix for slow/shared VPS")
    parser.add_argument("--dry-run-mock", action="store_true")
    args = parser.parse_args()

    os.environ["OMP_NUM_THREADS"] = str(args.threads)
    os.environ["MKL_NUM_THREADS"] = str(args.threads)
    os.environ["OPENBLAS_NUM_THREADS"] = str(args.threads)
    os.environ["NUMEXPR_NUM_THREADS"] = str(args.threads)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    run_id = f"{args.environment_id}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"

    # 1. Cold start & model load timing
    cold_stats: dict[str, Any] = {
        "run_id": run_id,
        "environment_id": args.environment_id,
        "mem_before_load": read_memory_snapshot(),
    }
    t_load_start = time.perf_counter_ns()
    with ResourceSampler(interval_ms=args.sampler_interval_ms) as sampler_load:
        if args.dry_run_mock:
            backbone: EmbeddingBackbone = MockEmbeddingBackbone()
            batch_val_report = {"mode": "MOCK_ONLY"}
        else:
            if args.checkpoint_dir is None or not args.checkpoint_dir.exists():
                raise SystemExit("ERROR: --checkpoint-dir is required for real benchmark")
            real_bb = Emotion2VecCPUBackbone(
                args.checkpoint_dir,
                threads=args.threads,
                interop_threads=args.interop_threads,
            )
            backbone = real_bb
            # Validate batching equivalence BEFORE running timed benchmark
            w_a = generate_synthetic_waveform(1.0, seed=7001)
            w_b = generate_synthetic_waveform(1.0, seed=7002)
            w_c = generate_synthetic_waveform(0.45, seed=7003)
            batch_val_report = real_bb.validate_batching(w_a, w_b, w_c)
    cold_load_ms = round((time.perf_counter_ns() - t_load_start) / 1e6, 3)

    cold_stats["model_load_and_batch_validation_ms"] = cold_load_ms
    cold_stats["load_mem_summary"] = sampler_load.summary()
    cold_stats["warm_resident_after_load"] = read_memory_snapshot()
    cold_stats["batch_status_label"] = backbone.batch_status_label
    cold_stats["batch_validation_report"] = batch_val_report

    # Collect environment fingerprint AFTER torch thread init
    env_fp = collect_environment_fingerprint(
        environment_id=args.environment_id,
        is_target_vps=args.is_target_vps,
        competing_workload_note=args.competing_workload,
        memory_definition=args.memory_definition,
        git_commit=args.git_commit,
        checkpoint_revision="6c303ba987b86b93193de93e34bb2b077a6bedc4",
        checkpoint_sha256="be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4",
        dtype="float32",
        concurrency=1,
    )
    env_label = env_fp["environment_label"]

    # 2. Build workloads (synthetic + real development-only)
    syn_durs = [1.0, 2.0, 3.0, 5.0, 8.0, 12.0] if args.compact_vps_suite else [1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0]
    syn_per = 1 if args.compact_vps_suite else args.synthetic_per_dur
    syn_samples, audio_map = build_synthetic_workload(
        durations_s=syn_durs,
        samples_per_duration=syn_per,
        base_seed=5000,
        include_edge_cases=not args.compact_vps_suite,
    )
    all_samples = list(syn_samples)
    real_audit: dict[str, Any] = {"status": "SKIPPED_BY_FLAG"}
    if not args.skip_real_audio:
        real_samples, real_audio, real_audit = build_real_dev_workload(
            cremad_dir=args.cremad_dir,
            emodb_dir=args.emodb_dir,
            cremad_exclusion_csv=args.cremad_exclusion_csv,
            cremad_target_n=args.cremad_n,
            emodb_target_n=args.emodb_n,
            split_seed=args.seed,
        )
        all_samples.extend(real_samples)
        audio_map.update(real_audio)

    # Determine active call policies
    active_policies = ["sequential_official"]
    if backbone.batch_supported and not args.dry_run_mock:
        active_policies.append("batched_validated")
    elif args.dry_run_mock:
        active_policies.append("batched_validated")

    feat_cfg = FeatureConfig()
    feat_extractor = LightweightFeatureExtractor(feat_cfg)

    # 3. Record explicit first cold forward (single 2.0s synthetic sample)
    rows: list[dict[str, Any]] = []
    first_sample = next((s for s in syn_samples if s.duration_s == 2.0), syn_samples[0])
    cold_row = execute_single_run(
        backbone=backbone,
        feat_extractor=feat_extractor,
        wav=audio_map[first_sample.sample_id],
        sample=first_sample,
        condition="B0-tech",
        chunk_s=None,
        overlap=None,
        r=None,
        call_policy="sequential_official",
        cold_or_warm="cold_first_forward",
        repetition=0,
        run_id=run_id,
        environment_id=args.environment_id,
        environment_label=env_label,
        timeout_s=args.timeout_s,
        sampler_interval_ms=args.sampler_interval_ms,
    )
    rows.append(cold_row)
    cold_stats["first_forward_row"] = cold_row

    # 4. Explicit warm-up runs before timed measurements
    warmup_durs = [1.0, 2.0]
    for w_i in range(args.warmup):
        for wd in warmup_durs:
            w_wav = generate_synthetic_waveform(wd, seed=8000 + w_i)
            for pol in active_policies:
                backbone.stats.reset()
                if pol == "sequential_official":
                    _ = backbone.embed_items([w_wav], policy=pol)
                else:
                    _ = backbone.embed_items([w_wav, w_wav], policy=pol)

    # 5. Profile candidate lightweight acoustic features separately on all workloads
    feature_profile_rows: list[dict[str, Any]] = []
    for sample in all_samples:
        if sample.workload_kind == "synthetic_edge":
            continue
        wav = audio_map[sample.sample_id]
        for w_c in (1.0, 1.5, 2.0):
            w_samp = bb.s_to_samples(w_c)
            chunks = bb.make_chunks(len(wav), w_samp, w_samp)
            cand_wavs = [wav[c.start : c.start + c.valid_len] for c in chunks]
            # Warm-up 1 pass
            _ = feat_extractor.extract_bag(cand_wavs)
            times_ms = []
            for _rep in range(max(5, args.repetitions)):
                t0 = time.perf_counter_ns()
                fmat = feat_extractor.extract_bag(cand_wavs)
                t1 = time.perf_counter_ns()
                if fmat.shape != (len(chunks), feat_extractor.feature_dim):
                    raise RuntimeError("Feature shape mismatch")
                times_ms.append((t1 - t0) / 1e6)
            feature_profile_rows.append(
                {
                    "environment_id": args.environment_id,
                    "workload_kind": sample.workload_kind,
                    "sample_id": sample.sample_id,
                    "duration_s": round(sample.duration_s, 6),
                    "chunk_s": w_c,
                    "N": len(chunks),
                    "feature_dim": feat_extractor.feature_dim,
                    "median_feature_ms": round(float(np.median(times_ms)), 4),
                    "p95_feature_ms": round(float(np.percentile(times_ms, 95)), 4),
                    "min_feature_ms": round(float(np.min(times_ms)), 4),
                    "max_feature_ms": round(float(np.max(times_ms)), 4),
                }
            )

    # 6. Main timed benchmark suite with randomized interleaved condition order
    rng = random.Random(args.seed)
    total_tasks: list[tuple[WorkloadSample, dict[str, Any], int]] = []

    for sample in all_samples:
        if sample.workload_kind == "synthetic_edge":
            # Edge cases run once (1 repetition) to verify robustness without skewing benchmark
            for cond, wc, ov, rv in [
                ("B0-tech", None, None, None),
                ("B1-tech", 1.0, 0.0, 1.0),
                ("P-K-det", 1.0, 0.0, 0.50),
            ]:
                total_tasks.append(
                    (
                        sample,
                        {
                            "condition": cond,
                            "chunk_s": wc,
                            "overlap": ov,
                            "r": rv,
                            "call_policy": "sequential_official",
                            "profile_features": False,
                        },
                        0,
                    )
                )
            continue

        if sample.workload_kind.startswith("real_dev"):
            # Real dev speech: primary 1.0s & 1.5s non-overlap r=0.50 + B0 + B1 (+ r=0.25 at 1.0s)
            specs = [
                {"condition": "B0-tech", "chunk_s": None, "overlap": None, "r": None, "call_policy": "sequential_official", "profile_features": False},
            ]
            for w_c in (1.0, 1.5):
                for pol in active_policies:
                    specs.append({"condition": "B1-tech", "chunk_s": w_c, "overlap": 0.0, "r": 1.0, "call_policy": pol, "profile_features": False})
                    specs.append({"condition": "P-K-det", "chunk_s": w_c, "overlap": 0.0, "r": 0.50, "call_policy": pol, "profile_features": False})
                if w_c == 1.0:
                    specs.append({"condition": "P-K-det", "chunk_s": 1.0, "overlap": 0.0, "r": 0.25, "call_policy": active_policies[-1], "profile_features": False})
            # Tail sensitivity on real utterances with tail < w
            w_1s = bb.s_to_samples(1.0)
            c1s = bb.make_chunks(sample.num_samples, w_1s, w_1s)
            k1s = bb.budget_k(len(c1s), 0.50)
            if len(c1s) >= 2 and k1s < len(c1s) and c1s[-1].valid_len < w_1s:
                for cond in ("P-K-full", "P-K-tail"):
                    specs.append({"condition": cond, "chunk_s": 1.0, "overlap": 0.0, "r": 0.50, "call_policy": "sequential_official", "profile_features": False})
        else:
            specs = build_condition_grid(
                sample,
                include_extended_grid=not args.compact_vps_suite,
                policies=active_policies,
            )

        for rep in range(args.repetitions):
            for sp in specs:
                total_tasks.append((sample, sp, rep))

    # Randomize order within each repetition wave so thermal/cache drift is balanced across conditions
    by_rep: dict[int, list[tuple[WorkloadSample, dict[str, Any], int]]] = {}
    for item in total_tasks:
        by_rep.setdefault(item[2], []).append(item)

    ordered_tasks: list[tuple[WorkloadSample, dict[str, Any], int]] = []
    for rep_idx in sorted(by_rep.keys()):
        wave = by_rep[rep_idx]
        rng.shuffle(wave)
        ordered_tasks.extend(wave)

    print(
        f"[{args.environment_id}] Running {len(ordered_tasks)} timed executions "
        f"(policies={active_policies}, reps={args.repetitions}, samples={len(all_samples)})",
        flush=True,
    )

    # Pre-measure WAV decode I/O overhead per real sample (median of 5 reads)
    decode_ms_map: dict[str, float] = {}
    for s in all_samples:
        if s.audio_path:
            p = Path(s.audio_path)
            if p.exists():
                d_runs = [measure_wav_decode_overhead_ms(p) for _ in range(5)]
                decode_ms_map[s.sample_id] = float(np.median(d_runs))

    failed_conditions: set[tuple[str, Any, Any, str]] = set()
    t_suite_start = time.monotonic()

    for idx, (sample, sp, rep) in enumerate(ordered_tasks):
        cond_key = (sp["condition"], sp["chunk_s"], sp["r"], sp["call_policy"])
        if cond_key in failed_conditions:
            # Do not aggressively retry permanently failing condition (OOM/timeout)
            continue

        row = execute_single_run(
            backbone=backbone,
            feat_extractor=feat_extractor,
            wav=audio_map[sample.sample_id],
            sample=sample,
            condition=sp["condition"],
            chunk_s=sp["chunk_s"],
            overlap=sp["overlap"],
            r=sp["r"],
            call_policy=sp["call_policy"],
            cold_or_warm="warm",
            repetition=rep,
            run_id=run_id,
            environment_id=args.environment_id,
            environment_label=env_label,
            profile_features=sp["profile_features"],
            decode_io_overhead_ms=decode_ms_map.get(sample.sample_id, 0.0),
            timeout_s=args.timeout_s,
            sampler_interval_ms=args.sampler_interval_ms,
        )
        rows.append(row)

        if row["status"] in ("oom", "timeout"):
            failed_conditions.add(cond_key)
            print(
                f"  [STOP_CONDITION] {cond_key} hit {row['status']}: {row['error']}",
                flush=True,
            )

        if (idx + 1) % 50 == 0 or (idx + 1) == len(ordered_tasks):
            elapsed = time.monotonic() - t_suite_start
            print(
                f"  progress {idx + 1}/{len(ordered_tasks)} ({elapsed:.1f}s elapsed, "
                f"last={sample.sample_id} {sp['condition']} {row['status']} {row['end_to_end_ms']}ms)",
                flush=True,
            )

    # 7. Write all sanitized artifacts
    raw_csv_path = args.output_dir / f"metrics-raw-{args.environment_id}.csv"
    with raw_csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=RAW_CSV_COLUMNS)
        writer.writeheader()
        for r_row in rows:
            writer.writerow(r_row)

    feat_csv_path = args.output_dir / f"feature-profile-{args.environment_id}.csv"
    if feature_profile_rows:
        with feat_csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(feature_profile_rows[0].keys()))
            writer.writeheader()
            writer.writerows(feature_profile_rows)

    (args.output_dir / f"environment-{args.environment_id}.json").write_text(
        json.dumps(env_fp, indent=2), encoding="utf-8"
    )
    (args.output_dir / f"cold-start-{args.environment_id}.json").write_text(
        json.dumps(cold_stats, indent=2), encoding="utf-8"
    )
    (args.output_dir / f"workload-manifest-{args.environment_id}.json").write_text(
        json.dumps(
            {
                "environment_id": args.environment_id,
                "seed": args.seed,
                "real_audio_audit": real_audit,
                "samples": [s.public_manifest_row() for s in all_samples],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (args.output_dir / f"benchmark-config-{args.environment_id}.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "environment_id": args.environment_id,
                "environment_label": env_label,
                "threads": args.threads,
                "interop_threads": args.interop_threads,
                "seed": args.seed,
                "warmup_runs_per_shape_policy": args.warmup,
                "repetitions": args.repetitions,
                "timeout_s": args.timeout_s,
                "sampler_interval_ms": args.sampler_interval_ms,
                "active_call_policies": active_policies,
                "batch_status_label": backbone.batch_status_label,
                "feature_config": feat_cfg.to_dict(),
                "timing_boundaries": {
                    "inference_no_io_ms": "preprocess(contiguous+chunking) + optional_feature + det_select + backbone + proxy_mean_agg",
                    "end_to_end_ms": "inference_no_io_ms + wav_decode_io_ms (0.0 for in-memory synthetic)",
                    "mil_selector_ms": "NOT_MEASURED (Phase 5B has no trained MIL selector)",
                    "rtf_e2e": "end_to_end_ms / 1000 / original_utterance_duration_s",
                    "rtf_backbone": "backbone_ms / 1000 / original_utterance_duration_s",
                },
                "total_rows_written": len(rows),
                "total_suite_wall_s": round(time.monotonic() - t_suite_start, 2),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"[{args.environment_id}] DONE in {time.monotonic() - t_suite_start:.1f}s -> {raw_csv_path.name}")


if __name__ == "__main__":
    main()
