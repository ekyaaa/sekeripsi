#!/usr/bin/env python3
"""Gate P1 Part A: Actual checkpoint audit for emotion2vec/emotion2vec_plus_large.

Verifies pinned files & SHA-256, inspects model.pt safely (testing weights_only=True
first), resolves parameter count and transformer block count discrepancy from
loaded model + state_dict, verifies FunASR Emotion2vec API/normalization/masking,
and validates FP32 CPU inference determinism and output contracts.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from env_probe import ResourceSampler, collect_environment_fingerprint, read_memory_snapshot
from workload_builder import generate_synthetic_waveform

PINNED_REPO_ID = "emotion2vec/emotion2vec_plus_large"
PINNED_REVISION = "6c303ba987b86b93193de93e34bb2b077a6bedc4"
EXPECTED_MODEL_SHA256 = "be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def summarize_state_dict(sd: dict[str, Any]) -> dict[str, Any]:
    """Summarize tensor counts, total parameters, bytes, dtypes, and prefix groups."""
    import torch

    total_tensors = 0
    total_elements = 0
    total_bytes = 0
    dtypes: dict[str, int] = defaultdict(int)
    prefix_stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"tensors": 0, "elements": 0, "bytes": 0}
    )
    non_tensor_keys: list[str] = []
    block_indices: dict[str, set[int]] = defaultdict(set)

    for k, v in sd.items():
        if not isinstance(v, torch.Tensor):
            non_tensor_keys.append(f"{k}:{type(v).__name__}")
            continue
        total_tensors += 1
        numel = int(v.numel())
        nbytes = int(numel * v.element_size())
        total_elements += numel
        total_bytes += nbytes
        dtypes[str(v.dtype)] += 1

        parts = k.split(".")
        pref = ".".join(parts[:2]) if len(parts) >= 2 else parts[0]
        prefix_stats[pref]["tensors"] += 1
        prefix_stats[pref]["elements"] += numel
        prefix_stats[pref]["bytes"] += nbytes

        # Track transformer block indices (blocks.<i>, prenet.<i>, context_encoder.<i>, etc.)
        for idx_pos, tok in enumerate(parts[:-1]):
            if tok in ("blocks", "context_encoder", "decoder_blocks", "layers") and parts[idx_pos + 1].isdigit():
                group = ".".join(parts[: idx_pos + 1])
                block_indices[group].add(int(parts[idx_pos + 1]))

    sorted_prefixes = dict(
        sorted(prefix_stats.items(), key=lambda kv: kv[1]["elements"], reverse=True)
    )
    block_summary = {
        g: {"count": len(idxs), "min": min(idxs), "max": max(idxs)}
        for g, idxs in sorted(block_indices.items())
    }
    return {
        "state_dict_entry_count": len(sd),
        "tensor_count": total_tensors,
        "non_tensor_keys": non_tensor_keys[:20],
        "total_elements": total_elements,
        "total_bytes": total_bytes,
        "total_mb": round(total_bytes / (1024 * 1024), 3),
        "dtypes": dict(dtypes),
        "prefix_breakdown": sorted_prefixes,
        "detected_block_groups": block_summary,
    }


def run_checkpoint_audit(
    checkpoint_dir: Path,
    *,
    threads: int = 2,
    interop_threads: int = 1,
    output_json: Path | None = None,
) -> dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = str(threads)
    os.environ["MKL_NUM_THREADS"] = str(threads)
    os.environ["OPENBLAS_NUM_THREADS"] = str(threads)
    os.environ["NUMEXPR_NUM_THREADS"] = str(threads)

    t0_import = time.perf_counter_ns()
    import torch
    import torch.nn.functional as F

    torch.set_num_threads(threads)
    torch.set_num_interop_threads(interop_threads)
    t1_import = time.perf_counter_ns()

    result: dict[str, Any] = {
        "repo_id": PINNED_REPO_ID,
        "pinned_revision": PINNED_REVISION,
        "expected_model_sha256": EXPECTED_MODEL_SHA256,
        "torch_import_ms": round((t1_import - t0_import) / 1e6, 3),
        "files": {},
    }

    # 1. File integrity & SHA-256 verification
    for fname in ("README.md", "config.yaml", "configuration.json", "tokens.txt", "model.pt"):
        p = checkpoint_dir / fname
        if not p.exists():
            result["files"][fname] = {"exists": False}
            continue
        digest = sha256_file(p)
        result["files"][fname] = {
            "exists": True,
            "bytes": p.stat().st_size,
            "sha256": digest,
        }
        if fname == "model.pt":
            result["model_sha256_matches_pinned_lfs"] = digest == EXPECTED_MODEL_SHA256

    model_pt = checkpoint_dir / "model.pt"
    if not model_pt.exists():
        raise FileNotFoundError(f"Pinned checkpoint missing: {model_pt.name}")

    # 2. Safe inspection of model.pt (try weights_only=True first!)
    mem_before_raw_load = read_memory_snapshot()
    raw_ckpt = None
    weights_only_ok = False
    weights_only_error = None
    with ResourceSampler(interval_ms=20.0) as sampler_raw:
        t0 = time.perf_counter_ns()
        try:
            raw_ckpt = torch.load(str(model_pt), map_location="cpu", weights_only=True)
            weights_only_ok = True
        except Exception as exc:
            weights_only_error = f"{type(exc).__name__}: {exc}"
            # Fall back to weights_only=False ONLY because model.pt SHA-256 matches pinned HF LFS hash
            if not result.get("model_sha256_matches_pinned_lfs"):
                raise RuntimeError(
                    "Refusing weights_only=False because model.pt SHA-256 does not match pinned LFS OID"
                ) from exc
            raw_ckpt = torch.load(str(model_pt), map_location="cpu", weights_only=False)
        raw_load_ms = round((time.perf_counter_ns() - t0) / 1e6, 3)

    top_keys = list(raw_ckpt.keys()) if isinstance(raw_ckpt, dict) else [type(raw_ckpt).__name__]
    # Locate state_dict inside raw checkpoint
    if isinstance(raw_ckpt, dict) and "model" in raw_ckpt and isinstance(raw_ckpt["model"], dict):
        sd_key = "model"
        sd = raw_ckpt["model"]
    elif isinstance(raw_ckpt, dict) and "state_dict" in raw_ckpt and isinstance(raw_ckpt["state_dict"], dict):
        sd_key = "state_dict"
        sd = raw_ckpt["state_dict"]
    elif isinstance(raw_ckpt, dict):
        sd_key = "<root>"
        sd = raw_ckpt
    else:
        sd_key = "<non-dict>"
        sd = {}

    extra_top_keys_summary = {}
    if isinstance(raw_ckpt, dict):
        for k, v in raw_ckpt.items():
            if k == sd_key:
                continue
            if isinstance(v, dict):
                extra_top_keys_summary[k] = {"type": "dict", "len": len(v), "sample_keys": list(v.keys())[:10]}
            else:
                extra_top_keys_summary[k] = {"type": type(v).__name__, "repr": repr(v)[:200]}

    sd_summary = summarize_state_dict(sd)
    result["raw_checkpoint_inspection"] = {
        "weights_only_true_supported": weights_only_ok,
        "weights_only_error": weights_only_error,
        "load_ms": raw_load_ms,
        "top_level_keys": top_keys,
        "state_dict_container_key": sd_key,
        "extra_top_keys_summary": extra_top_keys_summary,
        "state_dict_summary": sd_summary,
        "mem_before_mb": mem_before_raw_load["process_rss_mb"],
        "mem_summary": sampler_raw.summary(),
    }

    # Free raw checkpoint before FunASR load to measure FunASR load cleanly
    del raw_ckpt, sd
    import gc

    gc.collect()

    # 3. Inspect installed FunASR Emotion2vec code and load actual model
    import funasr
    from funasr import AutoModel
    from funasr.models.emotion2vec.model import Emotion2vec

    e2v_src_file = inspect.getsourcefile(Emotion2vec)
    inference_src = inspect.getsource(Emotion2vec.inference)
    extract_src = inspect.getsource(Emotion2vec.extract_features) if hasattr(Emotion2vec, "extract_features") else ""
    d2v_forward_src = ""

    mem_before_funasr = read_memory_snapshot()
    with ResourceSampler(interval_ms=20.0) as sampler_load:
        t0_load = time.perf_counter_ns()
        auto_model = AutoModel(
            model=str(checkpoint_dir),
            device="cpu",
            disable_update=True,
            disable_pbar=True,
            disable_log=True,
            ncpu=threads,
        )
        funasr_load_ms = round((time.perf_counter_ns() - t0_load) / 1e6, 3)

    model = auto_model.model
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)

    # Check actual loaded model parameters & buffers
    total_params = sum(int(p.numel()) for p in model.parameters())
    trainable_params = sum(int(p.numel()) for p in model.parameters() if p.requires_grad)
    frozen_params = sum(int(p.numel()) for p in model.parameters() if not p.requires_grad)
    param_bytes = sum(int(p.numel() * p.element_size()) for p in model.parameters())
    buffer_elements = sum(int(b.numel()) for b in model.buffers())
    buffer_bytes = sum(int(b.numel() * b.element_size()) for b in model.buffers())
    param_dtypes = sorted({str(p.dtype) for p in model.parameters()})
    param_devices = sorted({str(p.device) for p in model.parameters()})

    # Inspect actual module architecture & transformer block counts
    loaded_sd = model.state_dict()
    loaded_sd_summary = summarize_state_dict(loaded_sd)

    # Inspect model internals (Emotion2vec inherits/holds blocks & modality_encoders directly or via d2v_model)
    d2v = getattr(model, "d2v_model", model)
    d2v_info: dict[str, Any] = {}
    if d2v is not None:
        if hasattr(d2v, "extract_features"):
            d2v_forward_src = inspect.getsource(d2v.extract_features)
        d2v_info["class"] = type(d2v).__name__
        d2v_info["num_blocks"] = len(d2v.blocks) if hasattr(d2v, "blocks") else None
        if hasattr(d2v, "modality_encoders") and "AUDIO" in d2v.modality_encoders:
            audio_enc = d2v.modality_encoders["AUDIO"]
            d2v_info["audio_encoder_class"] = type(audio_enc).__name__
            d2v_info["audio_prenet_blocks"] = (
                len(audio_enc.context_encoder.blocks)
                if hasattr(audio_enc, "context_encoder") and hasattr(audio_enc.context_encoder, "blocks")
                else None
            )
            d2v_info["audio_extra_tokens_shape"] = (
                list(audio_enc.extra_tokens.shape)
                if hasattr(audio_enc, "extra_tokens") and audio_enc.extra_tokens is not None
                else None
            )
            d2v_info["audio_conv_layers"] = (
                len(audio_enc.local_encoder.conv_layers)
                if hasattr(audio_enc, "local_encoder") and hasattr(audio_enc.local_encoder, "conv_layers")
                else None
            )
        d2v_info["has_ema"] = getattr(d2v, "ema", None) is not None
        d2v_info["proj_shape"] = (
            list(model.proj.weight.shape) if hasattr(model, "proj") and model.proj is not None else None
        )

    # Compare raw checkpoint keys vs loaded model keys (re-open lightweight header via torch.load only if needed;
    # instead compare counts from summaries to avoid another 2GB peak, or check auto_model kwargs).
    # Actually we can compare loaded_sd key count vs raw sd key count directly.
    model_fingerprint = hashlib.sha256(
        json.dumps(
            {
                "pinned_revision": PINNED_REVISION,
                "model_sha256": result["files"]["model.pt"]["sha256"],
                "total_params": total_params,
                "param_dtypes": param_dtypes,
                "funasr_version": getattr(funasr, "__version__", "unknown"),
                "torch_version": torch.__version__,
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()

    # 4. Smoke test inference + output contract + determinism + padding mask test
    wav_2s = generate_synthetic_waveform(2.0, seed=5100)
    wav_1p25s = generate_synthetic_waveform(1.25, seed=5101)

    with ResourceSampler(interval_ms=20.0) as sampler_first:
        t0_first = time.perf_counter_ns()
        with torch.inference_mode():
            out_utt_1 = auto_model.generate(
                wav_2s, granularity="utterance", extract_embedding=True
            )
        first_forward_ms = round((time.perf_counter_ns() - t0_first) / 1e6, 3)

    with torch.inference_mode():
        out_utt_2 = auto_model.generate(
            wav_2s, granularity="utterance", extract_embedding=True
        )
        out_frame = auto_model.generate(
            wav_2s, granularity="frame", extract_embedding=True
        )

    feat_1 = np.asarray(out_utt_1[0]["feats"], dtype=np.float32)
    feat_2 = np.asarray(out_utt_2[0]["feats"], dtype=np.float32)
    frame_feat = np.asarray(out_frame[0]["feats"], dtype=np.float32)
    scores_1 = out_utt_1[0].get("scores")
    labels_1 = out_utt_1[0].get("labels")

    repeat_max_abs_diff = float(np.max(np.abs(feat_1 - feat_2)))
    repeat_mean_abs_diff = float(np.mean(np.abs(feat_1 - feat_2)))
    cos_sim = float(
        np.dot(feat_1.ravel(), feat_2.ravel())
        / (np.linalg.norm(feat_1.ravel()) * np.linalg.norm(feat_2.ravel()) + 1e-12)
    )
    frame_mean = np.mean(frame_feat, axis=0)
    frame_mean_vs_utt_max_diff = float(np.max(np.abs(frame_mean - feat_1)))

    # 5. Test true batching equivalence (same-length AND mixed-length with padding_mask!)
    batch_audit: dict[str, Any] = {
        "funasr_inference_loop_is_sequential": "for " in inference_src and "wav" in inference_src.lower(),
        "supports_padding_mask_in_extract_features": "padding_mask" in d2v_forward_src or "padding_mask" in extract_src,
        "same_length_batch_test": None,
        "mixed_length_padded_batch_test": None,
    }

    try:
        with torch.inference_mode():
            # Direct layer_norm + extract_features reference matching FunASR model.py
            t_a = torch.from_numpy(wav_2s).float()
            t_a_ln = F.layer_norm(t_a, t_a.shape)
            t_b = generate_synthetic_waveform(2.0, seed=5102)
            t_b_t = torch.from_numpy(t_b).float()
            t_b_ln = F.layer_norm(t_b_t, t_b_t.shape)

            # Official sequential outputs
            seq_a = np.asarray(
                auto_model.generate(wav_2s, granularity="utterance", extract_embedding=True)[0]["feats"],
                dtype=np.float32,
            )
            seq_b = np.asarray(
                auto_model.generate(t_b, granularity="utterance", extract_embedding=True)[0]["feats"],
                dtype=np.float32,
            )

            # Same-length batch (2 x 32000)
            batch_same = torch.stack([t_a_ln, t_b_ln], dim=0)
            pad_same = torch.zeros(batch_same.shape, dtype=torch.bool)
            res_same = model.extract_features(batch_same, padding_mask=pad_same)
            x_same = res_same["x"]  # (B, T, D)
            emb_same = x_same.mean(dim=1).cpu().numpy().astype(np.float32)

            diff_a = float(np.max(np.abs(emb_same[0] - seq_a)))
            diff_b = float(np.max(np.abs(emb_same[1] - seq_b)))
            cos_a = float(np.dot(emb_same[0], seq_a) / (np.linalg.norm(emb_same[0]) * np.linalg.norm(seq_a) + 1e-12))
            cos_b = float(np.dot(emb_same[1], seq_b) / (np.linalg.norm(emb_same[1]) * np.linalg.norm(seq_b) + 1e-12))
            batch_audit["same_length_batch_test"] = {
                "status": "ok",
                "output_shape": list(x_same.shape),
                "finite": bool(np.all(np.isfinite(emb_same))),
                "max_abs_diff_item0": diff_a,
                "max_abs_diff_item1": diff_b,
                "cosine_item0": cos_a,
                "cosine_item1": cos_b,
            }

            # Mixed-length batch: 2.0s (32000) + 1.25s (20000) padded to 32000 with padding_mask!
            seq_short = np.asarray(
                auto_model.generate(wav_1p25s, granularity="utterance", extract_embedding=True)[0]["feats"],
                dtype=np.float32,
            )
            t_short = torch.from_numpy(wav_1p25s).float()
            t_short_ln = F.layer_norm(t_short, t_short.shape)  # per-item layer_norm BEFORE padding!

            max_len = max(t_a_ln.shape[0], t_short_ln.shape[0])
            batch_mix = torch.zeros((2, max_len), dtype=torch.float32)
            pad_mix = torch.ones((2, max_len), dtype=torch.bool)
            batch_mix[0, : t_a_ln.shape[0]] = t_a_ln
            pad_mix[0, : t_a_ln.shape[0]] = False
            batch_mix[1, : t_short_ln.shape[0]] = t_short_ln
            pad_mix[1, : t_short_ln.shape[0]] = False

            res_mix = model.extract_features(batch_mix, padding_mask=pad_mix)
            x_mix = res_mix["x"]
            out_pm = res_mix.get("padding_mask")

            # Masked pooling over valid output frames
            if out_pm is not None:
                valid_mask = (~out_pm).unsqueeze(-1).float()
                emb_mix = (x_mix * valid_mask).sum(dim=1) / valid_mask.sum(dim=1).clamp(min=1.0)
            else:
                emb_mix = x_mix.mean(dim=1)
            emb_mix_np = emb_mix.cpu().numpy().astype(np.float32)

            diff_long = float(np.max(np.abs(emb_mix_np[0] - seq_a)))
            diff_short = float(np.max(np.abs(emb_mix_np[1] - seq_short)))
            cos_long = float(np.dot(emb_mix_np[0], seq_a) / (np.linalg.norm(emb_mix_np[0]) * np.linalg.norm(seq_a) + 1e-12))
            cos_short = float(np.dot(emb_mix_np[1], seq_short) / (np.linalg.norm(emb_mix_np[1]) * np.linalg.norm(seq_short) + 1e-12))

            # Also check what happens WITHOUT masked pooling (naive mean) to demonstrate padding pollution if any
            naive_short = x_mix[1].mean(dim=0).cpu().numpy().astype(np.float32)
            naive_diff_short = float(np.max(np.abs(naive_short - seq_short)))

            batch_audit["mixed_length_padded_batch_test"] = {
                "status": "ok",
                "output_shape": list(x_mix.shape),
                "output_padding_mask_present": out_pm is not None,
                "output_padding_mask_shape": list(out_pm.shape) if out_pm is not None else None,
                "output_valid_frames_per_item": [int((~out_pm[i]).sum().item()) for i in range(2)] if out_pm is not None else None,
                "finite": bool(np.all(np.isfinite(emb_mix_np))),
                "max_abs_diff_long_item": diff_long,
                "max_abs_diff_short_item": diff_short,
                "cosine_long_item": cos_long,
                "cosine_short_item": cos_short,
                "naive_unmasked_short_max_abs_diff": naive_diff_short,
            }
    except Exception as exc:
        batch_audit["error"] = f"{type(exc).__name__}: {exc}"

    result["funasr_loaded_model"] = {
        "funasr_version": getattr(funasr, "__version__", "unknown"),
        "emotion2vec_source_basename": os.path.basename(e2v_src_file) if e2v_src_file else None,
        "load_ms": funasr_load_ms,
        "first_forward_ms": first_forward_ms,
        "total_params": total_params,
        "trainable_params": trainable_params,
        "frozen_params": frozen_params,
        "param_bytes": param_bytes,
        "param_mb": round(param_bytes / (1024 * 1024), 3),
        "buffer_elements": buffer_elements,
        "buffer_bytes": buffer_bytes,
        "param_dtypes": param_dtypes,
        "param_devices": param_devices,
        "training_mode": bool(model.training),
        "d2v_internals": d2v_info,
        "loaded_state_dict_summary": loaded_sd_summary,
        "model_fingerprint_sha256": model_fingerprint,
        "mem_before_funasr_load_mb": mem_before_funasr["process_rss_mb"],
        "load_mem_summary": sampler_load.summary(),
        "first_forward_mem_summary": sampler_first.summary(),
        "warm_resident_snapshot": read_memory_snapshot(),
    }

    result["output_contract_and_determinism"] = {
        "utterance_embedding_shape": list(feat_1.shape),
        "utterance_embedding_dtype": str(feat_1.dtype),
        "utterance_embedding_finite": bool(np.all(np.isfinite(feat_1))),
        "frame_embedding_shape": list(frame_feat.shape),
        "frame_rate_hz_measured": round(frame_feat.shape[0] / 2.0, 2),
        "frame_mean_vs_utterance_max_abs_diff": frame_mean_vs_utt_max_diff,
        "repeat_determinism_max_abs_diff": repeat_max_abs_diff,
        "repeat_determinism_mean_abs_diff": repeat_mean_abs_diff,
        "repeat_determinism_cosine": cos_sim,
        "builtin_head_labels_order_smoke_only": labels_1,
        "builtin_head_scores_sum_smoke_only": round(float(sum(scores_1)), 6) if scores_1 else None,
        "builtin_head_note": "Smoke diagnostic only; Mode A uses 1024-dim frozen embeddings, NOT built-in 9-class head.",
    }

    result["batching_and_mask_audit"] = batch_audit
    result["funasr_inference_source_snippet"] = inference_src[:2500]
    result["funasr_extract_features_source_snippet"] = extract_src[:2000]

    if output_json is not None:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(result, indent=2), encoding="utf-8")

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Emotion2Vec+ Large pinned checkpoint")
    parser.add_argument("--checkpoint-dir", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--interop-threads", type=int, default=1)
    parser.add_argument("--output-json", type=Path, required=True)
    args = parser.parse_args()

    res = run_checkpoint_audit(
        args.checkpoint_dir,
        threads=args.threads,
        interop_threads=args.interop_threads,
        output_json=args.output_json,
    )
    print(json.dumps({
        "model_sha256_ok": res.get("model_sha256_matches_pinned_lfs"),
        "raw_total_elements": res["raw_checkpoint_inspection"]["state_dict_summary"]["total_elements"],
        "loaded_total_params": res["funasr_loaded_model"]["total_params"],
        "loaded_d2v_internals": res["funasr_loaded_model"]["d2v_internals"],
        "utt_shape": res["output_contract_and_determinism"]["utterance_embedding_shape"],
        "repeat_max_diff": res["output_contract_and_determinism"]["repeat_determinism_max_abs_diff"],
        "load_peak_rss_mb": res["funasr_loaded_model"]["load_mem_summary"].get("peak_rss_mb"),
        "load_cgroup_peak_mb": res["funasr_loaded_model"]["load_mem_summary"].get("cgroup_hwm_peak_mb"),
        "warm_rss_mb": res["funasr_loaded_model"]["warm_resident_snapshot"].get("process_rss_mb"),
        "batch_same": res["batching_and_mask_audit"].get("same_length_batch_test"),
        "batch_mix": res["batching_and_mask_audit"].get("mixed_length_padded_batch_test"),
    }, indent=2))


if __name__ == "__main__":
    main()
