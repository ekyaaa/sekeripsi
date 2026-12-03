# Paper Analysis

## Research Problem & Objective

Studi *agreement* dan *reliability* pada data ordinal multi-observer sering mencampuradukkan dua konsep yang berbeda, memilih metrik tanpa dasar, menafsirkan koefisien menggunakan tabel ambang tetap (Landis & Koch) tanpa *confidence interval*, dan mengabaikan perencanaan ukuran sampel. Artikel ini memberikan panduan menyeluruh untuk memilih, menghitung, menafsirkan, dan merencanakan studi *agreement* dan *reliability* data ordinal ketika terdapat `R >= 2` penilai.

## Methodology & Experimental Setup

- **Jenis studi**: Panduan metodologis & derivasi varians asimtotik (*delta method* + transformasi *Fisher-Z*) disertai studi kasus data klinis nyata (30 CTG x 3 ahli) dan simulasi ukuran sampel (1.000 dataset via R `orddata`).
- **Pemisahan konseptual inti (PDF pp. 1-2, 8, 10-12)**:
  - **Agreement** (*kesepakatan*): kedekatan skor antar-penilai pada objek yang sama. Diukur dengan metrik tidak terskala (`p_o`, `q_o`, `MAD` berbasis bobot linear `|j-k|`, `MSD` berbasis bobot kuadratik `(j-k)^2`) dan metrik terskala (*linear weighted kappa*).
  - **Reliability** (*reliabilitas*): kemampuan instrumen membedakan antar-objek dalam suatu populasi meski ada galat pengukuran; **bergantung pada heterogenitas populasi** (proporsi varians antar-objek terhadap total varians). Pada data ordinal, *quadratic weighted kappa* di bawah definisi *chance* 2 (ICC *two-way ANOVA*, memperhitungkan perbedaan gaya rating penilai) atau definisi *chance* 3 (ICC *one-way ANOVA*, penilai tak dibedakan/berbeda per objek) berfungsi sebagai estimator reliabilitas (dengan catatan asumsi model linear).
