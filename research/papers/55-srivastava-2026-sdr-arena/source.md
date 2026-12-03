# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)**. Pada berkas ini, nomor halaman cetak bagian bawah halaman sejajar dengan halaman fisik 1 sampai 17.

## Access Status

Full-text local PDF verified (`articles/proposal/55 - Srivastava (2026) - Benchmarking the Personalization Capabilities of Large Language.pdf`)

## Total PDF Pages

17

## Abstract (verified summary or excerpt)

Penulis memformalkan personalisasi sebagai masalah komunikasi dua pihak (*two-party problem*) antara pengirim (*sender*) dan penerima (*receiver*) dengan tujuan independen, berbeda dari benchmark personalisasi LLM satu pihak (*one-party*). Penulis memperkenalkan **SDR-Arena** dan korpus publik **SDR-Bench** (50.000 *customer success stories* dari 3.500 perusahaan lintas 22 industri) untuk menguji apakah agen LLM dapat merekonstruksi argumen (*pitch points*) yang secara historis memenangkan transaksi menggunakan informasi pra-kejadian saja, dinilai dengan metrik *Weighted Coverage Score* (WCS). Model terbaik (Claude Sonnet 4.6) mencapai 55,8% WCS, menunjukkan *personalization plateau* yang tidak teratasi oleh agen *deep-research*; studi ablasi add-one-in menunjukkan hambatan utama berada pada pencarian/formulasi kueri (*retrieval*), bukan penalaran (*reasoning*), dan dua studi lapangan dengan SDR profesional mendukung validitas metrik (48,2% pitch dinilai siap pakai tanpa revisi; korelasi terhadap strategi pakar r = 0,816).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract (PDF p. 1): Formulasi two-party personalization, SDR-Arena, SDR-Bench, temuan utama.
- Section 1: Introduction & Related Work (PDF pp. 1-3): Kontras one-party (LaMP, PersonaConvBench, PersonaLens, PersoBench) vs two-party sales outreach; daftar 4 kontribusi utama.
- Section 2: Problem Formulation (PDF pp. 3-6):
  - 2.1 Sales Development Lifecycle (PDF pp. 3-4)
  - 2.2 The Prediction Task (PDF p. 4): Tuple `(S, C, P, t)` dan output himpunan pitch points `O_hat`.
  - 2.3 Measuring Personalization through Content Coverage (PDF pp. 4-5): Landasan ELM (*content, not style*), ekstraksi ground-truth nuggets `V*` via GPT-4o, LLM Coverage Judge skala 0-5, rumus WCS, argumen WCS sebagai lower bound.
  - 2.4 SDR-Arena: The Evaluation Environment (PDF pp. 5-6): Historical Internet Simulator `W_t` berbasis Bright Data SERP API dengan batas tanggal ketat; 3 konfigurasi agen (Closed book / Direct, LLMs + Web Search, Deep Research Agents).
- Section 3: Dataset Construction (PDF p. 6): SDR-Bench (50.000 success stories), Private Enterprise Dataset (Fortune-100 Tech dan mid-sized Healthcare), serta Human Personalization Strategies.
- Section 4: Results & Analysis (PDF pp. 6-10):
  - 4.1 Discussion of Empirical Findings (PDF p. 7)
  - 4.2 The Bottleneck Is Retrieval, Not Reasoning (PDF p. 8): Ablasi Direct vs Search, probe memorisasi pre-2024 vs post-2024, dan eksperimen *expert-guided research reports* (`+ Customer`, `+ Seller`, `+ Product`, `+ All`).
  - 4.3 The Plateau Persists in a Discriminative Task (PDF p. 9): Tugas forced-choice N=5 email.
  - 4.4 Token Usage, Cost, and Performance (PDF p. 9)
  - 4.5 Human Alignment and Validation (PDF pp. 9-10): Validasi Coverage Judge vs 3 anotator manusia dan dua studi lapangan bersama 12 SDR senior.
- Section 5: Conclusion, Limitations, and 5.1 Ethical Considerations (PDF p. 10).
- References (PDF pp. 11-13).
- Appendix A: Replication Details (PDF pp. 13-16): A.1 SDR-Bench curation (Table 5), A.2 Enterprise email processing (Table 6) & 10-strategy personalization taxonomy (A.2.2), A.3 Human validation of pitch-point extraction (Table 7), A.4 Prompt Library (Box 1 Judge Prompt, Box 2 Generation Prompt, Box 3 Extraction Prompt).
- Appendix B: Supplementary Results and Analysis (PDF pp. 16-17): B.1 Token usage & cost (Table 8), B.2 Bootstrap 95% CI (Table 9), B.3 Industry distribution (Fig. 8), Qualitative Example (Fig. 7).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): Ringkasan arsitektur SDR-Arena (sales artifacts -> pitch point extraction -> Coverage Judge 0-5).
- Figure 2 (PDF p. 4): Sales Journey dari prospecting ke email, sales call, dan customer success story (memperlihatkan contoh event-based, industry-based, geography-based personalization).
- Figure 3 (PDF p. 7): Distribusi 10 strategi personalisasi pada 34.000 email enterprise nyata (Industry 25,2%, Lead persona 16,4%, Lead activity 13,7%, Relationship 13,4%, Firmographics 13,1%, None 6,1%, Event 5,6%, Technology 5,5%, Geography 0,7%, Buying-group activity 0,2%).
- Table 1 & Table 2 (PDF p. 7): WCS seluruh 8 konfigurasi (+Search) dan 6 konfigurasi Direct pada SDR-Bench dan Private Enterprise Dataset.
- Table 3 (PDF p. 8): Hasil ablasi add-one-in *expert-guided research reports* (`+ Customer`, `+ Seller`, `+ Product`, `+ All`) untuk Qwen-2.5-72B dan Claude Sonnet 4.6 (Direct & +Search, rata-rata 3 run).
- Table 4 (PDF p. 9): Akurasi diskriminatif N=5 vs WCS (Spearman rho = 0,97 email, 0,84 story).
- Table 7 (PDF p. 14): Validasi manusia ekstraksi pitch points GPT-4o (30 stories: TP 138, FP 11, FN 3, Precision 0,92, Recall 0,97, F1 0,95).
- Box 1, Box 2, Box 3 (PDF pp. 14-16): Prompt lengkap evaluasi judge, generasi 3 pitch points, dan ekstraksi ground-truth.
- Table 8 & Table 9 (PDF p. 16): Konsumsi token, biaya API per kueri, dan 95% bootstrap CI WCS (1.000 resamples).
