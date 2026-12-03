# Paper Analysis

## Research Problem & Objective

Banyak peneliti enggan memakai regresi ordinal karena kesulitan menafsirkan parameter (*thresholds*, *cumulative odds ratio*, *z-score* laten) dan tidak tersedianya rumus analitis *power analysis* untuk desain non-sederhana. Artikel ini menyediakan tutorial end-to-end berbasis simulasi R untuk memahami, mensimulasikan, menafsirkan, dan menghitung *statistical power* bagi model regresi kumulatif (*cumulative model*, CM).

## Methodology & Experimental Setup

- **Jenis studi**: Tutorial metodologis dan demonstrasi simulasi Monte Carlo di R (versi 4.4.1) menggunakan paket `ordinal` (`clm()`).
- **Spesifikasi model kumulatif (PDF pp. 3-5)**:
  - `P(Y_i <= k) = g^-1(alpha_k - beta^T x_i)` (Eq. 1), tanda minus dipilih agar `beta_j > 0` berarti peluang lebih tinggi berada di kategori `k` yang lebih tinggi.
  - Dua link utama: **logit** (`beta` = *cumulative log odds ratio*, `exp(beta)` = *cumulative OR*, SD laten `pi/sqrt(3) ~ 1,81`) dan **probit** (`beta` = pergeseran rata-rata laten dalam satuan SD / mirip Cohen's `d`).
  - Default `threshold = "flexible"` mengestimasi `k - 1` ambang tanpa memaksakan jarak seragam.
  - Opsi lanjutan pada `ordinal::clm()`: `nominal` untuk relaksasi *proportional odds* (*partial/non-proportional odds*) dan `scale` untuk model *location-scale*.
- **Alur simulasi & power analysis (PDF pp. 12-28)**:
  - Dua metode ekuivalen: (1) menghitung probabilitas tiap kategori dari ambang dan prediktor lalu menarik sampel multinomial, atau (2) membangkitkan variabel laten `Y* = beta^T x + eps` (logistik atau normal) lalu memotongnya dengan ambang `alpha` (`findInterval`).
  - Alur 6 langkah *power simulation* (pp. 26-27): tetapkan desain -> tentukan parameter/efek target -> tentukan grid kondisi (`n`, ukuran efek, distribusi baseline `prob0`) -> bangkitkan data -> ulangi `nsim` kali (disarankan besar, mis. 10.000; contoh memakai 1.000) dan ekstrak p-value -> hitung proporsi `p <= alpha` untuk memetakan kurva power (Fig. 11).

## Dataset / Domain / Sample Size

- **Domain**: Psikologi umum (data simulasi murni; tanpa dataset empiris nyata).
- **Contoh simulasi utama**:
  - 2 kelompok, `k = 4`, `N = 100`, `OR = 3` (logit) atau `OR = 4` (latent).
  - Interaksi `2 x 2`, `k = 3`, `n = 100/sel` (`N = 400`, probit).
  - Power analysis 2 kelompok, `k = 5`, `d = 0,4` (probit), `prob0` seragam, `nsim = 1.000`, `n = 20, 40, 60, 100, 200` per kelompok (menghasilkan power `0,225; 0,412; 0,522; 0,750; 0,964`, Fig. 11 p. 28).

## Evaluation Metrics & Statistical Methods

- *Cumulative odds ratio* (logit), *z-score shift* (probit), probabilitas prediksi per kategori `P(Y = k | x)` beserta 95% CI (`ggeffects::ggpredict`), konversi efek antar skala (`d = 0,5` setara `OR ~ 2,47`), dan *Monte Carlo empirical power* `mean(p <= alpha)`.

## Key Findings (Author Statement Only)

- (PDF p. 4): Link logit sering dipilih karena merupakan link kanonis dan penafsiran efek sebagai *odds ratio* umumnya lebih intuitif dibanding selisih *z-score* pada probit, sementara keduanya memberi hasil yang serupa (`ev-gambarota-01`).
- (PDF pp. 8-9): Model kumulatif dasar mengasumsikan *proportional odds* (satu `beta` konstan di semua `k - 1` ambang) demi parsimoni, namun dapat terlalu ketat pada sebagian skenario sehingga tersedia relaksasi parsial (*partial proportional odds*, `nominal`) atau *location-scale* (`scale`) (`ev-gambarota-02`, `ev-gambarota-03`).
- (PDF pp. 26, 29): *Power analysis* esensial untuk perencanaan studi konfirmatori dan praregistrasi; untuk model ordinal yang kompleks, tidak ada rumus analitis sehingga simulasi Monte Carlo adalah metode utama (`ev-gambarota-04`, `ev-gambarota-05`).
- (PDF pp. 21-22, 27-28): Penetapan parameter simulasi sebaiknya diterjemahkan ke probabilitas prediksi tiap kategori agar plausibilitas praktisnya dapat diperiksa sebelum menentukan ukuran sampel.

## Explicit Limitations

Author statement:
- (PDF p. 2): Tutorial hanya membahas satu variabel ordinal tunggal tanpa agregasi multi-item.
- (PDF p. 29, Conclusions): Tutorial utama **tidak** mendemonstrasikan simulasi model *non-proportional odds* maupun struktur **multilevel** (*random intercepts* dan *random slopes* ketika satu responden/unit dinilai berulang), dan mengarahkan pembaca ke materi tambahan OSF (`https://osf.io/93h5j`).

Analytical observation:
- **Batas transfer ke NexLeads**:
  1. Seluruh kode simulasi pada tubuh utama artikel memakai `ordinal::clm()` (pengamatan independen, 2 kelompok atau `2 x 2`), **bukan** `ordinal::clmm()` dengan pengukuran berulang 7 kondisi *within-prospect*, penilai tumpang tindih (*crossed/nested evaluators*), maupun koreksi multiplisitas Holm untuk 6 kontras terencana.
  2. Oleh karena itu, angka `n` pada Fig. 11 artikel ini **tidak boleh** dipakai langsung sebagai ukuran sampel NexLeads; yang ditransfer ke `statistical-analysis.md` adalah **alur 6 langkah simulasi Monte Carlo, konversi `prob0 -> alpha`, serta praktik mengecek probabilitas prediksi kategori**, lalu diperluas dengan komponen varians pilot (`prospect`, `evaluator`, `message`) dan koreksi multiplisitas.

## Relevance to Context Ablation Study

- **Pemilihan link function & pelaporan estimand**: Mendukung usulan memakai **link logit** sebagai spesifikasi utama CLMM karena *cumulative odds ratio* (`OR`) lebih mudah dikomunikasikan bersama probabilitas prediksi kategori (skor 4-5) dan selisih poin persentase, sementara link probit dapat dipakai sebagai pemeriksaan sensitivitas (`ev-gambarota-01`).
- **Verifikasi dan pelonggaran asumsi *proportional odds***: Memformalkan makna *proportional odds* (`ev-gambarota-02`) serta opsi relaksasi terarah (*partial proportional odds* via `nominal` atau *location-scale* via `scale`, `ev-gambarota-03`) sebagai bahan aturan fallback a priori (dikombinasikan dengan catatan probabilitas negatif Bürkner & Vuorre, 2019).
- **Kerangka *simulation-based power analysis* pasca-pilot**: Menyediakan fondasi alur simulasi Monte Carlo 6 langkah (`ev-gambarota-04`, `ev-gambarota-05`) untuk menentukan jumlah prospek dan pengulangan utama setelah studi pilot 5-10 prospek memperoleh distribusi kategori dasar `prob0` dan komponen varians aktual.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-gambarota-01` | `CLM-STAT-02` | 4 | Link function | "The logit link is often chosen because it is the canonical link function and is the default in many R packages and functions for fitting these models. Furthermore, interpreting effects as odds ratios (estimated via logit models) can usually be more intuitive compared to differences in z scores (estimated via probit models)." | `author statement` |
| `ev-gambarota-02` | `CLM-STAT-02b` | 8 | Proportional odds assumption | "The basic version of the CM model fitted above assumes the PO estimating a single β (instead of k − 1)." | `author statement` |
| `ev-gambarota-03` | `CLM-STAT-02b` | 9 | Proportional odds assumption | "There are CM models relaxing this assumption completely (non-proportional odds, Tutz, 2022) or partially (partial proportional odds, Peterson & Harrell, 1990). The advantage of the PO model is the parsimony. In some scenarios, the PO assumption can be considered too strict." | `author statement` |
| `ev-gambarota-04` | `CLM-STAT-02c` | 26 | Power Analysis | "Power analysis is a crucial and often necessary step when planning a confirmatory study (Lakens, 2022) or preparing a pre-registration or registered report (Chambers & Tzavella, 2022). Furthermore, statistical power for complex models can only be estimated using Monte Carlo simulations." | `author statement` |
| `ev-gambarota-05` | `CLM-STAT-02c` | 29 | Conclusions | "Nowadays, data simulation is a crucial skill when planning studies especially when no analytical solution to power analysis is available. A potential limitation of the tutorial is that there are several plausible scenarios that we did not discuss." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
