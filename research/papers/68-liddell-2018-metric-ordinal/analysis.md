# Paper Analysis

## Research Problem & Objective

Praktik menganalisis rating Likert dengan uji t, ANOVA, korelasi Pearson, atau regresi OLS sangat dominan di literatur ilmu perilaku karena kerap dianggap cukup "robust". Artikel ini menguji secara sistematis melalui survei literatur, simulasi Monte Carlo, dan data empiris nyata apa saja kegagalan inferensial yang muncul ketika data ordinal dianalisis dengan model metrik, serta mendemonstrasikan penyelesaiannya menggunakan model *ordered probit* Bayesian.

## Methodology & Experimental Setup

- **Jenis studi**: Survei bibliometrik praktik pelaporan + serangkaian simulasi Monte Carlo (hingga 10.000 replikasi) + demonstrasi pada data empiris nyata (*Educational Longitudinal Study of 2002*, ELS 2002).
- **Model pembanding**:
  - Model metrik: Welch's *t*-test (mengizinkan varians berbeda), regresi OLS linear dan kuadratik.
  - Model ordinal Bayesian: *ordered probit* (`p(y = k | mu[g], sigma[g], {theta_k}) = Phi((theta_k - mu[g])/sigma[g]) - Phi((theta_{k-1} - mu[g])/sigma[g])`, Eq. 3) dengan estimasi MCMC di JAGS (`runjags`), ambang ujung dikunci (`theta_1 = 1,5`, `theta_{K-1} = K - 0,5`), varians laten boleh berbeda antarkelompok (`sigma[g]`), serta keputusan berbasis **95% HDI vs ROPE** (*Region of Practical Equivalence*, pp. 10-11).
  - Pembanding tambahan: model ordinal frequentist (`MASS::polr`, asumsi *equal variance*, pp. 37-40).

## Dataset / Domain / Sample Size

- **Survei jurnal (PDF pp. 4-5)**: Seluruh terbitan tahun 2016 *JPSP*, *PS*, dan *JEP:G* yang memuat kata "Likert" (`78` artikel ditemukan, `68` memakai Likert sebagai variabel dependen).
- **Data empiris nyata (PDF pp. 19-22, 30-31)**: ELS 2002, Question 20F (*"Teachers are interested in the students"*, skala 1-4): School 1212 (`N = 32`) vs School 1762 (`N = 18`); School 1102 (`N = 21`) vs School 1791 (`N = 28`); regresi sikap vs jam belajar PR di School 1141.
- **Simulasi Monte Carlo**: `10.000` dataset per skenario (`N = 100/grup`, skala 7 poin, `mu = 5,0`, `sigma = 4,0` vs `2,0`; simulasi multi-item `Q = 1, 2, 4, 8`; simulasi regresi `100` pasangan `(x, y)`).

## Evaluation Metrics & Statistical Methods

