# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

9

## Abstract (verified summary or excerpt)

Panduan praktis penggunaan Generalized Linear Mixed Models (GLMM) untuk data tidak normal (biner, proporsi, hitungan) dengan struktur efek acak/klaster, meninjau metode estimasi likelihood (PQL, Laplace, GHQ, MCMC), prosedur inferensi (Wald, LRT, AIC/QAIC, Bayesian), kesalahan umum di literatur (58% studi menyalahgunakan GLMM), dan alur best-practice penyusunan model.

## Structure & Key Sections (with 1-based PDF pages)

- Introduction & Glossary (PDF p. 1-2): rasional GLMM menghindari pseudoreplikasi/transformasi gagal, glosarium istilah inti, dan temuan 311/537 (58%) analisis GLMM tidak tepat.
- Estimation & Box 1-2 / Table 1 (PDF p. 2-5): perbandingan PQL (bias pada biner dan Poisson mean < 5), Laplace approximation, Gauss-Hermite quadrature (GHQ), MCMC, serta pohon keputusan (Figure 1 p. 5).
- Inference & Box 3 (PDF p. 5-7): Wald Z/chi-square/t/F, keterbatasan Likelihood Ratio Test (LRT) untuk fixed effects pada sampel kecil-menengah (p. 6), boundary effects, residual df, model selection (AIC/AICc/QAIC), dan pendekatan Bayesian.
- Procedures, Box 4 & Conclusion (PDF p. 7-9): 6 langkah membangun model penuh (Box 4 p. 7), penanganan gagal konvergensi/singularitas/overdispersi, dan daftar pustaka.

## Tables & Figures Relevant to Thesis

- Box 2 Table I (PDF p. 4): perbandingan metode estimasi GLMM (PQL, Laplace, GHQ, MCMC).
- Box 3 Table I (PDF p. 6): perbandingan metode inferensi GLMM (Wald, LRT, IC/QAIC, DIC) beserta kelemahannya.
- Box 4 (PDF p. 7): panduan praktis 6 langkah penyusunan GLMM, aturan batas kompleksitas (>5-6 level per random effect dan >10-20 sampel per level perlakuan), serta pemeriksaan overdispersi, konvergensi, dan CI ekstrem.
