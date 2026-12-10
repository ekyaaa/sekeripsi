# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, arXiv `nonexclusive-distrib/1.0`, `arXiv:2110.03435v1`; do not redistribute publicly)

## Total PDF Pages

5

## Abstract (verified summary or excerpt)

Proposes LIGHT-SERNET, a lightweight fully convolutional neural network (FCNN) for SER on resource-constrained embedded/IoT devices. Extracts 40 MFCCs and applies three parallel 2D convolution paths (`3x3`, `9x1`, `1x11`) followed by 5 local feature learning blocks (LFLBs), global average pooling (GAP), and a single FC softmax head with post-training FP16 weight storage (`0.88 MB`). Evaluates 3-s vs 7-s input lengths on IEMOCAP and 3-s inputs on EMO-DB.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2): Motivation for compact embedded SER without heavy RNN/attention heads.
- Section 2 Architecture Design (PDF p. 2-3): Input pipeline (40 MFCCs, 64 ms Hamming, 16 ms overlap, 1024-pt FFT, 40-7600 Hz), Body Part I parallel 2D conv paths (`3x3`, `9x1`, `1x11`, 32 filters each; Fig. 1 & Fig. 2), Body Part II 5 LFLBs (`64, 96, 128, 160, 320` channels + GAP), Head (Dropout 0.3 + FC Softmax).
- Section 3 Experiments and Results (PDF p. 3-4): Datasets (IEMOCAP improvised 2,837; IEMOCAP scripted+improvised 5,531; EMO-DB 535), TensorFlow 2.5 on NVIDIA Tesla V100 GPU, 10-fold CV, FP32 training -> FP16 post-training weights (`0.88 MB`), Table 1 (3 s vs 7 s, CE-Loss vs Focal Loss), **Impact of input length (322 vs 760 MFLOPs; 1,610 vs 3,797 KB PMU)**, Tables 2-4 comparison with prior work.
- Section 4-5 Conclusion & References (PDF p. 4-5): Summary and 20 references.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): Full LIGHT-SERNET architecture diagram (Input MFCC -> 3 parallel conv paths -> 5 LFLBs + GAP -> Dropout + Softmax).
- Table 1 (PDF p. 3): Impact of input length (`3 s` vs `7 s`) and loss (`F-Loss` vs `CE-Loss`) on IEMOCAP (improvised), IEMOCAP (scripted+improvised), and EMO-DB in UA (%), WA (%), and F1 (%).
- Tables 2-4 (PDF p. 4): Model size (`0.88 MB` FP16) and UA/WA/F1 comparison on IEMOCAP (S+I), IEMOCAP (Imp), and EMO-DB vs prior SER models (`0.90 MB` to `323 MB`).
