# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, arXiv `nonexclusive-distrib/1.0`, `arXiv:2110.01900v4`; do not redistribute publicly)

## Total PDF Pages

5

## Abstract (verified summary or excerpt)

Introduces DistilHuBERT, a multi-task layer-wise knowledge distillation framework that trains a compact 2-layer Transformer student (`23.49M` params) initialized from HuBERT Base (`94.68M` params) to predict HuBERT's 4th, 8th, and 12th hidden layers using three temporary prediction heads (discarded after pre-training). Reduces parameter count by 75% and achieves 1.73x CPU inference speedup (73% faster) on 4 CPUs while retaining most SUPERB performance across 10 downstream speech tasks including Emotion Recognition (ER).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1): Memory and pre-training cost bottleneck of SSL speech models (HuBERT 95M-1B params, 2k GPU hours), multi-task hidden-layer distillation idea.
- Section 2 Methods (PDF p. 1-2): HuBERT overview, DistilHuBERT multi-task architecture (Fig. 1, p. 2), L1 + cosine similarity loss (Eq. 1), teacher initialization (CNN + first 2 Transformer layers), prediction head removal after pre-training.
- Section 3 Experiments (PDF p. 2-4):
  - Section 3.1 Setup (PDF p. 2): S3PRL + fairseq, 7-layer CNN + 2-layer Transformer, 960 h LibriSpeech, 1x 32 GB V100 GPU (~55 h, 200k updates, batch 24).
  - Section 3.2 SUPERB (PDF p. 2-3): Table 1 (10 downstream tasks including ER), Fig. 2 (params vs IC/SID/ASR).
  - **Section 3.3 Model Size and Inference Speed (PDF p. 3, Table 2)**: Measured CPU runtime on 4 CPUs, batch size 1, LibriSpeech `dev-clean`, averaged over 3 runs (`HuBERT 992 s` vs `DistilHuBERT 574 s` = `1.73x`).
  - Section 3.4-3.6 Ablations (PDF p. 4): Loss/init ablation (Table 3), layer selection analysis (Fig. 3, Table 4), small/out-of-domain distillation corpora (Table 5).
- Section 4-5 Conclusion & References (PDF p. 4-5): Summary and 35 references.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): DistilHuBERT pre-training vs frozen downstream usage diagram.
- Table 1 (PDF p. 3): SUPERB benchmark across 10 tasks (`ER Acc↑`: HuBERT teacher `64.92%`, DistilHuBERT `63.02%` [-1.90 pp], `w/ prediction heads` `62.73%`, FBANK `35.39%`; `# param`: `94.68M` vs `23.49M`).
- **Table 2 (PDF p. 3)**: Measured CPU inference speed on 4 CPUs (`batch_size = 1`, LibriSpeech `dev-clean`, 3-run avg): HuBERT (`94.68M`, `100%`) = `992 s (1.00x)`; DeCoAR 2.0 (`85.12M`, `90%`) = `924 s (1.07x)`; DistilHuBERT (`23.49M`, `25%`) = `574 s (1.73x)`.
