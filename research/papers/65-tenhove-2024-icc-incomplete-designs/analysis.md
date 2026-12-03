# Paper Analysis

## Research Problem & Objective

Mengatasi tiga keterbatasan utama panduan klasik pemilihan ICC (Shrout & Fleiss, 1979; McGraw & Wong, 1996) dengan merumuskan pedoman terpadu berbasis *Generalizability Theory* (GT) yang mencakup desain observasional tidak lengkap (*incomplete* dan *unbalanced*), mengklarifikasi definisi varians galat absolut vs relatif, dan meluruskan kesalahan umum pemilihan *fixed* vs *random raters*.

## Methodology & Experimental Setup

Derivasi matematis formal berdasarkan *Generalizability Theory* (Brennan, 2001a; Putka et al., 2008) yang menyatukan desain *one-way*, *complete two-way*, dan *incomplete two-way* melalui rata-rata harmonik jumlah penilai per subjek (`k_hat`) dan proporsi ketidak-tumpangtindihan penilai (`q`), disertai ilustrasi aplikasi pada tiga studi empiris psikologi perkembangan/klinis dan kode R terbuka (`lme4`/`brms`).

## Dataset / Domain / Sample Size

Artikel tutorial metodologis yang mendemonstrasikan 3 contoh studi empiris (domain observasi klinis dan perkembangan anak), termasuk Example 3 di mana 20% subjek dinilai 4 penilai dan 80% dinilai 1 penilai (*incomplete two-way design*).

## Evaluation Metrics & Statistical Methods

Komponen varians `sigma^2_s`, `sigma^2_r`, `sigma^2_sr`; `k_hat` (rata-rata harmonik penilai/subjek); `q` (proporsi *nonoverlap* penilai); `ICC(A, k_hat)` (galat absolut `sigma^2_r/k_hat + sigma^2_sr/k_hat`); `ICC(Q, k_hat)` (galat relatif desain tidak lengkap `q*sigma^2_r + sigma^2_sr/k_hat`); interval kepercayaan / kredibel; serta pembahasan ekstensi *latent variable* untuk rating ordinal/biner dan efek atenuasi reliabilitas terhadap kuasa statistik (*statistical power*).

## Key Findings (Author Statement Only)

- (PDF p. 2 & p. 10): Panduan berbasis GT memperluas pemilihan ICC ke desain observasional tidak lengkap (*incomplete* / *partial overlap*): `k_hat` mengakomodasi jumlah penilai berbeda antar-subjek, sementara `ICC` konsistensi memasukkan sebagian varians utama penilai sebesar `q * sigma^2_r` untuk memperhitungkan penilai yang tidak tumpang tindih.
- (PDF p. 8): Penilai jarang (jika pernah) tepat diperlakukan sebagai efek tetap (*fixed*) untuk estimasi IRR, termasuk saat memakai *convenience sample* penilai.
- (PDF p. 12): ICC **hanya** boleh diestimasi dari penilaian yang independen dan **tidak boleh** dihitung pada skor hasil sesi kalibrasi/konsensus karena tidak lagi mencerminkan reliabilitas antarpengamat independen.
- (PDF p. 12): Meskipun awalnya dirancang untuk data kontinu, kerangka ICC dapat diperluas ke rating biner/ordinal dengan mengasumsikan distribusi laten kontinu di balik skor ordinal.
- (PDF p. 13): Seluruh estimasi reliabilitas wajib disertai ukuran ketidakpastian (interval kepercayaan atau galat baku) dan komponen varians, serta dapat ditafsirkan melalui rumus atenuasi untuk memahami penurunan *power* analisis lanjutan.

## Explicit Limitations

Author statement:
- (PDF pp. 12-13): Desain multifaset yang lebih kompleks (mis. tambahan faset tetap seperti dimensi rubrik atau beberapa titik waktu) serta perencanaan ukuran sampel untuk studi IRR pada desain tidak lengkap masih memerlukan penelitian metodologis lanjutan; ICC dasar mengasumsikan skala kontinu sehingga data ordinal memerlukan perluasan variabel laten atau kehati-hatian interpretasi.

Analytical observation:
- ID `65` menutup secara tepat celah Batch 4 mengenai metrik reliabilitas pada **opsi desain *partial overlap* (*incomplete two-way observational design*)**, yang tidak dibahas oleh ID `77` (Vanbelle et al., 2024, yang berfokus pada desain lengkap). Karena rating NexLeads berskala ordinal 1-5, penggunaan `ICC(Q, k_hat)`/`ICC(A, k_hat)` dari ID `65` pada opsi *partial overlap* perlu didampingi catatan bahwa ia mengasumsikan pendekatan laten/kontinu dan tetap dipasangkan dengan metrik *agreement* ordinal (serta Krippendorff's alpha ordinal bila referensi primer Krippendorff kelak tersedia lokal).

## Relevance to Context Ablation Study

Langsung menutup celah statistik Batch 4 pada `statistical-analysis.md` dan `methodology.md`: (1) menyediakan dasar PDF terverifikasi untuk estimasi reliabilitas apabila skema penugasan evaluator praktisi pasca-pilot memilih **opsi *partial overlap* (*incomplete two-way design*)** (`ev-tenhove-01`, `ev-tenhove-02`); (2) memperkuat larangan keras menghitung *agreement*/reliabilitas pada skor hasil diskusi kalibrasi atau adjudikasi konsensus (`ev-tenhove-03`, selaras dengan preservasi rating asli di `methodology.md` Bagian 7); dan (3) mewajibkan pelaporan komponen varians serta interval ketidakpastian 95% untuk setiap indeks reliabilitas (`ev-tenhove-04`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-tenhove-01` | `CLM-STAT-07` | 2 | Abstract | "Based on generalizability theory (GT), we provide updated guidelines on selecting an ICC for IRR, which are applicable to both complete and incomplete observational designs." | `author statement` |
| `ev-tenhove-02` | `CLM-STAT-07b` | 10 | Implications of GT on ICC Selection | "By means of k, ICCs can accommodate differing numbers of raters per subject, and ICCs of interrater consistency include a portion of main-rater variance as error to account for nonoverlapping raters." | `author statement` |
| `ev-tenhove-03` | `CLM-STAT-07c` | 12 | Discussion | "We want to emphasize that ICCs should be estimated based on independent ratings." | `author statement` |
| `ev-tenhove-04` | `CLM-STAT-07d` | 13 | Discussion | "Moreover, all reliability estimates should be accompanied by measures of uncertainty (i.e., confidence intervals or standard errors; AERA, APA, & NCME, 2018)." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
