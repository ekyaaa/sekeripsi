# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Sinyal ucapan mengandung banyak segmen redundan yang meningkatkan biaya komputasi model CNN-LSTM sekaligus mengganggu efisiensi pengenalan emosi. Penulis bertujuan merancang kerangka SER yang menyeleksi beberapa *key segments* representatif dari utterance sebelum ekstraksi spektrogram dan CNN menggunakan *K-means clustering* berbasis ukuran kesamaan *Radial Basis Function* (RBF), lalu mengekstrak fitur `ResNet101` (`FC-1000`), menormalisasi fitur, dan memodelkan urutan temporalnya dengan *deep BiLSTM* 2 lapis.

## Methodology & Experimental Setup

- **Segmentasi & seleksi klaster pra-backbone (Author statement, PDF p. 3-5, 7)**:
  - Utterance dibagi menjadi segmen berdurasi **`500 ms`** dengan **overlap `25%`** (PDF p. 4, 7).
  - Penentuan jumlah klaster `K` bersifat **unsupervised dan dinamis** per utterance menggunakan pendekatan *shot boundary detection*: mulai $K = 1$, hitung selisih pasangan antar-segmen berurutan; bila melampaui suatu *threshold* (nilai threshold tidak dilaporkan), $K$ dinaikkan 1 (PDF p. 3-4).
  - Pengelompokan menggunakan *K-means* dengan jarak **1-D Gaussian RBF** (Eq. 1-7, PDF p. 5) menggantikan jarak Euclidean. Dari setiap klaster dipilih **1 *key segment*** yang paling dekat dengan sentroid klaster (PDF p. 2, 4).
  - **Karakteristik seleksi**: *Unsupervised* (tidak dilatih untuk diskriminasi emosi), **multi-segmen dan dapat non-kontigu** (1 wakil per klaster akustik), serta berlangsung **sebelum** konversi STFT dan ekstraksi CNN `ResNet101` (Figure 1, PDF p. 4).
  - **Catatan supervisi**: Teks Section III-A (PDF p. 4) menyatakan *"Single label is assigned to all segment of one utterance and give to K-mean clustering [35] algorithm"*, namun klasifikasi akhir dilakukan pada tingkat urutan *key segments* lewat *deep BiLSTM* (PDF p. 5-6).
- **Backbone & klasifier (Author statement, PDF p. 2-6)**:
  - Setiap *key segment* dikonversi ke spektrogram 2-D via STFT, lalu fitur diekstrak dari lapisan **`FC-1000` `ResNet101` pralatih** (*transfer learning*, ImageNet CNN).
  - Fitur CNN dinormalisasi menggunakan rata-rata dan standar deviasi global (PDF p. 7), lalu dimasukkan berurutan ke **BiLSTM 2 lapis** (forward & backward) diikuti Softmax untuk klasifikasi emosi utterance.
- **Lingkungan & optimisasi (Author statement, PDF p. 6-8)**:
  - Implementasi: **MATLAB 2019b** (*Neural Network Toolbox*), dilatih dan dievaluasi pada **1 NVIDIA GeForce GTX 1070 (8 GB GPU)** (PDF p. 7).
  - Optimizer Adam, lr `0.001`, batch size `512` (dipilih dari grid `{256, 512, 1024}` dan `{0.01, 0.001, 0.0001}`), 20% validasi dari data latih, cross-entropy loss (PDF p. 6-8).

## Dataset / Domain / Sample Size

- **IEMOCAP (PDF p. 6-7, Table 2 [visual raster])**: 4 emosi, total `5.531` utterance (Anger `1.103`, Sad `1.084`, Happy `1.636`, Neutral `1.708`; 10 aktor, 5 sesi, 16 kHz; jumlah Happy 1.636 sesuai konvensi gabungan Happy+Excited walau tidak ditulis eksplisit di teks).
- **EMO-DB (PDF p. 7, Table 3 [visual raster])**: 7 emosi, total `535` utterance (10 aktor, 16 kHz, 2-3 s).
- **RAVDESS (PDF p. 7, Table 4 [visual raster])**: 8 emosi, total `1.440` utterance (24 aktor, 48 kHz).

## Evaluation Metrics & Statistical Methods

