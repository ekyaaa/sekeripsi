# Paper Analysis

## Research Problem & Objective

Menyediakan formulasi komputasi terpadu satu koefisien reliabilitas (Krippendorff's alpha) yang dapat menangani banyak penilai, data hilang/tidak lengkap, dan berbagai tingkat skala pengukuran dari nominal hingga rasio.

## Methodology & Experimental Setup

Formulasi aljabar berbasis rasio ketidaksepakatan teramati D_o terhadap ketidaksepakatan peluang acak D_e, dibobot oleh fungsi perbedaan kuadratik metric delta^2_{ck} dan hanya menghitung nilai yang dapat dipasangkan dalam unit (m_u >= 2).

## Dataset / Domain / Sample Size

Dataset ilustratif kecil (2x10 biner, 2x12 nominal, 4x12 dengan 7 nilai hilang untuk nominal/ordinal/interval/rasio).

## Evaluation Metrics & Statistical Methods

Krippendorff's alpha (binary, nominal, ordinal, interval, ratio, circular, bipolar).

## Key Findings (Author Statement Only)

- (PDF p. 1): Krippendorff's alpha = 1 - D_o / D_e berlaku untuk jumlah penilai berapa pun, kategori/skala berapa pun (nominal, ordinal, interval, rasio), data hilang/tidak lengkap, dan sampel kecil maupun besar.
- (PDF p. 4-5, 9): Unit yang hanya dinilai oleh 1 penilai (m_u = 1) tidak membentuk pasangan perbandingan (1*(1-1) = 0) sehingga tidak masuk ke total nilai pairable n dan tidak berkontribusi pada D_o maupun D_e.
- (PDF p. 5-8): Pilihan fungsi jarak skala mengubah nilai alpha secara substantif pada matriks data yang sama (contoh Section C/D: nominal 0,743; ordinal 0,815; interval 0,849; rasio 0,797), dan fungsi jarak ordinal bergantung pada frekuensi marginal penggunaan tiap kategori.
- (PDF p. 1): Nilai alpha dapat negatif bila terdapat ketidaksepakatan sistematis atau sampling error, dan mengevaluasi reliabilitas satu variabel pada satu waktu.

## Explicit Limitations

Author statement:
- (PDF p. 1): Alpha mengevaluasi reliabilitas satu variabel pada satu waktu dan membutuhkan variasi kategori agar D_e > 0 (ketika semua penilai memberi nilai identik konstan pada seluruh unit, D_e = 0 sehingga alpha tidak terdefinisi / 0/0 secara aljabar).
- (PDF p. 5, 9): Unit dengan hanya satu penilaian (m_u <= 1) otomatis gugur dari estimasi reliabilitas.

Analytical observation:
- Dokumen 10 halaman ini adalah catatan komputasional institusional (bukan artikel jurnal peer-reviewed), tidak memaparkan konstruksi bootstrap confidence interval secara rinci, tidak membahas kappa/prevalence paradox secara mendalam (ditutup oleh ID 77 Vanbelle et al. 2024), dan tidak memisahkan secara eksplisit reliabilitas vs agreement absolut seperti ID 77 dan ID 65.

## Relevance to Context Ablation Study

Menutup celah referensi Krippendorff's alpha pada statistical-analysis.md Bagian 6: dipakai sebagai pendamping terverifikasi bagi Vanbelle et al. (ID 77) dan ten Hove et al. (ID 65) khusus ketika terdapat data hilang / partial overlap, baik dengan fungsi perbedaan ordinal (rating kualitas 1-5) maupun nominal (label 3 kelas audit klaim pada unit klaim yang sudah disejajarkan), selalu disertai distribusi skor, metrik unscaled (p_o/MAD), dan bootstrap 95% CI serta pengecekan kasus batas D_e = 0.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-krippendorff-01` | `CLM-STAT-09` | 1 | Introduction | "Krippendorff’s alpha (α) is a reliability coefficient developed to measure the agreement among observers, coders, judges, raters, or measuring instruments drawing distinctions among typically unstructured phenomena or assign computable values to them." | `author statement` |
| `ev-krippendorff-02` | `CLM-STAT-09b` | 1 | Introduction | "Unlike other specialized coefficients, α is a generalization of several known reliability indices. It enables researchers to judge a variety of data with the same reliability standard." | `author statement` |
| `ev-krippendorff-03` | `CLM-STAT-09c` | 5 | Section C | "Thus, the margins of coincidence matrices do not represent all values that occur in a reliability data matrix, only those that can be paired within units, here n=40 pairable values over all units." | `author statement` |
| `ev-krippendorff-04` | `CLM-STAT-09d` | 5 | Section D | "Note that α accounts for different metrics or levels of measurement by weighing the observed and expected coincidences by the squared difference between the coinciding values." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
