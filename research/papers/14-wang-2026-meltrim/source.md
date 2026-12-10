# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, Version of Record)

## Total PDF Pages

15 (printed proceedings pages 13751-13765)

## Abstract (verified summary or excerpt)

Introduces MelTrim, a two-stage coarse-to-fine **dataset pruning (coreset selection)** framework for speech classification (SER, SID, and a small ASR test). Step 1 performs utterance-level coarse filtering via 20-dim MFCC -> flatten -> 2D UMAP -> DBSCAN clustering; Step 2 performs frame-level utility pruning using gradient norm from a lightweight pre-trained Judge Model (Whisper-tiny) on candidate sub-utterance segments of length `L/4`.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2; pp. 13751-13752): Empirical Sylber cosine-similarity evidence of inter-sample and intra-sample redundancy on M3ED (Fig. 1); pipeline overview (Fig. 2).
- Section 2 Method: MelTrim (PDF p. 2-5; pp. 13752-13755):
  - Section 2.1 Preliminaries: Dataset pruning formal objective (PDF p. 2-3).
  - Section 2.2 Step 1 Utterance-level Coarse Filtering: 20-dim MFCC, zero-pad/truncate + flatten, 2D UMAP, DBSCAN outlier removal + proportional centroid sampling (PDF p. 3-4).
  - Section 2.3 Step 2 Frame-level Fine-grained Pruning: Random split into `K` segments of length `w = L/4`, frozen Judge Model gradient-norm upper bound on gradient-flow utility (`Theorem 4`), per-utterance max + global top-m coreset selection (PDF p. 4-5).
- Section 3 Experiments (PDF p. 5-8; pp. 13755-13758): Setup (MEAD, MELD, M3ED from EmoBox 4 classes; VoxCeleb1 10-speaker subset; 11 DP baselines; 10 repeats), SER/SID/ASR results, ablations (MFCC vs Whisper, Whisper vs Wav2Vec2 Judge, Loss vs Utility), wall-clock training time on NVIDIA H20 GPU (Table 8).
- Section 4-6 Conclusion, Limitations, Broader Impact & Ethics (PDF p. 8-9; pp. 13758-13759): Unimodal acoustic scope, fairness/bias risks from Judge-based pruning.
- Appendices A-F (PDF p. 12-15; pp. 13762-13765): Related work, Proof of Theorem 4, MELD ASR WER table (Table 9), cross-architecture Whisper T/B/S/M transfer (Table 10), PCA/t-SNE/UMAP & KNN/K-Means/DBSCAN & segment-split ablations (Tables 11-14), formal justification of MFCC vs Whisper representation collapse (Appendix E), hyperparameter sensitivity (Appendix F).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 1): Inter-sample and intra-sample cosine similarity heatmaps on M3ED via Sylber syllable features.
- Figure 2 (PDF p. 2): Full MelTrim pipeline showing Step 1 (MFCC+UMAP+DBSCAN), Step 2 (Segment split + Judge Model utility + Top-K), and Judge pre-training on whole data.
- Tables 1-3 (PDF p. 6): SER WA (%), UA (%), and F1 (%) on MEAD, MELD, and M3ED at ultra-low coreset ratios (0.026%-2.426%, 1-50 samples/class) vs 11 baselines and Whole dataset.
- Table 5 (PDF p. 8): Ablation comparing MFCC vs Whisper-tiny embeddings for Step 1 coarse filtering (MFCC wins consistently across WA/UA/F1 on MEAD and M3ED).
- Table 6 (PDF p. 8): Judge pre-training ablation (Whisper-tiny vs Wav2Vec 2.0).
- Table 8 (PDF p. 8): Stage-by-stage wall-clock timing (seconds) on 1x NVIDIA H20 (NVLink) GPU for MFCC extraction, UMAP+DBSCAN, Judge pre-training, GradNorm scoring, and coreset training vs 40-epoch whole-data training.
- Tables 13-14 (PDF p. 14): Sensitivity to segment length (`1/3, 1/4, 1/5`) and number of random segments (`4, 5, 6`) on MELD.