- **Protokol split (Author statement, PDF p. 6-7, 9-10)**:
  - **Speaker-Independent (SI)**: 5-fold CV berbasis penutur/sesi (IEMOCAP: 4 sesi latih / 1 sesi uji; EMO-DB: 8 penutur latih / 2 penutur uji; RAVDESS: 5-fold 80:20 menurut penutur).
  - **Speaker-Dependent (SD)**: 80:20 acak (*shuffled*).
- **Metrik (PDF p. 9)**: Precision, Recall, F1 per kelas, Weighted Accuracy, Un-weighted Accuracy, confusion matrix; **tidak ada uji signifikansi statistik** maupun interval kepercayaan lintas fold.
- **Metrik waktu proses (PDF p. 8, Table 8 [visual raster])**: Hanya melaporkan satu angka detik total per korpus (*training + testing time* pada GTX 1070 GPU) terhadap dua arsitektur berbeda dari literatur (`ACRNN [52]`, `ADRNN [53]`), tanpa *latency* per utterance, tanpa RTF, tanpa RAM, dan tanpa evaluasi CPU.

## Key Findings (Author Statement Only)

- (PDF p. 1, 8-9, Tables 5-7, 9-11 [visual raster]): Akurasi Speaker-Independent (`SI`, dilaporkan sebagai *un-weighted accuracy* di Figures 4-6):
  - **IEMOCAP**: `72.25%` (Table 9: Weighted P/R/F1 `0.74/0.74/0.74`, Un-weighted `0.73/0.72/0.72`; per-kelas recall Anger `83%`, Sad `78%`, Neutral `70%`, Happy `58%`).
  - **EMO-DB**: `85.57%` (Table 10: Weighted `0.86/0.86/0.86`, Un-weighted `0.86/0.84/0.85`; catatan: teks p. 10 menulis `85.75%` namun abstrak/Table 6/Figure 5/Table 16 menulis `85.57%`).
  - **RAVDESS**: `77.02%` (Table 11: Weighted `0.80/0.86/0.81`, Un-weighted `0.86/0.77/0.77`).
- (PDF p. 8, 10-11, Tables 5-7, Figures 7-9 [visual raster]): Akurasi Speaker-Dependent (`SD`): IEMOCAP `81.01%` (Figure 7 menyebut `81.02%`), EMO-DB `91.14%`, RAVDESS `82.01%` (Figure 9 menyebut `82.02%`).
- (PDF p. 8, Table 8 [visual raster]): Total waktu proses korpus pada GTX 1070 GPU: `Prop model` `10.452 s` (IEMOCAP), `6.250 s` (RAVDESS), `5.396 s` (EMO-DB), dibandingkan `ACRNN [52]` (`13.487 s` IEMOCAP, `6.811 s` EMO-DB) dan `ADRNN [53]` (`13.887 s` IEMOCAP, `7.187 s` EMO-DB).

## Explicit Limitations

Author statement:
- (PDF p. 11, Section IV-G): Akurasi kelas *happy* relatif rendah karena mudah tertukar dengan kelas lain dan ukuran dataset SER lebih kecil dibanding domain citra/video/teks.

Analytical observation:
- **Bukti efisiensi runtime sangat lemah dan tidak terablasi**:
  1. Tidak ada perbandingan **Prop model dengan clustering vs Prop model tanpa clustering (semua segmen)**! Table 8 hanya membandingkan waktu total training+testing seluruh korpus (`10.452 s` ~ 2,9 jam di GTX 1070 GPU) terhadap dua arsitektur jaringan yang sama sekali berbeda (`ACRNN`, `ADRNN`).
  2. Tidak dilaporkan berapa rata-rata jumlah segmen awal vs jumlah *key segments* `K` yang terpilih per utterance (*segment reduction rate* tidak diketahui!), berapa nilai *threshold* shot boundary detection, berapa *overhead* waktu clustering RBF-KMeans, maupun latensi per utterance pada CPU.
