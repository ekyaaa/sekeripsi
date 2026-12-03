# Paper Analysis

## Research Problem & Objective

Menyintesis landasan teoretis, algoritma, bukti empiris, dan hambatan operasional penerapan Automatic Query Expansion untuk mengatasi kesenjangan kosakata (vocabulary mismatch) dalam information retrieval.

## Methodology & Experimental Setup

Tinjauan literatur sistematis lintas paradigma IR (linguistic/thesaurus, global corpus statistics, pseudo-relevance feedback/PRF, search logs, web mining) disertai perbandingan metrik MAP/P@N dan Robustness Index pada koleksi TREC.

## Dataset / Domain / Sample Size

Koleksi benchmark IR standar (terutama TREC ad-hoc dan web tracks) yang dirangkum dari studi primer 1960-an hingga 2011.

## Evaluation Metrics & Statistical Methods

Mean Average Precision (MAP), Precision@K, Robustness Index (RI = (n+ - n-)/|Q|), dan waktu eksekusi kueri.

## Key Findings (Author Statement Only)

- (PDF p. 2, 4-5): Perluasan kueri efektif mengatasi vocabulary mismatch, namun risiko terbesarnya adalah query drift yang merusak presisi kueri individual.
- (PDF p. 22, 34): Sekitar sepertiga istilah perluasan PRF standar bersifat merugikan (mengutip Cao et al., 2008), dan secara empiris pada TREC sekitar seperempat kueri mengalami penurunan kinerja (RI sekitar 0,5) meski rata-rata keseluruhan naik.
- (PDF p. 37): Penyetelan parameter tetap ala benchmark TREC sulit dipertahankan pada aplikasi pencarian nyata dengan korpus sangat dinamis dan tugas pencarian yang terus berubah.
- (PDF p. 38, 41): Menampilkan daftar istilah perluasan kepada pengguna serta mengizinkan peninjauan/modifikasi (menjembatani AQE dan IQE) meningkatkan transparansi, kendali, dan robustness.

## Explicit Limitations

Author statement:
- (PDF p. 34-38): Variabilitas performa antarkueri tinggi (kurang robust), ketergantungan pada parameter tetap pada korpus dinamis, perlambatan waktu kueri hingga satu orde besaran, serta rendahnya transparansi kotak-hitam bagi pengguna.

Analytical observation:
- Survei klasik tahun 2012 ini berfokus pada IR dokumen teks (TREC/web search praneural/pra-LLM), bukan pencarian direktori perusahaan B2B atau LLM query rewriting modern; penggunaannya di NexLeads adalah landasan konseptual dan kehati-hatian adaptasi, bukan klaim penerapan PRF klasik.

## Relevance to Context Ablation Study

Menutup celah referensi IR/query expansion pada Tahap 3 Lead Discovery (business-logic.md). Menegaskan secara jujur bahwa perluasan kata kunci terstruktur berbasis P/Ca di NexLeads merupakan adaptasi formulasi kueri linguistik/interaktif yang dapat diaudit (IQE-terinspirasi, dengan logging query_id dan peninjauan istilah perluasan), bukan AQE pseudo-relevance feedback otomatis yang rentan query drift dan tidak transparan.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-carpineto-01` | `CLM-PIPE-09` | 2 | Section 1 | "One of the most natural and successful techniques is to expand the original query with other words that best capture the actual user intent" | `author statement` |
| `ev-carpineto-02` | `CLM-PIPE-09b` | 34 | Section 8.1 | "It is well known that the performance of AQE presents a marked variability across queries. In particular, while the majority of queries are improved, some are hurt." | `author statement` |
| `ev-carpineto-03` | `CLM-PIPE-09c` | 37 | Section 10.1 | "The second problem is that while such a tuning is standard in benchmarks like TREC, it becomes very difficult for real search applications with highly dynamic corpora, unpredictable queries, and continuously evolving search tasks" | `author statement` |
| `ev-carpineto-04` | `CLM-PIPE-09d` | 38 | Section 10.3 | "A simple method to reduce the lack of transparency and increase user control over the relationships between query and results is to display the list of expansion features used by the system for ranking the documents." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
