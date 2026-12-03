# Paper Analysis

## Research Problem & Objective

Artikel ini menyediakan panduan teoretis dan praktis untuk memilih, mengestimasi, membandingkan, dan menafsirkan tiga kelas utama model regresi ordinal (kumulatif, sekuensial, dan *adjacent-category*) dalam kerangka Bayesian multilevel (`brms`), sebagai alternatif yang secara teoretis dan inferensial tepat terhadap praktik lazim menganalisis skala Likert dengan model metrik.

## Methodology & Experimental Setup

- **Jenis studi**: Tutorial metodologis dan derivasi matematis dengan dua studi kasus data empiris sekunder (tanpa eksperimen simulasi baru; merujuk simulasi Liddell & Kruschke, 2018).
- **Kerangka pemodelan utama (PDF pp. 2-7, 16-21)**:
  - **Cumulative model**: `Pr(Y = k | eta) = F(tau_k - eta) - F(tau_{k-1} - eta)` (Eq. 3, A5); mengasumsikan `Y` berasal dari kategorisasi variabel laten kontinu `Y~ = eta + eps` dengan `K` ambang terurut. Link *logit* menghasilkan *proportional odds model* (McCullagh, 1980, Eq. A9); link *probit* menggunakan distribusi normal standar.
  - **Category-specific effects (`cs()`)**: mengizinkan prediktor memiliki efek berbeda pada tiap kategori/ambang. Penulis membuktikan (Eq. A6, p. 17) bahwa efek spesifik-kategori dalam model kumulatif dapat menghasilkan probabilitas negatif (`F(tau_{k+1} - eta_{k+1}) - F(tau_k - eta_k) < 0`), sehingga secara alami lebih aman diimplementasikan pada model *adjacent-category* (`acat`) atau *sequential* (`sratio`).
  - **Unequal variances (`disc`)**: memodelkan diskriminasi `disc = 1/s = exp(eta_disc)` (Eqs. A23-A24) dengan baseline `s = 1` agar varians laten boleh berbeda antarkelompok/kondisi.
  - **Multilevel extension (PDF pp. 13-14)**: format data panjang (*long format*, satu baris per rating) dengan `rating ~ 1 + predictor + (1|person) + (1|item)` untuk memodelkan ketergantungan antar-rating dari penilai sama dan item sama secara simultan.
- **Perangkat lunak**: R `brms` (Stan / NUTS MCMC) dan perbandingan model melalui approximate LOOCV (`loo()` / LOOIC).

## Dataset / Domain / Sample Size

- **Studi kasus 1 (PDF pp. 2-3, 8-14)**: U.S. General Social Survey 2006 mengenai opini pendanaan riset sel punca (Likert 4 poin, `N = 829` responden, prediktor keyakinan religius 3 kategori).
- **Studi kasus 2 (PDF pp. 4-6, 14-15, 21-23)**: 2013-2015 U.S. National Survey of Family Growth (NSFG), `N = 1.597` perempuan menikah, durasi pernikahan dalam tahun hingga perceraian (termasuk data tersensor kanan pada Appendix B).

## Evaluation Metrics & Statistical Methods

- Estimasi Bayesian posterior penuh (mean posterior, `Est.Error`, 95% credible interval), diagnostik MCMC (`Rhat <= 1,1`, `Eff.Sample > 1.000`), probabilitas kategori marginal (`marginal_effects(..., categorical = TRUE)`), dan perbandingan model LOOIC (aturan praktis `Delta LOOIC > 2 * SE` dipadukan dengan alasan teoretis dan parsimoni, bukan ambang mekanis tunggal).

## Key Findings (Author Statement Only)

- (PDF pp. 1-3, 16): Model kumulatif merupakan pilihan paling natural dan paling hemat komputasi bagi item Likert ketika skor ordinal dipahami sebagai kategorisasi konstruk laten kontinu (`ev-burkner-01`, `ev-burkner-02`).
- (PDF pp. 6, 11, 17): Melonggarkan efek konstan lintas kategori (*category-specific effects*) dalam model kumulatif dapat memicu probabilitas negatif dan masalah *fitting*; oleh karena itu `brms` mengarahkannya ke model *adjacent-category* atau *sequential* (`ev-burkner-03`).
- (PDF pp. 13-14): Untuk desain dengan banyak item per orang, model ordinal multilevel dalam format panjang mengendalikan ketergantungan antar-rating dari orang yang sama dan item yang sama secara bersamaan (`ev-burkner-04`).
- (PDF p. 18): Pemilihan fungsi distribusi/link (*logit* vs *probit*) pada model kumulatif umumnya hanya berdampak kecil pada estimasi parameter dan kecocokan model (`ev-burkner-05`).
- (PDF pp. 12-13, 16): Mengabaikan potensi varians laten yang tidak sama dapat meningkatkan *false alarm rate* dan mendistorsi estimasi parameter; perbandingan model sebaiknya memadukan kriteria fit (LOOIC) dengan parsimoni dan dasar teori.

