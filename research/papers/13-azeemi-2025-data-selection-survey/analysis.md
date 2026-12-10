# Paper Analysis

## Research Problem & Objective

- **Author statement**: Literature on speech data selection is fragmented across tasks (ASR, TTS, anti-spoofing, speaker recognition, SER) with no unified taxonomy or standardized efficiency reporting (PDF p. 2, 15). The survey synthesizes 153 PRISMA-screened studies along granularity, selection process, and selection criteria to map efficiency-accuracy trade-offs (PDF p. 1, 4).

## Methodology & Experimental Setup

- **Survey protocol (PDF p. 3-4)**: Multi-database search (Google Scholar, Dimensions.ai, IEEE Xplore, ACM DL, SpringerLink, ScienceDirect, DBLP) using task-specific queries combining `"data selection" OR "active learning" OR "data pruning" OR "subset selection"` with task names.
- **Explicit scope boundary (PDF p. 3)**: Excluded papers focusing solely on model architecture, training algorithms, or model pruning without data selection/pruning/active learning.
- **Pruning target / phase audit (Author statement + analytical audit, PDF p. 1-6, 14-15)**:
  - Overwhelmingly targets **training-time data reduction and annotation-cost reduction** (static coreset pruning before training, dynamic training pruning, or active learning).
  - **Exception noted on PDF p. 5**: Briefly cites `SpeechPrune [10]` under segment-level pruning as an inference-time token pruning example for Speech LLMs, blurring the boundary between training-data selection and inference-time token reduction.
  - **SER section (Section V-F, PDF p. 14-15 & Table 5 image inspection)**: Out of 8 highlighted SER works, **7 operate at sample-level** (5 Active Learning, 2 Static training selection); only **1 study (`Le et al. [135]`) operates at segment/sub-utterance level**, and it is **Static Diversity-based training-data selection** ("Achieves median unweighted average recall of 70.68% using less than 50% of the training data", Table 5, PDF p. 15), **not** inference-time backbone acceleration.

## Dataset / Domain / Sample Size

- Secondary literature corpus: **153 included studies** across 7 speech tasks (ASR, TTS, Anti-Spoofing, Speaker Recognition, Emotion Recognition [refs 135-168], KWS, Diarization). No new empirical benchmark or primary dataset evaluation is run by the survey authors.

## Evaluation Metrics & Statistical Methods

- Aggregates heterogeneous metrics reported in primary studies (WER/CER for ASR, MOS for TTS, EER for anti-spoofing/speaker, UAR/Accuracy/MAE for SER, training-time speedups like 1.6x dynamic ASR pruning). No meta-analysis or standardized statistical test is performed.
- **Hardware / CPU inference profiling**: **Not reported** (survey explicitly notes computational complexity reporting varies widely across primary studies, PDF p. 15).

## Key Findings (Author Statement Only)

- (PDF p. 4-7, Fig. 4): Across speech tasks, **sample-level selection predominates**, whereas **segment-level selection is much rarer** (concentrated mostly in TTS) despite its high potential when only parts of an utterance carry task-relevant acoustic cues.
- (PDF p. 7, 14-15): In **SER**, **active learning** is the predominant paradigm (reducing manual labeling cost and mitigating class imbalance), while segment-level selection is rare (`Le et al. [135]` for training-time sub-utterance selection).
- (PDF p. 15-16): Static pruning incurs upfront selection cost to accelerate training, whereas dynamic and active learning methods add runtime overhead depending on scoring frequency and criterion complexity; over-pruning and fairness/bias amplification remain major unsolved risks.

## Explicit Limitations

Author statement:
- (PDF p. 14): SER data selection struggles with severe class imbalance, subjective/ambiguous labels, and the acted-vs-naturalistic trade-off.
- (PDF p. 15): Evaluating computational complexity across selection methods is difficult because primary studies report overhead inconsistently.
- (PDF p. 15): Risk of over-pruning (especially in low-resource settings) and amplification of demographic/class biases.

Analytical observation:
- **Training-vs-inference conflation**: Although the survey centers on training-set selection and active learning, Section IV-A briefly groups inference-time token pruning (`SpeechPrune [10]`) alongside training sub-utterance pruning without explicitly separating **training-data pruning** from **inference-time input/token reduction**.
- **Not direct SER CPU inference evidence**: None of the SER entries in Table 5 report CPU inference latency, RTF, or peak RAM on a frozen SSL backbone.
- **Minor figure labeling error**: Figure 4 (PDF p. 7) swaps the left-margin axis labels "Selection Criteria" and "Pruning Granularity".

## Critical Appraisal

- **Value as positioning anchor**: Provides strong peer-reviewed taxonomy language (granularity, static/dynamic process, uncertainty/diversity/hybrid criteria) and confirms that **segment-level selection in SER is underexplored** relative to sample-level active learning.
- **Boundary of transfer**: Cannot be cited as proof that segment selection accelerates CPU inference; its SER evidence pertains primarily to training-data and annotation efficiency, plus cross-task warnings on selection overhead and bias amplification.

## Relevance to SER Segment Selection Study

Supports **Group G6 / RQ1-RQ2** by framing our proposed inference-time segment selector cleanly outside training-only coreset selection and active learning, while underscoring two recurring hazards highlighted across 153 speech studies: (1) unmeasured selection overhead and (2) class/demographic bias from aggressive pruning.

## Implications for Proposed Study

- **Taxonomy clarity (`proposed design`)**: Explicitly distinguish in BAB II between *training-time data selection/pruning* (Azeemi et al., 2025; MelTrim) and *inference-time segment selection before a frozen backbone* (our proposed MIL selector).
- **Fairness & overhead discipline (`analytical inference`)**: Follow Azeemi et al.'s warning by reporting per-class recall/UAR (guarding against over-pruning minority/low-arousal emotions) and isolating selector overhead from backbone compute in CPU profiling.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-azeemi-13-01` | `CLM-SER-13-01` | 1 | Abstract | "This survey provides a comprehensive overview and introduces a unifying taxonomy for data selection methods in speech processing, structured along three key dimensions: selection granularity (sample-level vs. segment-level), selection process (static, dynamic, or active learning), and selection criteria (uncertainty, diversity, or hybrid approaches)." | `author statement` |
| `ev-azeemi-13-02` | `CLM-SER-13-02` | 5 | Section IV-A (Pruning Granularity) | "While segment-level studies are more limited than sample-level ones, this granular approach is particularly valuable for tasks requiring precise focus on specific acoustic features within longer sequences." | `author statement` |
| `ev-azeemi-13-03` | `CLM-SER-13-03` | 7 | Section IV-C (Selection Criteria) | "Regarding the selection process, active learning methods are predominantly used for emotion recognition tasks, whereas static pruning methods are more frequently adopted for other speech-related tasks." | `author statement` |
| `ev-azeemi-13-04` | `CLM-SER-13-04` | 14 | Section V-F (Emotion Recognition) | "Data selection in emotion recognition [135], [136], [137], [138], [139], [140], [141], [142], [143], [144], [145], [146], [147], [148], [149], [150], [151], [152], [153], [154], [155], [156], [157], [158], [159], [160], [161], [162], [163], [164], [165], [166], [167], [168] is crucial because not all recorded utterances carry strong emotional content, and some may have ambiguous labels, making the quality and reliability of training data particularly important." | `author statement` |
| `ev-azeemi-13-05` | `CLM-SER-13-05` | 15 | Section VI (Conclusion) | "Furthermore, evaluating the computational complexity of different selection methods presents a challenge, as reporting varies widely in the literature." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
