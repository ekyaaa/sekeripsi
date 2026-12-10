# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-3)**: Penelitian SER berbahasa Indonesia terkendala keterbatasan korpus beranotasi yang terbuka dan terstandarisasi. Penulis menyusun `E-SERAVD`, korpus audio-video 4 emosi dasar (*Happy, Angry, Neutral, Sad*) dari dialog 6 film komersial Indonesia yang dipotong menurut *timestamp* subtitle dan divalidasi 3 penilai.

## Methodology & Experimental Setup

- **Sumber data & pemotongan (Author statement, PDF p. 3-4)**: 6 film Indonesia (*The Architecture of Love*, *Ada Apa Dengan Cinta*, *Dua Hati Biru*, *Home Sweet Loan*, *Habibie and Ainun 3*, *Dilan 1990*) dipotong otomatis berbasis berkas subtitle `.srt`, lalu disaring secara manual dari konten bahasa asing dan dibersihkan via Adobe Audition (*denoising*, normalisasi `-3 dB`, *Center Channel Extractor* `300-3000 Hz`).
- **Anotasi (Author statement, PDF p. 5, 8-9)**: 3 rater menilai secara *double-blind* dengan *Majority Rule* (`>= 2/3` sepakat); reliabilitas antar-penilai diukur dengan Fleiss' Kappa (`Pe = 0.434`, `Po = 0.780`, `K = 0.611`).
- **Fitur & model baseline (Author statement, PDF p. 5-6, 10)**: MFCC `16 kHz`, frame `25 ms` (overlap 50%), FFT `512` (catatan: Sec. III-E p. 5 menyebut 40 Mel filter bank, sedangkan Sec. IV-E p. 10 menyebut 24 filter bank & 20 koefisien DCT), diklasifikasikan dengan CNN memakai split **"Pareto approach 80% training / 20% testing"** tanpa pemisahan penutur (*no speaker ID / no speaker-independent split*).

## Dataset / Domain / Sample Size

- **E-SERAVD (acted Indonesian movie dialogues, PDF p. 4, 7-10)**:
  - Subset evaluasi seimbang: **`1.000` berkas audio** (`250` per kelas: Angry, Neutral, Sad, Happy).
  - Durasi klip: **`1.0-5.6 s`** (puncak di **`1.8-2.0 s`**, sebagian besar `1.0-2.5 s`, klip `> 3.0 s` jarang, dan klip `> 4 s` sengaja dihindari/dipecah; mean Happy `2.45 s`, Angry `2.3 s`, Neutral `2.33 s`, Sad `2.93 s`).
  - Jumlah dan identitas aktor/penutur **tidak tercatat** pada kode penamaan berkas (`DATA-FORMAT-MOVIE CODE-UT-ID FILE`, PDF p. 6).
  - Tautan Kaggle di p. 6 memuat akhiran `/settings` (tautan admin) dan tidak menyertakan lisensi hak cipta eksplisit atas potongan 6 film komersial berhak cipta.

## Evaluation Metrics & Statistical Methods

- Fleiss' Kappa (`K = 0.611`), independent two-tailed t-test atas durasi antar-kelas, Accuracy, Precision, Recall, F1-score, dan confusion matrix (tanpa uji signifikansi model atau validasi silang lintas penutur).

## Key Findings (Author Statement Only)

- (PDF p. 8): Pada potongan film mentah, kelas *Neutral* sangat dominan (`63%`), diikuti *Angry* (`16%`), *Sad* (`11%`), dan *Happy* (`10%`). Mayoritas klip berdurasi pendek (`1.0-2.5 s`, puncak `1.8-2.0 s`), dan durasi `> 3.0 s` jarang ditemukan.
- (PDF p. 9): Reliabilitas 3 rater mencapai Fleiss' Kappa `0.611` (`Po = 0.780`, `Pe = 0.434`).
- (PDF p. 10-11): Pada subset seimbang `1.000` berkas, confusion matrix (Fig. 13) mencatat `860/1.000` prediksi benar (Happy `215/250`, Angry `213/250`, Neutral `200/250`, Sad `232/250`) dengan keseluruhan F1 `86%`.

## Explicit Limitations

Author statement:
- (PDF p. 4, 6, 12): Dialog film tidak menangkap emosi autentik/spontan; dataset masih berukuran relatif kecil (`1.000` berkas) dan belum mencakup keragaman dialek atau lingkungan bising; tahap sirkulasi belum tuntas di akhir studi.

