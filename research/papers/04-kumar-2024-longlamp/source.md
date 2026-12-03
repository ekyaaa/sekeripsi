# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 24).

## Access Status

Full-text local PDF verified (`articles/proposal/04 - Kumar (2024) - LongLaMP A Benchmark for Personalized Long-form Text Generation.pdf`)

## Total PDF Pages

24

## Abstract (verified summary or excerpt)

Penulis merumuskan masalah generasi teks panjang terpersonalisasi (*personalized long-text generation*) yang melampaui tugas teks sangat pendek (seperti subjek email atau judul). Penulis memperkenalkan benchmark **LongLaMP** berisi 4 tugas generasi teks panjang pada dua skema split (User dan Temporal) dan mengevaluasi kerangka Retrieval-Augmented Generation (RAG) pada pengaturan zero-shot dan fine-tuned, melaporkan peningkatan 5,7% hingga 128% dibanding baseline non-personalized (rata-rata peningkatan ROUGE-1 30,21% dan ROUGE-L 47,5% pada Conclusion p. 8).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1 Introduction (PDF pp. 1-2): Motivasi peralihan dari teks pendek ke teks panjang; ringkasan 4 tugas LongLaMP, 2 setting (User & Temporal), dan kerangka RAG.
- Section 2: LongLaMP Benchmark (PDF pp. 2-4):
  - 2.1 Problem Formulation (PDF pp. 2-3): `(x, y, P_u)` untuk memaksimalkan kemiripan output `y_bar` terhadap teks target `y` milik pengguna `u`.
  - 2.2 The LongLaMP Benchmark (PDF p. 3): Definisi LongLaMP-1 (Email Completion), LongLaMP-2 (Abstract Generation), LongLaMP-3 (Review Writing), LongLaMP-4 (Topic Writing).
  - 2.3 Dataset Splits and Evaluation (PDF pp. 3-4): User Setting (cold start, tanpa overlap user), Temporal Setting (kronologis; kecuali Topic Writing acak karena tanpa timestamp), dan metrik ROUGE-1, ROUGE-L, METEOR.
- Section 3: Framework (PDF p. 4): Pipeline RAG 4 komponen (`phi_q`, retriever `R` [BM25 / Contriever], `phi_p`, dan `LLM`).
- Section 4: Experiments (PDF pp. 4-8):
  - 4.1 Experimental Setup (PDF pp. 4-5): Zero-shot GPT-3.5-turbo (`2023-07-01-preview`) dan Llama-2-7b-chat-hf; fine-tuned FlanT5-base (single run).
  - 4.2 Zero-shot Results (PDF pp. 5-7, Table 2 & Table 3)
  - 4.3 Fine-tuning Results (PDF pp. 6-8, Table 4)
  - 4.4 Hyperparameter Sensitivity (PDF p. 8, Fig. 2): Dampak variasi `k` (jumlah item profil yang diambil), plus pembanding Non-Personalized Random, Personalized Untuned, dan Recency.
- Section 5: Related Work (PDF p. 8).
- Section 6: Conclusion (PDF pp. 8-9).
- Section 7: Limitations & Section 8: Ethics Statement (PDF p. 9): Mitigasi pre-training exposure via Avocado email privat, keterbatasan metrik standar, dan risiko privasi fine-tuning.
- References (PDF pp. 9-11).
- Appendix A: Benchmark Details (PDF pp. 11-18): Kurasi data per tugas, Table 5 perbedaan 4 tugas, contoh sintetis/sampel Fig. 3-9.
- Appendix B-C: Prompt templates (PDF pp. 18-19, Table 6 PPEP & AIP; pemotongan 750 kata untuk abstrak dan 100 kata review untuk Llama-7B) & hyperparameters (temp 0,6 GPT-3.5; temp 0,8 & top_p 0,95 Llama-7B).
- Appendix D-E: Validation tables, persentase gain, dan eksperimen tambahan (Recency, Non-Personalized Random, Personalized Untuned; PDF pp. 19-24).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 1): Arsitektur RAG personalisasi (`user documents + user attributes -> retrieval -> prompt -> LLM`).
- Table 1 (PDF p. 5): Statistik panjang input, panjang output, context length, dan profile size untuk 4 tugas x 2 setting (mis. Email Completion output rata-rata 92,59-92,80 kata; Review 296-305 kata).
- Figure 2 (PDF p. 5) & Section 4.4 (PDF p. 8): Kurva sensitivitas jumlah item profil `k` (menunjukkan *diminishing returns* dan penurunan performa saat `k` terlalu besar).
- Table 2, 3, 4 (PDF pp. 5-6): Hasil zero-shot (LLaMA2, GPT-3.5) dan fine-tuned (FlanT5-base) lintas retriever BM25 vs Contriever dan `k=1,2,4`.
- Table 5 (PDF p. 18): Perbandingan karakteristik tugas (Audience, Purpose, Style, Content, Credibility/Trust, Length, Structure).
- Table 6 (PDF p. 19): Templat PPEP dan AIP yang dipakai untuk menyusun prompt dengan profil pengguna.
