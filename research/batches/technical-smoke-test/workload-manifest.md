# Phase 5B Workload Manifest & Data Safety Audit

- **Date**: `2026-12-11`
- **Split & Sampling Seed**: `20261211` (aligned with `pilot-contract.md` Sec. 7)
- **Raw Audio Policy**: Zero raw `.wav` files, private cache paths, or held-out speakers are stored in Git. All sample IDs and speaker IDs in repository artifacts are anonymized.
- **Separation Rule**: Synthetic signals, synthetic edge cases, real CREMA-D development speech, and real Emo-DB development speech are strictly segregated in all metrics and summaries.

---

## 1. Workload A: Synthetic Technical Workload (`14` benchmark + `4` edge robustness)

Synthetic signals test tensor shapes, memory scaling, batching equivalence, and wall-clock latency scaling across controlled durations. They are **not** natural speech and carry no SER quality interpretation.

- **Signal generation**: Deterministic 16 kHz mono float32 multi-harmonic linear chirp + slow amplitude modulation + fixed-seed Gaussian noise (`peak = 0.4`, non-silent, spectrally non-degenerate).
- **Benchmark durations (`local_cgrp_2vcpu_4gb`)**: `1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0 s` (`2` seeds per duration = `14` utterances; seeds `5000..5601`).
- **Compact VPS durations (`vps_2vcpu_4gb`)**: `1.0, 2.0, 3.0, 5.0, 8.0, 12.0 s` (`1` seed per duration = `6` utterances; `v0` seeds).
- **Separate edge-case robustness set (`synthetic_edge`, excluded from benchmark summary stats)**:
  - `syn_edge_short_0p5s` (`0.5 s`, `L < w`, seed `9001`)
  - `syn_edge_tail_2p05s` (`2.05 s`, short `0.05 s` tail, seed `9002`)
  - `syn_edge_silence_2p0s` (`2.0 s`, all-zero silence, seed `9003`)
  - `syn_edge_impulse_2p0s` (`2.0 s`, single impulse at midpoint, seed `9004`)

---

## 2. Workload B: Real Speech Development-Only Workload (`22` utterances)

Verified from legal local datasets audited in Phase 5A (stored strictly outside Git). Held-out folds/speakers were locked prior to selection and never read into memory. No utterances or speakers were concatenated to artificially synthesize longer clips; natural corpus durations are preserved as-is.

| Corpus | Total WAV Audited | Excluded (Manifest) | Clean Pool | Speaker Split (`seed=20261211`) | Dev Pool Utterances | Selected Dev Subset | Distinct Dev Speakers | Duration Range (s) | Holdout Touched |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **CREMA-D** | `7,442` | `7` (`1` all-zero + `6` cross-label SHA-256 duplicates per `crema-d-exclusion-manifest.csv`) | `7,435` | 5 speaker folds (`55` dev speakers in folds `0..2`; `36` holdout speakers locked in folds `3..4`) | `4,491` | **`12`** | `12` | `1.768 - 3.604` | `0` (locked) |
| **Emo-DB** | `535` | `0` | `535` | `8` dev speakers; `2` holdout speakers locked | `429` | **`10`** | `8` | `1.558 - 4.486` | `0` (locked) |
| **IEMOCAP** | `0` | `N/A` | `N/A` | `REAL_AUDIO_NOT_AVAILABLE` (academic release pending) | `0` | `0` | `0` | `N/A` | `N/A` |
| **MSP-IMPROV** | `0` | `N/A` | `N/A` | `REAL_AUDIO_NOT_AVAILABLE` (EULA pending) | `0` | `0` | `0` | `N/A` | `N/A` |

**Total valid real development-only speech utterances profiled**: **`22`** (`12` CREMA-D + `10` Emo-DB; all verified 16 kHz mono 16-bit PCM, non-silent, unique SHA-256, zero held-out speakers).

### Selected Real Development Utterances (Anonymized)