- **Potensi kebocoran normalisasi fitur global**: Section IV-D (PDF p. 7) menyebut *"normalize the extracted features with global mean and standard deviation"* tanpa menyatakan apakah statistik normalisasi dihitung hanya pada *training fold* (berbeda dengan Xia et al. 2020 yang menegaskan *train-only z-norm*).
- **Kesalahan dan inkonsistensi metodologis/numerik serius**:
  1. **Definisi WA dan UA terbalik di teks** (PDF p. 9): Penulis menulis *"weighted accuracy, the ratio between correctly classified emotion and total emotion in consistent class"* (seharusnya per-kelas/recall) dan *"un-weighted accuracy, mean the ratio with in correct predicted emotion and total emotion in whole dataset"* (itu definisi overall/weighted accuracy!).
  2. **Kontradiksi angka peningkatan normalisasi**: Teks p. 8 mengklaim normalisasi menaikkan akurasi `(0.4%)` IEMOCAP, `(0.23%)` EMO-DB, `(0.19%)` RAVDESS, padahal Table 5-7 (visual raster p. 8) menunjukkan kenaikan SI jauh berbeda: IEMOCAP `70.31% -> 72.25%` (`+1.94%`), EMO-DB `85.01% -> 85.57%` (`+0.56%`), RAVDESS `76.21% -> 77.02%` (`+0.81%`).
  3. **Ketidakjelasan fitur input clustering**: Paper menulis jarak RBF dihitung atas segmen $x = [x_1, \dots, x_P]^T$ (Eq. 5, PDF p. 5) dengan `σ_i = exp(α, S_i)` (Eq. 6, notasi tidak standar dan $\alpha$ tidak diberi nilai), tanpa menjelaskan apakah input ke K-means adalah sampel waveform mentah 500 ms (8.000 sampel pada 16 kHz) atau fitur akustik tertentu.
  4. **Pemilihan hiperparameter diuji pada tabel hasil yang sama**: Batch size & lr terbaik (`512`, `0.001`) tampak dipilih langsung berdasarkan performa SD/SI pada Tables 5-7 tanpa memisahkan *nested validation*.

## Critical Appraisal

`Mustaqeem et al. (2020)` adalah **kontra-bukti penting** bahwa ide memilih **lebih dari satu segmen non-kontigu sebelum ekstraktor fitur mendalam** sudah pernah diusulkan di SER sejak 2020. Oleh sebab itu, riset kita **tidak boleh** mengklaim kebaruan semata pada "seleksi subset non-kontigu pra-backbone". Namun, perbedaan mekanistik dan bukti empirisnya sangat tajam:
1. **Unsupervised acoustic redundancy removal vs supervised weak-label emotional saliency**: Mustaqeem menggunakan *unsupervised* K-means berbasis kemiripan RBF (memilih 1 wakil sentroid per klaster untuk mengurangi kesamaan akustik, tanpa supervisi label emosi dan tanpa kontrol anggaran komputasi eksplisit $K$ yang deterministik). Segmen hening atau segmen netral yang membentuk klaster tersendiri tetap akan dipilih sebagai *key segment*! Sebaliknya, pendekatan MIL (*PROPOSED*) belajar memberi skor saliensi emosional menggunakan supervisi lemah tingkat utterance dengan budget eksplisit.
2. **Tidak ada bukti pengurangan komputasi yang valid**: Klaim pengurangan waktu proses Mustaqeem tidak didukung oleh ablasi *all-segments vs key-segments*, tidak melaporkan *reduction rate*, dan hanya mengukur total waktu korpus di MATLAB pada GTX 1070 GPU.
3. **Kualitas pelaporan lemah**: Definisi WA/UA terbalik, kontradiksi angka normalisasi, parameter threshold/$\alpha$ hilang, dan ketiadaan kode membuat paper ini kuat sebagai pembanding konseptual *unsupervised clustering* (`B4` di `methodology.md`), tetapi bukan bukti kuat bahwa seleksi pra-backbone hemat CPU.

## Relevance to SER Segment Selection Study

Menjadi rujukan P0 utama untuk kelompok *G4* dan landasan konseptual baseline opsional **`B4` (clustering-based segment selection)** dalam `methodology.md`. Sekaligus menjadi pagar anti-overclaim agar proposal kita tidak mengklaim "seleksi multi-segmen non-kontigu sebelum backbone" sebagai hal baru tanpa membedakannya secara tegas dari *unsupervised clustering* Mustaqeem (2020).

