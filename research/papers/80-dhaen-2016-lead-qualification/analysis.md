# Paper Analysis

## Research Problem & Objective

Mengatasi keterbatasan kualitas dan kelengkapan data komersial untuk kualifikasi prospek B2B dengan memanfaatkan teks situs web multibahasa dan pengetahuan pakar domain.

## Methodology & Experimental Setup

Mencocokkan daftar perusahaan ke URL situs (Algorithm 1: query mesin pencari + Levenshtein < 10 + direktori bisnis), meng-crawl halaman utama dan tautan tingkat pertama, membentuk vektor keanggotaan klaster lewat fuzzy spherical k-means pada matriks TF-IDF, menambahkan fitur biner expert knowledge (media sosial & kontak), lalu melatih regresi logistik terawasi berbasis label penawaran historis.

## Dataset / Domain / Sample Size

Basis data historis penawaran B2B tahun 2013-2014 milik satu perusahaan pemasok energi komoditas (laju penawaran dasar 1,37%; 44% perusahaan berhasil dicocokkan ke situs web vs 8-9% pada data komersial; 22% situs teridentifikasi tidak dapat di-crawl karena Flash/gambar).

## Evaluation Metrics & Statistical Methods

Cross-validated AUC, Recall, Precision, F1-score, dan tingkat konversi penawaran pada uji lapangan blinded 4 bulan (uji signifikansi p < 0,05).

## Key Findings (Author Statement Only)

- (PDF p. 6, 12): Data komersial hanya mencocokkan 8-9% perusahaan ke alamat web dan menghasilkan AUC hampir acak (0,526) karena tingginya nilai hilang.
- (PDF p. 13, 17): Model berbasis web crawling + expert knowledge mencapai AUC 0,62 (Recall 0,6316; Precision 0,0202; F1 0,0388) dan pada uji lapangan 4 bulan menaikkan tingkat penawaran kuartil teratas menjadi 6,4% dibanding 2,8% kelompok sisa dan 1,37% baseline.
- (PDF p. 16, 18): Penambahan expert domain knowledge hanya meningkatkan AUC hingga sekitar 50 klaster; di atas 50 klaster informasi tersebut sudah terserap dan justru menurunkan AUC akibat tambahan noise.
- (PDF p. 12, 19): Sebanyak 22% situs perusahaan yang ditemukan tidak dapat di-crawl (Flash murni atau berbasis gambar), menegaskan adanya bias cakupan situs web.

## Explicit Limitations

Author statement:
- (PDF p. 19): Metodologi sangat bergantung pada keberadaan situs web berteks HTML yang dapat di-crawl; perusahaan tanpa situs atau bersitus Flash/gambar otomatis tersingkir.
- (PDF p. 19): Jarak Levenshtein mentah tanpa normalisasi panjang string tidak adil bagi nama perusahaan pendek vs panjang.
- (PDF p. 18-19): Penambahan fitur pakar tidak selalu bermanfaat pada dimensi fitur tinggi (>50 klaster) dan studi terbatas pada satu perusahaan energi B2B.

Analytical observation:
- Model sangat bergantung pada label historis transaksi/penawaran (supervised logistic regression), sehingga tidak dapat langsung digunakan pada kondisi cold-start kemitraan baru seperti tahap awal NexLeads.
- Presisi absolut sangat rendah (2,02%) karena class imbalance tajam (baseline 1,37%) dan berkas lokal merupakan Working Paper bukan versi final DSS 2016.

## Relevance to Context Ablation Study

Memperkuat landasan NexLeads pada dua sisi: (1) membenarkan penggunaan data web publik multi-sumber ketimbang bergantung penuh pada basis data komersial ber-missingness tinggi sekaligus mendokumentasikan bias crawlability/visibilitas HTML di Tahap 3-4 dan metodologi sampling, serta (2) menjadi pembanding empiris mengapa kualifikasi ML terawasi membutuhkan data label historis dan mengapa WSM berbasis rubrik eksplisit dipakai sebagai alat bantu prioritas pada skenario cold-start.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-dhaen-01` | `CLM-PIPE-08` | 1 | Abstract | "Commercial data, however, tends to be expensive and of ambiguous quality due to missing information. This study proposes web crawling data in combination with expert knowledge as an alternative." | `author statement` |
| `ev-dhaen-02` | `CLM-PIPE-08b` | 12 | Section 4.2 | "Testing further showed that models using commercial data performed consistently worse compared to those using web data (AUC of 0.526)." | `author statement` |
| `ev-dhaen-03` | `CLM-PIPE-08c` | 18 | Section 5 | "Up until around 50 clusters, expert domain knowledge leads to an increase in AUC. After that, the additional expert information is imbedded in the clusters and performance decreases due to an increase in noise." | `author statement` |
| `ev-dhaen-04` | `CLM-PIPE-08d` | 19 | Section 6 | "Only leads with a website that can be crawled are potential candidates as input for the model. Moreover, text embedded in HTML is a necessary requirement for the proposed approach to work. As a result, leads with flash websites or image based websites are excluded as well." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
