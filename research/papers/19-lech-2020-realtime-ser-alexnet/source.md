# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, Version of Record)

## Total PDF Pages

14

## Abstract (verified summary or excerpt)

Evaluates real-time SER using transfer learning with ImageNet-pretrained AlexNet on RGB spectrogram images extracted from 1-second speech blocks on EMO-DB, testing effects of bandwidth reduction (16 kHz -> 8 kHz) and mu-law companding across four frequency scales (linear, ERB, Mel, log). Reports stage-decomposed CPU timing in MATLAB 2019a on an HP Z440 Intel Xeon workstation (`26.7-30.3 ms` per 1-s block).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Introduction (PDF p. 1-2): Real-time streaming SER via speech-to-image transfer learning and telecommunications bandwidth/companding effects.
- Related Works (PDF p. 2-3): Conventional SER, CNN spectrogram SER, real-time SER latency criteria, practical transmission factors.
- Methods (PDF p. 3-9): Overview & hardware (HP Z440 Xeon 2.1 GHz, 128 GB RAM, MATLAB 2019a, p. 4), downsampling 16 -> 8 kHz & mu-law companding (p. 4-5), **1-s block buffering with 10-ms stride & naive sentence-to-block label propagation** (p. 5), STFT 16 ms Hamming / 4 ms hop -> 257x259 array -> jet colormap RGB -> 256x256 AlexNet fine-tuning (p. 5-9, Table 1).
- Experiments (PDF p. 9-10): EMO-DB summary (Table 2), 5-fold speaker- and gender-independent CV (80/20), Experiments 1-5 schedule, weighted average performance metrics (Eqs. 9-13).
- Results (PDF p. 10-12): Experiments 1-4 (Tables 3-6), **Experiment 5 stage-decomposed CPU timing (Table 7, PDF p. 11-12)**, Fig. 9 summary.
- Conclusion & References (PDF p. 12-14).

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 9): AlexNet fine-tuning hyperparameters (SGDM, minibatch 128, 5 epochs, lr 0.0001).
- Tables 3-6 (PDF p. 11): Weighted precision, recall, F-score, and accuracy (%) across Linear, ERB, Mel, and Log scales for 16 kHz baseline (`80.5%` Mel), 8 kHz (`76.8%` Mel), mu-law 16 kHz (`75.8%` Mel), and combined 8 kHz + mu-law (`73.7%` Mel).
- **Table 7 (PDF p. 12)**: Stage-decomposed CPU runtime (`ms` per 1-s block, MATLAB `timeit`, avg over 3 runs) on HP Z440 Intel Xeon 2.1 GHz / 128 GB RAM:
  - Exp 1 (16 kHz): `18.7 ms` inference + `11.6 ms` feature (`8.0 ms` STFT + `3.6 ms` RGB) = **`30.3 ms`**.
  - Exp 2 (8 kHz): `18.6 ms` inference + `8.3 ms` feature (`4.7 ms` STFT + `3.6 ms` RGB) = **`26.9 ms`**.
  - Exp 3 (mu-law 16 kHz): `18.4 + 11.1 (7.5 + 3.6) = 29.5 ms`.
  - Exp 4 (mu-law 8 kHz): `18.5 + 8.2 (4.6 + 3.6) = 26.7 ms`.
