# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, `arXiv:2505.18860v1`)

## Total PDF Pages

5

## Abstract (verified summary or excerpt)

Proposes Local Gate Predictor (`localGP`), a layer-wise context-driven dynamic temporal pruning mechanism for the OWSM-v3.1 E-Branchformer speech foundation model on ASR and Speech Translation (ST), conditioned on external pretrained context models (ECAPA-TDNN speaker embeddings, BEATs 2nd-layer acoustic events, and URIEL lang2vec). Reduces encoder computation by 56.7 GFLOPs while improving ST BLEU over fully fine-tuned OWSM-v3.1.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1): Contrast between `globalGP` (uniform utterance-wise module mask) and `localGP` (layer-wise dynamic frame/token mask with external context).
- Section 2 Preliminaries and Related Works (PDF p. 1-2): Static vs dynamic pruning, Straight-through Gumbel-Softmax Estimator (SGSE) binary gating, `globalGP` review.
- Section 3 Proposed Method (PDF p. 2): Algorithm 1 (`localGP` cross-attention gate predictor), Section 3.2 temporal (frame-level) vs utterance-wise pruning (`cgMLP` always kept unpruned on all frames due to kernel size).
- Section 4 Experiments (PDF p. 3-4): OWSM-v3.1 on Europarl-ST v1.1 (de, fr, it; ~20 h each; 30-s fixed inputs; 30% target sparsity), Table 1 (WER, BLEU, encoder GFLOPs), encoder wall-clock time (`0.124 s` vs `0.111 s`), decoder batching speedup loss, Section 4.4 encoder VAD-like pattern & silence-frame retention, Section 4.5 decoder token-space statistical tests (Table 2).
- Section 5-7 Conclusion, Acknowledgements & References (PDF p. 4-5): Summary, HPC cluster allocations (Bridges2/Delta), 35 references.

## Tables & Figures Relevant to Thesis

- Algorithm 1 (PDF p. 2): Layer-wise Local Gate Predictor using cross-attention between layer input `x_i` and accumulated context `(C_key, C_value)`.
- Table 1 (PDF p. 3): WER, BLEU, and Encoder GFLOPs across 10 configurations of OWSM-v3.1 (`full fine-tuning` = `568.5 GFLOPs`; `globalGP` = `452.5`; `localGP front` = `541.6`; `localGP + spk` = `511.8`; `localGP + event` = `510.1`; `localGP + spk + event` = `497.0`).
- Figure 1 (PDF p. 4): Log-Mel spectrogram vs layer-by-layer self-attention temporal pruning mask showing VAD-like pruning in deeper layers while retaining silence attention in middle/later layers.
- Table 2 (PDF p. 4): Mann-Whitney U (`p < 0.0001`) and Welch's t-test (`p < 0.0001`) on decoder source-attention sparsity for word-initial tokens.
