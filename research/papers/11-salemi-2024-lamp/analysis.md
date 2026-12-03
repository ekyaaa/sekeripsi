# Paper Analysis

## Research Problem & Objective

Benchmark NLP utama umumnya menerapkan paradigma "one-size-fits-all" yang tidak mengukur adaptasi model terhadap kebutuhan pengguna spesifik. LaMP bertujuan menyediakan benchmark komprehensif lintas 7 tugas (klasifikasi dan generasi teks pendek) serta menguji solusi augmentasi berbasis retrieval (IPA dan FiD) agar LLM dapat dipersonalisasi melalui konteks input tanpa harus melakukan fine-tuning terpisah untuk setiap pengguna.

## Methodology & Experimental Setup

- **Formulasi profil/konteks**: Profil pengguna `P_u = {(x_u1, y_u1), ..., (x_um, y_um)}` berupa pasangan input-output historis milik pengguna yang sama (one-party personalization).
- **Retrieval & integrasi konteks (PDF pp. 4-5, 19-20)**:
  - Query `q = phi_q(x_i)` diambil langsung dari input target; retriever `R(q, P_u, k)` memilih top-`k` entri profil memakai BM25, Contriever, Recency (hanya pada split temporal), atau Random.
  - Dua strategi integrasi: **In-Prompt Augmentation (IPA)** (menggabungkan entri profil ke dalam prompt lewat PPEP/AIP, dengan pemangkasan bagian non-templat agar total <= 256 token) dan **Fusion-in-Decoder (FiD)** (`k=16`, hanya untuk model encoder-decoder fine-tuned).
- **Model & baseline (PDF pp. 5-8, 20)**: Fine-tuned `FlanT5-base` (250M), zero-shot `FlanT5-XXL` (11B) dan `GPT-3.5-turbo` (tidak dijalankan di LaMP-6 Avocado demi privasi/NDA); baseline non-personalized meliputi No-Retrieval, Random item dari semua profil pengguna, serta SVM/BERT/BART di Appendix E. Seluruh hasil berbasis single run (PDF p. 5).
- **Kendali kebocoran data yang dilaporkan (PDF pp. 3-4, 10, 15-18)**:
  1. *User-based separation* (`LaMP-iU`): tidak ada pengguna yang muncul di lebih dari satu split (cold-start).
  2. *Time-based separation* (`LaMP-iT`): pengurutan kronologis item tiap pengguna agar profil selalu berasal dari waktu sebelum sampel train/val/test.
  3. *Pre-training leakage control*: penulis secara eksplisit memperingatkan bahwa sebagian besar dataset publik (tweet, artikel, review) mungkin sudah dilihat LLM saat pre-training, sehingga menyertakan dataset email privat **Avocado** (LaMP-6) yang tidak tersedia di web publik.

## Dataset / Domain / Sample Size

Tujuh tugas berbahasa Inggris pada dua split (Table 1, PDF p. 3):
- Klasifikasi: (1) Citation Identification (biner, Citation Network V14; test 2.500U/1.500T), (2) Movie Tagging (15 tag, MovieLens+MovieDB; test 870U/1.557T), (3) Product Rating (ordinal 1-5 bintang, Amazon Reviews; test 2.500U/2.500T).
- Generasi teks pendek (rata-rata output hanya **7,3 sampai 17,0 kata**): (4) News Headline (HuffPost; ~10 kata), (5) Scholarly Title (Citation Network V14; ~9,3-9,7 kata), (6) Email Subject (Avocado; ~7,3 kata), (7) Tweet Paraphrasing (Sentiment140; ~17 kata).

## Evaluation Metrics & Statistical Methods

- Klasifikasi: Accuracy (LaMP-1), Accuracy & F1 (LaMP-2), MAE & RMSE (LaMP-3; catatan: skor ordinal 1-5 diperlakukan dengan MAE/RMSE metrik).
- Generasi: Hanya `ROUGE-1` dan `ROUGE-L` (PDF p. 4).
- Statistik: Perbandingan nilai metrik dari single run dan rata-rata peningkatan relatif lintas benchmark; tanpa evaluasi manusia, tanpa uji signifikansi statistik formal, dan tanpa audit faktualitas/faithfulness.

## Key Findings (Author Statement Only)

- (PDF p. 2, p. 9): Personalisasi berbasis retrieval menghasilkan peningkatan relatif rata-rata **23,5%** dengan fine-tuning (`FlanT5-base`) dan **12,2%** pada zero-shot LLM (`FlanT5-XXL`) lintas tugas LaMP.
- (PDF p. 6, Table 2 & Table 3): Sekadar memasukkan informasi acak dari profil pengguna tidak cukup; memilih entri yang paling relevan (BM25/Contriever) atau terbaru (Recency) secara konsisten mengungguli pemilih acak di seluruh dataset, tanpa satu pemenang tunggal di semua tugas.
- (PDF p. 7, Fig. 2): Menambah jumlah item `k` umumnya meningkatkan performa, tetapi beberapa tugas mengalami penurunan saat `k` membesar karena batas panjang konteks.
- (PDF p. 7): Pada fine-tuning, `FiD` mengungguli `IPA` pada hampir semua tugas klasifikasi (kecuali LaMP-1T), sedangkan `IPA` mengungguli `FiD` pada seluruh tugas generasi teks.
- (PDF p. 8, Table 4): Pada zero-shot, profil pengguna meningkatkan seluruh tugas kecuali LaMP-7 (Tweet Paraphrasing), di mana performa justru sedikit menurun (mis. FlanT5-XXL ROUGE-1: 0,453 -> 0,448 pada user split).

