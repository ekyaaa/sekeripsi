# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 25), berbeda dari nomor halaman cetak prosiding EMNLP 2023 (12076 sampai 12100, selisih +12075).

## Access Status

Full-text local PDF verified (`articles/proposal/43 - Min (2023) - FActScore Fine-grained Atomic Evaluation of Factual Precision in.pdf`)

## Total PDF Pages

25

## Abstract (verified summary or excerpt)

Evaluasi faktualitas teks panjang buatan LLM sulit karena satu teks (bahkan satu kalimat tunggal) sering mencampurkan informasi yang didukung dan tidak didukung, serta anotasi manusia mahal. Penulis memperkenalkan **FActScore** (*Factual precision in Atomicity Score*), metrik yang memecah generasi teks menjadi serangkaian *atomic facts* (kalimat pendek berisi satu potongan informasi) dan menghitung persentase fakta atomik yang didukung oleh sumber pengetahuan tepercaya (`C`, di sini Wikipedia bahasa Inggris). Evaluasi manusia pada biografi 183 tokoh menunjukkan FActScore InstructGPT 42,5%, ChatGPT 58,3%, dan PerplexityAI 71,5%. Penulis juga mengembangkan estimator otomatis berbasis retrieval + LLM (`Retrieve->LM + NP`) dengan *error rate* < 2% pada agregasi sistem, lalu mengevaluasi 6.500 generasi dari 13 subjek.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Motivasi fakta atomik (rerata 4,4 fakta/kalimat pada ChatGPT, 40% kalimat campuran benar-salah).
- Section 2: Related Work (PDF pp. 2-3).
- Section 3: FActScore: Evaluating Factual Precision of Long-form Text Generation (PDF pp. 3-6):
  - 3.1 Definition (PDF p. 3, rumus terverifikasi visual): Dua ide kunci (*atomic fact* & dukungan relatif terhadap sumber `C`), rumus `f(y)` dan `FActScore(M)`, 3 asumsi eksplisit, serta pernyataan bahwa FActScore tidak mengukur recall.
  - 3.2-3.4 Studied LMs, Data Collection (183 entitas Wikidata, 3 langkah, anotator Upwork $4/generasi, agreement 88-96%), Results (Table 1, Figure 2 penurunan akurasi pada entitas langka dan bagian akhir teks, Table 2 kategori error PerplexityAI).
- Section 4: Estimating FActScore for Automatic Evaluation (PDF pp. 6-9): 4 varian estimator (`No-context LM`, `Retrieve->LM`, `NP`, `Retrieve->LM + NP`), evaluasi Error Rate (Table 3), dan evaluasi 12 LLM + Human pada 500 entitas (Table 4-5, Figure 3).
- Section 5: Conclusion, Future Work, & Limitations (PDF pp. 9-10): Batas cakupan (tidak berlaku untuk fakta bernuansa/debatable atau sumber saling bertentangan), keterbatasan estimator, dan ketiadaan *factual recall* / penalti abstensi.
- References (PDF pp. 10-14).
- Appendices A-C (PDF pp. 15-25): A.2 revisi manusia atas dekomposisi InstructGPT (18% split, 34% merge, p. 15), A.4 contoh `Supported`/`Not-supported`/`Irrelevant` (Table 7), A.5 analisis ketidaksepakatan (70% *inherent debatability*, Table 8) & cakupan Wikipedia (10% fakta tidak didukung di Wikipedia ternyata didukung di web, p. 16), B.2 `F1_MICRO` vs `ER` (Figure 4, p. 17), B.3 ablasi TF vs QA prompting & kategori error ChatGPT (70% ketiadaan bukti langsung, Table 13, p. 19), B.5 uji skala kecil abstrak NLP (ER 7,41), C eksperimen penyuntingan, serta Table 15 prompt dekomposisi lengkap (p. 23).

## Tables & Figures Relevant to Thesis

- Section 3.1 Definition (PDF p. 3, terverifikasi visual): Rumus resmi `f(y) = (1/|A_y|) sum_{a in A_y} I[a is supported by C]` dan `FActScore(M) = E_{x in X}[f(M_x) | M_x responds]`.
- Table 1 (PDF p. 4): Statistik respons, `% responding`, `# facts/response`, `Supported`, `Not-supported`, `Irrelevant`, `Abstains`, dan FActScore (42,5%, 58,3%, 71,5%).
- Table 2 (PDF p. 5) & Table 8 (PDF p. 16): Taksonomi error presisi (kontradiksi satu kalimat, kontradiksi tingkat halaman, subjektif, konflik sumber) dan penyebab ketidaksepakatan anotator.
- Appendix A.5 (PDF p. 16): Uji cakupan sumber (3 dari 30 = 10% fakta langka yang `Not-supported` di Wikipedia ternyata didukung di web).
- Appendix B.2 Figure 4 (PDF p. 17) & Table 13 (PDF p. 19): Perbedaan error tingkat sistem (`ER`) vs tingkat klaim individual (`F1_MICRO`) dan bias *overestimation* ChatGPT.
