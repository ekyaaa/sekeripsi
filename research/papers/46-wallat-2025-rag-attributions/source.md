# Paper Source Notes

## Access Status

Full-text local PDF verified (versi arXiv v1, 23 Dec 2024)

## Total PDF Pages

19 (halaman fisik PDF 1-19)

## Abstract (verified summary or excerpt)

Memisahkan konsep *citation correctness* (apakah dokumen tersitasi mendukung pernyataan) dari *citation faithfulness* (apakah LLM secara kausal mengandalkan dokumen tersitasi alih-alih melakukan *post-rationalization* dari memori parametrik). Melalui eksperimen pada model *RAG-optimized* Command-R+ (104B) pada NaturalQuestions, ditemukan hingga 57% sitasi tidak *faithful* karena *post-rationalization*.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF pp. 1-2): Perbedaan *citation correctness* vs *citation faithfulness* dan risiko *post-rationalization*.
- Section 2 Background & Attribution Generation Methods (PDF pp. 3-5): Klasifikasi GTR (post-hoc), RTG (post-hoc), RTG (direct), dan Verifiable RTG (Figure 2 p. 4); penjelasan mengapa atribusi post-hoc tidak *faithful* secara desain.
- Section 3-4 Formalization & Necessary Conditions (PDF pp. 5-10): Definisi formal *attribution* dan *citation faithfulness* serta dua syarat perlu uji kausal/kontrafaktual (p. 10).
- Section 5 Post-Rationalization Experiment (PDF pp. 10-12): Eksperimen Command-R+ (104B) pada 1.444 pertanyaan NaturalQuestions + KILT Wikipedia dump (BM25 -> ColBERT v2 top-5), menunjukkan proporsi *post-rationalization* hingga 57%.
- Section 6-7 Discussion, Outlook & Conclusion (PDF pp. 12-13): Anjuran desain kontrafaktual yang ketat dan implikasi bagi peninjau manusia bahwa keluaran LLM tidak dapat diasumsikan *faithful* secara bawaan.
- References (PDF pp. 13-19).

## Tables & Figures Relevant to Thesis

- Figure 2 (PDF p. 4): Spektrum empat arsitektur atribusi berdasarkan tingkat kerentanan terhadap perilaku tidak *faithful* dan *post-rationalization*.
- Section 5 Results (PDF pp. 10-11): Bukti empiris *post-rationalization* hingga 57% pada Command-R+ dengan penyisipan dokumen pengganggu/tidak relevan.