## Explicit Limitations

Author statement:
- (PDF p. 8, Section 5): Metrik generasi teks yang umum dipakai (ROUGE, BLEU, METEOR, BERTScore) tidak memasukkan preferensi pengguna dalam proses evaluasi sehingga mungkin tidak sepenuhnya cocok untuk generasi terpersonalisasi.
- (PDF p. 10, Limitations): Mayoritas dataset berasal dari web publik sehingga rentan bocor ke data pre-training LLM; model dapat berperforma lebih buruk pada kasus yang benar-benar belum pernah dilihat.
- (PDF p. 10, Limitations): LaMP sengaja membatasi diri pada teks pendek karena evaluasi teks panjang jauh lebih sulit (subjektif, tanpa referensi tunggal, menuntut koherensi, pemahaman konteks, akurasi semantik & faktual, serta sangat bergantung pada human judgment yang rentan bias).
- (PDF p. 10, Limitations): Risiko privasi (*membership inference attacks*) pada fine-tuning data pribadi tidak diteliti lebih lanjut.
- (PDF p. 8): Penulis menegaskan hasil zero-shot GPT-3.5 vs FlanT5-XXL sangat bergantung pada kualitas dan konfigurasi prompt (*prompt sensitivity*).

Analytical observation:
- **Objek keluaran terlalu pendek dan satu pihak**: Tugas email di LaMP (LaMP-6) hanya membangkitkan *subjek email* rata-rata 7 kata agar mirip gaya pengirim internal, jauh berbeda dari pesan penawaran B2B utuh dua pihak.
- **Tidak ada taksonomi blok konteks bisnis maupun ablasi komponen**: Semua konteks berupa daftar entri historis homogen yang diambil lewat top-`k` retrieval, bukan blok konteks B2B heterogen (`P, Ca, Co, Ct, I, B`).
- **Pendekatan metrik pada data ordinal**: Pada LaMP-3 (rating ordinal 1-5), penulis mengevaluasi dengan MAE/RMSE (bukan model ordinal), yang relevan sebagai kontras terhadap kehati-hatian pemodelan ordinal di NexLeads.

## Relevance to Context Ablation Study

- **Justifikasi mengapa LaMP tidak menyelesaikan masalah NexLeads**: LaMP adalah benchmark peer-reviewed fondasional untuk personalisasi LLM berbasis prompt/RAG, tetapi terbatas pada personalisasi satu pihak, keluaran sangat pendek (7-17 kata), profil historis homogen, dan metrik leksikal ROUGE tanpa evaluasi manusia atau audit faktualitas.
- **Dukungan terhadap selektivitas konteks dan evaluasi manusia**: Temuan bahwa pemilihan konteks relevan lebih penting daripada sekadar menambah entri profil (dan bahwa penambahan konteks pada LaMP-7 bahkan bisa menurunkan hasil) selaras dengan rasional Leave-One-Context-Out di NexLeads untuk menguji apakah setiap blok benar-benar memberi kontribusi marginal positif.
- **Dukungan langsung terhadap protokol evaluasi & anti-leakage**: Pernyataan eksplisit Limitations (PDF p. 10) bahwa generasi teks panjang tidak memiliki referensi tunggal dan menuntut evaluasi koherensi, penggunaan konteks, akurasi faktual, serta penilaian manusia secara langsung menopang keputusan NexLeads menolak BLEU/ROUGE dan memakai *human evaluation* + audit faktualitas + *frozen snapshot*.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-salemi-01` | `CLM-CTX-03` | 1 | Section 1 | "LaMP consists of three personalized text classification tasks: (1) Personalized Citation Identification (binary classification), (2) Personalized Movie Tagging (categorical classification with 15 tags), and (3) Personalized Product Rating (ordinal classification from 1 to 5-star rating for e-commerce products). Further, LaMP includes four text generation datasets: (4) Personalized News Headline Generation, (5) Personalized Scholarly Title Generation, (6) Personalized Email Subject Generation, and (7) Personalized Tweet Paraphrasing." | `author statement` |
| `ev-salemi-02` | `CLM-CTX-03b` | 6 | Section 4.2 | "Generally, the results indicate that incorporating any information from the user profile into the input is not sufficient, but rather selecting the most relevant and/or recent information is crucial." | `author statement` |
| `ev-salemi-03` | `CLM-CTX-03c` | 10 | Limitations | "The data used for creating the LaMP benchmark mostly consists of publicly available data on the Web, e.g., public tweets, scholarly articles, news articles, and product reviews. We should take this into consideration that some of this data may have been observed by the large language models during their pretraining process." | `author statement` |
| `ev-salemi-04` | `CLM-CTX-03c` | 10 | Limitations | "Conversely, evaluating long text generation poses significant challenges due to its subjective nature, absence of a definitive reference, the necessity for coherence and consistency, contextual comprehension, varied output, semantic and factual accuracy, as well as the limitations of conventional metrics." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
