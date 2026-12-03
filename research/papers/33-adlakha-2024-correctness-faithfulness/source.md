# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 19), berbeda dari nomor halaman cetak jurnal TACL (681 sampai 699, selisih +680).

## Access Status

Full-text local PDF verified (`articles/proposal/33 - Adlakha (2024) - Evaluating Correctness and Faithfulness of Instruction-Following.pdf`)

## Total PDF Pages

19

## Abstract (verified summary or excerpt)

Model *instruction-following* seperti ChatGPT, Alpaca, Flan-T5, dan Llama-2 menghasilkan jawaban QA yang panjang dan berinformasi tambahan sehingga metrik tradisional (EM dan F1) tidak lagi andal. Penulis mengevaluasi model pada dua dimensi terpisah: (1) **correctness w.r.t. information need** (apakah jawaban memenuhi kebutuhan informasi pengguna) dan (2) **faithfulness w.r.t. provided knowledge** (apakah seluruh informasi dalam jawaban didukung atau dapat disimpulkan dari pasase pengetahuan yang diberikan, termasuk kemampuan menahan diri menjawab saat pasase tidak relevan). Berdasarkan evaluasi manusia pada 1.800 respons (1.200 correctness, 600 faithfulness), penulis mengusulkan `Recall` untuk correctness dan `K-Precision` untuk faithfulness serta menemukan adanya *trade-off* antara correctness dan faithfulness pada model besar (GPT-3.5, Llama-2).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Pembedaan formal correctness vs faithfulness; contoh One Direction/Mullingar (benar secara dunia nyata, tetapi tidak didukung pasase input).
- Section 2: Related Work (PDF pp. 2-3).
- Section 3: Experimental Setup (PDF pp. 3-4): 3 dataset QA Wikipedia (Natural Questions, HotpotQA, TopiOCQA; Table 1), 4 model (Flan-T5 11B, Alpaca 7B, GPT-3.5 turbo, Llama-2 7B chat), retriever DPR.
- Section 4: Correctness w.r.t. Information Need (PDF pp. 5-9): Metrik (EM, F1, Recall, BERTScore, BEM, GPT3.5/GPT4-Eval), human evaluation 1.200 respons (Fleiss' Kappa 76,4%, agreement 92,42%), analisis kegagalan F1 (60,81% *More Elaborate Answers*), korelasi metrik (Table 3), dan perbandingan vs FiD (Table 4).
- Section 5: Faithfulness w.r.t. Provided Knowledge (PDF pp. 9-12):
  - 5.1 Metrics: `K-Precision`, `K-F1`, `K-F1++`, `K-Precision++`, `K-BertS`, `FaithCritic`, `Q2`, `LLMCritic` (GPT-3.5 & GPT-4).
  - 5.2 Faithfulness w.r.t. Relevant Knowledge: Human evaluation 600 -> 544 respons (`fully`, `partially`, `not at all`; Fleiss' Kappa 70,57%, agreement 86,33%), korelasi metrik (Table 5).
  - 5.3-5.4 Faithfulness w.r.t. Irrelevant Knowledge (`Instr. v2`, `P_IR`, `P_G` over-abstention) & hasil skala besar (Table 6).
- Section 6: Conclusion & Limitations (PDF p. 12): Penegasan penting bahwa *low faithfulness != incorrect* karena pengetahuan parametrik, dan kerentanan *hacking* pada Recall/K-Precision.
- References (PDF pp. 12-17) & Appendices A-C (PDF pp. 17-19): Parameter generasi (Appendix A), dampak retriever (Appendix B), dan evaluasi kondisi *retrieved passages* dengan `Instr. v1` vs `Instr. v2` (Appendix C, Table 7).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): Ilustrasi konkret perbedaan correctness (benar memenuhi pertanyaan) vs partial faithfulness (fakta benar secara dunia nyata tetapi tidak terdapat di pasase input).
- Table 3 (PDF p. 8) & Table 5 (PDF p. 11): Korelasi Spearman/Kendall metrik otomatis vs penilaian manusia untuk correctness dan faithfulness (`LLMCritic GPT-4` hanya mencapai Spearman 54,99 pada faithfulness; `GPT-3.5` hanya 23,85).
- Table 6 (PDF p. 11) & Table 7 (PDF p. 19): Trade-off correctness vs faithfulness serta tingkat *over-abstention* (`P_G`) saat diinstruksikan menahan diri (`Llama-2` menolak menjawab >50% pada pasase emas).
