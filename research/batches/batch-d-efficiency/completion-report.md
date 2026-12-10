# Batch D Completion Report

- **Batch**: Phase 3, Batch D - Acoustic features, pruning & CPU efficiency (`research/batches/batch-d-efficiency/`)
- **Overall Batch Status**: `COMPLETE` (all 11 assigned PDFs reviewed full-text and verified; `0` `PARTIAL`, `0` `BLOCKED`)
- **Date**: 2026-12-09
- **Baseline Commit**: `8d5b2924652e95e2fcb573bb1a733da678f7c051` (`feat: add new article for citation`)
- **Workspace & Branch Audit**:
  - Active workspace path: `/home/mashupsoat/College/Skripsi/sekeripsi`
  - Active branch: `main` (at baseline commit `8d5b292`; note `git worktree list` showed `review/batch-d` pointing to the same commit `8d5b292` on a `prunable` worktree path `/home/mashupsoat/College/Skripsi/sekeripsi-batch-d`, so no external worktrees were touched and no git branch switching/reset/stash/commit/push was executed).
  - Manifest `02B` (`research/parallel-review-assignment.md`): **Not found** in repository at commit `8d5b292`. Execution therefore strictly followed the initial Batch D assignment in the prompt (**Article IDs `12, 13, 14, 15, 16, 17, 18, 19, 38, 41, 43`**) without taking over any ID from another batch.

---

## 1. Assignment Verification & Article Status Table (11/11 `COMPLETE`)

All 11 PDFs were resolved strictly via `articles/proposal/article-list.md` Article IDs and verified directly on disk (SHA-256, page count, extractable text layer, metadata consistency):

| Article ID | Paper Folder (`research/papers/`) | Exact PDF Filename (`articles/proposal/`) | SHA-256 (Full) | Pages | Scope | Review Status | Verified Quotes |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `12` | `12-eyben-2016-gemaps/` | `12 - Eyben (2016) - The Geneva Minimalistic Acoustic Parameter Set GeMAPS.pdf` | `9facd6fd7c2d24c2990413e9405bd8567e581972832a82a25e2bb5de44d50280` | 13 | `PUBLIC_CC` | `COMPLETE` | 10 |
| `13` | `13-azeemi-2025-data-selection-survey/` | `13 - Azeemi (2025) - A Survey on Data Selection for Efficient Speech Processing.pdf` | `f8516cd6e48c304f15b3a2787fb65a3e7b9ab4fe8c29dc93950f222ac6fd3b36` | 20 | `PUBLIC_CC` | `COMPLETE` | 5 |
| `14` | `14-wang-2026-meltrim/` | `14 - Wang (2026) - MelTrim Coarse-to-Fine Data Pruning for Speech Classification.pdf` | `64c2a8ece4f315dcb1489c4db3bc88a0e0b02be5a7f684a03ed9aa832c041346` | 15 | `PUBLIC_CC` | `COMPLETE` | 7 |
| `15` | `15-lin-2025-speechprune/` | `15 - Lin (2025) - SpeechPrune Context-Aware Token Pruning.pdf` | `dd02e209b91f8cec3dfdfe6ac430b32329c86490d1077dd5fc2001de535db7f4` | 6 | `PUBLIC_CC` | `COMPLETE` | 6 |
| `16` | `16-someki-2025-context-dynamic-pruning/` | `16 - Someki (2025) - Context-Driven Dynamic Pruning for Large Speech Foundation Models.pdf` | `4c553a39f2fdbf8230b1e22083cdccf693c15b1ef89d76f7a90bcf807ce1dbbd` | 5 | `PUBLIC_CC` | `COMPLETE` | 6 |
| `17` | `17-shinde-2024-adaptive-quantization/` | `17 - Shinde (2024) - Lightweight Neural Networks for SER Layer-wise Adaptive Quantization.pdf` | `445789843a3f88c2a14ac3533a8188f76ef5477f6f88c967fd3e25e439cc98ae` | 12 | `PUBLIC_CC` | `COMPLETE` | 4 |
| `18` | `18-bertero-2016-realtime-ser/` | `18 - Bertero (2016) - Real-Time Speech Emotion and Sentiment Recognition.pdf` | `2339f3a1bc17514211f36759cdde07f5cab8551f2faa0a5c796e26f5262626b2` | 6 | `PUBLIC_CC` | `COMPLETE` | 4 |
| `19` | `19-lech-2020-realtime-ser-alexnet/` | `19 - Lech (2020) - Real-Time Speech Emotion Recognition Pre-trained Image Network.pdf` | `7de53073dbff45aed16d473b1245179b8d6bd85fc09a268291b53780425f8dfa` | 14 | `PUBLIC_CC` | `COMPLETE` | 5 |
| `38` | `38-lee-2025-token-pruning-audio-transformers/` | `38 - Lee (2025) - Token Pruning in Audio Transformers.pdf` | `4a261bcd7e6268ea1ef64ef966cd8f6ceaea5e1317e5592d8ad138d0c9ca7373` | 8 | `PUBLIC_CC` | `COMPLETE` | 6 |
| `41` | `41-aftab-2022-light-sernet/` | `41 - Aftab (2022) - LIGHT-SERNET Lightweight FCNN for Speech Emotion Recognition.pdf` | `2d123ee1adf4df34259873d749a865b72e979198a60c91bed4e5aef3412eafa8` | 5 | `LOCAL_ONLY` | `COMPLETE` | 4 |
| `43` | `43-chang-2022-distilhubert/` | `43 - Chang (2022) - DistilHuBERT Layer-Wise Distillation of Hidden-Unit BERT.pdf` | `42975b9b7e4b8941e06ac7aeb0f687849a67b60c2ec260dc5291c55ac333e74b` | 5 | `LOCAL_ONLY` | `COMPLETE` | 5 |
| **Total** | **11 paper folders (33 files)** | **11 PDFs (109 total pages)** | **0 SHA-256 mismatches / 0 duplicates** | **109** | **9 CC / 2 Local** | **11/11 `COMPLETE`** | **62** |

