# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/36 - Mao (2022) - Enhancing Segment-Based SER by Iterative Self-Learning.pdf` (`arXiv:2103.16456v1`, 12 halaman). Nomor halaman cetak preprint (1-12) identik dengan **nomor halaman fisik PDF (1-based)** `1-12`.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, `submittedVersion` `arXiv:2103.16456v1`, 12 halaman; bukan VoR IEEE/ACM TASLP)

## Total PDF Pages

12

## Abstract (verified summary or excerpt)

Penulis menyoroti bahwa SER berbasis segmen menghadapi masalah *label noise* karena korpus emosi tidak memiliki label segmen sehingga segmen mewarisi label utterance secara naif, padahal informasi emosi tidak tersebar merata sepanjang utterance dan DNN mudah *over-fit* terhadap *noisy labels*. Penulis mengusulkan kerangka *Deep Self-Learning* (DSL) yang secara iteratif mengoreksi label segmen menjadi label lunak dinamis (*dynamically-generated soft emotion labels*) untuk melatih ulang backbone DCNN. Eksperimen pada CASIA, Emo-DB, dan SAVEE melaporkan peningkatan akurasi menggunakan varian *Weighted Dynamic Soft Labeling* (`WDSL`) (PDF p. 1-2).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section I: Introduction** (PDF p. 1-2): Kelangkaan data latih SER, sumber *label noise* (distribusi emosi tidak merata + subjektivitas akting/anotasi), ketakmurnian emosi (*emotional impurity*), ringkasan 4 strategi pelabelan (`BDSL`, `WDSL`, `GSL`, `DHL`/`HDL`), Figure 1.
- **Section II: Related Work** (PDF p. 2): *Data Augmentation in SER*, *Learning with Noisy Labels*, dan *Soft Labeling in SER*.
- **Section III: Segment-Based SER** (PDF p. 2-3): Perumusan ulang SER berbasis segmen dengan label warisan sebagai masalah *learning with noisy labels*, Eq. (1), Figure 2.
- **Section IV: Our Approach** (PDF p. 3-5):
  - **IV.A Problem Formulation** (PDF p. 3-4): Optimisasi bersama parameter $\theta$ dan label laten $\hat{Y}$ (Eq. 2-3).
  - **IV.B DSL Framework** (PDF p. 4): Pipeline iteratif $C_{\theta^0} \to C_{\theta^1} \to \dots$, fungsi loss KL-divergence / cross-entropy (Eq. 4-5), dan 4 aturan pembaruan label: `BDSL` (Eq. 6-7), `WDSL` (Eq. 8-9), `GSL` (Eq. 10-11), `DHL/HDL` (Eq. 12-13).
  - **IV.C Utterance-level Emotion Classification** (PDF p. 5): Algorithm 1, 8 statistik agregasi per kelas ($8 \times K$ fitur, Eq. 14-18), klasifier Random Forest (RF).
- **Section V: Emotional Corpora** (PDF p. 5): CASIA (7.200), Emo-DB (535), SAVEE (480), Table I.
- **Section VI: Acoustic Features** (PDF p. 5-6): Resampling 16 kHz, 64-bin log-Mel filterbanks (0.125-7.5 kHz, Eq. 19), segmen 335 ms (32 frame), hop 30 ms (CASIA) dan 10 ms (Emo-DB, SAVEE).
- **Section VII: Backbone Networks** (PDF p. 6): `VGG19`, `DenseNet22`, `MobileNetV2`, `EfficientNet-B0`.
- **Section VIII: Experiments** (PDF p. 6-10): `VIII.A Setup` (10-fold stratified CV tingkat utterance + CV kedua untuk RF), `VIII.B DSL-BDSL` (Table II, Figure 3), `VIII.C DSL-HDL & DSL-GSL` (Table III, Figures 4-5), `VIII.D DSL-WDSL` (Figure 6), `VIII.E Ablation on alpha` (Table IV), `VIII.F Discussion` (Table V, Figures 7-9).
- **Section IX: Conclusions** (PDF p. 10): Ringkasan dan rencana *contrastive learning*.
- **References** (PDF p. 11-12): 56 referensi.

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 2): Contoh prediksi probabilitas segmen VGG19 sepanjang berkas CASIA `"Happy liuchanhg 382.wav"`.
- **Figure 2** (PDF p. 3): Diagram sistem DSL (blok merah: re-training DCNN iteratif $\theta^0 \to \theta^T$; blok biru: inferensi pada seluruh segmen Val/Test -> statistik $8 \times K$ -> klasifier utterance).
- **Equations (4)-(13)** (PDF p. 4): Loss KL/CE iteratif dan 4 aturan pembaruan label (`BDSL`, `WDSL`, `GSL`, `HDL`).
- **Algorithm 1 & Equations (14)-(18)** (PDF p. 5): Pseudocode *Iterative Self-Learning* dan 8 fitur statistik agregasi utterance.
- **Table I** (PDF p. 5): Ringkasan CASIA, Emo-DB, dan SAVEE.
- **Table II** (PDF p. 6): Hasil `DSL-BDSL` (iterasi 0, 1, 2) lintas 4 backbone (`VGG19`, `DenseNet22`, `MobileNetV2`, `EfficientNet-B0`) yang menunjukkan kolaps performa pada iterasi ke-2.
- **Table III** (PDF p. 7): Perbandingan `No DSL`, `DSL-GSL`, `DSL-HDL`, `DSL-BDSL` (`EfficientNet-B0`).
- **Figures 3-6** (PDF p. 8): Kontur probabilitas segmen lintas iterasi untuk `BDSL` (kolaps seragam), `HDL` (osilasi kuat), `GSL` (kolaps seragam), dan `WDSL` (stabil).
- **Figures 7-9** (PDF p. 9): Akurasi per kelas emosi pada CASIA, Emo-DB, dan SAVEE.
- **Table IV & Table V** (PDF p. 10): Ablasi bobot $\alpha \in [0, 1]$ untuk `WDSL` dan perbandingan metode akhir.
