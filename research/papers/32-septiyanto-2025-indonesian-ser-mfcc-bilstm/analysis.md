# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Penelitian SER bahasa Indonesia masih didominasi pembelajaran mesin konvensional (Random Forest `90%` pada `IndoWaveSentiment`). Penulis mengusulkan kombinasi ekstraksi 40 MFCC, augmentasi audio 5 metode, dan arsitektur BiLSTM dua lapis untuk mengklasifikasikan 5 emosi ucapan bahasa Indonesia.

## Methodology & Experimental Setup

- **Korpus & prapemrosesan (Author statement, PDF p. 2-3)**: `IndoWaveSentiment` (Bustamin et al., 2024, Mendeley Data): `300` berkas WAV dari `10` responden (5M, 5F) yang mengucapkan **satu kalimat tunggal** (*"The quality of this phone is pretty good"* dalam terjemahan bahasa Indonesia) pada 5 kelas (*neutral, happy, surprised, disgusted, disappointed*), 2 tingkat intensitas (*normal, strong*), 3 pengulangan. Audio dimuat `16 kHz`, dinormalisasi `[-1, 1]`, dan dipangkas hening (`top_db=20`).
- **Augmentasi pra-split (Author statement, PDF p. 3, 5-6)**: Lima teknik augmentasi (Gaussian noise `0.005`, time stretch `0.8-1.2`, pitch shift `+/-3` semitone, circular time shift `<=20%`, speed `0.9-1.1`) diterapkan pada rasio `2:1` sehingga jumlah total sampel naik dari **`300` menjadi `900`** (180 per kelas).
- **Ekstraksi fitur & pemodelan (Author statement, PDF p. 4-6)**: 40 MFCC diekstrak per frame (`20-40 ms`, overlap 50%) lalu **dirata-ratakan sepanjang waktu (*temporally averaged*) menjadi satu vektor statis 40 dimensi**, dimasukkan ke BiLSTM 2 lapis (`256`, `128` unit; `324.869` param) dengan bentuk input `(40, 1)`. Data dibagi **`80:20` stratified split** (`720` train / `180` test; `36` sampel/kelas di confusion matrix Fig. 6).

## Dataset / Domain / Sample Size

- **`IndoWaveSentiment` (acted single-sentence Indonesian corpus, PDF p. 2-3)**: Hanya **`300` rekaman asli** dari `10` aktor/penyiar, **1 kalimat tunggal** bernuansa ulasan produk (*sentiment-like*), 5 kelas (*neutral, happy, surprised, disgusted, disappointed*), durasi rekaman **tidak dilaporkan**.

## Evaluation Metrics & Statistical Methods

- Overall accuracy (`93.33%`), precision (`93.7%`), recall (`93.3%`), F1-score (`93.3%`), dan confusion matrix pada 180 sampel; tanpa cross-validation lintas penutur dan tanpa uji signifikansi statistik.

## Key Findings (Author Statement Only)

- (PDF p. 1, 6-7): Model mencapai akurasi `93.33%` (168/180 benar; 12 salah) dengan `Surprised` `100%` (36/36), `Disappointed` `94.44%` (34/36), `Disgusted` & `Neutral` `91.67%` (33/36), dan `Happy` `88.89%` (32/36).

## Explicit Limitations

Author statement:
- Tidak ada bagian *Limitations* eksplisit pada paper.

