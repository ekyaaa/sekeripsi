# Paper Analysis

## Research Problem & Objective

Evaluasi manusia dalam NLG secara sistematis kekurangan *statistical power* (Card et al., 2020), dan sebagian besar studi tetap memakai model interval/metrik (termasuk LME) untuk skala Likert. Artikel ini menyelidiki dampak nyata perlakuan ordinal-sebagai-interval terhadap *statistical power* pada evaluasi teks NLG dan merumuskan rekomendasi berbasis simulasi untuk memperbaiki daya uji.

## Methodology & Experimental Setup

- **Jenis studi**: Meta-estimasi parameter dari 6 dataset evaluasi manusia NLG + studi simulasi *power analysis* perbandingan model LME vs CLMM.
- **Model yang dibandingkan (PDF pp. 2-4)**:
  - **LME (`lme_re`)**: `lme4` + koreksi derajat bebas `lmerTest` (memperbaiki penggunaan z-value mentah pada Card et al., 2020), `rating ~ system + (system|participant) + (system|item)`.
  - **CLMM (`clm_re`)**: *ordered probit* pada paket R `ordinal` (`P(Y = i) = Phi(tau_i - X*beta - Z*u) - Phi(tau_{i-1} - X*beta - Z*u)`, Eq. 2), dengan *random effects* peserta dan item.
- **Desain simulasi (PDF p. 4)**:
  - Parameter jarak ambang dan varians by-participant / by-item diekstrak dari 6 dataset NLG nyata (membentuk skenario varians `Low`, `General`, `High`, serta `Extreme Low`/`Extreme High` dari PPLM di Appendix B).
  - Faktor simulasi: 2 sistem dibandingkan; 3 atau 10 rating per teks; 50, 100, atau 500 item per sistem; ukuran efek 0,25x, 0,5x, 0,75x, atau 1,0x jarak ambang rata-rata; 100 replikasi simulasi per sel; ambang signifikansi `p < 0,05`.
  - Penugasan item tidak penuh (*incomplete block*): tiap penilai hanya melihat 25 item dan tidak melihat item yang sama lintas kondisi.

## Dataset / Domain / Sample Size

- **Domain**: Evaluasi manusia pada *Natural Language Generation* (sampling LM, summarisation, chit-chat, style/topic transfer, data-to-text restoran).
- **6 Dataset kalibrasi (Table 1, PDF p. 8)**: `HUSE 1-3` (6-point typicality, crowdworkers), `PPLM` (5-point fluency, ahli), `NEM 1-2` dan `reNEM` (6-point quality/naturalness/informativeness, crowdworkers; total 4.000 hingga 41.000 rating, median 7.400).

## Evaluation Metrics & Statistical Methods

- *Empirical statistical power* (proporsi simulasi yang mendeteksi efek pada `p < 0,05`), kurva power lintas ukuran efek/sampel/varians, serta perbandingan komponen varians antar-penilai (`NEM` vs `reNEM`).

## Key Findings (Author Statement Only)

- (PDF pp. 1, 2): Hingga 84% studi skala Likert NLG memperlakukan data ordinal sebagai interval; kombinasi asumsi interval, varians tinggi, dan efek halus membuat evaluasi manusia NLG makin *under-powered* (`ev-howcroft-01`).
- (PDF p. 4, Fig. 2): CLMM **selalu** mencapai *statistical power* lebih tinggi daripada LME untuk setiap ukuran efek dan tingkat varians, dengan keunggulan terbesar pada varians tinggi, efek kecil, dan sampel kecil (`ev-howcroft-02`).
- (PDF p. 4): CLMM dengan **50 item** mencapai *power* yang kira-kira setara dengan LME dengan **100 item** (`ev-howcroft-03`).
- (PDF p. 5): Pada 9 dari 12 perbandingan sistem nyata dalam meta-analisis, selisih antar-sistem berada di bawah `0,46` (kurang dari `0,75x` jarak ambang); pada ukuran efek tersebut dengan 100 item dan 3 rating per teks, studi **memerlukan model ordinal** untuk mencapai power 80% (kecuali pada skenario varians rendah).
- (PDF p. 5): Terdapat tiga cara inti meningkatkan power evaluasi manusia: (1) mengurangi *noise* rating melalui definisi, panduan, dan pelatihan penilai yang jelas (dicontohkan `reNEM` vs `NEM`, `ev-howcroft-04`), (2) menambah item/penilai berpandu *simulation-based power analysis*, dan (3) menganalisis data ordinal dengan model ordinal (`ev-howcroft-05`).