---

## 2. Evidence & Validation Summary

- **Total Verified Verbatim Quotes (`VERIFIED`)**: **`62`** `author statement` rows (`10 + 5 + 7 + 6 + 6 + 4 + 4 + 5 + 6 + 4 + 5 = 62`), plus **`5`** explicitly separated candidate synthesis inferences (`SYN-D-01` to `SYN-D-05`) in `evidence-candidates.md`.
- **Evidence ID & Claim ID Compatibility**:
  - All 62 Evidence IDs follow `ev-<firstauthor>-<article-id>-<nn>` (`0` duplicates). Verified against `.agents/skills/citation-evidence-verifier/scripts/verify_citations.py` (`extract_citations_from_tex` accepts any comma-separated string ID without restrictive regex), confirming 100% verifier compatibility.
  - All 62 Claim IDs follow `CLM-SER-<article-id>-<nn>` (`0` duplicates).
- **Validation Methods Executed & Observed Results**:
  1. **Dual-Engine Quote & Page Verification (`PyMuPDF 1.28.2` + `pdftotext` poppler-utils)** using the exact `normalize_text` and `verify_quote_in_pdf` rules from `verify_citations.py`:
     - Result: **`62/62 PASS`** (`0` failures), **`100%` 1-to-1 parity** between all 11 `analysis.md` quote tables and `research/batches/batch-d-efficiency/evidence-candidates.md`.
     - Tool quirk documented: On 2-column IEEE PDF `15` (`SpeechPrune`), default `pdftotext` without `-raw` interleaves left and right columns; both `PyMuPDF` and `pdftotext -raw` match all 6 quotes on ID `15` cleanly (`exact`).
     - Visual inspection performed on raster image figures/tables of `13` (PDF p. 7 Fig. 4 heatmap and PDF p. 15 Table 5 SER summary).
  2. **Repository Corpus & Citation Verifier**:
     - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus` -> **PASS (`EXIT=0`)**: 43 catalog entries, 43 physical PDFs, `Utama 24/24`, `Pendukung 19/19`, `0` missing/unlisted/empty/corrupt (`format check: header_only` because `pypdf` is not installed in the current environment).
     - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` -> **PASS (`EXIT=0`)**: inactive `proposal` scaffold skipped cleanly, corpus PASS.
  3. **Hygiene & Scope Checks**:
     - Em-dash (`R-02`) scan across all 37 Batch D files: `0` hits.
     - `git diff --check` & `git status --short`: `0` whitespace errors; strictly limited to owned paths (`research/papers/{12,13,14,15,16,17,18,19,38,41,43}-*/` and `research/batches/batch-d-efficiency/`). Zero modifications to any canonical file, PDF, `.agents/`, `latex/`, `web/`, or `revisions/`.

---

## 3. Failures, Limitations & Unknowns

