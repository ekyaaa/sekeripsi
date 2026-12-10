# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF pp. 1-2):** Keberagaman bahasa, noise latar, variabilitas antar-penutur, budaya, dan subjektivitas ekspresi emosi menghambat akurasi SER. Survei ini bertujuan meninjau database SER (acted, elicited, natural), membandingkan fitur akustik vs non-akustik serta klasifikasi ML tradisional vs deep learning, dan merumuskan kesenjangan penelitian.

## Methodology & Experimental Setup

- **Sifat studi:** Survei literatur kualitatif/deskriptif dengan tabel kompilasi dan hitungan jumlah makalah per kategori fitur/klasifikasi (bukan studi eksperimental atau meta-analisis kuantitatif).
- **Celah cakupan krusial (Observed gap):** Meskipun terbit pada **2024**, survei ini **tidak membahas** *self-supervised speech representation models* modern (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`) - di Section VI p. 25 penulis sendiri mengakui adanya *"a limited exploration of more advanced feature sets, such as deep learned representations"*. Selain itu, survei **tidak membahas MIL**, **tidak membahas seleksi segmen adaptif**, dan pada bagian segmentasi hanya menyebut satu studi lama 2010 pada korpus Mandarin dengan KNN (`[175]`, PDF p. 21).

## Dataset / Domain / Sample Size

- Membahas korpus klasik seperti EmoDB, IEMOCAP, SAVEE, TESS, MSP-IMPROV, EYASE; namun terdapat **kesalahan klasifikasi/atribusi editorial** pada PDF pp. 4-5 (lihat *Critical Appraisal*).

## Evaluation Metrics & Statistical Methods

- Tidak menjalankan eksperimen atau uji statistik; tabel hanya menyalin metrik dan ringkasan deskriptif dari studi terdahulu (mis. Table 22 perbandingan kualitatif kecepatan vs akurasi).

## Key Findings (Author Statement Only)

- (PDF p. 1): SER didefinisikan sebagai *"the automatic identification and interpretation of emotions conveyed through speech signals"*, dan sinyal ceria cenderung memiliki pitch lebih tinggi, energi lebih besar, dan laju bicara lebih cepat dibanding suara sedih.
- (PDF p. 2): Tantangan utama meliputi *background noise*, *inter-speaker variability*, pengaruh budaya, dan subjektivitas ekspresi emosional; pengembangan aplikasi *real-time* dan **model ringan (*lightweight models*) untuk lingkungan ber-sumber daya terbatas** dinyatakan krusial.
- (PDF pp. 7-8): Fitur lokal (*local features*) menangkap fluktuasi halus pada segmen suara singkat (pitch, intensitas, durasi), sedangkan fitur global (*global features*) menangkap kontur prosodi dan organisasi menyeluruh atas fragmen panjang atau keseluruhan utterance.
- (PDF p. 16): Prediksi dimensi *valence* pada SER dimensional sangat diuntungkan oleh penggabungan fitur linguistik/semantik dengan fitur akustik (karena sentimen selaras dengan valensi).
- (PDF pp. 24-25): Survei menyimpulkan bahwa riset SER masih terlalu bergantung pada fitur konvensional (MFCC, spektral, prosodik) serta dataset akting yang melebih-lebihkan ekspresi dan timpang bahasa (bahasa Inggris, Mandarin, Jerman mendominasi; bahasa ber-sumber daya rendah kurang terwakili).
- (PDF p. 25, Table 22): Klasifikasi tradisional (seperti GMM/ELM) lebih cepat dan lebih ringan dibanding DNN/RNN/CNN dengan attention, yang memberi akurasi lebih tinggi namun dengan biaya komputasi dan sumber daya yang lebih besar.

## Explicit Limitations

Author statement:
- (PDF pp. 24-26): Keterbatasan generalisasi dari dataset akting ke kondisi *real-world* spontan, ketimpangan sumber daya bahasa, kerentanan terhadap noise/variabilitas penutur, serta perlunya penelitian integrasi multimodal dan privasi data.

Analytical observation:
- **Ketidakakuratan klasifikasi/atribusi korpus pada PDF sumber:**
  1. Pada PDF p. 4, penulis menulis *"The Berlin Database of Emotional Speech (EmoDB) and the Emotional Prosody Speech and Transcripts (EMO-DB)"* seolah-olah kedua nama itu berbeda dalam bahasa Jerman (padahal Emotional Prosody Speech and Transcripts adalah korpus LDC bahasa Inggris).
  2. Pada PDF p. 5, penulis mengklasifikasikan `IEMOCAP` (scripted & improvised dyadic actors) dan `MSP-IMPROV` (acted/improvised lab scenarios) sebagai *"Natural Speech Emotion Database"*, bertentangan dengan taksonomi standar (yang menempatkan keduanya pada kategori *acted/elicited/simulated*, sebagaimana di konvensi Latif ID `26` Table 4 dan Antoniou ID `07`).
  3. Di PDF p. 3, pengantar survei memasukkan *Mental Health Monitoring* sebagai salah satu aplikasi potensial SER - untuk skripsi ini, batas non-diagnosis klinis tetap wajib ditegakkan (`research-requirements.md`: SER hanya klasifikasi label emosi akustik dataset).
- **Ketinggalan cakupan 2024:** Tidak membahas Transformer audio SSL modern (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`) maupun metode seleksi segmen/pruning yang sudah berkembang 2021-2024.

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Berguna hanya secara terbatas sebagai referensi tambahan (2024) untuk (1) definisi umum SER dan perbedaan fitur lokal vs global, (2) urgensi *lightweight models* pada lingkungan ber-sumber daya terbatas, (3) trade-off akurasi vs kompleksitas klasik vs DL, serta (4) keterbatasan bahasa ber-sumber daya rendah (relevan jika membahas posisi Indonesia sebagai *low-resource*).
- **Larangan penggunaan:** Dilarang mengutip `Dar & Delhibabu (2024)` untuk taksonomi atau detail dataset IEMOCAP/EmoDB/MSP-IMPROV karena adanya kesalahan editorial pada PDF pp. 4-5; gunakan paper primer / EmoBox (`08`) / Antoniou (`07`) / CREMA-D (`39`).

