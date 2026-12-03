# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 23), berbeda dari nomor halaman cetak prosiding EMNLP 2026 (22456 sampai 22478, selisih +22455).

## Access Status

Full-text local PDF verified (`articles/proposal/30 - Su (2026) - Sell More Play Less Benchmarking LLM Realistic Selling Skill.pdf`)

## Total PDF Pages

23

## Abstract (verified summary or excerpt)

Penulis memperkenalkan **SalesLLM benchmark**, benchmark dwibahasa (Mandarin/ZH dan Inggris/EN) untuk mengevaluasi kapabilitas penjualan proaktif LLM secara realistis pada domain *Financial Services* dan *Consumer Goods*, dibangun dari 30.074 konfigurasi skrip sintetis yang dikurasi menjadi 1.805 skenario multi-giliran (1.000 ZH, 805 EN) dengan 5 tingkat kesulitan dan persona pelanggan terkontrol. Untuk mengatasi *role inversion* pada simulator umum seperti GPT-4o (17,44%), penulis melatih simulator pelanggan khusus **CustomerLM** (Qwen3-8B dengan SFT + DPO pada 8.000+ dialog) yang menurunkan *role inversion* menjadi 8,8%. Kerangka evaluasi ganda menggabungkan klasifikasi niat beli (`S_buy`) dan LLM judge empat sub-dimensi proses penjualan (`S_sell`), yang divalidasi oleh 8 praktisi penjualan pada 2.000 dialog terpisah (Krippendorff's alpha = 0,86; korelasi manusia-otomatis Pearson r = 0,86).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2)
- Section 2: Related Work (PDF p. 2)
- Section 3: The SalesLLM Benchmark (PDF pp. 3-6):
  - 3.1 Scenario Synthesis and Curation (30.074 skrip -> 1.805 skenario lintas 5 tier kesulitan dari `easy` sampai `adversarial`, multi-SKU, dan *long-horizon follow-up*; PDF pp. 3-4).
  - 3.2 Realistic User Simulation: CustomerLM (SFT + DPO pada Qwen3-8B; PDF p. 4).
  - 3.3 Dual-Track Evaluation Framework (`Final_Score = 0.5 * S_buy + 0.5 * S_sell`; klasifikasi niat beli RoBERTa/BERT 5 level + LLM judge 4 sub-dimensi; PDF pp. 4-6).
- Section 4: Experiments and Analysis (PDF pp. 6-10):
  - 4.1-4.2 Main Benchmark Results lintas 15 LLM + Human Group baseline (praktisi junior-menengah >=1 tahun) & analisis sensitivitas simulator GPT-4o vs CustomerLM (PDF pp. 6-7).
  - 4.3 Human Evaluation Validation (8 praktisi perusahaan, 2.000 dialog, inter-annotator agreement, within-tier agreement, per-sub-dimension validation; PDF p. 7).
  - 4.4 Diagnostic Analyses (perilaku taktik agresif yang menurunkan skor Delta = -0,34, role inversion Table 6, multi-product & long-horizon; PDF pp. 8-10).
- Section 5: Conclusion, Limitations, Ethics Statement (PDF pp. 10-11): Pembahasan eksplisit keterbatasan dinamika B2B enterprise siklus lambat (p. 10) dan pengamatan agen penjualan menghalusinasi konsesi/diskon tidak sah (pp. 10-11).
- References (PDF pp. 11-12).
- Appendices A sampai P (PDF pp. 13-23):
  - Appendix G (prompt judge), Appendix I (taktik follow-up agresif), Appendix K (antarmuka anotasi manusia), Appendix M (Table M.1-M.3 agreement & validasi sub-dimensi, p. 22), Appendix N (sensitivitas bobot alpha, p. 22), Appendix O (Judge Bias Mitigation by Construction: absolut 0-10 untuk menghilangkan *position bias*, p. 22), Appendix P (Definisi 4 sub-dimensi & Protokol Anotasi Manusia lengkap: kalibrasi, blinding, pengacakan sub-dimensi, overlap >=2 penilai, pp. 22-23).

## Tables & Figures Relevant to Thesis

- Table 2 (PDF p. 5): Perbandingan akurasi klasifikasi niat beli (`S_buy`): RoBERTa/BERT fine-tuned 93,51% ZH / 92,94% EN vs GPT-4o zero-shot 69,6% / 68,85% dan 10-shot 78,42% / 81,92%.
- Table 3 (PDF p. 7): Perbandingan skor 15 LLM pada simulator GPT-4o vs CustomerLM (menunjukkan korelasi hanya r = 0,57 ZH dan r = 0,24 EN serta perubahan peringkat leaderboard).
- Table 6 (PDF p. 9): Penurunan *role inversion* dari 17,44% (GPT-4o) ke 8,8% (CustomerLM).
- Table M.1 & Table M.3 (PDF p. 22): Reliabilitas antar-penilai manusia (Krippendorff's alpha = 0,86, ICC(2,1) = 0,82, mean pairwise Pearson r = 0,82) dan korelasi manusia-judge per sub-dimensi (r = 0,79 sampai 0,86).
- Appendix O (PDF p. 22) & Appendix P (PDF pp. 22-23): Prinsip mitigasi bias judge dengan penilaian absolut 0-10 dan protokol lengkap validasi praktisi manusia.
