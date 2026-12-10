# Batch D Critical Findings, Risks & Decisions

- **Batch**: Phase 3, Batch D (`12, 13, 14, 15, 16, 17, 18, 19, 38, 41, 43`)
- **Purpose**: Document counter-evidence, methodological traps, unanswered questions, and evidence-backed proposed decisions, strictly separating **Fixable Protocol Controls** from **Hard Blockers / External Constraints**.

---

## 1. Counter-Evidence & Claim Boundaries (Do Not Overclaim)

1. **None of the 11 Batch D papers prove that pre-backbone segment selection saves CPU wall-clock latency on a ~300M SSL SER model**:
   - `14` (MelTrim) and `13` (Azeemi) reduce *training* data/cost on GPU or annotation budgets (`ev-wang-14-04`, `ev-wang-14-06`, `ev-azeemi-13-03`), not deployment inference.
   - `15` (SpeechPrune) prunes *after* the Whisper audio encoder on an RTX6000 GPU and requires a text query (`ev-lin-15-02`, `ev-lin-15-05`).
   - `16` (Someki) and `38` (Lee & Lee) prune *inside* fine-tuned non-SER encoders (`ev-someki-16-01`, `ev-lee-38-03`) and either report theoretical MACs only (`38`) or fail to report unpruned CPU latency (`16`).
   - `17` (Shinde) and `41` (LIGHT-SERNET) report zero measured wall-clock latency.
   - `18` (Bertero), `19` (Lech), and `43` (DistilHuBERT) measure CPU runtime, but on a 1-filter 8 kHz CNN (`18`), AlexNet on a 128 GB Xeon (`19`), and 23.5M/94.7M HuBERT on 4 CPUs over LibriSpeech (`43`) - none on `2 vCPU / 4 GB RAM` with `Emotion2Vec+ Large`.
2. **Feature-extraction & context-extractor overhead can erase backbone savings (`ev-someki-16-06`, `ev-lech-19-01`, `ev-lech-19-04`)**:
   - In Lech (`19`), STFT + RGB feature generation took `11.6 ms` out of `30.3 ms` (**38.3%** of CPU time).
   - In Someki (`16`), adding two pretrained context models (ECAPA-TDNN + BEATs) reduced encoder GFLOPs slightly (`511.8 -> 497.0`) while **negating net computational savings** once extractor cost is counted.
   - In Eyben (`12`), openSMILE `eGeMAPS` (SHS F0 + Viterbi + LP formants + jitter/shimmer) reports **zero CPU timing**. If `feature_ms + selector_ms` exceeds `backbone_ms` saved on short utterances (e.g., 2-4 s), selection will produce a **net end-to-end slowdown**!
3. **Segment selection will NOT substantially reduce static RAM footprint (`ev-lin-15-04`)**:
   - SpeechPrune Table I shows 80% token pruning cuts activation storage by `79%` (`0.19 -> 0.04 GB`) yet reduces Total Memory by only **`2.3%`** (`13.40 -> 13.09 GB`) because model weights remain loaded. On `4 GB RAM`, `Emotion2Vec+ Large` (~300M params, ~1.2 GB FP32 weights + PyTorch/FunASR baseline) dominates static RSS; segment selection can only curb dynamic activation spikes on long audio.
4. **Blind 3-second truncation hurts IEMOCAP SER (`ev-aftab-41-04`) and low-intensity / silence frames still carry signal (`ev-lee-38-02`, `ev-lee-38-04`, `ev-lee-38-05`, `ev-someki-16-05`)**:
   - LIGHT-SERNET (`41`) loses `>3.69-4.78 pp` UA/WA/F1 when shortening IEMOCAP inputs from `7 s` to `3 s`.
   - Lee & Lee (`38`) prove SSL AudioMAE retains `~1.9x` more low-intensity patches than supervised AST, and pruning purely by mean energy degrades accuracy sharply at tight budgets (`kr <= 0.6`).
   - Implication: Our thesis must NOT assume a 3-s single chunk is sufficient or that high-energy chunks alone carry emotion; low-arousal emotions (*sadness*, *neutral*) are vulnerable to both over-pruning and energy bias.
5. **Lightweight from-scratch / distilled models are real strategic alternatives (`41`, `43`)**:
   - Reviewers may ask: *"Why run a frozen 300M `Emotion2Vec+ Large` with segment selection instead of deploying a 0.88 MB FCNN (`41`) or a distilled 23.5M SSL encoder (`43`)?"*
   - Answer grounded in Batch D evidence: (a) `41` requires task-specific supervised training from scratch and lacks cross-corpus SSL generalization; (b) `43` loses 1.90 pp on SUPERB ER, requires 55 GPU-hours of distillation pre-training, and still achieves only `1.73x` CPU speedup because its 7-layer CNN still processes 100% of audio duration (`ev-chang-43-03`, `ev-chang-43-04`); (c) pre-backbone segment selection is **orthogonal/complementary** to model compression because it shrinks input duration before both CNN and Transformer without retraining the foundation model.

---

## 2. Fixable Risks & Protocol Controls (Actionable Before/During Pilot)

