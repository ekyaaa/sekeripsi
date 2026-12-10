# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/04 - Mustaqeem (2020) - Clustering-Based Speech Emotion Recognition.pdf`. **Nomor halaman fisik PDF (1-based)** adalah `1` sampai `15`, berkorespondensi dengan halaman cetak jurnal `79861` sampai `79875`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0). Catatan akses ekstraksi: teks prosa & caption memiliki *text layer* penuh; seluruh isi sel Tables 1-17 dan Figures 1-11 berupa gambar raster dan telah diinspeksi secara visual langsung dari halaman PDF.

## Total PDF Pages

15 (halaman cetak jurnal 79861-79875)

## Abstract (verified summary or excerpt)

Penulis mengusulkan kerangka SER berbasis pemilihan segmen kunci (*key sequence segment selection*) menggunakan pengelompokan *K-means* dengan ukuran kesamaan *Radial Basis Function* (RBF) sebelum ekstraksi spektrogram STFT, fitur `FC-1000` dari `ResNet101` pralatih, normalisasi mean/standar deviasi, dan klasifikasi *deep BiLSTM* 2 lapis + Softmax. Penulis mengklaim pemrosesan segmen kunci mengurangi kompleksitas komputasi dan meningkatkan akurasi pada IEMOCAP (`72.25%`), EMO-DB (`85.57%`), dan RAVDESS (`77.02%`).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract, Index Terms, Section I. Introduction** (PDF p. 1-2; cetak 79861-79862): Motivasi, ringkasan metode RBF K-means + ResNet101 + BiLSTM, 4 klaim kontribusi.
- **Section II. Literature Review of SER** (PDF p. 2-3; cetak 79862-79863): Tinjauan CNN/LSTM/transfer learning.
- **Section III. Proposed Technique of SER** (PDF p. 3-6; cetak 79863-79866):
  - **III-A. Pre-processing and Sequence Selection** (PDF p. 4): Segmentasi `500 ms`, penentuan $K$ dinamis ala *shot boundary detection* (threshold selisih pasangan berurutan), *K-means* dengan RBF, ambil 1 segmen terdekat ke sentroid tiap klaster.
  - **III-B. Similarity Measuring Based on RBF** (PDF p. 4-5): Formulasi 1-D Gaussian RBF (Eq. 1-7) dengan lebar adaptif $\sigma_i = \exp(\alpha, S_i)$.
  - **III-C. CNN Feature Extraction and RNN** (PDF p. 5-6): STFT spectrogram, fitur `FC-1000` ResNet101, persamaan LSTM (Eq. 8-14).
  - **III-D. Bi-Directional LSTM** (PDF p. 6): BiLSTM 2 lapis, Adam lr `0.001`, validasi 20%, cross-entropy.
- **Section IV. Experimental Setup and Results** (PDF p. 6-11; cetak 79866-79871):
  - **IV-A/B/C. Datasets** (PDF p. 6-7): IEMOCAP (4 kelas, 5.531 utterance), EMO-DB (7 kelas, 535 utterance), RAVDESS (8 kelas, 1.440 utterance); Tables 2-4.
  - **IV-D. Experimental Evaluation** (PDF p. 7): Overlap `25%`, MATLAB 2019b, NVIDIA GeForce GTX 1070 8 GB GPU.
  - **IV-E. Model Optimization** (PDF p. 7-8): Pengaruh batch size, lr, normalisasi (Tables 5-7), dan perbandingan waktu proses total (Table 8).
  - **IV-F. Speaker Independent Performance** (PDF p. 8-10): 5-fold CV berbasis penutur/sesi, Tables 9-11, Figures 4-6.
  - **IV-G. Speaker Dependent Performance** (PDF p. 10-11): 80:20 random shuffle, Tables 12-14, Figures 7-9.
- **Section V. Discussion** (PDF p. 11-13; cetak 79871-79873): Perbandingan SOTA (Tables 15-17) dan perbandingan backbone CNN (Figures 10-11).
- **Section VI. Conclusion and Future Work** (PDF p. 13; cetak 79873).
- **References & Author Biographies** (PDF p. 13-15; cetak 79873-79875).

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 4, diinspeksi visual): Diagram arsitektur: `Input speech -> Segments -> K-mean Clustering -> Key-Segment Sequence -> STFT -> Spectrograms -> Resnet 101 Architecture -> Normalization -> Bidirectional LSTM -> Output`.
- **Tables 2-4** (PDF p. 7, gambar raster, diinspeksi visual): Distribusi kelas IEMOCAP (`5.531`: Anger 1103, Sad 1084, Happy 1636, Neutral 1708), EMO-DB (`535`), RAVDESS (`1.440`).
- **Tables 5-7** (PDF p. 8, gambar raster, diinspeksi visual): Akurasi SD/SI un-normalized vs normalized pada variasi batch size (256/512/1024) dan lr (0.01/0.001/0.0001).
- **Table 8** (PDF p. 8, gambar raster, diinspeksi visual): Waktu proses total korpus (`ACRNN`: IEMOCAP 13487 s, EMO-DB 6811 s; `ADRNN`: IEMOCAP 13887 s, EMO-DB 7187 s; `Prop model`: IEMOCAP **10452 s**, RAVDESS **6250 s**, EMO-DB **5396 s**).
- **Tables 9-11 & Figures 4-5** (PDF p. 9, gambar raster, diinspeksi visual): Precision, Recall, F1, Weighted & Un-weighted per kelas (SI).
- **Tables 15-17 & Figures 10-11** (PDF p. 12, gambar raster, diinspeksi visual): Perbandingan SD/SI terhadap baseline literatur dan variasi CNN (AlexNet, VGG-16, VGG-19, ResNet-50, Proposed/ResNet-101).