## Explicit Limitations

Author statement:
- (PDF p. 15): Artikel ini tidak menyajikan simulasi baru mengenai keunggulan model ordinal atas regresi linear (merujuk Liddell & Kruschke, 2018).
- (PDF pp. 8, 13): Estimasi Bayesian MCMC (`brms`) jauh lebih lambat secara komputasi dibanding estimasi frequentist MLE, dan ekstensi multilevel multi-item hanya dibahas ringkas (bukan studi kasus penuh tutorial).
- (PDF p. 16): Artikel tidak memaparkan tutorial implementasi frequentist/komersial (SPSS, SAS, Stata, maupun `ordinal::clmm`), serta tidak membahas koreksi multiplisitas frequentist (seperti Holm) atau *simulation-based power analysis*.

Analytical observation:
- **Batas transfer ke NexLeads**:
  1. Tutorial berfokus pada data survei psikologi/sosiologi ber-sampel besar (`N = 829` dan `1.597`) dengan estimasi Bayesian `brms` untuk desain tanpa pengukuran berulang 7 kondisi *within-prospect* dan tanpa koreksi multiplisitas family 6 kontras terencana.
  2. Pada NexLeads, pemodelan frequentist (`ordinal::clmm`) maupun alternatif Bayesian (`brms`) dapat dijadikan pasangan utama-fallback/sensitivitas, tetapi tutorial ini sendiri tidak memberikan formula uji omnibus LRT frequentist, prosedur Holm, maupun uji nonparametrik Friedman/Wilcoxon.

## Relevance to Context Ablation Study

- **Justifikasi teoretis pemilihan Cumulative Link Mixed Model (CLMM)**: Rating kualitas pesan B2B skala 1-5 (`Relevance`, `Personalization`, `Alignment`, `General message quality`) merupakan kategorisasi konstruk persepsi kontinu sehingga kelas **model kumulatif** adalah pilihan paling beralasan secara teoretis (`ev-burkner-02`) dibanding memperlakukannya sebagai metrik (`ev-burkner-01`).
- **Struktur multilevel format panjang untuk mencegah pseudoreplikasi**: Menopang pemodelan langsung pada tingkat rating individual dengan pengelompokan lintas `prospect` dan evaluator/pesan (`ev-burkner-04`).
- **Rencana fallback terarah saat asumsi *proportional odds* atau *equal variance* dilanggar**: Menjadi dasar formal bagi rencana fallback `statistical-analysis.md` untuk (a) memodelkan *unequal latent variance* (`scale`/`disc`) jika varians antar kondisi berbeda, atau (b) beralih ke model *adjacent-category* dengan `cs()` atau *partial proportional odds* (Note 9, p. 23) dengan kesadaran atas risiko probabilitas negatif pada model kumulatif (`ev-burkner-03`), serta mendukung sensitivitas link logit vs probit (`ev-burkner-05`).
- **Pelaporan probabilitas prediksi kategori**: Menopang keputusan menyajikan probabilitas prediksi setiap kategori/skor tinggi beserta interval ketidakpastian (tidak hanya koefisien skala laten yang sulit ditafsirkan).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-burkner-01` | `CLM-STAT-01` | 1 | Abstract | "Ordinal variables, although extremely common in psychology, are almost exclusively analyzed with statistical models that falsely assume them to be metric. This practice can lead to distorted effect-size estimates, inflated error rates, and other problems." | `author statement` |
| `ev-burkner-02` | `CLM-STAT-01` | 3 | Classes of Ordinal Models (Cumulative models) | "The categorization interpretation is natural for many Likert-item data sets, in which ordered verbal (or numerical) labels are used to obtain discrete responses about a possibly continuous psychological variable. Given the widespread use of Likert items in psychology, cumulative models are possibly the most important class of ordinal models for psychological research." | `author statement` |
| `ev-burkner-03` | `CLM-STAT-01b` | 6 | Generalizations of ordinal models (Category-specific effects) | "one can model the predictor as having category-specific effects by estimating not one but K coefficients for it. Doing so is unproblematic in sequential and adjacent-category models, but may lead to negative probabilities, and thus problems in model fitting, in cumulative models" | `author statement` |
| `ev-burkner-04` | `CLM-STAT-01c` | 13 | Fitting Ordinal Models in R (Multiple Likert items) | "one can fit a multilevel ordinal model that takes the items and participants into account, incorporating all information in the data into the model while controlling for dependencies between ratings from the same person and between ratings of the same item." | `author statement` |
| `ev-burkner-05` | `CLM-STAT-01d` | 18 | Appendix A (Cumulative model) | "Applying cumulative models with different response functions to the same data will often lead to similar estimates of the parameters τ and b, as well as to similar model fits (McCullagh, 1980), so the distribution chosen usually has only a minor impact on the results." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