## Implications for Proposed Study

- **Penguatan posisi kebutuhan komputasi ringan (`ev-dar-25-02`):** Menyediakan rujukan eksplisit tahun 2024 tentang urgensi *lightweight models* di lingkungan ber-sumber daya terbatas dan trade-off biaya komputasi DL/attention vs kecepatan (Table 22).
- **Batas etika non-klinis:** Saat mengutip ruang lingkup aplikasi SER, pastikan membedakan klasifikasi emosi akustik terapan dari klaim diagnosis klinis kesehatan mental.

## Relevance to SER Segment Selection Study

Survei SER tambahan (G1/G5): menyediakan definisi umum SER, dikotomi fitur lokal/segmental vs global, kebutuhan efisiensi/lightweight deployment, serta catatan kesenjangan representasi bahasa ber-sumber daya rendah.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-dar-25-01` | `CLM-SER-25-01` | 1 | Section I | "Speech Emotion Recognition (SER), the automatic identification and interpretation of emotions conveyed through speech signals, is a rapidly expanding field." | `author statement` |
| `ev-dar-25-02` | `CLM-SER-25-02` | 2 | Section I | "Background noise, inter-speaker variability, cultural influences, and the subjectivity of emotional expression all make it difficult to accurately classify emotions [4]." | `author statement` |
| `ev-dar-25-03` | `CLM-SER-25-03` | 2 | Section I | "Additionally, real-time applications and the development of lightweight models are crucial for enhancing SER performance in resource-constrained environments [8]." | `author statement` |
| `ev-dar-25-04` | `CLM-SER-25-04` | 7 | Section IV | "Local features in speech emotion analysis concentrate on particular phonological, prosodic, and auditory traits within brief speech segments. These characteristics record subtle variations in temporal and spectral patterns that reflect emotional states." | `author statement` |
| `ev-dar-25-05` | `CLM-SER-25-05` | 24 | Section VI | "However, their adaptability to real-world, spontaneous emotional speech remains a challenge due to the inherent complexity of natural emotions, which tend to be more subtle and less exaggerated than those artificially induced in laboratory settings." | `author statement` |
| `ev-dar-25-06` | `CLM-SER-25-06` | 25 | Section VI | "Additionally, there is a notable imbalance in the linguistic diversity of Speech Emotion Recognition (SER) datasets, with well-resourced languages such as English, Mandarin, and German being overrepresented, while low-resource languages like Kashmiri are underrepresented." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
