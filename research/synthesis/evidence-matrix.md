# Evidence Matrix

Dokumen ini adalah otoritas kanonis untuk memetakan keputusan rancangan dan klaim penelitian ke berkas PDF fisik di `articles/proposal/`.

## Aturan Pengisian

- Kolom `article_id` mengikuti penomoran permanen pada [../../articles/proposal/article-list.md](../../articles/proposal/article-list.md).
- `pdf_page` wajib mencatat **nomor halaman fisik PDF 1-based** (dibedakan dari nomor halaman cetak jurnal/prosiding).
- `exact_quote` wajib berupa kutipan verbatim singkat yang disalin langsung dari halaman PDF tersebut dan benar-benar mendukung klaim.
- Jangan mengisi `pdf_page` atau `exact_quote` sebelum PDF fisik dibaca langsung. Jangan mengutip laporan Consensus sebagai sumber primer.
- Artikel pendukung yang belum tersedia fisik di `articles/proposal/` (ID `27`, `31`, `60`, `61`, `69`, `70`, `71`, `73`) **tidak boleh** dimasukkan sebagai bukti full-text lokal selama PDF fisiknya belum ada.

## Matriks Pemetaan Awal (Seluruh Entri `PENDING` Verifikasi Full-Text)

| claim_id | decision/claim | type | article_id | exact_pdf_filename | pdf_page | exact_quote | verification_status |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- | :---: |
| `CLM-CTX-01` | Evaluasi personalisasi teks panjang berbasis profil dan konteks pada LLM (pembanding objek & tugas) | proposed design | 04 | `04 - Kumar (2024) - LongLaMP A Benchmark for Personalized Long-form Text Generation.pdf` | | | `PENDING` |
| `CLM-CTX-02` | Kerangka dan taksonomi *context engineering* untuk penyusunan konteks LLM | proposed design | 10 | `10 - Mei (2025) - A Survey of Context Engineering for Large Language Models.pdf` | | | `PENDING` |
| `CLM-CTX-03` | Benchmark personalisasi LLM berbasis profil/riwayat (pembanding desain konteks) | proposed design | 11 | `11 - Salemi (2024) - LaMP When Large Language Models Meet Personalization.pdf` | | | `PENDING` |
| `CLM-CTX-04` | Lanskap dan klasifikasi metode personalisasi LLM sebagai konteks tinjauan pustaka | proposed design | 17 | `17 - Zhang (2025) - Personalization of Large Language Models A Survey.pdf` | | | `PENDING` |
| `CLM-NEAR-01` | Verifikasi ruang lingkup dan atribusi benchmark personalisasi LLM / pembanding terdekat (cek atribusi SDR-Arena/SDR-Bench secara langsung pada PDF) | proposed design | 55 | `55 - Srivastava (2026) - Benchmarking the Personalization Capabilities of Large Language.pdf` | | | `PENDING` |
| `CLM-NEAR-02` | Evaluasi personalisasi teks generatif menggunakan LLM (AuPEL; cek atribusi, dimensi, dan batasan terhadap evaluasi manusia) | proposed design | 78 | `78 - Wang (2023) - Automated Evaluation of Personalized Text Generation using Large.pdf` | | | `PENDING` |
| `CLM-DOM-01` | Pemanfaatan Generative AI untuk pesan pemasaran terpersonalisasi dan evaluasi terkait | proposed design | 21 | `21 - Lee (2024) - Developing Personalized Marketing Service Using Generative AI.pdf` | | | `PENDING` |
| `CLM-DOM-02` | Pengaruh *source disclosure* terhadap penilaian pesan buatan AI (justifikasi blinding dalam evaluasi) | proposed design | 22 | `22 - Lim (2024) - The effect of source disclosure on evaluation of AI-generated.pdf` | | | `PENDING` |
| `CLM-DOM-03` | Sensitivitas dan perancangan metode evaluasi manusia pada teks/dialog generatif | proposed design | 29 | `29 - Smith (2022) - Human Evaluation of Conversations is an Open Problem comparing the.pdf` | | | `PENDING` |
| `CLM-DOM-04` | Evaluasi kapabilitas penjualan LLM pada skenario realistis (pembanding domain B2B/sales) | proposed design | 30 | `30 - Su (2026) - Sell More Play Less Benchmarking LLM Realistic Selling Skill.pdf` | | | `PENDING` |
| `CLM-DOM-05` | Keandalan sistem penjualan/telemarketing berbasis LLM (pembanding domain sales & reliabilitas) | proposed design | 32 | `32 - Zhang (2026) - AI-Salesman Towards Reliable Large Language Model Driven.pdf` | | | `PENDING` |
| `CLM-FAC-01` | Pembedaan antara *correctness* (dukungan faktual) dan *faithfulness* (kesetiaan terhadap konteks yang diberikan) | proposed design | 33 | `33 - Adlakha (2024) - Evaluating Correctness and Faithfulness of Instruction-Following.pdf` | | | `PENDING` |
| `CLM-FAC-02` | Evaluasi faktualitas LLM pada skenario dunia nyata / *in-the-wild* | proposed design | 35 | `35 - Bayat (2025) - FactBench A Dynamic Benchmark for In-the-Wild Language Model.pdf` | | | `PENDING` |
| `CLM-FAC-03` | Adaptasi prinsip dekomposisi klaim atomik dan presisi faktual (FActScore) | proposed design | 43 | `43 - Min (2023) - FActScore Fine-grained Atomic Evaluation of Factual Precision in.pdf` | | | `PENDING` |
| `CLM-FAC-04` | Adaptasi prinsip pemisahan klaim terverifikasi dari non-klaim (VeriScore) | proposed design | 44 | `44 - Song (2024) - VeriScore Evaluating the factuality of verifiable claims in.pdf` | | | `PENDING` |
| `CLM-FAC-05` | Sensitivitas dan validasi metode dekomposisi klaim atomik | proposed design | 47 | `47 - Wanner (2024) - A Closer Look at Claim Decomposition.pdf` | | | `PENDING` |
| `CLM-FAC-06` | Kerangka pengukuran atribusi (*attributable to identified sources*) untuk verifikasi dukungan bukti | proposed design | 54 | `54 - Rashkin (2023) - Measuring Attribution in Natural Language Generation Models.pdf` | | | `PENDING` |
| `CLM-STAT-01` | Dasar pemodelan regresi ordinal untuk data rating skala Likert | proposed design | 62 | `62 - Bürkner (2019) - Ordinal Regression Models in Psychology A Tutorial.pdf` | | | `PENDING` |
| `CLM-STAT-02` | Interpretasi parameter, simulasi data, dan power analysis untuk model regresi ordinal | proposed design | 64 | `64 - Gambarota (2024) - Ordinal regression models made easy A tutorial on parameter.pdf` | | | `PENDING` |
| `CLM-STAT-03` | Risiko memperlakukan rating ordinal evaluasi manusia NLP sebagai data interval dan dampaknya pada statistical power | proposed design | 66 | `66 - Howcroft (2021) - What happens if you treat ordinal ratings as interval data Human.pdf` | | | `PENDING` |
| `CLM-STAT-04` | Masalah inferensial penggunaan model metrik pada data ordinal | proposed design | 68 | `68 - Liddell (2018) - Analyzing ordinal data with metric models What could possibly go wrong.pdf` | | | `PENDING` |
| `CLM-STAT-05` | Penerapan Cumulative Link Mixed Models (CLMM) untuk data rating berulang lintas item dan penilai | proposed design | 76 | `76 - Taylor (2022) - Rating norms should be calculated from cumulative link mixed.pdf` | | | `PENDING` |
| `CLM-STAT-06` | Pemilihan dan pelaporan metrik agreement serta reliabilitas data ordinal multi-observer | proposed design | 77 | `77 - Vanbelle (2024) - A comprehensive guide to study the agreement and reliability of.pdf` | | | `PENDING` |