| Risk / Finding | Evidence Anchor | Proposed Fixable Control (`PROPOSED`) |
| :--- | :--- | :--- |
| **Feature-set conflation (`MFCC/RMS/ZCR` vs `GeMAPS/eGeMAPS`)** | `ev-eyben-12-03..05`, `ev-eyben-12-10` | Never label `MFCC+RMS+ZCR+F0` as GeMAPS. Run a pilot comparison between fast vectorized `MFCC+RMS+ZCR+flux` vs `openSMILE eGeMAPS (88)` measuring both `feature_ms` and downstream `Macro F1 / UAR`. |
| **All-unvoiced chunk edge case in GeMAPS/F0 features** | `ev-eyben-12-07`, `ev-eyben-12-08` | Explicitly handle silence/unvoiced candidate chunks (`F0 = 0` for all frames) with clean zero/sentinel handling + voicing-ratio feature; verify no `NaN`/`Inf` enters MIL selector. |
| **Test-set speaker normalization leakage (`spkstd`)** | `12` Sec. 4.3 (`analysis.md`) | Fit z-score scalers strictly on `train split` global statistics (never test-speaker `spkstd` or `stdI`). |
| **Short-utterance negative speedup (overhead > savings)** | `ev-lech-19-04`, `ev-someki-16-06` | Stratify CPU latency/RTF reporting by utterance duration bucket (`<=3 s`, `3-6 s`, `6-10 s`, `>10 s`), report `%` 1-chunk bags, and compute empirical break-even duration $T_{\text{break-even}}$. |
| **Batching ragged/divergent selections loses speedup** | `ev-someki-16-04` | Keep fixed candidate chunk length so selected top-K chunks have uniform shape; explicitly profile `batch_size = 1` (sequential `K` calls) vs `batch_size = K` (1 batched call) for latency vs peak RSS trade-off. |
| **Energy/arousal bias & rare-emotion pruning** | `ev-lee-38-04`, `ev-wang-14-07` | Evaluate `B5` vs `B2`/`B3` across aggressive budgets (`25%, 50%, 75%`) reporting per-class recall, confusion matrices, and UAR (specifically inspecting *sadness* and *neutral*). |
| **Downsampling 16 kHz -> 8 kHz hurts SER** | `ev-lech-19-05` | Maintain `16 kHz` (also required by `Emotion2Vec+ Large`); do not use narrowband downsampling as a shortcut. |
| **FP16 / sub-byte quantization illusion on x86 CPU** | `ev-aftab-41-02`, `ev-shinde-17-03` | Benchmark `Emotion2Vec+ Large` in standard `FP32` on CPU first; treat PyTorch `INT8` dynamic quantization only as an explicitly measured optional ablation, never assumed faster. |
| **Speaker-dependent CV leakage in efficiency baselines** | `ev-shinde-17-02`, `41` Sec. 3.2 | Enforce strict speaker/session-independent splits before chunking; flag `17` and `41` accuracy numbers as non-comparable to strict LOSO/session-independent benchmarks. |

---

## 3. Hard Blockers & Unresolved External Constraints

1. **No empirical `Emotion2Vec+ Large` CPU baseline yet (`PENDING` Pilot)**:
   - Batch D confirms zero published CPU latency, RTF, or peak RSS measurements for `Emotion2Vec+ Large` (~300M) on `2 vCPU / 4 GB RAM`. Until the pilot runs the profiling protocol in `batch-summary.md` Section 3, it remains **unknown** whether `B0` (full utterance) or `B1` (all chunks) even fits cleanly inside `4 GB RAM` without OOM or swapping, and what actual `backbone_ms` vs `feature_ms` ratio occurs.
2. **Dataset duration distribution audit still `PENDING` (Dataset Feasibility Agent)**:
   - Because break-even CPU savings require utterances long enough to yield multiple chunks ($M \ge 2$, ideally $M \ge 3$), datasets dominated by 2-3 s clips (like EMO-DB) will have near-zero segment reduction at 3-s chunks. Chunk duration (`1.5 s` / `2 s` / `3 s`) cannot be locked until the dataset agent reports actual duration histograms for IEMOCAP, CREMA-D, and Emo-DB.
3. **Three P0 paywalled papers & missing `research/parallel-review-assignment.md` (Integrator / Cross-Batch)**:
   - Manifest `02B` (`research/parallel-review-assignment.md`) was not present in the repo at commit `8d5b292`; integrator must confirm no additional IDs were assigned to Batch D beyond `12-19, 38, 41, 43`.
   - Novelty positioning of pre-backbone MIL vs learned pre-selection / clustering / post-encoder MIL depends on Batch A/B full-text reviews of `01` Zhao (2026), `04` Mustaqeem (2020), `33` SEAEI-MIL, and the three paywalled P0s (`L07` MSMF-MIL, `L28` Gil-Pita 2025, `L43` Zhang 2026).
4. **Catalog metadata correction & `LOCAL_ONLY` redistribution guard (Integrator)**:
   - **`17` author list**: `articles/proposal/article-list.md` omits 3rd author **Avinash Kumar Sharma** (lists `Shinde & Jain (2024)` instead of `Shinde, Jain & Sharma (2024)` / `Shinde et al. (2024)`). Worker did not edit `article-list.md`; flagged for integrator.
   - **`41` & `43` are `LOCAL_ONLY`**: Both arXiv PDFs (`nonexclusive-distrib/1.0`) must remain excluded from any public GitHub push or GitHub Pages deployment.
   - **`pypdf` missing from Python environment**: `verify_citations.py --strict` requires `pypdf` once LaTeX documents become active; Batch D verified all 62 quotes with `PyMuPDF` + `pdftotext` using the verifier's exact normalization rules.