## Explicit Limitations

Author statement:
- (PDF p. 3): Dataset kalibrasi didominasi skala 6 poin (bukan 5 poin yang paling umum di NLG), dan hanya memodelkan *ordered probit* dalam paket `ordinal` (walau penulis menyebut link logit/model lain di footnote 4 dan Appendix C).
- (PDF p. 4): Hanya menjalankan 100 replikasi per kombinasi sel simulasi (karena biaya komputasi fitting CLMM berulang).

Analytical observation:
- **Batas transfer ke NexLeads**:
  1. Simulasi ID `66` hanya membandingkan **2 sistem** (1 uji pada `p < 0,05` tanpa koreksi multiplisitas), memakai desain *crowdworker* di mana tiap penilai hanya melihat 25 item dan tidak melihat item sama di kedua kondisi.
  2. Sebaliknya, NexLeads membandingkan **7 kondisi (`E0-E6`)** dalam desain *within-prospect* dengan **6 kontras terencana + koreksi Holm** dan jumlah praktisi B2B yang jauh lebih kecil (mis. 3 praktisi) yang menilai banyak pesan per penilai. Oleh karena itu, angka 50 atau 100 item pada ID `66` tidak dapat disalin langsung sebagai `N` akhir NexLeads; simulasi power wajib dikalibrasi ulang pada data pilot NexLeads dengan memperhitungkan koreksi multiplisitas dan varians praktisi.

## Relevance to Context Ablation Study

- **Bukti langsung domain NLP/NLG untuk menolak LME/ANOVA dan memilih CLMM**: Membuktikan bahwa pada evaluasi manusia atas teks hasil LLM (domain yang dekat secara metodologis dengan evaluasi email hasil LLM NexLeads), CLMM menggandakan efisiensi sampel efektif dibanding LME (`ev-howcroft-01`, `ev-howcroft-02`, `ev-howcroft-03`).
- **Tautan erat antara protokol rubrik (Batch 2) dan *statistical power* (Batch 4)**: Mengonfirmasi bahwa rubrik berjangkar 1-5 yang ketat dan ronde kalibrasi praktisi (`methodology.md` Bagian 7) tidak hanya meningkatkan reliabilitas, tetapi secara langsung meningkatkan *statistical power* melalui penurunan varians antar-penilai (`ev-howcroft-04`).
- **Rasional *simulation-based power analysis* berbasis pilot**: Mendukung keputusan tidak mengunci angka ilustrasi 30 prospek sebelum pilot 5-10 prospek mengestimasi varians prospek, varians evaluator, dan distribusi skor untuk simulasi power (`ev-howcroft-05`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-howcroft-01` | `CLM-STAT-03` | 1 | Abstract | "Previous work has shown that human evaluations in NLP are notoriously under-powered. Here, we argue that there are two common factors which make this problem even worse: NLP studies usually (a) treat ordinal data as interval data and (b) operate under high variance settings while the differences they are hoping to detect are often subtle." | `author statement` |
| `ev-howcroft-02` | `CLM-STAT-03` | 4 | Section 4.3 (Results) | "The message is clear: the ordinal model is always more likely to detect a true effect of any size than the corresponding linear model is (all of the solid lines of a given color are always above their dashed counterpart). However, this is especially true for settings with high variance and for smaller effect sizes." | `author statement` |
| `ev-howcroft-03` | `CLM-STAT-03b` | 4 | Section 4.3 (Results) | "Moreover, the ordinal model using only 50 items is approximately as powerful as the linear model using 100 items!" | `author statement` |
| `ev-howcroft-04` | `CLM-STAT-03c` | 5 | Section 6 (Conclusion) | "We see three core ways to improve the power of human evaluations: First, reduce noise in human ratings. The reNEM dataset’s clear definitions, guidance, and training reduced noise in the resulting human ratings, which reduces between-participants variance and increases the ability of a statistical model to distinguish between similar systems." | `author statement` |
| `ev-howcroft-05` | `CLM-STAT-03c` | 5 | Section 6 (Conclusion) | "In addition to providing clear instructions, we can also design experiments to include more items and more participants, using power analyses like the ones presented in this paper to estimate how large a sample we need before collecting any data. Most importantly, however, we recommend researchers use ordinal models to analyse ordinal data to have the greatest statistical power when testing hypotheses." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