- Tingkat *false alarm* (galat Tipe I), *correct detection rate* (*power*), bias estimasi *effect size* (Cohen's `d`), *Kullback-Leibler (KL) divergence* probabilitas prediksi kategori terhadap probabilitas pembangkit/teramati, dan aturan 95% HDI terhadap ROPE.

## Key Findings (Author Statement Only)

- (PDF pp. 1, 4-5): **100% (68 dari 68)** artikel relevan di *JPSP*, *PS*, dan *JEP:G* (2016) menganalisis variabel dependen Likert dengan model metrik; nol analisis memakai model ordinal.
- (PDF pp. 1, 16-18, Fig. 4): Di bawah kombinasi *floor/ceiling asymmetry* (atau lebar bin tak seragam) dan varians laten berbeda (`sigma = 4` vs `2`, `mu_1 = mu_2 = 5,0`), Welch's *t*-test menghasilkan *false alarm rate* **0,182** (jauh di atas 0,05) dan bias rata-rata *effect size* **0,148** (vs sejati 0,0), sedangkan Bayesian *ordered probit* menghasilkan *false alarm rate* **0,047** dan rata-rata *effect size* **-0,007** (`ev-liddell-01`, `ev-liddell-02`).
- (PDF pp. 26-28, Fig. 9): Merata-ratakan beberapa item Likert menjadi skor skala gabungan ("Likert scale", `Q = 2, 4, 8`) **tidak menyelesaikan** bias *floor/ceiling asymmetry* dan bahkan menaikkan *false alarm rate* menjadi **0,201** pada `Q = 8` karena SD mengecil di sekitar mean yang bias (`ev-liddell-03`).
- (PDF pp. 28-31, Figs. 10-12): Model *ordered probit* memprediksi probabilitas tiap kategori secara jauh lebih akurat (mean KL divergence **0,033** vs **0,355** pada simulasi; **0,100** vs **0,246** pada data ELS nyata).
- (PDF pp. 35-37, Figs. 15-16): Perbedaan varians laten tidak selalu terlihat pada SD skor ordinal teramati; sering kali satu-satunya cara mengecek apakah pendekatan metrik bermasalah adalah memasang model ordinal, sehingga hasil model ordinal seharusnya dipakai langsung (`ev-liddell-04`).
- (PDF pp. 10-11): Dalam kerangka Bayesian, pengujian ekivalensi praktis dilakukan secara eksplisit dengan membandingkan 95% HDI terhadap ROPE (*Region of Practical Equivalence*) (`ev-liddell-05`).
- (PDF pp. 38-39, Fig. 17): Model ordinal frequentist yang mengasumsikan *equal variance* (`MASS::polr`) tetap dapat mengalami inflasi *false alarm* (**0,100**) dan bias *effect size* (**0,288**) bila varians laten antarkelompok sangat berbeda (`sigma = 4` vs `2`) (`ev-liddell-06`).

## Explicit Limitations

Author statement:
- (PDF p. 20): Keberadaan kasus perselisihan model metrik vs ordinal pada data nyata tidak otomatis berarti sebagian besar dataset akan memperlihatkan perselisihan ekstrem, namun peneliti tidak dapat mengetahuinya tanpa menjalankan model ordinal.
- (PDF pp. 7-8, 39): Model pada artikel ini hanya berfokus pada desain antar-kelompok independen (2 kelompok, regresi sederhana, kuadratik) tanpa *crossed/nested random effects* (multilevel) dan hanya menguji `MASS::polr` (bukan `ordinal::clm/clmm` dengan argumen `scale` atau `brms`).

Analytical observation:
- **Status versi PDF lokal**: Berkas fisik lokal adalah **draf SSRN Nov 6, 2017** (bukan cetakan final *JESP* 2018); klaim *sign inversion* yang dikutip oleh Bürkner & Vuorre (2019) tidak boleh diatribusikan ke halaman PDF lokal ini sebelum versi *JESP* 2018 diverifikasi pada Batch 5.
- **Batas transfer ke NexLeads**:
  1. Demonstrasi 2 kelompok independen tanpa struktur *repeated measures* `prospect`/`evaluator` berbeda dengan desain *within-prospect* 7 kondisi NexLeads.
  2. Peringatan penting dari p. 39 (`ev-liddell-06`) tentang asumsi *equal variance* pada model ordinal frequentist berarti rencana CLMM NexLeads wajib menyertakan pemeriksaan sensitivitas heterogenitas skala (*scale effects* di `ordinal::clm`/`clmm` atau `disc` di `brms`) bila varians antar kondisi `E0-E6` diduga berbeda (misalnya `E0` generik seragam vs `E1` lebih bervariasi, atau sebaliknya).

## Relevance to Context Ablation Study

- **Argumen fundamental menolak skor rata-rata mentah & uji parametrik metrik**: Menjelaskan secara mekanistik (*floor/ceiling asymmetry* + *unequal bin width* + *unequal latent variance*) mengapa merata-ratakan rating 1-5 antar evaluator atau memakai repeated-measures ANOVA/LME berisiko memicu *false alarm* tinggi, kehilangan power, dan distorsi ukuran efek (`ev-liddell-01`, `ev-liddell-02`, `ev-liddell-03`, `ev-liddell-04`).
- **Pemeriksaan varians laten heterogen (sensitivitas)**: Temuan p. 39 (`ev-liddell-06`) memotivasi penambahan uji sensitivitas *unequal latent variance* (model *location-scale* / `brms` `disc`) dalam `statistical-analysis.md`.
- **Dasar batas klaim ekivalensi & opsi MEC (Bayesian ROPE)**: Memberi pijakan terverifikasi untuk membedakan ketidak-signifikan dari ekivalensi praktis dan mencontohkan bagaimana margin ekivalensi (seperti ROPE pada Bayesian HDI, `ev-liddell-05`) diperlukan jika di masa depan dilakukan uji *Minimum Effective Context* (MEC) (sementara referensi TOST frequentist dicatat untuk Batch 5).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-liddell-01` | `CLM-STAT-04` | 1 | Abstract | "We demonstrate that treating ordinal data as metric can yield low correct detection rates, distorted effect size estimates, and greatly inflated false alarm rates. Moreover, we demonstrate that the averaging of multiple ordinal items into a Likert scale does not solve these problems." | `author statement` |
| `ev-liddell-02` | `CLM-STAT-04` | 16 | Two groups, single item (Monte Carlo simulations) | "The simulation showed an actual false alarm rate of 0.182, far above the 0.05 anticipated by the t test. Thus, we have established that the ordinal-as-metric approach has inflated false alarm rates under the conditions described above." | `author statement` |
| `ev-liddell-03` | `CLM-STAT-04b` | 28 | Summary: Taking average of multiple items | "In summary, Likert scales do not solve any of the problems highlighted here with the ordinal-as-metric approach, and in some cases may even exacerbate them." | `author statement` |
| `ev-liddell-04` | `CLM-STAT-04c` | 37 | General discussion (Detecting differences in variances) | "often the only method to determine potential problems in an ordinal-as-metric approach is to apply an ordinal model, in which case the results of the ordinal analysis ought to be utilized regardless." | `author statement` |
| `ev-liddell-05` | `CLM-STAT-04d` | 10 | Bayesian analysis for ordered probit model | "If the 95% HDI falls outside of the ROPE, the null value is rejected, because the 95% most credible values are all not practically equivalent to the null value. If the 95% HDI falls entirely within the ROPE, the null value is accepted for practical purposes" | `author statement` |
| `ev-liddell-06` | `CLM-STAT-04e` | 39 | General discussion (Frequentist ordinal model) | "These conditions led to a false alarm rate of 0.100 for the frequentist ordered probit regression, and a mean estimated effect size of 0.288. Recall that the ordinal-as-metric t test yielded a false alarm rate of 0.182 and a mean estimated effect size of 0.148." | `author statement` |

## Verification Status

`VERIFIED` (berdasarkan PDF lokal SSRN Draft Nov 6, 2017)

## Last Updated

2026-12-03
