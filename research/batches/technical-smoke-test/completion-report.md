# Completion Report: Phase 5B Technical Smoke Test & CPU Feasibility

- **Date**: `2026-12-11`
- **Git Baseline**: `d57d648b33c963125446a4da431326ab1926d673` (`main`, no commit, push, deploy, reset, or visibility change performed)
- **Proposal Status**: `latex/proposal/` remains `inactive` (untouched; no BAB I-IV prose or claimed results written)

---

## 1. Readiness Gate Verdicts (Phase 5B Only)

| Gate | Verdict | Evidence-Backed Rationale |
| :--- | :---: | :--- |
| **P1 (Checkpoint & 4 GB CPU Feasibility)** | **`PASS_ON_PROXY`** *(with **`PARTIAL`** on shared `ACTUAL_TARGET_VPS` and **`FAIL`** for stock `funasr.AutoModel` at 4 GB zero-swap)* | Pinned checkpoint `emotion2vec/emotion2vec_plus_large` (`6c303ba9`, SHA-256 verified) audited directly (`162.14M` actual model params / `164.05M` instantiated, `4` prenet + `8` main blocks, `1024`-d FP32 finite deterministic embeddings). Stock `funasr.AutoModel` OOM-kills (`exit 137`) at both `4.0 GB decimal` and `4.0 GiB` zero-swap due to `copy.deepcopy` over `1.30 GB` of bundled `last_optimizer_state` (`4,646 MiB` cgroup peak). Using a safe non-invasive `weights_only=True` loader (equivalent within `3.58e-7`) passes strict `2.0 vCPU / 3,999,997,952 B / 0 swap` (`local_cgrp_2vcpu_4gb`: `3,104 MiB` load cgroup HWM, `1,072 MiB` warm RSS, `1,450-1,675 MiB` warm inference peak, `0 / 2,483` OOM/error). On the live shared `ACTUAL_TARGET_VPS` (`3.777 GiB` RAM with 6 active EVA containers using `~1.61 GiB`), all `361 / 361` runs passed with `0` OOM and zero EVA disruption (`905-1,618 MiB` warm RSS), but startup load spilled `735.9 MiB` transiently into swap (`PARTIAL`). |
| **P2-technical (Proxy CPU Break-Even & Headroom)** | **`HEADROOM_OBSERVED_VS_B0`** | Across `w in {1.0, 1.5} s`, `ov = 0%`, `r in {0.50, 0.25}` on multi-chunk utterances (`N >= 2, K < N`), deterministic subset proxy `P-K-det` beats both `B0` and `B1` even after subtracting full-bag vectorized lightweight feature extraction (`4.1 ms` real dev proxy; `6.0-49.2 ms` VPS): `+133.9` to `+333.0 ms` (`1.32x-2.32x` vs B0) on CREMA-D/Emo-DB dev proxy (`+66.5` to `+131.9 ms` under conservative `P-K-full` sequential), and `+736` to `+4,074 ms` (`1.75x-2.47x` vs B0 batched) on `2.0-8.0 s` audio on `ACTUAL_TARGET_VPS`. Negative headroom confirmed for `N = 1` and for `ov = 50%` (`-117` to `-239 ms`). `mil_selector_ms` remains `NOT_MEASURED`. |
| **P2-full, P3, P4** | **`PENDING_PHASE_6`** | No trained MIL selector (`B5`), no SER classification quality evaluation, and no soft-to-hard or ranking transfer test executed in Phase 5B. |
| **Next Research Action** | **`READY_FOR_MIL_PILOT_CONDITIONAL`** | Technical feasibility and CPU headroom justify proceeding to Phase 6 MIL pilot on development folds, conditional on: (1) using the safe `weights_only=True` loader, (2) enforcing `BATCHING_SAME_LENGTH_BUCKET_ONLY` (disallowing mixed-length padded batches due to `0.1538` Conv1D bleed), (3) applying `N = 1` bypass and `ov = 0%` default, (4) noting shared-VPS load-time swap caveat, and (5) user/supervisor review of `PROPOSED` design decisions (all remain `PROPOSED`). |
| **Publication Readiness (Separate)** | **`NOT_READY`** | Unchanged from Phase 4B: `15` `LOCAL_ONLY` PDFs remain in local tree / public Git history (`f2fd134`), `deploy-pages.yml` (`build:ci`) does not yet enforce `--public-mode` end-to-end. Verified zero model weights, zero raw WAVs, zero new `LOCAL_ONLY` PDFs, and zero private paths/IPs added by Phase 5B. |

---

## 2. Executed Commands, Exit Codes, and Test Summary