- **Tiga definisi *chance* untuk *weighted kappa* (PDF pp. 5-8)**:
  - Def. 1 (`kappa_w1`): acak seragam `1/K` (PABAK / Brennan-Prediger).
  - Def. 2 (`kappa_w2`): marginal berbeda per observer (Cohen's weighted kappa; **direkomendasikan untuk studi inter-observer** dengan himpunan penilai tetap yang mungkin memiliki gaya rating berbeda).
  - Def. 3 (`kappa_w3`): marginal sama lintas observer (Scott's pi / Fleiss' kappa pada bobot nominal; **direkomendasikan untuk intra-observer** atau ketika tiap objek dinilai himpunan penilai berbeda).
  - Selisih `kappa_w2` vs `kappa_w3` mendiagnosis perbedaan sistematis gaya rating antar-penilai.
- **Inferensi & ukuran sampel (PDF pp. 8-10)**:
  - 95% Wald CI berbasis *delta method* untuk `p_o`, `MAD`, `MSD` (memerlukan `N > 20`, p. 7), dan 95% CI berbasis transformasi *Fisher-Z* untuk *weighted kappa* (stabilisasi varians).
  - Simulasi ukuran sampel berbasis lebar CI atau power uji `H0: rho <= rho0` (memerlukan perkiraan proporsi tiap kategori `K`).

## Dataset / Domain / Sample Size

- **Domain**: Metodologi biostatistika / validasi tes klinis (contoh klasifikasi CTG obstetri).
- **Contoh empiris (PDF p. 3, 7-8)**: `N = 30` rekaman CTG, `R = 3` ahli obstetri, `K = 3` kategori ordinal (*Normal*, *Suspicious*, *Pathological*).
- **Simulasi ukuran sampel (Tables 8-9, PDF pp. 9-10)**: `1.000` replikasi, `R = 5..8` penilai, `N = 30..80` objek.

## Evaluation Metrics & Statistical Methods

- *Unscaled agreement*: `p_o`, `q_o`, `MAD` (rata-rata jarak absolut antar pasangan penilai), `MSD`.
- *Scaled agreement & reliability*: `kappa_w1`, `kappa_w2`, `kappa_w3` dengan bobot nominal, linear, dan kuadratik; 95% CI Wald (*delta method*) dan *Fisher-Z*; paket R `weightagree`, `irrCAC`, `magree`.

## Key Findings (Author Statement Only)

- (PDF pp. 1-2): **Agreement** mengukur kedekatan pengamatan pada objek yang sama (`ev-vanbelle-07`), sedangkan **reliability** mengukur kemampuan instrumen membedakan antar-objek dalam populasi dan bergantung pada heterogenitas populasi (`ev-vanbelle-01`).
- (PDF p. 8): *Weighted kappa* bisa mendekati nol meski kesepakatan teramati tinggi (mis. `p_ow = 0,85`) pada populasi homogen (*kappa paradox*), bukan anomali semata melainkan cerminan distribusi populasi (`ev-vanbelle-02`).
- (PDF pp. 10-11): Studi *agreement* wajib melaporkan **distribusi kategori objek**, minimal **satu ukuran tidak terskala** (`p_o` atau `MAD` + 95% Wald CI) dan **satu ukuran terskala** (*linear weighted kappa* dengan *chance* Def. 2 + 95% *Fisher-Z* CI untuk inter-observer), serta *quadratic weighted kappa* Def. 2 bila mengukur reliabilitas (`ev-vanbelle-03`, `ev-vanbelle-04`).
- (PDF p. 11): Penulis **tidak menganjurkan** tabel klasifikasi ambang tetap (seperti Landis & Koch) karena tiga alasan: ambang bersifat subjektif/tergantung konteks, mengabaikan ketidakpastian (95% CI), dan nilai koefisien berubah drastis bergantung skema bobot serta definisi *chance* (pada data CTG yang sama: `0,48` nominal = *fair*, `0,58` linear = *moderate*, `0,70` kuadratik = *substantial*; `ev-vanbelle-05`).
- (PDF p. 12): Untuk **skala nominal** (kategori tidak terurut), metrik terbatas pada proporsi kesepakatan `p_o` dan *nominal weighted kappa* (Fleiss' kappa = nominal + Def. 3), dan tidak ada ukuran reliabilitas standar tanpa dikotomisasi yang berisiko mencampur kategori (`ev-vanbelle-06`).

## Explicit Limitations

Author statement:
- (PDF pp. 7, 12): Formula SE *delta method* mengandalkan aproksimasi sampel besar (`N > 20`), dan penentuan ukuran sampel mengasumsikan distribusi marginal penilai seragam (*chance* Def. 3).
- (PDF p. 12): Penafsiran *quadratic weighted kappa* sebagai reliabilitas bertumpu pada asumsi model linear (interval & galat simetris bervarians konstan) yang sering tidak realistis dekat batas skala ordinal.
- (PDF p. 12): Artikel hanya mencakup metrik umum (sengaja tidak memaparkan Gwet's AC, Krippendorff's alpha, maupun desain data tidak lengkap/*missing raters* secara eksplisit).

Analytical observation:
- **Hal yang TIDAK dicakup ID `77` (jangan salah diatribusikan!)**:
  1. Vanbelle et al. (2024) **tidak membahas Krippendorff's alpha** maupun penanganan eksplisit **desain penugasan tidak lengkap (*partial overlap* / *missing values*)** dengan `R` penilai yang hanya menilai sebagian subset pesan. Oleh karena itu, apabila NexLeads menerapkan desain *partial overlap* (tidak semua praktisi menilai semua pesan) atau memilih **ordinal/nominal Krippendorff's alpha**, rujukan primer Krippendorff (atau artikel pendukung lokal ID `65` Hove et al., 2024 untuk ICC desain tidak lengkap) **wajib ditelaah dan ditambahkan pada Batch 5**.
  2. Pada desain *full overlap* (ketiga praktisi menilai himpunan pesan yang sama, mis. pada pilot/kalibrasi atau desain utama bila feasible), panduan Vanbelle et al. (2024) berlaku langsung dan sangat presisi (khususnya pasangan `p_o`/`MAD` + *linear weighted kappa* Def. 2 + *quadratic weighted kappa* Def. 2 + 95% CI + distribusi kategori).

## Relevance to Context Ablation Study

- **Protokol pelaporan agreement vs reliability untuk rating ordinal praktisi (skala 1-5)**:
  - Memisahkan secara tegas pelaporan **agreement** (`p_o`, `MAD`, *linear weighted kappa* Def. 2) dari **reliability** (*quadratic weighted kappa* Def. 2 / ICC) beserta distribusi skor 1-5 dan 95% CI (`ev-vanbelle-01`, `ev-vanbelle-03`, `ev-vanbelle-04`, `ev-vanbelle-07`), agar *kappa paradox* ketika pesan terkonsentrasi di skor tertentu (mis. banyak skor 4-5 pada `E1` atau skor 1-2 pada `E0`) tidak keliru ditafsirkan sebagai kegagalan penilai (`ev-vanbelle-02`).
  - Membandingkan `kappa_w2` vs `kappa_w3` secara diagnostik untuk mendeteksi apakah seorang praktisi lebih "ketat" atau lebih "longgar" secara sistematis (yang kemudian ditangani oleh efek evaluator dalam CLMM).
  - Menolak pemakaian tabel ambang kaku Landis & Koch secara membabi-buta; kriteria kecukupan kesepakatan pilot/utama harus ditentukan berbasis konteks dan mempertimbangkan **batas bawah 95% CI**, bukan angka titik semata (`ev-vanbelle-05`).
- **Protokol pelaporan agreement nominal 3 kelas untuk audit klaim (`verdict_full` & `verdict_prompt`)**:
  - Karena label audit klaim (`supported`, `contradicted`, `not found`) bersifat **nominal tak terurut**, panduan p. 12 (`ev-vanbelle-06`) mengonfirmasi bahwa pelaporan wajib memakai `p_o` + *nominal weighted kappa* (Def. 2 jika anotator tetap yang sama; Def. 3 / Fleiss' kappa jika set anotator bervariasi) + distribusi kelas + 95% CI (atau *nominal Krippendorff's alpha* bila ada *missing/partial overlap*, dengan rujukan Krippendorff dicatat untuk Batch 5), dan dilakukan pada **unit klaim terdekomposisi yang identik** secara terpisah dari evaluasi kualitas dekomposisi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-vanbelle-07` | `CLM-STAT-06` | 1 | Background | "Agreement refers to the closeness of observations made by the same (intra-observer) or by different (inter-observer) observers on the same patients/objects [1]" | `author statement` |
| `ev-vanbelle-01` | `CLM-STAT-06` | 2 | Background | "Reliability refers to the ability of a measurement instrument to differentiate between patients/objects within a particular population despite measurement error. Reliability is a population characteristic, that depends on the heterogeneity of the population [2]." | `author statement` |
| `ev-vanbelle-02` | `CLM-STAT-06b` | 8 | Extension to more than two observers | "weighted kappa coefficients can be close to 0 (e.g., κ̂w3 ∼ 0) despite good weighted agreement (e.g., pow = 0.85), especially in homogeneous populations." | `author statement` |
| `ev-vanbelle-03` | `CLM-STAT-06c` | 10 | General recommendations | "In agreement studies, we suggest reporting at least one unscaled and one scaled coefficient. This is because scaled coefficients compare the weighted disagreement to what would be expected by chance but do not provide the magnitude of the weighted disagreement itself." | `author statement` |
| `ev-vanbelle-04` | `CLM-STAT-06c` | 10 | General recommendations | "For intra- and inter-observer agreement studies, we recommend the proportion of agreement or the mean absolute deviation with a 95% Wald confidence interval as unscaled agreement measure because they possess the simplest interpretation. As scaled agreement coefficient, we recommend using the linear weighted kappa coefficient with chance definition 2 for inter-observer studies" | `author statement` |
| `ev-vanbelle-05` | `CLM-STAT-06d` | 11 | Discussion | "Like other authors [13], we do not advise the use of standard tables to qualify the strength of agreement/reliability as poor, fair, etc. (see e.g. the well-known Landis and Koch table [14] for kappa coefficients) for at least three reasons." | `author statement` |
| `ev-vanbelle-06` | `CLM-STAT-06e` | 12 | Discussion | "In the case of nominal scales, where the categories cannot be ordered, the agreement measures are limited to the proportion of agreement and to the weighted kappa coefficient with nominal weights. Therefore, there is no reliability measure in that case." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
