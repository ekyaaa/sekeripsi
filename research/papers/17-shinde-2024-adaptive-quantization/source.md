# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, Version of Record)

## Total PDF Pages

12

## Abstract (verified summary or excerpt)

Introduces a 3-hidden-layer MLP SER classifier (~169K parameters) over MFCC, Chroma, and Mel-spectrogram features paired with a Layer Importance-Guided Adaptive Quantization (LAQ) scheme assigning mixed 1-to-8-bit precisions per layer based on parameter proportion, normalized entropy, and normalized variance. Reduces theoretical model storage from 676 KB (FP32) to 25-43 KB (average bit-width 1.23-2.00 bits) across TESS, EMODB, and SAVEE.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2): Motivation for compact SER on edge devices, Fig. 1 overview, three contributions.
- Section 2 Related Work (PDF p. 3): Deep SER, handcrafted features, model compression (pruning, quantization, distillation) and limitations of uniform fixed-bit quantization.
- Section 3 Methodology (PDF p. 3-5): Proposed framework (Fig. 2, p. 4), Section 3.2.1 Layer Importance Computation (Eqs. 1-4: `N_P`, `N_E`, `N_V`), Section 3.2.2 Layer-wise Adaptive Quantization iterative bit-width search with adaptive margin `T_margin(l)` (Eq. 5).
- Section 4 Experimental Setup (PDF p. 5-6): Datasets (EMODB, SAVEE, TESS), PyTorch implementation on Kaggle CPUs, 80/10/10 stratified split, hyperparameters (Table 1), average bit-width metric (Eq. 6), 2HL-9HL MLP architectures (Table 2).
- Section 5 Results (PDF p. 6-9): Hidden-layer depth comparison (Fig. 3), importance weights `(w_P, w_E, w_V)` ablation (Table 3), fixed 8-to-1-bit vs LAQ size/accuracy comparison (Table 4), confusion matrices (Fig. 4), comparison with literature (Table 5).
- Section 6 Conclusion & References (PDF p. 9-12): Summary, lack of cross-dataset validation, 68 references.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 5): Training hyperparameters (Adam, Cross-Entropy, batch size 32, lr 0.001, dropout 0.1, early stopping patience 5).
- Table 2 (PDF p. 6): MLP architectures tested (`2HL` to `9HL`; selected `3HL = [256, 512, 64]`, ~169K parameters).
- Table 3 (PDF p. 7): Importance weight ablation showing `w_P=0.11, w_E=0.01, w_V=0.88` achieves best bit-width/accuracy (`1.226 b / 99.29%` TESS, `2.000 b / 75.93%` EMODB, `1.933 b / 81.25%` SAVEE).
- Table 4 (PDF p. 8): Model size (KB) and accuracy (%) across 32-bit baseline (`676 KB`), fixed 8-bit (`169 KB`) down to 1-bit (`21 KB`), and Proposed LAQ (`25 KB / 1.23 b` TESS, `43 KB / 2.00 b` EMODB, `40 KB / 1.93 b` SAVEE).
- Table 5 (PDF p. 9): Comparison of accuracy and parameter count against prior SER studies on TESS, EMODB, and SAVEE.
