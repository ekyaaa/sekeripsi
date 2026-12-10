# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/22 - Dror (2018) - The Hitchhikers Guide to Testing Statistical Significance in NLP.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1-10`, disertai padanan halaman cetak prosiding `1383-1392`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, 10 halaman lengkap)

## Total PDF Pages

10 (printed proceedings pages 1383-1392)

## Abstract (verified summary or excerpt)

Makalah teoretis/panduan metodologis ini merumuskan konsep dasar pengujian signifikansi statistik untuk perbandingan berpasangan dua algoritma pada NLP, menyusun pohon keputusan praktis pemilihan uji parametrik vs non-parametrik berdasarkan distribusi statistik uji dan ukuran data, menyurvei praktik pengujian signifikansi pada makalah empiris ACL 2017 dan TACL 2017, serta memaparkan dua masalah terbuka utama: pengamatan yang saling bergantung (*dependent observations*) dan pengujian signifikansi pada *cross-validation* (PDF p. 1 / printed p. 1383).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction** (PDF p. 1-2 / printed p. 1383-1384): Motivasi uji signifikansi tunggal sebagai blok dasar analisis replikabilitas, kekhasan metrik evaluasi NLP, ringkasan isu ketergantungan data & CV.
- **Section 2: Preliminaries** (PDF p. 2-3 / printed p. 1384-1385): `2.1 Statistical Significance Testing` ($\delta(X) = M(A, X) - M(B, X)$, Eq. 1, Type I vs Type II error, statistical power), `2.2 Evaluation Measures in NLP` (Table 1: 12 metrik populer termasuk F-scores, Accuracy, Precision/Recall).
- **Section 3: Statistical Significance in NLP** (PDF p. 3-6 / printed p. 1385-1388): `3.1 Parametric vs. Non-parametric Tests` (uji normalitas Shapiro-Wilk, Kolmogorov-Smirnov, Anderson-Darling), `3.2.1 Parametric Tests` (Paired Student's t-test & batasannya pada F-score/BLEU/ROUGE), `3.2.2 Non-parametric Tests` (sampling-free: Sign test, McNemar's test, Cochran's Q, Wilcoxon signed-rank; sampling-based: Pitman's permutation / approximate randomization, Paired bootstrap), `3.3 Significance Test Selection` (Figure 1 decision tree).
- **Section 4: Survey of ACL and TACL papers** (PDF p. 7-8 / printed p. 1389-1390): Audit 180 makalah ACL 2017 & 33 makalah TACL 2017 (Tables 2-3), tiga jenis kesalahan uji (footnote 3 p. 7), koreksi *multiple hypothesis testing* (Bonferroni), peringatan penyalahgunaan kata *"significant"*.
- **Section 5: Open Questions** (PDF p. 8-9 / printed p. 1390-1391): (1) Pengamatan tidak independen (*dependent observations* dari dokumen/penulis sama), dan (2) Ketergantungan antar-fold pada *cross-validation* (usulan *per-fold p-value* + $K_{\text{Bonferroni}}$ replicability analysis).
- **Section 6: Conclusions & References** (PDF p. 9-10 / printed p. 1391-1392).

## Tables & Figures Relevant to Thesis

- **Table 1** (PDF p. 3): Frekuensi metrik evaluasi di ACL/TACL 2017 (`F-scores`, `Accuracy`, `Precision/Recall`, dll.).
- **Figure 1** (PDF p. 6): Pohon keputusan pemilihan uji signifikansi statistik (known distribution? -> parametric vs non-parametric; data size small? -> bootstrap/randomization vs sampling-free).
- **Table 2 & Table 3** (PDF p. 7): Statistik praktik pelaporan signifikansi, kesalahan uji (footnote 3), dan kelangkaan koreksi multiplisitas pada ACL/TACL 2017.
