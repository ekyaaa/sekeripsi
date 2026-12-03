# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 25), yang identik dengan pagination artikel SAGE OnlineFirst (1-25) pada berkas lokal ini.

## Access Status

Full-text local PDF verified (`articles/proposal/62 - Bürkner (2019) - Ordinal Regression Models in Psychology A Tutorial.pdf`)

## Total PDF Pages

25

## Abstract (verified summary or excerpt)

Variabel ordinal sangat umum dalam psikologi (terutama item Likert), tetapi hampir selalu dianalisis dengan model statistik metrik yang keliru mengasumsikan jarak kategori sama, sehingga memicu distorsi ukuran efek, inflasi galat Tipe I, dan kesalahan inferensi lain. Tutorial ini memaparkan tiga kelas utama model regresi ordinal: model kumulatif (*cumulative*), model sekuensial (*sequential*), dan model kategori berdekatan (*adjacent-category*), beserta generalisasinya untuk efek spesifik-kategori (*category-specific effects*) dan varians laten tak sama (*unequal variances* via parameter `disc`). Implementasi Bayesian multilevel ditunjukkan di R menggunakan paket `brms` pada dua dataset nyata (opini pendanaan riset sel punca dan durasi pernikahan hingga perceraian), disertai derivasi matematis (Appendix A) dan ekstensi data tersensor (Appendix B).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Introduction (PDF pp. 1-2): Ringkasan masalah model metrik pada data ordinal (merujuk Liddell & Kruschke, 2018), kegagalan rata-rata multi-item menyelesaikan masalah, dan motivasi tutorial.
- Classes of Ordinal Models (PDF pp. 2-7):
  - Cumulative models (PDF pp. 2-4): Kategorisasi variabel laten kontinu `Y~` melalui `K` ambang (`tau_k`), `Pr(Y = k|eta) = F(tau_k - eta) - F(tau_{k-1} - eta)` (Eq. 3).
  - Sequential models (PDF pp. 4-6): Proses bertahap (`Y = k | Y >= k`), `Pr(Y = k|eta) = F(tau_k - eta) * prod_{j=1}^{k-1} (1 - F(tau_j - eta))` (Eq. 8).
  - Adjacent-category models (PDF p. 6): Keputusan antar dua kategori berdekatan `Pr(Y = k | Y in {k, k+1}, eta) = F(tau_k - eta)` (Eq. 13).
  - Generalizations: Category-specific effects & Unequal variances (PDF pp. 6-7, Box 1 p. 7).
- Fitting Ordinal Models in R (`brms`) (PDF pp. 7-15):
  - Box 2: Basics of Bayesian Statistics (PDF p. 8).
  - Contoh 1: Stem-cell research opinion (4-point Likert, `N = 829`; PDF pp. 8-14): `cumulative("probit")`, `acat("probit")` dengan `cs(belief)`, `cumulative("probit")` dengan `lf(disc ~ 0 + belief, cmc = FALSE)`, perbandingan model dengan `loo()` / LOOIC (Tables 5-6 p. 13), serta ekstensi **Multiple Likert items** (multilevel `rating ~ 1 + belief + (1|person) + (1|item)` dan `(cs(1)|item)`, PDF pp. 13-14).
  - Contoh 2: Years until divorce (`sratio("cloglog")`, PDF pp. 14-15).
- Conclusion, Objections & Counterarguments, Software Options, Choosing Between Ordinal Models (PDF pp. 15-16).
- Appendix A: Derivations of the Three Classes of Ordinal Models (PDF pp. 16-21): Proportional odds assumption (Eq. A9, p. 18), risiko probabilitas negatif pada efek spesifik-kategori dalam model kumulatif (Eq. A6, p. 17), perbandingan link logit/probit/cloglog (Fig. A1, p. 18), dan parameterisasi diskriminasi `disc = exp(eta_disc)` (Eqs. A23-A24, pp. 20-21).
- Appendix B: Modeling Right-Censored Marriage Duration via Expanded Binary Regression (PDF pp. 21-23).
- Notes (termasuk Note 9 tentang *partial proportional odds* p. 23) & References (PDF pp. 23-25).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 4): Perbandingan visual tiga kelas model ordinal (cumulative, sequential, adjacent-category).
- Box 1 (PDF p. 7): Ringkasan taksonomi model ordinal dan sintaks `brms` termasuk `cs()` dan `disc`.
- Figure 2 (PDF p. 10): Contoh pelaporan probabilitas prediksi per kategori beserta interval ketidakpastian 95%.
- Tables 5-6 (PDF p. 13): Perbandingan model ordinal via LOOIC beserta SE dan prinsip tidak memutus model hanya dari cutoff tunggal.
- Figure A1 & Equations A5-A9 (PDF pp. 17-18): Derivasi matematis *proportional odds*, risiko probabilitas negatif saat melonggarkan PO di model kumulatif, dan kemiripan link logit vs probit.
