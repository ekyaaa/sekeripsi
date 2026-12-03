# Paper Analysis

## Research Problem & Objective

Penelitian yang merangkum penilaian manusia pada skala Likert umumnya melaporkan rata-rata (*mean*) dan *SD* per item, yang mengasumsikan interval seragam dan memicu artefak hubungan mean-SD (efek lantai/langit-langit tampak seperti konsistensi tinggi). Artikel ini mengevaluasi *Cumulative Link Mixed Effects Models* (CLMM) melalui empat seri simulasi dan analisis ulang data nyata guna membuktikan keunggulan CLMM dalam mengestimasi lokasi dan sebaran laten sambil mengendalikan bias gaya respons dan variabilitas penilai.

## Methodology & Experimental Setup

- **Jenis studi**: Empat seri simulasi Monte Carlo (100 hingga 250 iterasi per kondisi) + analisis ulang dataset empiris besar (Simpson et al., 2013).
- **Skenario simulasi & model (PDF pp. 4-14)**:
  - Lima pola respons (*equidistant*, *left-biased*, *right-biased*, *edge-biased*, *centre-biased*) pada skala 7 poin.
  - Perbandingan CLMM frequentist (`ordinal::clmm`, link probit, *flexible thresholds*, *equal variance*) dengan `(1|item_id)` saja vs `(1|item_id) + (1|participant_id)` (Sim 2 & 2b).
  - Perbandingan CLMM *equal variance* vs Bayesian distributional CLMM (`brms`, `disc ~ 0 + (1|item_id) + (1|participant_id)`) (Sim 3).
  - Uji ketahanan (*robustness*) terhadap 5 distribusi laten & *random effects* (normal, logistik, seragam, bimodal, *half-normal*) (Sim 4a & 4b).
- **Analisis data nyata (PDF pp. 14-18)**: Membandingkan Bayesian distributional CLMM (`brms`, 6 rantai x 6.000 iterasi, waktu komputasi berjam-jam) dengan frequentist equal-variance CLMM (`ordinal`, waktu komputasi beberapa menit) pada 81.199 rating.

## Dataset / Domain / Sample Size

- **Domain**: Psikolinguistik / *rating norms* (persepsi kemiripan karakter ortografi).
- **Data nyata (Simpson et al., 2013, PDF p. 14)**: `2.704` pasangan karakter, `677` peserta, `81.199` observasi skala Likert 7 poin (`108-120` rating/peserta, `29-31` rating/item).

## Evaluation Metrics & Statistical Methods

- Akurasi pemulihan parameter laten (distribusi galat estimasi & LOESS tracking), korelasi estimasi lokasi laten antar-model (`r = 0,997`), perbandingan *log-likelihood* lintas link function, dan perbandingan efisiensi komputasi `ordinal` (ML) vs `brms` (MCMC).

## Key Findings (Author Statement Only)

- (PDF pp. 1, 4-6): Rata-rata dan SD skor Likert terdistorsi oleh pola respons non-linear (mis. *edge-biased* atau *left/right-biased*), sedangkan CLMM memulihkan lokasi laten secara linier di seluruh pola respons (`ev-taylor-01`).
- (PDF pp. 6-9, Sim 2 & 2b): Memodelkan *participant random effects* bersama *item random effects* tidak menurunkan akurasi saat varians item lebih besar, dan memberi peningkatan akurasi substansial ketika varians peserta besar (`ev-taylor-02`).
- (PDF pp. 11-12, 17, 19, Fig. 9 & Fig. 14): Apabila peneliti terutama tertarik pada pergeseran rata-rata/lokasi laten (bukan varians laten), CLMM *equal variance* frequentist (`ordinal`) menghasilkan estimasi lokasi laten yang sangat mirip (`r = 0,997` pada data nyata) dengan Bayesian distributional CLMM (`brms`) dengan biaya komputasi jauh lebih rendah (`ev-taylor-03`).
- (PDF pp. 12-14, Sim 4): CLMM tetap jauh lebih akurat daripada rata-rata Likert bahkan ketika distribusi variabel laten atau *item random effects* sangat non-normal (seragam, bimodal, *half-normal*).
- (PDF pp. 19-20): *Flexible thresholds* direkomendasikan sebagai default paling informatif dan generalizable kecuali ada alasan teoretis kuat untuk membatasi ambang (`ev-taylor-04`); pemilihan link (probit vs logit) umumnya hanya berdampak kecil dan wajib dilaporkan secara eksplisit.
- (PDF p. 21): Bahkan setelah CLMM menghilangkan artefak pola respons ordinal, skor tetap mencerminkan **persepsi subjektif** (dianalogikan dengan ilusi Müller-Lyer), bukan ukuran objektif realitas eksternal (`ev-taylor-05`).

