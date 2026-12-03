# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 30), yang identik dengan pagination cetak artikel (1-30).

## Access Status

Full-text local PDF verified (`articles/proposal/64 - Gambarota (2024) - Ordinal regression models made easy A tutorial on parameter.pdf`)

## Total PDF Pages

30

## Abstract (verified summary or excerpt)

Data ordinal seperti item Likert dan skala rating sering dianalisis dengan model metrik meskipun berdampak buruk pada inferensi (penurunan power dan inflasi galat Tipe I) serta prediksi. Tutorial ini menjelaskan model regresi kumulatif (*cumulative model*, CM) dengan pendekatan berbasis simulasi di R (paket `ordinal::clm()`): memaparkan struktur umum, ambang (*thresholds*), asumsi *proportional odds* (PO) / *parallel slopes*, interpretasi parameter pada link logit (odds ratio kumulatif) vs probit (selisih z-score laten), dua alur simulasi data (multinomial dan formulasi variabel laten), simulasi interaksi kategorikal-kategorikal dan numerik-kategorikal, serta prosedur *Monte Carlo power analysis* dan kurva power untuk perencanaan ukuran sampel.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Introduction (PDF pp. 1-2): Masalah model metrik pada data ordinal, cakupan item ordinal tunggal, paket R (`ordinal`, `dplyr`, `tidyr`, `ggplot2`, `ordinalsim`).
- Ordinal Regression Models, Model Notation & Link Function (PDF pp. 3-5): Formula `P(Y_i <= k) = g^-1(alpha_k - beta^T x_i)` (Eq. 1), probabilitas kategori tunggal `P(Y_i = k)` (Eq. 2), formulasi laten `Y_i* = beta^T x_i + eps_i` (Eq. 3), perbandingan logit (`sigma = pi/sqrt(3) ~ 1,81`) vs probit (`sigma = 1`) pada Table 1 & Fig. 2.
- Model Fitting (`ordinal::clm()`, PDF pp. 5-6): Argumen `formula`, `link`, `data`, `nominal` (relaksasi PO), `scale` (*location-scale*), `threshold = "flexible"`.
- Interpreting Parameters (PDF pp. 6-11):
  - Logit model: odds & cumulative odds ratio (PDF pp. 6-7).
  - Proportional odds assumption (Eq. 4, Fig. 4, PDF pp. 8-10) & referensi relaksasi NPO / PPO / *location-scale*.
  - Probit model, z-scores, konversi efek ke unit SD laten, dan *parallel slopes* (Eq. 5, PDF pp. 10-11).
- Simulating Data (PDF pp. 12-26):
  - Simulasi dari distribusi multinomial (PDF pp. 12-18).
  - Simulasi dari distribusi laten `sim_ord_latent()` (PDF pp. 18-21).
  - Pemilihan nilai parameter `alpha` (`prob_to_alpha`) dan `beta` (konversi Cohen's `d = 0,5` ke `OR ~ 2,47` via Sánchez-Meca et al., 2003; pengecekan probabilitas prediksi, PDF pp. 21-22).
  - Desain interaksi `2 x 2` kategorikal (sum-to-zero contrast) dan interaksi numerik x kategorikal (PDF pp. 22-26).
- Power Analysis (PDF pp. 26-28): Alur 6 langkah simulasi Monte Carlo, contoh estimasi power pada `k = 5`, `d = 0,4`, `n = 40/grup` (power 0,418), dan kurva power `n = 20..200` (Fig. 11, p. 28).
- Conclusions, Limitations & References (PDF pp. 29-30): Pengakuan keterbatasan bahwa tutorial utama tidak membahas model non-PO dan struktur multilevel (dialihkan ke materi tambahan OSF).

## Tables & Figures Relevant to Thesis

- Table 1 & Figure 2 (PDF p. 4): Hubungan fungsi link dan invers link logit vs probit serta fungsi R (`qlogis`/`plogis` vs `qnorm`/`pnorm`).
- Figure 4 (PDF p. 8): Ilustrasi visual *proportional odds* (kurva paralel) vs *non-proportional odds* (kemiringan heterogen).
- Figure 6 & Figure 7 (PDF p. 22): Pemetaan probabilitas kategori dasar (`prob0`) ke ambang `alpha` dan efek pergeseran lokasi laten pada probabilitas kategori prediksi.
- Figure 11 (PDF p. 28): Contoh kurva power berbasis simulasi Monte Carlo untuk model kumulatif 5 kategori.
