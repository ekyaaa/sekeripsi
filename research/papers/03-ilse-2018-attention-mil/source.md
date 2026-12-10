# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/03 - Ilse (2018) - Attention-based Deep Multiple Instance Learning.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (berkas ini tidak mencantumkan nomor halaman cetak prosiding di margin, sehingga halaman fisik 1-10 identik dengan urutan halaman makalah utama).

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0; main paper 10 halaman; berkas Supplementary/Appendix terpisah tidak termasuk dalam PDF lokal ini)

## Total PDF Pages

10

## Abstract (verified summary or excerpt)

Penulis merumuskan masalah *Multiple Instance Learning* (MIL) biner sebagai pembelajaran distribusi Bernoulli dari label bag yang probabilitasnya diparameterisasi penuh oleh jaringan saraf. Berdasarkan *Fundamental Theorem of Symmetric Functions*, penulis mengusulkan operator agregasi *permutation-invariant* berbasis jaringan saraf dua lapis yang berkorespondensi dengan mekanisme *attention* (serta varian *gated attention*) untuk menggantikan operator *max* dan *mean* tetap. Bobot *attention* memberikan indikasi kontribusi tiap instance terhadap label bag (*key instances* / ROI) sekaligus mencapai performa sebanding atau lebih unggul pada lima dataset MIL klasik, `MNIST-BAGS`, dan dua dataset histopatologi (`BREAST CANCER`, `COLON CANCER`) (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- **Title & Abstract** (PDF p. 1): Rumusan MIL biner, distribusi Bernoulli, *attention-based pooling*, ringkasan eksperimen.
- **Section 1: Introduction** (PDF p. 1-2): Motivasi *weakly annotated data*, masalah deteksi *key instances*, tiga paradigma MIL, dekomposisi tiga tahap, dan kontribusi.
- **Section 2: Methodology** (PDF p. 2-4):
  - **Section 2.1: Multiple instance learning (MIL)** (PDF p. 2-3): Formulasi bag $X = \{x_1, \dots, x_K\}$ dengan $K$ bervariasi dan label biner $Y \in \{0,1\}$, Eq. (1)-(2), *Bernoulli log-likelihood*, Theorem 1 (Zaheer et al., 2017, Eq. 3), Theorem 2 (Qi et al., 2017, Eq. 4), perbandingan *instance-level* vs *embedding-level approach*.
  - **Section 2.2: MIL with Neural Networks** (PDF p. 3): Parameterisasi $h_k = f_\psi(x_k)$ dan $g_\phi: \mathcal{H}^K \to [0,1]$, syarat diferensiabilitas MIL pooling.
  - **Section 2.3: MIL pooling** (PDF p. 3): Operator *max* (Eq. 5), *mean* (Eq. 6), serta operator tetap lain (*log-sum-exp*, ISR, *noisy-or*, *noisy-and*).
  - **Section 2.4: Attention-based MIL pooling** (PDF p. 3-4): *Attention* $z = \sum_{k=1}^K a_k h_k$ (Eq. 7-8), *Gated attention* (Eq. 9), pembahasan *flexibility* dan *interpretability* (sebagai *proxy* skor instance, bukan klasifier instance langsung).
- **Section 3: Related work** (PDF p. 4-5): MIL pooling, MIL dengan jaringan saraf, MIL dengan attention, MIL untuk pencitraan medis.
- **Section 4: Experiments** (PDF p. 5-8): Protokol umum (10-fold CV x 5 repetisi; dimensi $L \in \{64, 128, 256\}$; inisialisasi Glorot & Bengio; bias nol), Subbagian 4.1 Classical MIL datasets (PDF p. 5-6), 4.2 MNIST-BAGS (PDF p. 6-7), 4.3 Histopathology datasets (PDF p. 7-8).
- **Section 5: Conclusion** (PDF p. 8): Ringkasan temuan dan keterbatasan eksplisit (fokus biner, belum multiclass MIL, belum *repulsion points* maupun ketergantungan antar-instance).
- **Acknowledgements & References** (PDF p. 9-10): Pendanaan dan daftar pustaka lengkap.

## Tables & Figures Relevant to Thesis

- **Equations (1)-(4)** (PDF p. 2): Asumsi standar MIL biner $Y = \max_k \{y_k\}$ dan dekomposisi fungsi simetris (Theorem 1 & 2).
- **Equations (5)-(8)** (PDF p. 3): Operator pooling *max*, *mean*, dan *Attention-based MIL pooling* ($z = \sum_k a_k h_k$, softmax normalisasi bobot $a_k$).
- **Equation (9)** (PDF p. 4): *Gated attention mechanism* dengan $\tanh(V h_k^\top) \odot \operatorname{sigm}(U h_k^\top)$.
- **Table 1** (PDF p. 5): Akurasi klasifikasi (rata-rata +/- *standard error of mean*, 5 repetisi) pada 5 dataset MIL klasik (`MUSK1`, `MUSK2`, `FOX`, `TIGER`, `ELEPHANT`).
- **Figures 1-3** (PDF p. 6): Test AUC pada `MNIST-BAGS` untuk rata-rata ukuran bag 10, 50, dan 100 dengan variasi jumlah bag latih (50-500).
- **Figure 4** (PDF p. 7): Contoh bobot attention $a_1 \dots a_{13}$ pada satu bag positif berisi 13 citra MNIST (menyorot semua angka '9').
- **Tables 2 & 3** (PDF p. 8): Hasil `BREAST CANCER` dan `COLON CANCER` (Accuracy, Precision, Recall, F-score, AUC; rata-rata +/- SEM, 5 repetisi).
- **Figure 5** (PDF p. 8): Visualisasi heatmap ROI histopatologi dengan bobot attention ter-rescaling $a'_k = (a_k - \min(a))/(\max(a) - \min(a))$.
