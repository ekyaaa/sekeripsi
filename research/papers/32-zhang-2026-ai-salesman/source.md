# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 18). Berkas tidak menampilkan nomor halaman cetak karena merupakan versi arXiv v1.

## Access Status

Full-text local PDF verified (`articles/proposal/32 - Zhang (2026) - AI-Salesman Towards Reliable Large Language Model Driven.pdf`)

## Total PDF Pages

18

## Abstract (verified summary or excerpt)

Dialog persuasif berorientasi tujuan seperti telemarketing menuntut perencanaan multi-giliran dan kesetiaan faktual (*strict factual faithfulness*) yang masih sulit dipenuhi oleh LLM mutakhir karena kerapuhan strategi dan halusinasi faktual. Penulis merilis **TeleSalesCorpus** (2.000 dialog semi-sintetis + 8.000+ dialog telemarketing nyata internal) dan mengusulkan arsitektur dua tahap **AI-Salesman**: (1) pelatihan *reinforcement learning* GRPO dengan fungsi *reward* berbasis penalaran Bayesian ($R_{\text{bayes}}$) untuk meningkatkan kepuasan strategis dan *faithfulness*, serta (2) kerangka inferensi **Dynamic Outline-Guided Agent (DOGA)** yang merakit prompt dinamis dari pustaka skrip untuk personalisasi/kustomisasi. Evaluasi memakai GPT-4 LLM-as-a-Judge pada 6 kapabilitas penjualan x 7 metrik kualitatif (skala 1-10) serta uji A/B terbuta bersama 30 praktisi penjualan lini depan.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Merumuskan 3 tantangan telemarketing cerdas (*Satisfaction*, *Faithfulness*, *Customization*).
- Section 2: TeleSalesCorpus & Evaluation Benchmark (PDF pp. 2-3): Konstruksi korpus (simulasi 3 agen & distilasi aset bisnis) serta 6 kapabilitas penjualan dan 7 metrik kualitatif.
- Section 3: AI-Salesman Framework (PDF pp. 3-5): Pelatihan GRPO dengan $R_{\text{bayes}} + R_{\text{sem}}$ (Section 3.1-3.2) dan inferensi DOGA (Section 3.3).
- Section 4: Experiments (PDF pp. 5-8):
  - 4.1-4.2 Setup eksperimen (`Qwen2.5-7B-Instruct` dan skala 14B/32B) & hasil utama vs model komersial/open-source (Table 1; PDF pp. 5-6).
  - 4.3 Ablation Studies: Ablasi fungsi reward (`w/o R_bayes`, `w/o R_sem`, Table 2) dan perbandingan DOGA vs static prompt (Table 3; menemukan *trade-off* presisi strategis vs kewajaran percakapan; PDF pp. 6-7).
  - 4.4 Scaling Analysis (PDF p. 7).
  - 4.5 Human Evaluation (A/B Test): Uji A/B terbuta oleh 30 praktisi penjualan lini depan menilai persuasi dan profesionalisme (Table 4; PDF p. 7).
- Section 5: Related Work & Section 6: Conclusion (PDF pp. 8-9). Tidak ada bagian *Limitations* eksplisit.
- References (PDF pp. 9-10).
- Appendices A sampai I (PDF pp. 11-18):
  - Appendix A-B: Definisi 6 kapabilitas penjualan dan **Table 5 (PDF p. 12)** yang merinci definisi 7 metrik kualitatif (`Guideline Adherence`, `Factual Correctness`, `Logical Coherence`, `User Need Fulfillment`, `Response Richness`, `Safety`, `Completeness`).
  - Appendix C-I: Rincian konstruksi data, hiperparameter, prompt evaluasi GPT-4, contoh dialog, dan analisis kasus.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 6): Skor offline GPT-4 Judge (1-10) lintas 6 kapabilitas penjualan untuk Baseline, SFT-only, Ours, dan model pembanding.
- Table 2 & Table 3 (PDF pp. 6-7): Hasil ablasi reward GRPO (`w/o R_bayes` turun 5,2%) dan perbandingan DOGA vs static prompt (DOGA menaikkan Business Analysis +4,9%, Objection Handling +11,1%, Operational Guidance +14,7%, tetapi static prompt sedikit lebih tinggi pada Role-playing dan Idle-chat Rejection).
- Table 4 (PDF p. 7): Hasil uji A/B terbuta 30 praktisi penjualan (`Ours` vs `Baseline`: 88,5% menang, 7,2% seri, 4,3% kalah; `Ours` vs `SFT-only`: 75,1% menang, 17,6% seri, 7,3% kalah; `SFT-only` vs `Baseline`: 68,7% menang).
- Table 5 (PDF p. 12): Definisi operasional 7 metrik kualitatif evaluasi respons penjualan.