| Sample ID | Corpus | Split / Fold | Anonymized Speaker | Duration (s) | Samples (`L`) | `N` (`1.0 s`) | `K` (`r=0.50`) | File SHA-256 (prefix) |
| :--- | :--- | :--- | :--- | ---: | ---: | :---: | :---: | :--- |
| `cremad_dev_001` | CREMA-D | `fold_2` | `cremad_spk_de2d0a78` | `1.768` | `28,295` | `2` | `1` | `159ec1ff75fb` |
| `cremad_dev_002` | CREMA-D | `fold_1` | `cremad_spk_c6d537e1` | `1.969` | `31,498` | `2` | `1` | `3ae952afa89f` |
| `cremad_dev_003` | CREMA-D | `fold_0` | `cremad_spk_ae4def1e` | `2.102` | `33,634` | `3` | `2` | `6aff5c7aaa08` |
| `cremad_dev_004` | CREMA-D | `fold_0` | `cremad_spk_2c8b871e` | `2.236` | `35,769` | `3` | `2` | `7bc2649018b7` |
| `cremad_dev_005` | CREMA-D | `fold_0` | `cremad_spk_2ec42bc1` | `2.336` | `37,371` | `3` | `2` | `4d86e78492b7` |
| `cremad_dev_006` | CREMA-D | `fold_1` | `cremad_spk_f00f2e7b` | `2.436` | `38,972` | `3` | `2` | `c7f89136fb2b` |
| `cremad_dev_007` | CREMA-D | `fold_1` | `cremad_spk_2f1987bf` | `2.536` | `40,574` | `3` | `2` | `78ba7bbeff59` |
| `cremad_dev_008` | CREMA-D | `fold_2` | `cremad_spk_be1722b1` | `2.636` | `42,175` | `3` | `2` | `5d35cbdeedab` |
| `cremad_dev_009` | CREMA-D | `fold_2` | `cremad_spk_95536279` | `2.769` | `44,311` | `3` | `2` | `3faec6433464` |
| `cremad_dev_010` | CREMA-D | `fold_2` | `cremad_spk_0f0b82fa` | `2.903` | `46,446` | `3` | `2` | `8f413d3cbc58` |
| `cremad_dev_011` | CREMA-D | `fold_0` | `cremad_spk_8c9a013a` | `3.136` | `50,183` | `4` | `2` | `fa5b516f0628` |
| `cremad_dev_012` | CREMA-D | `fold_2` | `cremad_spk_b281bc2c` | `3.604` | `57,658` | `4` | `2` | `a3473a0761ec` |
| `emodb_dev_001` | Emo-DB | `dev_8spk` | `emodb_spk_3fdba35f` | `1.558` | `24,933` | `2` | `1` | `206a0f2825dc` |
| `emodb_dev_002` | Emo-DB | `dev_8spk` | `emodb_spk_323783be` | `1.791` | `28,650` | `2` | `1` | `93543f2e3e38` |
| `emodb_dev_003` | Emo-DB | `dev_8spk` | `emodb_spk_4a44dc15` | `1.977` | `31,629` | `2` | `1` | `24dbe06e6dee` |
| `emodb_dev_004` | Emo-DB | `dev_8spk` | `emodb_spk_0b8efa5a` | `2.180` | `34,877` | `3` | `2` | `be7effa7e5f7` |
| `emodb_dev_005` | Emo-DB | `dev_8spk` | `emodb_spk_4fc82b26` | `2.426` | `38,815` | `3` | `2` | `0bd26d6e99cc` |
| `emodb_dev_006` | Emo-DB | `dev_8spk` | `emodb_spk_e629fa65` | `2.656` | `42,494` | `3` | `2` | `c5b06b7e8c06` |
| `emodb_dev_007` | Emo-DB | `dev_8spk` | `emodb_spk_8527a891` | `2.935` | `46,956` | `3` | `2` | `c83721be5126` |
| `emodb_dev_008` | Emo-DB | `dev_8spk` | `emodb_spk_3514acf6` | `3.185` | `50,954` | `4` | `2` | `2e398c67605e` |
| `emodb_dev_009` | Emo-DB | `dev_8spk` | `emodb_spk_3514acf6` | `3.655` | `58,475` | `4` | `2` | `8222b5c43015` |
| `emodb_dev_010` | Emo-DB | `dev_8spk` | `emodb_spk_4a44dc15` | `4.486` | `71,768` | `5` | `3` | `70249d53c1aa` |

Machine-readable full manifest with complete SHA-256 hashes is saved in [`workload-manifest.json`](workload-manifest.json). Note that CREMA-D Hugging Face mirror provenance against the official release remains `PENDING` (unchanged from Phase 4B).
