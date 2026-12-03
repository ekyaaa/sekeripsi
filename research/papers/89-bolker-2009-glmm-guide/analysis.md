# Paper Analysis

## Research Problem & Objective

Memberikan panduan praktis estimasi, diagnostik, dan inferensi GLMM untuk data non-normal berklaster (biner, proporsi, hitungan) sekaligus mencegah penyalahgunaan teknis yang meluas.

## Methodology & Experimental Setup

Tinjauan metodologis GLMM disertai survei audit 537 analisis GLMM pada literatur ekologi & evolusi sejak 2005 dan studi kasus bekerja pada hitungan buah Arabidopsis (Box 1).

## Dataset / Domain / Sample Size

Survei 537 analisis GLMM literatur EE sejak 2005 serta dataset contoh Arabidopsis (Poisson -> quasi-Poisson ber-overdispersi skala 10,8).

## Evaluation Metrics & Statistical Methods

Proporsi kesalahan penerapan GLMM di literatur (58%), bias estimasi PQL pada data biner/kecil, QAIC, dan pemeriksaan residual Pearson/overdispersi.

## Key Findings (Author Statement Only)

- (PDF p. 1-2): Mengabaikan efek acak pada data berklaster menimbulkan pseudoreplikasi, sedangkan mentransformasi data hitungan banyak nol ke normal sering gagal; namun 311 dari 537 analisis GLMM (58%) dalam literatur menggunakan alat secara tidak tepat.
- (PDF p. 4): Penalized quasilikelihood (PQL) menghasilkan estimasi bias kuat pada data biner maupun Poisson dengan rata-rata < 5, sehingga Laplace approximation, GHQ, atau MCMC lebih disarankan.
- (PDF p. 6): Likelihood Ratio Test (LRT) tidak disarankan untuk menguji fixed effects pada GLMM ketika ukuran sampel kecil hingga menengah (membutuhkan sampel total dan jumlah blok besar).
- (PDF p. 7, Box 4): Batasi kompleksitas model a priori (>5-6 level per random effect; >10-20 sampel per level perlakuan), periksa overdispersi dan kegagalan konvergensi/singularitas/CI raksasa, serta sederhanakan struktur efek acak bila data tidak mencukupi.

## Explicit Limitations

Author statement:
- (PDF p. 1, 6-7): GLMM kompleks sulit dikonvergensikan dan tidak ada satu prosedur inferensi universal; LRT tidak andal untuk fixed effects pada sampel kecil-menengah, GHQ tidak layak untuk >2-3 faktor acak, dan perhitungan residual df serta efek batas varians nol (boundary effects) masih menantang.

Analytical observation:
- Berfokus pada domain ekologi dan evolusi (tahun 2009, sebelum perkembangan paket modern seperti glmmTMB dan brms); transfernya ke audit klaim email B2B NexLeads adalah prinsip umum pemodelan data biner/hitungan berklaster dan peringatan kehati-hatian kompleksitas model.

## Relevance to Context Ablation Study

Menutup celah referensi primer GLMM untuk analisis sekunder audit klaim pada statistical-analysis.md Bagian 7. Secara langsung mendukung: (1) pemodelan klaim biner (supported vs non-supported) dengan logit link dan random effects (prospect/message) bila data memadai; (2) peringatan keras atas overdispersi, gagal konvergensi, singularitas, dan ukuran sampel/level acak kecil; serta (3) rasional menjaga analisis sekunder audit klaim tetap sederhana dan deskriptif-berklaster bila kejadian langka/separasi terjadi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-bolker-01` | `CLM-STAT-10` | 1 | Introduction | "Generalized linear mixed models (GLMMs) provide a more flexible approach for analyzing nonnormal data when random effects are present." | `author statement` |
| `ev-bolker-02` | `CLM-STAT-10b` | 1 | Introduction | "Despite the availability of accurate techniques for estimating GLMM parameters in simple cases, complex GLMMs are challenging to fit and statistical inference such as hypothesis testing remains difficult." | `author statement` |
| `ev-bolker-03` | `CLM-STAT-10c` | 2 | Introduction | "311 out of 537 GLMM analyses (58%) used these tools inappropriately in some way" | `author statement` |
| `ev-bolker-04` | `CLM-STAT-10d` | 6 | Inference | "Although widely used throughout statistics, the LR test is not recommended for testing fixed effects in GLMMs, because it is unreliable for small to moderate sample sizes" | `author statement` |
| `ev-bolker-05` | `CLM-STAT-10e` | 7 | Box 4 | "Restrict the model a priori to a feasible level of complexity, based on rules of thumb (>5-6 random-effect levels per random effect and >10-20 samples per treatment level or experimental unit)" | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
