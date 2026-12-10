# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/01 - Zhao (2026) - Not All Segments Are Needed Lightweight Adaptive Pre-Selection.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)**, yang identik dengan penomoran halaman cetak jurnal `1 of 21` hingga `21 of 21`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0)

## Total PDF Pages

21

## Abstract (verified summary or excerpt)

Penulis mengusulkan `AdaPre-Selection`, modul *front-end* ringan yang diletakkan sebelum model backbone SER untuk mengidentifikasi dan mengekstrak satu segmen ucapan kontigu kaya emosi dari fitur MFCC sebelum ekstraksi fitur mendalam. Modul ini terdiri atas *Active Emotion Positioning* (AEP: blok IEIM, TLS, dan STPS) serta *Passive Emotion Constraint* (PEC dengan *Pearson correlation loss*). Evaluasi dilakukan pada IEMOCAP dan MSP-IMPROV (4 emosi) dengan empat backbone CNN SER (`GLAM`, `LIGHT-SERNET`, `Improved-CNN`, `PTDA-DYCNN`) dibandingkan tiga prapemrosesan standar (*Segmentation*, *Truncation*, *Variable-length Input*).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Authors, Abstract, Keywords** (PDF p. 1): Metadata publikasi MDPI *Electronics*, abstrak, dan awal Section 1.
- **Section 1. Introduction** (PDF p. 1-3): Motivasi distribusi emosi yang jarang (mengutip Leygue et al. 2025 dan Mao et al. 2020), penolakan penggunaan model SSL besar (~95 M parameter seperti wav2vec 2.0 / HuBERT) sebagai *front-end pre-selector*, serta ringkasan kontribusi `AdaPre-Selection`.
- **Section 2. Methodology** (PDF p. 3-7):
  - **2.1 Active Emotion Positioning (AEP) Module** (PDF p. 3-6):
    - **2.1.1 IEIM** (PDF p. 3-4): Matriks selisih waktu-frekuensi $D = D^T + D^F$ pada MFCC (Eq. 1-2); Figure 1 (PDF p. 4).
    - **2.1.2 TLS** (PDF p. 5): Indikator emosi global $d_g = \mathcal{P}(\mathrm{Conv}_1(D))$ dan panjang segmen terpilih $N'_T = \min(N_{T_{\max}}, [\frac{d_g}{d_g + \gamma N_T} N_T])$ (Eq. 3-4).
    - **2.1.3 STPS** (PDF p. 5-6): Skor titik awal $A_{sp}$ (Eq. 5), relaksasi k-top acak $\xi$ (Eq. 6), *cropping* $X' = X(n^{sp}:n^{sp}+N'_T)$, serta **Algorithm 1** (PDF p. 6) yang menyebut *Straight-Through Estimator* (STE) untuk melewati `argmax`.
  - **2.2 Passive Emotion Constraint (PEC) Module** (PDF p. 6-7): Cabang CNN $G(\cdot)$ pada $X$ dan $X'$, korelasi Pearson `pcc` (Eq. 7), dan loss total $Loss = Loss_{cla} + (1 - pcc)$ (Eq. 8).
- **Section 3. Experiments** (PDF p. 7-18):
  - **3.1 Datasets** (PDF p. 7-8): IEMOCAP (improvised, 4 kelas, 2.943 utterance) dan MSP-IMPROV (4 kelas, 4.379 utterance), Table 1.
  - **3.2 Implementation Details and Metrics** (PDF p. 8): 60-dim MFCC (Hamming 48 ms, shift 24 ms), 5-fold random 80/20 CV, Adam, lr $10^{-4}$, batch 32, 30 epoch, metrik WA, UA, dan ACC=(WA+UA)/2.
  - **3.3.1 Performance Comparison and Applicability Analysis** (PDF p. 8-12): Table 2 (WA/UA 4 backbone x 5 metode), Table 3 (paired t-test), Table 4 (GFLOPs, Params, Time ms, FPS pada RTX 5080), analisis subset pendek $\le 2.5$ s ber-arousal tinggi, Figures 2-3.
  - **3.3.2 Ablation Experiments** (PDF p. 13-15): Table 5 (`w/o PEC`, `w/o STPS`, `w/o TLS`), Figures 4-5.
  - **3.3.3 Parameter Analysis** (PDF p. 15-18): Sensitivitas $T_{\max}$, $S$, $\gamma$, $\xi$ (Figures 6-9).
  - **3.4 Summary of Parameter Selection Guidelines** (PDF p. 18): Analisis gabungan $(T_{\max}, \gamma)$ pada Figure 10.
- **Section 4. Conclusions** (PDF p. 19): Ringkasan, keterbatasan eksplisit (acted English, belum cross-corpus/tonal/spontaneous, belum kuantifikasi proporsi frame emosional), pernyataan penulis & data.
- **References** (PDF p. 20-21): 33 referensi.

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 4, diinspeksi visual): Diagram skematis AEP (EIM, TLS, STPS) dan PEC ($G(\cdot)$ + $Loss_{pcc}$) sebelum *Feature Extraction Model*.
- **Algorithm 1** (PDF p. 6, diinspeksi visual): Pseudocode *forward pass* & STE *backward pass* `AdaPre-Selection`.
- **Table 1** (PDF p. 8): Distribusi kelas IEMOCAP (2.943 utterance: Anger 289, Happy 947, Sad 608, Neutral 1099) dan MSP-IMPROV (4.379 utterance: Anger 1303, Happy 1226, Sad 1021, Neutral 829).
- **Table 2** (PDF p. 9): Perbandingan WA/UA (rata-rata +/- SD 5-fold) 4 backbone (`GLAM`, `LIGHT-SERNET`, `Improved-CNN`, `PTDA-DYCNN`) dengan *Segmentation*, *Variable-length Input*, *Truncation*, `AdaPre-selection`, dan `AdaPre-selection-Gshared`.
- **Table 3** (PDF p. 10): p-value *paired t-test* lintas 5 fold untuk `AdaPre-Selection` vs 3 baseline prapemrosesan.
- **Table 4** (PDF p. 10): Parameter efisiensi (`GFLOPs`, `Params (M)`, `Time (ms)`, `FPS`) untuk 4 backbone + `AdaPre-Selection` pada MFCC `6 x 256` di NVIDIA RTX 5080 GPU.
- **Table 5** (PDF p. 14): Hasil ablasi (`w/o PEC`, `w/o STPS`, `w/o TLS`).
- **Figures 6-10** (PDF p. 15-18): Analisis sensitivitas $T_{\max}$, $S$, $\gamma$, $\xi$, dan heatmap gabungan $(T_{\max}, \gamma)$.
