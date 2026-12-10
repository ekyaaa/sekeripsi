# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY-NC 4.0, Version of Record)

## Total PDF Pages

8 (printed proceedings pages 2802-2809)

## Abstract (verified summary or excerpt)

Applies attention-based TopK token pruning inside ViT-based audio spectrogram transformers (AudioMAE and AST) across four audio/speech classification benchmarks (AudioSet-20K, Speech Commands V2, ESC-50, VoxCeleb-1), reducing MACs by 30-40% with <1% accuracy drop. Directly compares attention-based TopK against patch intensity (mean energy) and variation (std) pruning, demonstrating that low-intensity patches remain important and that self-supervised AudioMAE retains ~1.9x more low-intensity tokens than supervised AST.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2; pp. 2802-2803): Unique challenge of audio vs image token pruning (silences and low-intensity spectral bands carry information), summary of 6 findings.
- Section 2 Related Works (PDF p. 2; p. 2803): Audio Spectrogram Transformers, ViT token reduction (EViT, ATS, ToMe, DynamicViT), accelerating audio transformers (DAISY, HuBERT-EE, FastAST).
- Section 3 Token Pruning on Audio Transformer Models (PDF p. 2-4; pp. 2803-2805): TopK pruning placed between MHSA and MLP in ViT blocks 4, 7, and 10 (Fig. 2); token-to-token attention (AudioMAE) vs `[CLS]` attention (AST); training hyperparameters on 2 GPUs with AMP; MACs via `torchprofile`; Table 1-3 results.
- Section 4 Analysis of TopK Pruning on Audio Models (PDF p. 4-6; pp. 2805-2807): Visualizations (Fig. 3), **Section 4.2 statistical pruning using Intensity (mean) and Variation (std)**, Section 4.3 Kendall's tau correlation (Fig. 4-5, Table 4), Section 4.4 retained vs pruned attention ratio `gamma/Gamma` (Fig. 6, Table 5), Section 4.5 retained patch statistics (Fig. 7).
- Section 5 Ablation Studies (PDF p. 6-7; pp. 2807-2808): Removing low- vs high-intensity clusters (Table 6), AudioMAE-CLS vs AST-MP aggregation ablation (Fig. 8).
- Section 6-7 Conclusion, Discussions & References (PDF p. 7-8; pp. 2808-2809): Summary, open questions, 41 references.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 3): Head-to-head budget-matched comparison of **Attention TopK (A)** vs **Intensity/Mean Energy (I)** vs **Variation/Std (V)** across `kr = 0.9` to `0.4` on AS-20K (mAP), SPC-2, ESC-50, and VoxCeleb-1 (Top-1 Acc).
- Table 2 (PDF p. 3): Theoretical `MAC(G)` across datasets (`N = 64, 256, 512` tokens) for `kr = 1.0` down to `0.4` (e.g., 512 tokens: `48.6 -> 31.1` GMACs at `kr = 0.7`, `20.8` GMACs at `kr = 0.4`).
- Table 3 (PDF p. 4): Fair MAC-matched comparison of TopK pruning vs FastAST (ToMe token merging).
- Figure 5 (PDF p. 5-6): Kendall's tau correlations (`0.36 - 0.68`) between patch intensity/variation and attention scores across all 12 ViT blocks.
- Table 6 (PDF p. 6): Inference-time ablation discarding low-intensity (`C1-C2`) vs high-intensity (`C4-C5`) tokens at blocks 1-11.
- Figure 8 (PDF p. 7): CDF of retained patch intensity showing AudioMAE retains more low-intensity patches than AST regardless of `[CLS]` vs mean pooling.