Analytical observation (**peringatan kebocoran data parah & keterbatasan korpus**):
1. **Augmentation-before-split data leakage (kritis!)**: Urutan pada Fig. 1 & Sec. 2.3/3.3/3.5 menunjukkan 300 berkas asli **diaugmentasi lebih dulu menjadi 900 sampel**, lalu **900 sampel tersebut dibagi 80:20 stratified** menghasilkan `180` sampel uji (`36`/kelas di Fig. 6 = tepat 20% dari 900!). Artinya salinan teraugmentasi dari **utterance dan penutur yang persis sama** bocor antara data latih dan data uji (berbanding terbalik dengan praktik bersih *train-only augmentation* di `30` Stefanowska 2024). Akurasi `93.33%` sangat terinflasi oleh *utterance + speaker leakage*.
2. **Skala korpus sangat kecil & 1 kalimat tunggal bernuansa sentimen**: Hanya 300 rekaman asli dari 10 penutur pada **satu kalimat tunggal** ulasan ponsel, dengan label campuran sentimen-emosi (`disappointed`, `disgusted`, `surprised` tanpa `angry` atau `sad`!).
3. **Penggunaan BiLSTM secara artifisial di atas vektor MFCC statis**: Karena 40 MFCC sudah dirata-ratakan sepanjang waktu menjadi vektor `(40, 1)`, BiLSTM sebenarnya berjalan melintasi indeks koefisien cepstral `1..40`, **bukan** melintasi sumbu temporal audio!
4. **Durasi audio & biaya inferensi CPU tidak dilaporkan**.

## Critical Appraisal

Paper ini berfungsi sebagai **studi kasus kontra-contoh (*anti-pattern*) kebocoran data** di literatur SER lokal: memperlihatkan bagaimana *pre-split augmentation* + *random stratified split* pada korpus kecil satu kalimat menghasilkan angka akurasi semu `93.33%` yang tidak mencerminkan generalisasi *speaker-independent* maupun realitas percakapan Indonesia.

## Relevance to SER Segment Selection Study

Relevan secara kritis untuk *G7/G8*: memperlihatkan keterbatasan `IndoWaveSentiment` (300 klip, 1 kalimat, taksonomi sentimen-emosi tidak selaras 4 kelas standar SER) serta menegaskan aturan wajib *anti-leakage* (pemisahan penutur/sesi sebelum chunking, normalisasi, maupun augmentasi).

## Implications for Proposed Study

- **Tolak `IndoWaveSentiment` sebagai benchmark evaluasi utama (`PROPOSED`)**: Terlalu kecil (300 klip), hanya 1 kalimat ulasan produk, taksonomi kelas tidak cocok (tanpa *angry*/*sad*), dan durasi sangat pendek sehingga tidak bermakna untuk seleksi segmen multi-chunk.
- **Pertahankan disiplin anti-leakage ketat (`methodology.md`)**: Split penutur/sesi wajib dilakukan pada tingkat utterance asli sebelum segala bentuk chunking, normalisasi fitur, atau augmentasi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-septiyanto-32-01` | `CLM-SER-32-01` | 2 | Section 2.1 | "This dataset contains voice recordings from 10 respondents (5 male and 5 female) who are radio announcers, singers, and professional voice actors. Each respondent uttered the sentence “The quality of this phone is pretty good” with five emotion variations, namely neutral, happy, surprised, disgusted, and disappointed." | `author statement` |
| `ev-septiyanto-32-02` | `CLM-SER-32-02` | 3 | Section 2.3 | "Standard data augmentation techniques were applied to increase dataset diversity and reduce overfitting, using an augmentation ratio of 2:1, resulting in a total of 900 samples from the original 300 samples." | `author statement` |
| `ev-septiyanto-32-03` | `CLM-SER-32-03` | 4 | Section 2.4 | "The implementation is automated using an audio processing library, extracting 40 MFCC coefficients. The extracted results are temporally averaged to produce a 40-dimensional feature vector based on the original duration of the recording." | `author statement` |
| `ev-septiyanto-32-04` | `CLM-SER-32-04` | 6 | Section 3.5 | "The data was divided with a ratio of 80:20 using stratified split to maintain a balanced class distribution." | `author statement` |
| `ev-septiyanto-32-05` | `CLM-SER-32-05` | 7 | Section 3.6 | "The confusion matrix in Figure 6 demonstrates the impressive performance of the BiLSTM model with an overall accuracy of 93.33%. The balanced sample distribution with 36 samples each per class resulted in highly accurate predictions." | `author statement` |

## Verification Status

`VERIFIED` (5/5 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
