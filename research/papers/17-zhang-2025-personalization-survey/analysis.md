# Paper Analysis

## Research Problem & Objective

Literatur personalisasi LLM terpecah menjadi dua arus terpisah: generasi teks terpersonalisasi secara langsung dan pemanfaatan LLM sebagai modul perantara untuk tugas hilir (seperti sistem rekomendasi). Survei ini menyatukan keduanya ke dalam satu kerangka formal dan menyusun taksonomi terpadu untuk jenis data, kriteria kualitas, granularitas, teknik, evaluasi, dan dataset personalisasi LLM, serta merumuskan celah riset terbuka.

## Methodology & Experimental Setup

Ini merupakan **survei peer-reviewed (TMLR)** yang membangun 5 taksonomi utama dari literatur personalisasi LLM (bukan studi eksperimen primer):
1. **Taksonomi Data Personalisasi (Section 3.3, PDF pp. 8-10, Fig. 2)**: (i) *Static Attributes* (demografi/atribut tetap pengguna & metadata item), (ii) *Interaction History* (perilaku/aktivitas dinamis), (iii) *User-Written Text* (ulasan, dialog, unggahan), dan (iv) *Pair-Wise Human Preferences* (umpan balik eksplisit). (Catatan: teks caption Fig. 2 p. 8 tertulis "three primary formats" namun mencantumkan keempat format `(i)` sampai `(iv)`.)
2. **Taksonomi Kriteria Kualitas Personalisasi (Section 3.5, PDF pp. 11-13, Fig. 4 & Table 1)**: (i) *Tone and Style* (Writing Style, Tone), (ii) *Relevance* (Content Relevance, Contextual Relevance), dan (iii) *Accuracy* (Factual Accuracy, User Data Accuracy).
3. **Taksonomi Granularitas (Section 4, PDF pp. 15-18)**: *User-level* (individu spesifik), *Persona-level* (kelompok berbasis atribut/peran bersama), dan *Global Preference* (norma umum).
4. **Taksonomi Teknik (Section 5, PDF pp. 18-28, Table 3)**: RAG (Sparse/Dense), Prompting (Contextual, Persona-based, Profile-Augmented, Prompt Refinement), Representation Learning (Full FT, PEFT, Embedding), dan RLHF.
5. **Taksonomi Evaluasi & Dataset (Sections 6-7, PDF pp. 28-33, Tables 4-5)**: *Intrinsic* (langsung pada teks) vs *Extrinsic* (dampak pada tugas hilir); dataset dengan vs tanpa ground-truth text.

## Dataset / Domain / Sample Size

- **Cakupan dataset di Table 5 (PDF p. 32)**: LaMP, LongLaMP, MovieLens-1M, Recipe, Amazon, Microsoft News, BookCrossing, TripAdvisor, Yelp, ConvAI2, Empathetic Conversations, PRISM, OpinionQA, GlobalOpinionQA.
- **Cakupan domain (Section 8, PDF pp. 33-36)**: Pendidikan, kesehatan, hukum/keuangan/pemrograman (sub-bagian Other Domains), sistem rekomendasi, dan pencarian (*search*).
- **Pemeriksaan langsung cakupan B2B & ablasi (PDF pp. 1-41)**: Seluruh 41 halaman teks utama memiliki **0 kemunculan** kata `B2B`, `sales`, `outreach`, `ablation`, `leave-one`, maupun `faithfulness`. Tidak ada satu pun dataset di Table 5 yang merupakan pesan penawaran B2B dua pihak.

## Evaluation Metrics & Statistical Methods

Survei meninjau metrik intrinsik (BLEU, ROUGE-1/L, METEOR, BERTScore, Hits@K, EGISES, PerSEval, win rate, human evaluation, LLM-as-a-judge) dan ekstrinsik (Precision/Recall/NDCG, Accuracy/F1, MAE/RMSE). Tidak melakukan eksperimen atau pengujian statistik primer.

## Key Findings (Author Statement Only)

- (PDF pp. 12-13, Section 3.5 & Table 1): Evaluasi personalisasi LLM memerlukan tiga dimensi kriteria inti: *Tone and Style*, *Relevance* (meliputi *content relevance* dan *contextual relevance*), serta *Accuracy* (meliputi *factual accuracy* dan *user data accuracy*, misalnya jabatan yang akurat dan mutakhir).
- (PDF pp. 15-17, Section 4): Terdapat trade-off antar granularitas: *user-level* paling presisi tetapi rawan *cold-start* dan sparsitas data; *persona-level* efisien saat data individu terbatas tetapi menuntut pengetahuan domain; pendekatan hibrida dan *context-aware* diperlukan untuk menyeimbangkan presisi dan skalabilitas.
- (PDF p. 23, Section 5.2.2 & 5.2.3): *Persona prompting* berisiko menimbulkan *character hallucination*, stereotip/bias, dan karikatur; *profile-augmented prompting* menghadapi dua masalah utama pada basis data profil: informasi tidak relevan yang mendistraksi model dan profil yang tidak lengkap/jarang (*cold-start*).
- (PDF pp. 27-28, Section 5.5): Personalisasi berbasis prompting bersifat ringan tanpa retraining, tetapi performanya menurun ketika jendela konteks jenuh (*saturated*).
- (PDF pp. 29-30, Section 6.1 & pp. 37-38, Section 9.1): LLM belum siap menggantikan penilai manusia sepenuhnya karena varians tinggi, bias posisi, bias persona internal, dan *overconfidence*; **evaluasi manusia tetap tak tergantikan** (*indispensable*). Penulis secara eksplisit menekankan perlunya **eksperimen terkontrol yang secara sistematis mengisolasi dan menganalisis dimensi personalisasi** (PDF p. 37).
- (PDF pp. 38, 40, Sections 9.2 & 9.4): Banyak dataset menyingkirkan sampel dengan data sedikit (*preprocessing exclusion*) yang melemahkan ketangguhan pada skenario data jarang; selain itu LLM dapat menginferensi atribut sensitif dari teks tak terstruktur meski telah dianonimisasi, sehingga batas privasi dan minimalisasi PII perlu dirancang eksplisit.

