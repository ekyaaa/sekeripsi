# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 15).

## Access Status

Full-text local PDF verified (`articles/proposal/78 - Wang (2023) - Automated Evaluation of Personalized Text Generation using Large.pdf`)

## Total PDF Pages

15

## Abstract (verified summary or excerpt)

Penulis mengusulkan **AuPEL**, kerangka evaluasi otomatis berbasis LLM tanpa referensi manusia untuk mengevaluasi generasi teks terpersonalisasi pada tiga dimensi semantik terpisah: *personalization*, *quality*, dan *relevance*. Validasi melalui eksperimen terkontrol membandingkan LLM evaluator terhadap anotator manusia terlatih dan metrik kemiripan leksikal (BLEU, ROUGE), menguji akurasi (kesesuaian terhadap *assumed truth*), konsistensi, dan sensitivitas. Penulis melaporkan AuPEL lebih akurat, konsisten, dan sensitif dibanding metrik tradisional maupun penilai manusia yang bukan target pengguna asli.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1 Introduction (PDF pp. 1-2): Motivasi keterbatasan BLEU/ROUGE dan biaya anotasi manusia; perumusan personalisasi sebagai *author attribution*; klaim kontribusi.
- Section 2: Related Work (PDF pp. 2-3): Personalized text generation, evaluation metrics, LLMs as evaluator.
- Section 3: Methodology (PDF pp. 3-4):
  - 3.1 Automated Evaluation of Personalized Text Generation (PDF p. 3): Formulasi `X_hat_t = G(U_t, Q)`.
  - 3.2 Multi-faceted Evaluation (PDF p. 3): Definisi formal `Quality`, `Relevance`, dan `Personalization`.
  - 3.3 Author Attribution as a Proxy for Personalization Evaluation (PDF pp. 3-4): Transformasi personalisasi menjadi fungsi atribusi penulis `AA(X, t)`.
  - 3.4 LLM as Evaluator (PDF p. 4): Evaluasi pairwise A/B dengan prompt terpisah per dimensi, pengulangan genap (40 kali, urutan dibalik 20/20), dan konversi ke Elo rating dengan bootstrap.
- Section 4: Experimental Setup (PDF pp. 4-5): 4.1 Datasets (Table 1: 4 kategori Amazon reviews, Reddit, Avocado email), 4.2 Generators (T5 Base/Large/XL/XXL fine-tuned + PaLM 2-IT-S) & Evaluators (PaLM 2-IT-L default, PaLM 2-IT-S, Human, BLEU, ROUGE-1/2/L), 4.3 Human Evaluators (2 penilai terlatih per pasang pada 250 test cases/dataset).
- Section 5: Evaluate the Evaluators (PDF pp. 5-9):
  - 5.1 Accuracy / Agreement with Assumed Truth `GOLD > XXL > XL` (PDF pp. 5-6, Fig. 1)
  - 5.2 Consistency and Sensitivity (PDF pp. 6-7, Fig. 2)
  - 5.3 Generator-level Evaluations (PDF pp. 7-8, Table 2 & Table 3)
  - 5.4 Ablation Study (PDF pp. 7-8, Table 4): **Swap-context ablation** (`U_t -> U_t'` dan `Q -> Q'`).
  - 5.5 Emerging Ability of LLM Evaluators (PDF pp. 8-9, Fig. 3): PaLM 2-IT-L vs PaLM 2-IT-S.
- Section 6: Conclusion and Discussion (PDF p. 9): Catatan penting bahwa hasil bukan bukti "superhuman performance" dan pengecualian eksplisit terhadap *hallucination checks*.
- References (PDF pp. 9-10).
- Appendix A (PDF pp. 11-15): A.1 Elo formula, A.2 Dataset filtering & 85/5/10 user split, A.3 Generation prompts (Table 5), A.4 Traditional NLG metrics (Table 6), A.5 Sensitivity (Fig. 4-5), A.6 Elo 95% CI (Fig. 6), A.7 Pairwise T5 tables (Tables 10-15), A.8 PaLM 2-IT-S vs Human (Table 7), A.9 Per-dataset swap-context ablation (Tables 8-9), Table 16 qualitative evaluator explanations.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 4): Statistik 6 dataset (panjang rata-rata 91-126 kata; Avocado email 111 kata, 16.886 train / 211 val / 856 test).
- Figure 1 (PDF p. 5): Akurasi kesesuaian terhadap *assumed truth* (GOLD > XXL > XL) lintas dimensi dan dataset.
- Figure 2 (PDF p. 7) & Figure 4 (PDF p. 12): Kurva konsistensi dan sensitivitas terhadap ukuran sampel N.
- Table 2 (PDF p. 8): Peringkat Elo AuPEL vs BLEU/ROUGE untuk T5 Base sampai XXL.
- Table 4 (PDF p. 8), Table 8 & Table 9 (PDF p. 13): Hasil **swap-context ablation** agregat dan per dataset (menunjukkan kebocoran gaya penulis dari immediate context `Q` ke dimensi Personalization).
- Figure 3 (PDF p. 8): Perbandingan evaluator PaLM 2-IT-L vs PaLM 2-IT-S (lonjakan tie rate >30% pada Personalization untuk evaluator lebih kecil).
- Table 7 (PDF p. 13): PaLM 2-S-IT vs Human (Quality win 75,5%, tetapi Personalization hanya 8,6% dan Relevance 28,3%).