Analytical observation (kesalahan metodologis & editorial serius pada sumber):
1. **Tanpa ID penutur & tanpa split *speaker-independent***: Skema penamaan hanya memuat kode film (6 film), bukan identitas aktor, dan pembagian 80:20 acak berisiko tinggi menimbulkan *speaker leakage* dan *movie-channel leakage*.
2. **Rumus metrik keliru & inkonsistensi angka internal**: Eq. (5) (PDF p. 6) menulis `Recall = TP / (TP + FP)` (identik dengan Precision) dan Eq. (6) menulis `F1score = (1 * Precision * Recall) / (Precision + Recall)` (hilang faktor 2). Abstrak & kesimpulan mengklaim akurasi `90%`, padahal kurva Fig. 12 p. 10 menunjukkan validasi `~73%` dan confusion matrix Fig. 13 p. 10 menghasilkan `860/1000 = 86%` (dan nampak dihitung atas seluruh 1.000 berkas, bukan 200 test set!).
3. **Klaim *cross-corpus* tidak masuk akal dan kesalahan faktual korpus**: p. 11 mengklaim evaluasi E-SERAVD ke TESS mencapai `100%` akurasi (diakui mungkin *overfitting*), menyebut RAVDESS buatan Inggris (*"researchers in the UK"*, padahal Kanada/Ryerson), serta menyebut jumlah Mel filter bank berbeda antara p. 5 (`40`) dan p. 10 (`24`).
4. **Risiko hak cipta & ketidakcocokan durasi**: Sumber berasal dari 6 film komersial berhak cipta, dan mayoritas klip (`1.0-2.5 s`) terlalu pendek untuk seleksi segmen multi-chunk pada jendela `3 s`.

## Critical Appraisal

Meskipun `E-SERAVD` menjadi referensi kontekstual penting bahwa korpus SER bahasa Indonesia mulai berkembang, **kualitas dokumentasi, absennya ID penutur, risiko hak cipta film komersial, dan pendeknya durasi klip (`1.0-2.5 s`) membuatnya TIDAK layak dijadikan korpus evaluasi utama** bagi riset seleksi segmen kita. Selain itu, dialog film berlakon tidak boleh disamakan dengan skenario percakapan spontan aplikasi *deployment* aktual.

## Relevance to SER Segment Selection Study

Relevan secara sekunder (*G7*): memberi bukti empiris status korpus SER bahasa Indonesia terkini sekaligus alasan terverifikasi mengapa korpus internasional dengan ID penutur/sesi lengkap (`IEMOCAP`, `CREMA-D`, `Emo-DB`) tetap dibutuhkan sebagai benchmark inti.

## Implications for Proposed Study

- **Jangan gunakan `E-SERAVD` sebagai benchmark utama (`PROPOSED`)**: Ketiadaan ID penutur (melanggar syarat *speaker-independent*), isu hak cipta film, dan dominasi durasi `1.0-2.5 s` tidak mendukung pengujian seleksi segmen anti-leakage.
- **Jangan klaim generalisasi ke bahasa Indonesia tanpa data valid**: Jika kelak dibutuhkan evaluasi bahasa Indonesia, perlu korpus dengan ID penutur eksplisit dan lisensi audio yang bersih.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-santoso-31-01` | `CLM-SER-31-01` | 1 | Abstract | "In this study, we provided EEPIS’s Speech Emotion Recognition Audio Video Dataset (E-SERAVD), an Indonesian speech emotion recognition dataset that contains four basic emotions: Happy, Angry, Neutral, and Sad. The data obtained from the Indonesian movies and scenes were trimmed to capture emotional expressions." | `author statement` |
| `ev-santoso-31-02` | `CLM-SER-31-02` | 4 | Section III-A | "A movie dialogue provides a powerful model for studying emotions. Although it does not capture authentic or spontaneous emotions, this limitation is recognized in dataset development." | `author statement` |
| `ev-santoso-31-03` | `CLM-SER-31-03` | 6 | Section III-F | "This study used the Pareto approach with 80% of the training set and 20% of the testing set. The training and testing processes are then performed using a CNN algorithm [13], [14]." | `author statement` |
| `ev-santoso-31-04` | `CLM-SER-31-04` | 8 | Section IV-C | "Audio clips between 1.0 and 2.5 seconds have a very high chance of occurring. This shows that the dataset contained mostly very short clips. The figure also indicates that the distribution has a long right tail, meaning that it is positively skewed. Durations above 3.0 seconds are less common; therefore, long audio clips are rare." | `author statement` |
| `ev-santoso-31-05` | `CLM-SER-31-05` | 9 | Section IV-D | "Based on the evaluation conducted using Fleiss’ Kappa (refer to Subsection III. D); each emotional expression had a score of Pe = 0.434, Po = 0.780, and K = 0.611." | `author statement` |
| `ev-santoso-31-06` | `CLM-SER-31-06` | 10 | Section IV-E | "To determine the extent of the composition of our dataset, we present the first condition for a balanced dataset, where each emotional expression consists of 250 files for Angry, 250 files for Neutral, 250 files for Sad, and 250 files for Happy, totaling 1000 files." | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