## Explicit Limitations

Author statement:
- (PDF p. 30): Pada saat survei ditulis, belum ada kerangka *LLM-as-a-judge* komprehensif yang dirancang khusus untuk evaluasi personalisasi secara sistematis, dan metrik kuantitatif yang ada umumnya terikat pada formulasi tugas serta ketersediaan label emas (PDF p. 37).
- (PDF p. 38): Dataset yang ada sering mengalami ketidakseimbangan (*imbalanced data*) karena menyaring keluar pengguna beraktivitas rendah, sehingga evaluasi dapat bias terhadap pengguna dengan riwayat padat.

Analytical observation:
- **Paradigma satu pihak dominan**: Sebagaimana disorot juga oleh ID `55`, survei ini berfokus pada personalisasi untuk pengguna yang berinteraksi langsung dengan sistem/asisten atau rekomendasi (satu pihak), belum memetakan komunikasi persuasif B2B dua pihak (*seller -> prospect*).
- **Tidak menurunkan 6 blok NexLeads secara langsung**: Empat format data Fig. 2 (*Static Attributes*, *Interaction History*, *User-Written Text*, *Pair-Wise Preferences*) dan tiga granularitas Section 4 memberikan prinsip pengelompokan yang berguna, tetapi **bukan** bukti bahwa enam blok kerja NexLeads (`P, Ca, Co, Ct, I, B`) adalah taksonomi standar literatur.
- **Survei lintas domain (sumber sekunder)**: Rujukan tentang studi individual di dalam survei harus diverifikasi ke artikel primernya bila hendak dikutip sebagai bukti empiris spesifik.

## Relevance to Context Ablation Study

- **Dasar konseptual untuk kriteria evaluasi & taksonomi data (adaptasi eksplisit)**:
  - Kriteria *Relevance* (*Content* + *Contextual Relevance*) dan *Accuracy* (*Factual Accuracy* + *User Data Accuracy*, termasuk contoh jabatan terkini di PDF p. 12) selaras dengan dimensi rubrik `Relevance` serta audit `Factual support` / `Faithfulness` pada NexLeads.
  - Kategorisasi data *Static Attributes* vs *Interaction History* (dinamis) dan granularitas *Persona-level* vs *User-level* membantu menjelaskan perbedaan peran blok `Co` (atribut statis perusahaan), `Ct` (peran/persona kontak), dan `B` (sinyal aktivitas dinamis), sembari jujur menyatakan bahwa `P`, `Ca`, dan `I` adalah blok operasional spesifik penjualan B2B (adaptasi desain `PROPOSED`).
- **Dukungan terhadap desain eksperimen terkontrol, evaluasi manusia, dan penanganan bias seleksi**:
  - Seruan untuk eksperimen terkontrol yang mengisolasi dimensi secara sistematis (PDF p. 37) dan kesimpulan bahwa evaluasi manusia tetap tak tergantikan (PDF p. 30) menguatkan protokol *blinded human evaluation* NexLeads.
  - Peringatan tentang distraksi informasi tidak relevan (PDF p. 23), *character hallucination* (PDF p. 23), bias seleksi saat menyaring entitas berdata tidak lengkap (PDF pp. 16, 38), dan privasi/inferensi PII (PDF p. 40) langsung relevan dengan aturan *missing data / selection bias reporting*, audit overlap blok, dan minimalisasi data kontak di `methodology.md` dan `business-logic.md`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-zhang-01` | `CLM-CTX-04b` | 8 | Section 3.3 (Fig. 2) | "It categorizes the data into three primary formats: (i) Static Attributes, which include demographic information and item metadata that remain relatively constant over time; (ii) Interaction History, capturing dynamic user behaviors and preferences through previous activities and engagement data; (iii) User-Written Text, encompassing reviews, dialogues, and social media posts that provide rich insights into user sentiment and preferences; and (iv) Pair-Wise Human Preferences, explicit feedback or annotations that guide the system to align with individual user needs." | `author statement` |
| `ev-zhang-02` | `CLM-CTX-04` | 12 | Section 3.5 (Fig. 4) | "We propose a framework that expands the dimensions of personalization criteria LLMs along three aspects: (i) Tone and Style, which includes writing style and tone preferences to match the user-written text; (ii) Relevance, encompassing content relevance to user interests and contextual relevance for specific situations; and (iii) Accuracy, which ensures both factual correctness and accurate representation of user data." | `author statement` |
| `ev-zhang-03` | `CLM-CTX-04c` | 23 | Section 5.2.3 | "First, the size of the user data is often so large that it may exceed the model’s context length or contain a significant amount of irrelevant information, which can distract the model" | `author statement` |
| `ev-zhang-04` | `CLM-CTX-04d` | 30 | Section 6.1 | "Additionally, human evaluation remains indispensable in this area. Methods like human preference judgments and pairwise comparisons are commonly used to assess the alignment between generated content and user-specific requirements." | `author statement` |
| `ev-zhang-05` | `CLM-CTX-04d` | 37 | Section 9.1 | "Controlled experiments that systematically isolate and analyze dimensions such as style, topic, and user preferences can provide valuable insights." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
