# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 23), berkorespondensi dengan halaman cetak prosiding ACL `7370` sampai `7392`.

## Access Status

Full-text local PDF verified (`articles/proposal/11 - Salemi (2024) - LaMP When Large Language Models Meet Personalization.pdf`)

## Total PDF Pages

23

## Abstract (verified summary or excerpt)

Penulis memperkenalkan **LaMP** (*Language Model Personalization*), benchmark untuk melatih dan mengevaluasi LLM dalam menghasilkan keluaran terpersonalisasi yang terdiri atas 7 tugas (3 klasifikasi teks dan 4 generasi teks pendek) berbasis profil pengguna berisi banyak entri historis. Penulis mengusulkan dua pendekatan augmentasi berbasis retrieval (In-Prompt Augmentation / IPA dan Fusion-in-Decoder / FiD) serta menguji retriever berbasis term matching (BM25), semantik (Contriever), dan berbasis waktu (Recency) pada model fine-tuned dan zero-shot.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1 Introduction (PDF pp. 1-2 / cetak 7370-7371): Kontras benchmark "one-size-fits-all" (GLUE, SuperGLUE, KILT, GEM) vs personalisasi LLM; ringkasan 7 tugas, 2 split, dan 2 metode RAG.
- Section 2: The LaMP Benchmark (PDF pp. 2-4 / cetak 7371-7373):
  - Problem Formulation & Overview (PDF p. 2)
  - 2.1 Tasks Definitions (PDF pp. 2-4): LaMP-1 s.d. LaMP-7.
  - 2.2 Data Splits (PDF p. 4): User-based (`LaMP-iU`) dan Time-based (`LaMP-iT`).
  - 2.3 Evaluation (PDF p. 4): Accuracy, F1, MAE/RMSE, ROUGE-1/ROUGE-L.
- Section 3: Retrieval Augmentation for Personalizing LLMs (PDF pp. 4-5 / cetak 7373-7374): Alasan menghindari per-user fine-tuning; komponen `phi_q`, `R`, `phi_p`; IPA vs FiD; pilihan retriever (BM25, Contriever, Recency, Random).
- Section 4: Experiments (PDF pp. 5-8 / cetak 7374-7377):
  - 4.1 Experimental Setup (PDF p. 5): FlanT5-base (fine-tuned), FlanT5-XXL dan GPT-3.5-turbo (zero-shot); max input 512 / output 128 token; beam size 4; single run.
  - 4.2 Fine-Tuning Retrieval Augmented LMs (PDF pp. 5-7, Table 2, Table 3, Fig. 2)
  - 4.3 Zero-Shot Personalized Results for LLMs (PDF pp. 7-8, Table 4)
- Section 5: Research Problems Enabled by LaMP (PDF p. 8 / cetak 7377): Prompting, Evaluation of Personalized Text Generation, Learning to Retrieve.
- Section 6: Related Work & Section 7: Conclusion (PDF pp. 8-9 / cetak 7377-7378).
- Limitations (PDF pp. 9-10 / cetak 7378-7379): Task definitions, Leakage to LLM pretraining data (alasan inklusi Avocado privat), Evaluating personalized generation (kesulitan evaluasi teks panjang dan ketergantungan pada human judgment), Privacy and personalization.
- References (PDF pp. 10-15 / cetak 7379-7384).
- Appendix A-G (PDF pp. 15-23 / cetak 7384-7392): Detail konstruksi dataset dan split, templat prompt (Fig. 3, Table 5), pemangkasan panjang prompt `L_bar = 256` pada bagian non-templat (p. 19-20), hasil validasi, baseline non-personalized tambahan (SVM, BERT, BART), lisensi, dan pengungkapan bantuan ChatGPT untuk parafrasa penulisan makalah.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 3): Statistik 7 tugas x 2 split (perhatikan Output Length tugas generasi sangat pendek: 7,34-16,96 kata).
- Figure 1 (PDF p. 4): Alur retrieval-augmented personalization (`phi_q`, `R`, `phi_p`).
- Table 2 & Table 3 (PDF pp. 6-7): Hasil fine-tuned FlanT5-base pada user-based dan time-based separation (No-Retrieval, Random all-users, Random user-profile, BM25, Contriever, Recency, Tuned IPA, Tuned FiD).
- Figure 2 (PDF p. 6): Pengaruh jumlah item profil `k` terhadap performa (beberapa tugas turun saat `k` terlalu besar).
- Table 4 (PDF p. 8): Hasil zero-shot FlanT5-XXL dan GPT-3.5 (menunjukkan perbaikan di semua tugas kecuali LaMP-7 Tweet Paraphrasing).
- Table 5 (PDF p. 19): Templat PPEP dan AIP untuk 7 tugas.