- **Failures**: `0` paper intake failures, `0` quote mismatches (an initial pre-write check caught 5 cross-page/glyph quotes and 1 `pdftotext` column-interleaving quirk; all were corrected to strictly single-page verbatim quotes before finalizing).
- **Environment Limitation**: `pypdf` is not installed in Python (`pypdf=False`), so `verify_citations.py` runs in `header_only` mode on the corpus. Full-text verification was performed with `PyMuPDF` (`1.28.2`) and `pdftotext` mirroring `verify_citations.py`'s exact normalization logic; `pypdf` should still be installed before LaTeX `--strict` quote checks are activated in later phases.
- **Substantive Empirical Unknowns (Cannot Be Answered from Literature Alone)**:
  1. Actual CPU `feature_ms` of `openSMILE eGeMAPS (88)` vs vectorized `MFCC+RMS+ZCR+flux` on `2 vCPU / 4 GB RAM` (not reported in `12`).
  2. Actual `Emotion2Vec+ Large` (~300M) static RSS, dynamic peak RSS delta, `p50/p95` latency, RTF, and OOM threshold on `2 vCPU / 4 GB RAM` across `B0/B1/B2/B3/B5`.
  3. Empirical break-even utterance duration $T_{\text{break-even}}$ where MIL selection saves net end-to-end CPU wall-clock time over `B0`/`B1` (depends on dataset duration histograms from the Dataset Feasibility batch).
  4. Whether `Emotion2Vec+ Large` exhibits the same low-intensity patch reliance (~1.9x) observed for AudioMAE in `38`, and how severely `B3` (RMS energy top-K) penalizes *sadness* and *neutral* UAR on SER corpora.

---

## 4. Files Created (Strictly Within Batch D Ownership)

- **33 Paper Review Files** (`metadata.md`, `source.md`, `analysis.md` for each of the 11 IDs):
  - `research/papers/12-eyben-2016-gemaps/`
  - `research/papers/13-azeemi-2025-data-selection-survey/`
  - `research/papers/14-wang-2026-meltrim/`
  - `research/papers/15-lin-2025-speechprune/`
  - `research/papers/16-someki-2025-context-dynamic-pruning/`
  - `research/papers/17-shinde-2024-adaptive-quantization/`
  - `research/papers/18-bertero-2016-realtime-ser/`
  - `research/papers/19-lech-2020-realtime-ser-alexnet/`
  - `research/papers/38-lee-2025-token-pruning-audio-transformers/`
  - `research/papers/41-aftab-2022-light-sernet/`
  - `research/papers/43-chang-2022-distilhubert/`
- **4 Batch D Output Files**:
  - `research/batches/batch-d-efficiency/batch-summary.md`
  - `research/batches/batch-d-efficiency/evidence-candidates.md`
  - `research/batches/batch-d-efficiency/critical-findings.md`
  - `research/batches/batch-d-efficiency/completion-report.md`
- **Canonical / Protected Files Modified**: **None (`0`)**.

---

## 5. Questions & Recommendations for Integrator

1. **Manifest 02B Confirmation**: Because `research/parallel-review-assignment.md` did not exist at commit `8d5b292`, please confirm whether any additional PDF IDs (for example, `42` Vesper or `30` Stefanowska) belong to another batch (e.g., Batch B/C/E) and verify there are no unassigned gaps.
2. **Catalog Author Correction for ID `17`**: Update `articles/proposal/article-list.md` and `research/pdf-acquisition-report.md` during integration from `Shinde & Jain (2024)` to `Shinde, Jain & Sharma (2024)` (`Shinde et al., 2024`), as PDF page 1 lists three authors: Tushar Shinde, Ritika Jain, and Avinash Kumar Sharma.
3. **Cross-Batch Synthesis Coordination**:
   - Merge Batch D's pruning-position taxonomy (`training-only` `13, 14` vs `post-encoder` `15` vs `in-encoder` `16, 38`) with Batch A/B's full-text audit of pre-backbone/clustering P0 papers (`01` Zhao 2026, `04` Mustaqeem 2020) before drafting any gap/novelty statement in `research/synthesis/research-gap.md`.
   - Combine Batch D's **Pilot CPU Profiling Protocol** (`batch-summary.md` Section 3) with Dataset Feasibility duration histograms before locking chunk duration (`1.5 s / 2 s / 3 s`) and feature extractor (`eGeMAPS` vs `MFCC+RMS+ZCR+flux`).
4. **Git & Redistribution Handling**:
   - Note that Batch D outputs were written cleanly on `main` (uncommitted) because the `review/batch-d` worktree was `prunable`; integrator/user can commit these 37 untracked files to `review/batch-d` or `main` as preferred.
   - Ensure `41` and `43` (`LOCAL_ONLY`) PDFs remain excluded from any public GitHub push or GitHub Pages deploy, and install `pypdf` before running `--strict` quote checks on active LaTeX manuscripts.
