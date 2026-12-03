# Paper Analysis

## Research Problem & Objective

Menunjukkan secara formal mengapa Simple Additive Weighting (WSM/SAW) yang tampak sederhana dan transparan dapat menghasilkan peringkat yang tidak stabil dan menyesatkan, serta mengevaluasi alternatif agregasi multiplikatif.

## Methodology & Experimental Setup

Analisis matematis dan demonstrasi numerik (6 kandidat lintas 4 metode normalisasi dan skenario shortlisting), analisis geometri kurva indiferens (linearity trap), serta studi ilustrasi empiris pada 83 sekolah bisnis UK (Complete University Guide 2013).

## Dataset / Domain / Sample Size

Dataset ilustratif 6 kandidat (Sections 2-3) dan data publik 83 British Business Schools tanpa missing data dari Complete University Guide 2013 (Section 9).

## Evaluation Metrics & Statistical Methods

Perubahan urutan peringkat (rank reversal), rata-rata selisih peringkat absolut, serta rujukan eksternal R-squared perbandingan model aditif vs multiplikatif pada harga berlian (Kondraske, 2011: 0,28 vs 0,85).

## Key Findings (Author Statement Only)

- (PDF p. 5-7, 23): Pilihan metode normalisasi (divide-by-max, min-max range, z-score, divide-by-sum) secara drastis mengubah peringkat akhir SAW karena bobot efektif berubah secara implisit mengikuti rentang normalisasi.
- (PDF p. 7-8, 23-24): Ketika kandidat yang lemah dikeluarkan untuk membentuk shortlist, seluruh 4 normalisasi berbasis data (data-dependent normalization) memicu rank reversal di antara kandidat yang tersisa.
- (PDF p. 9-10, 14): Fungsi aditif linier mengasumsikan laju trade-off konstan hingga titik nol dan rentan linearity trap (menyingkirkan kandidat seimbang/all-rounder demi kandidat ekstrem yang timpang).
- (PDF p. 18): Agregasi multiplikatif bersifat scale-invariant tanpa perlu normalisasi dan menangkap diminishing returns, tetapi mensyaratkan skala rasio dengan nol absolut dan menjadikan nilai nol pada satu kriteria apa pun sebagai veto total (skor akhir = 0).

## Explicit Limitations

Author statement:
- (PDF p. 18): Pendekatan multiplikatif tidak dapat digunakan secara langsung bila kriteria bukan skala rasio atau bila nilai nol pada satu kriteria tidak bermakna diskualifikasi mutlak.
- (PDF p. 21): Pada studi kasus CUG, Tofallis tidak menyelesaikan masalah missing data secara formal (memilih mengeluarkan institusi dengan missing data agar menghindari distorsi rata-rata parsial).

Analytical observation:
- Berkas lokal adalah Working Paper (bukan versi cetak INFORMS Transactions on Education 2014), tidak membahas B2B sales/ICP secara langsung, dan argumennya justru merupakan kritik ketat terhadap WSM/SAW yang wajib dijadikan pagar kehati-hatian di NexLeads, bukan justifikasi tanpa syarat atas WSM.

## Relevance to Context Ablation Study

Sangat krusial untuk Tahap 8 ICP Scoring & Ranking (WSM) pada business-logic.md: (1) memaksa penggunaan rubrik berjangkar tetap ke [0, 1] alih-alih normalisasi berbasis data sampel (min-max/z-score) guna menghindari rank reversal saat shortlist atau saat kandidat ditambah/dihapus; (2) mendokumentasikan secara jujur trade-off WSM (linearity trap & constant trade-offs) vs WPM multiplikatif (yang justru bermasalah jika Buying signals = 0 memicu veto total pada skor akhir); (3) mempertegas risiko re-normalisasi parsial saat missing data; dan (4) mempertahankan WSM murni sebagai alat bantu prioritas pra-eksperimen dengan uji sensitivitas bobot.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-tofallis-01` | `CLM-PIPE-13` | 23 | Section 10 | "The pitfall lies in the normalization step: because there is no universal agreement on how this step should be carried out, a change in the way the data is normalized can lead to different rankings and hence decision outcomes." | `author statement` |
| `ev-tofallis-02` | `CLM-PIPE-13b` | 23 | Section 10 | "If the same scoring technique is re-applied to the shortlist, a reversal of ranks can occur among the remaining candidates, leading to a change in the final decision." | `author statement` |
| `ev-tofallis-03` | `CLM-PIPE-13c` | 10 | Section 3.3 | "a simple additive value function can dismiss candidates which may be described as ‘reasonable all-rounders’, even if these may be what the decision maker would have preferred. Zeleny (1982) calls this the ‘linearity trap’." | `author statement` |
| `ev-tofallis-04` | `CLM-PIPE-13d` | 18 | Section 7 | "For re-scaling to be permissible requires that the attributes are measured on a ratio scale. Note that if a candidate has a zero score on any criterion then it automatically has a zero score on the multiplicative score function." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