## Implications for Proposed Study

- **Perjelas pembeda terhadap `Mustaqeem (2020)` (`PROPOSED`)**: Pembeda bukan sekadar "non-kontigu pra-backbone", melainkan: (1) *learned emotion-salient ranking* dengan supervisi lemah tingkat utterance (*attention MIL*) vs *unsupervised acoustic clustering* (yang tetap memilih wakil klaster hening/netral), (2) kontrol **budget eksplisit** ($K$ atau rasio tetap) vs $K$ dinamis berbasis threshold tak-terkendali, (3) target backbone SSL ucapan besar beku (`Emotion2Vec+ Large`) vs ImageNet CNN (`ResNet101`) atas spektrogram STFT, dan (4) evaluasi CPU *end-to-end* terablasi (*all-chunks `B1` vs selected chunks*) dengan *reduction rate* dan overhead selector terukur.
- **Desain baseline `B4` (*clustering*, `PROPOSED`)**: Bila `B4` diimplementasikan pada eksperimen, lakukan K-means pada fitur akustik ringan per chunk dengan **jumlah klaster disamakan dengan budget $K$** (budget-matched) agar perbandingan melawan MIL (`B5`), random (`B2`), dan energy (`B3`) benar-benar adil dan terukur overhead CPU-nya.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-mustaqeem-04-01` | `CLM-SER-04-01` | 2 | Section I | "In the proposed method, we select the emotional segments from whole audio, utilizing RBF based similarity measurement technique to select one segment from each cluster. The selected sequence of segments is converted into spectrograms using the STFT algorithm." | `author statement` |
| `ev-mustaqeem-04-02` | `CLM-SER-04-02` | 3 | Section III | "Primarily start K = 1, and estimate the pairwise difference if the consecutive segment difference within threshold when the difference exceeds from threshold the ‘‘K’’ value automatically increases by one unit. Due to this process, we select the value of ‘‘K’’ dynamically for clustering to make groups accordingly." | `author statement` |
| `ev-mustaqeem-04-03` | `CLM-SER-04-03` | 4 | Section III-A | "In this paper, we have done different observations on multiple frame durations to optimally select 500ms window size to convert single utterance into several segments. Single label is assigned to all segment of one utterance and give to K-mean clustering [35] algorithm to group the similar segment with each other." | `author statement` |
| `ev-mustaqeem-04-04` | `CLM-SER-04-04` | 7 | Section IV-D | "The recommended system was implemented in MATLAB 2019b utilizing the neural network toolbox for features extraction, model training, and evaluations. The data are divided into training and testing folds with an 80:20 % ratio and generated spectrograms of every segment. The suggested model was trained and evaluated on a single NVIDIA GeForce GTX 1070, 8 GB on-board memory GPU system." | `author statement` |
| `ev-mustaqeem-04-05` | `CLM-SER-04-05` | 8 | Section IV-E | "Table 8 illustrated the processing time of the model which indicates that the proposed model takes less time in training and testing due to the efficient strategy of the model. In the proposed model we didn’t take all segments of each utterance, but we just select one segment form each cluster as a key segment that represent the whole cluster and train a model on that selected cluster." | `author statement` |
| `ev-mustaqeem-04-06` | `CLM-SER-04-06` | 9 | Section IV-F | "Similarly, we find out the weighted accuracy, the ratio between correctly classified emotion and total emotion in consistent class. The un-weighted accuracy, mean the ratio with in correct predicted emotion and total emotion in whole dataset." | `author statement` |
| `ev-mustaqeem-04-07` | `CLM-SER-04-07` | 1 | Abstract | "The robustness and effectiveness of the suggested SER model is proved from the experimentations when compared to state-of-the-art SER methods with an achieve up to 72.25%, 85.57%, and 77.02% accuracy over IEMOCAP, EMO-DB, and RAVDESS dataset, respectively." | `author statement` |
| `ev-mustaqeem-04-08` | `CLM-SER-04-08` | 7 | Section IV-D | "We separated each utterance into multiple segments ‘‘fs’’ with respect to time ‘‘t’’ with 25% overlapping to select the sequence" | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