## Explicit Limitations

Author statement:
- (PDF pp. 19-20): Model utama mengasumsikan satu himpunan ambang bersama lintas semua peserta (penulis mencatat opsi `thres(gr = participant_id)` di `brms` bila gaya respons antar-penilai sangat heterogen, namun berbiaya parameter tinggi).
- (PDF p. 12): Kinerja asumsi *equal variance* dapat terpengaruh apabila perbedaan varians laten sangat besar relatif terhadap perbedaan lokasi laten (selaras dengan peringatan ID `68` p. 39).
- (PDF p. 21): CLMM tidak mengubah penilaian subjektif menjadi kebenaran objektif (`ev-taylor-05`).

Analytical observation:
- **Batas transfer ke NexLeads**:
  1. Fokus artikel ini adalah estimasi *random effects* per item untuk norma stimulus dengan jumlah peserta sangat besar (`677` peserta), sehingga `(1|participant_id)` terestimasi sangat stabil sebagai *random intercept*.
  2. Pada NexLeads, jumlah evaluator praktisi sangat kecil (target awal 3 praktisi) sedangkan kondisi eksperimen `E0-E6` adalah *fixed effect* utama. Ketika jumlah level pengelompokan evaluator hanya 2-3 orang, estimasi varians *random intercept* `evaluator` menjadi tidak stabil/berisiko singularitas, sehingga memodelkan `evaluator` sebagai *fixed effect* (dengan catatan batas generalisasi ke populasi praktisi) adalah adaptasi metodologis yang lebih tepat bagi jumlah penilai kecil.

## Relevance to Context Ablation Study

- **Justifikasi teknis konfigurasi CLMM utama (`ordinal::clmm` + *flexible thresholds*)**: Menopang penggunaan `ordinal::clmm` berbasis *maximum likelihood* dengan `threshold = "flexible"` (`ev-taylor-01`, `ev-taylor-04`) dan *equal variance* sebagai spesifikasi primer yang efisien secara komputasi (`ev-taylor-03`), sekaligus tetap menyediakan pemeriksaan sensitivitas *unequal variance* (`brms` `disc` / `ordinal` `scale`) untuk menghormati catatan ID `68` p. 39.
- **Pemodelan efek silang prospek dan penilai**: Mendukung pemasukan efek prospek dan efek penilai secara simultan agar variasi antar-prospek dan kecenderungan skor tiap evaluator tidak mencemari estimasi efek kondisi `E0-E6` (`ev-taylor-02`).
- **Penguatan batas klaim validitas eksternal**: Penegasan Taylor et al. (`ev-taylor-05`) memperkokoh aturan proyek bahwa pemodelan CLMM meningkatkan ketepatan inferensi persepsi praktisi (*perceived relevance/quality*), tetapi **tidak** menjadikannya bukti *reply rate* atau konversi penjualan aktual.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-taylor-01` | `CLM-STAT-05` | 1 | Abstract | "Inter-item relations in such ordinal scales can be more appropriately modelled by cumulative link mixed effects models (CLMMs). In a series of simulations, and with a reanalysis of an existing rating norms dataset, we show that CLMMs can be used to more accurately norm items, and can provide summary statistics analogous to the traditionally reported means and SDs, but which are disentangled from participants’ response biases." | `author statement` |
| `ev-taylor-02` | `CLM-STAT-05b` | 9 | Simulation 2 (Discussion) | "Fitting CLMMs which estimate item as well as participant random effects is unlikely to reduce accuracy of estimates and will provide a gain in accuracy which is dependent on the relative variability of items and participants." | `author statement` |
| `ev-taylor-03` | `CLM-STAT-05c` | 12 | Simulation 3 | "assuming equal variance, when variances across items and participants are in fact unequal, may not be overly problematic, provided the researcher is not interested in the differences in variance of the latent distribution." | `author statement` |
| `ev-taylor-04` | `CLM-STAT-05d` | 20 | Discussion | "We consider flexible thresholds to be the most informative and most generalisable option. There may be cases when specifying constraints on threshold locations is desirable for norming items, but we argue that in such cases researchers should clearly explain and justify the use of non-flexible thresholds." | `author statement` |
| `ev-taylor-05` | `CLM-STAT-05e` | 21 | Discussion | "Regardless of how subjective judgements are analysed, they will still be inherently subjective." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
