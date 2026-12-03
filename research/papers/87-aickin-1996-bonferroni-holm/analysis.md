# Paper Analysis

## Research Problem & Objective

Memperkenalkan perhitungan praktis Holm-adjusted P values dan bukti elementer keunggulan daya uji prosedur Holm (1979) dibanding Bonferroni agar praktisi riset meninggalkan Bonferroni yang terlalu konservatif.

## Methodology & Experimental Setup

Eksposisi matematis elementer (menggunakan ketidaksamaan Bonferroni atas t hipotesis nol benar), penurunan rumus nilai-P teradjustasi q_i = min(1, max_{1 <= j <= i} (n - j + 1) P_(j)), dan ilustrasi numerik satu studi praklinis 3 kelompok.

## Dataset / Domain / Sample Size

Ilustrasi studi praklinis 3 kelompok (control, UVB, UVB + vitamin E; 5 mencit per kelompok) mengenai kadar vitamin E kulit.

## Evaluation Metrics & Statistical Methods

Bonferroni-adjusted P values vs Holm-adjusted P values (q_i) pada taraf alpha = 0,05.

## Key Findings (Author Statement Only)

- (PDF p. 1-2, terverifikasi visual): Pengujian banyak hipotesis atas satu isu membuat P value individual tidak lagi akurat mencerminkan signifikansi statistik; prosedur Holm (1979) mengendalikan batas galat Tipe I pada alpha dalam situasi yang sama persis dengan Bonferroni namun tidak pernah menolak lebih sedikit hipotesis daripada Bonferroni.
- (PDF p. 2, terverifikasi visual): Nilai-P teradjustasi Holm didefinisikan sebagai q_i = min(1, max_{1 <= j <= i} (n - j + 1) P_(j)) sehingga hipotesis H_(i) ditolak jika dan hanya jika q_i <= alpha.
- (PDF p. 2): Pada contoh Table 1 (3 kontras), Bonferroni hanya mendeteksi 1 perbandingan signifikan (.001) dan gagal pada dua lainnya (.070, .082), sedangkan Holm mendeteksi ketiganya (.001, .047, .047) pada taraf 0,05.
- (PDF p. 2): Penulis mencatat bahwa bila perbandingan spesifik antar kelompok merupakan fokus interpretasi, uji omnibus ANOVA F-test tidak menunjukkan kelompok mana yang berbeda dan kurang bertenaga bila hanya sebagian kecil kelompok berbeda, sehingga menyarankan langsung ke prosedur Holm.

## Explicit Limitations

Author statement:
- (PDF p. 2-3): Penulis secara eksplisit tidak ikut menyelesaikan perdebatan kapan koreksi multiple testing diperlukan secara filosofis, melainkan menegaskan bahwa begitu keputusan untuk menyesuaikan diambil, peneliti wajib memakai metode yang paling bertenaga (Holm alih-alih Bonferroni).

Analytical observation:
- Artikel ini adalah eksposisi sekunder/brief (bukan penemu metode Holm; sumber primer kini tersedia sebagai ID 91 Holm 1979), contoh empirisnya berasal dari biostatistik hewan berukuran kecil (3 kelompok), dan berkas lokal berupa pindaian 1996 dengan kekurangan OCR pada simbol matematika (<= terbaca <, alpha terbaca a) sehingga verifikasi visual wajib dipertahankan.

## Relevance to Context Ablation Study

Mendampingi ID 91 (Holm, 1979) pada statistical-analysis.md Bagian 5: (1) menyediakan rumus eksplisit Holm-adjusted P values (q_i) yang langsung dipakai keluaran software statistik (R emmeans/p.adjust) untuk family 6 kontras primer Relevance (E1 vs E0, E2..E6), dan (2) memberi dasar literatur eksplisit bagi Opsi B (Direct Holm Family Control tanpa gerbang keras omnibus) dalam perbandingan terbuka Opsi A vs Opsi B untuk dikunci pada Prompt 6C.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-aickin-01` | `CLM-STAT-08` | 1 | Introduction | "It is well recognized that when one tests multiple hypotheses, all bearing on a single issue, the individual P values of the tests may not be an appropriate guide to actual statistical significance." | `author statement` |
| `ev-aickin-02` | `CLM-STAT-08b` | 2 | Methods | "provided a method that applies in the same cases as the Bonferroni procedure but is uniformly more powerful." | `author statement` |
| `ev-aickin-03` | `CLM-STAT-08c` | 2 | Methods | "Holm's procedure never rejects fewer hypotheses than the Bonferroni procedure does." | `author statement` |
| `ev-aickin-04` | `CLM-STAT-08d` | 2 | Results | "For this reason, if individual group differences are to be interpreted, there is no reason to perform the analysis of variance; it is better to proceed directly to Holm's procedure." | `author statement` |
| `ev-aickin-05` | `CLM-STAT-08e` | 3 | Discussion | "As we have shown, Holmed P values are easy to compute. Consequently, there does not appear to be any valid reason to continue using the Bonferroni procedure." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