| Step | Command / Scope | Exit Code | Outcome |
| :--- | :--- | :---: | :--- |
| Phase 4B math tests | `python3 research/batches/design-alignment/scripts/test_bag_budget.py` | `0` | `25` passed, `0` failed, `0` skipped |
| Phase 5B harness unit tests (in 4 GB container) | `docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b ... unittest discover -s .../tests -v` | `0` | `10` passed, `0` failed, `0` skipped *(proves harness logic only, not model feasibility)* |
| Stock `AutoModel` 4.0 GB decimal 0-swap probe | `docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b ... AutoModel("/ckpt")` | **`137`** | Cgroup OOM kill (reproduced) |
| Stock `AutoModel` 4.0 GiB binary 0-swap probe | `docker run --rm --cpus=2 --memory=4294967296b --memory-swap=4294967296b ... AutoModel("/ckpt")` | **`137`** | Cgroup OOM kill (reproduced) |
| Checkpoint audit (8 GiB diagnostic container) | `docker run --rm --cpus=2 --memory=8g --memory-swap=8g ... audit_checkpoint.py` | `0` | SHA-256 verified, `162.14M` params, `12` blocks, `0.1538` mixed-pad drift vs `<6e-7` same-len batch |
| Safe `weights_only=True` loader 4.0 GB 0-swap probe | `docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b ... Emotion2vec + weights_only=True` | `0` | `3,208.65 MiB` cgroup HWM peak, `0.0 MiB` swap, `0` OOM, `12 s` inference finite |
| Stock vs safe loader equivalence check | `docker run --rm --cpus=2 --memory=8g ... equivalence check` | `0` | `max_abs_diff = 3.58e-7`, `cosine = 1.000000` |
| Full `HARD_LIMITED_CONTAINER_PROXY` benchmark | `docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b ... run_benchmark.py --environment-id local_cgrp_2vcpu_4gb` | `0` | `2,483` rows (`2,482` timed + `1` cold_first_forward), `0` OOM, `0` errors (`1,798 s`) |
| `ACTUAL_TARGET_VPS` benchmark (`--oom-score-adj=900`) | `docker run --rm --cpus=2 --memory=3200000000b --memory-swap=5200000000b ... run_benchmark.py --environment-id vps_2vcpu_4gb --is-target-vps` | `0` | `361` rows (`360` timed + `1` cold_first_forward), `0` OOM, `0` errors, all 6 EVA containers healthy; temp files & test image cleaned up afterward |
| Metric summarization | `python3 research/batches/technical-smoke-test/scripts/summarize_results.py ...` | `0` | Merged `2,844` raw rows -> `259` summary groups |
| Strict citation & corpus verifier | `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` | `0` | `49` PDFs readable, `0` errors (`proposal` inactive skipped) |
| Git diff whitespace & privacy/leakage audit | `git diff --check` + grep check for IPs, private user paths, `model.pt`, `.wav`, em dashes | `0` | Clean |

---

## 3. Choices Made Without Prior User Sign-Off (Explicitly Flagged)

1. **Selected `4.0 GB decimal (4,000,000,000 B)` as the stricter zero-swap container cap** (while also testing `4 GiB = 4,294,967,296 B` zero-swap for the stock `AutoModel` OOM verification and recording the VPS's exact `4,056,002,560 B` RAM + `3,221,217,280 B` swap). Formal selection of Decision D05 remains with the user.
2. **Implemented a non-invasive local `weights_only=True` loader** using FunASR's unmodified `Emotion2vec` class to bypass `funasr 1.2.6`'s `copy.deepcopy(ori_state)` OOM bug without modifying `model.pt` or global packages.
3. **Used a `34`-dim vectorized `numpy`/`scipy` candidate lightweight feature set** (`MFCC + F0/voiced + RMS + ZCR`, non-GeMAPS) for feature-overhead profiling; final feature set remains `PENDING` Phase 6.
4. **Ran compact synthetic suite (`1..12 s`) on `ACTUAL_TARGET_VPS` with `--oom-score-adj=900`** and cleaned up `/tmp/ser_smoke_5b` + `ser-smoke-5b:latest` afterward to protect active EVA services and preserve VPS disk headroom.

---

## 4. Files Created and Updated

- **Created under `research/batches/technical-smoke-test/`**: `README.md`, `docker/{Dockerfile,requirements.txt}`, `scripts/{__init__,env_probe,workload_builder,features,audit_checkpoint,backbone_runner,run_benchmark,summarize_results}.py`, `tests/test_harness.py`, `environment.json`, `environment.md`, `checkpoint-audit.md`, `workload-manifest.json`, `workload-manifest.md`, `benchmark-config.json`, `feature-profile.csv`, `metrics-raw.csv`, `metrics-summary.csv`, `cpu-feasibility-report.md`, `completion-report.md`.
- **Non-destructively updated**: `research/research-status.md`, `research/change-log.md`, `research/README.md`, and status pointer appended to `research/batches/dataset-feasibility/checkpoint-audit.md`.
- **Untouched**: all PDFs in `articles/proposal/`, `research/synthesis/evidence-matrix.md`, `latex/proposal/` (`inactive`), `web/`, `revisions/`, EVA production containers and `/root/vps-blueprints`.
