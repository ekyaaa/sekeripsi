# Paper Source Notes

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, Publisher Version of Record, IEEE Xplore; tidak untuk redistribusi publik)

## Total PDF Pages

12 (halaman cetak jurnal: 7539-7550)

## Abstract (verified summary or excerpt)

Penulis mengusulkan kerangka *Multi-Scale Mixed Feature-Based Multiple Instance Learning* (`MSMF-MIL`) untuk SER yang memperlakukan setiap utterance sebagai bag dan segmen di dalamnya sebagai instance. Kerangka menggabungkan tiga model terpisah lintas skala: model CNN-MIL tingkat frame (MFCC), model CNN-MIL tingkat utterance (blok spektrogram), dan model ResNet18 pralatih tingkat segmen (log Mel-spectrogram), lalu memadukan vektor probabilitas softmax ketiga cabang secara berbobot. Evaluasi pada IEMOCAP (4 kelas, 4.490 sampel), Emo-DB (4 kelas, 339 sampel), dan URDU (4 kelas, 400 sampel) melaporkan 67,76% WA / 58,39% UA (IEMOCAP), 93,80% WA / 91,92% UA (Emo-DB), dan 95,75% WA/UA (URDU).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section I: Introduction (PDF p. 1-2, cetak 7539-7540): Motivasi distribusi emosi tidak seragam di consumer electronics, pengantar MIL, dan ringkasan 3 kontribusi MSMF-MIL.
- Section II: Related Work (PDF p. 2-3, cetak 7540-7541): Tinjauan fitur/model SER (Table I) dan perkembangan MIL klasik, neural MIL (Ilse et al., Mao et al., Fu et al.).
- Section III: Proposed Framework (PDF p. 3-6, cetak 7541-7544): Arsitektur 3 cabang (Fig. 1), Formulasi MIL Frame-level (Eq. 1-5), Utterance-level, Segment-level ResNet18 (Eq. 6), Late Fusion (Eq. 7), dan Algorithm 1.
- Section IV: Experiments (PDF p. 6-10, cetak 7544-7548): Datasets (Table II), ekstraksi fitur & parameter model, hasil ablasi (Table III), perbandingan SOTA (Table IV), matriks konfusi (Fig. 2), efisiensi komputasi (Table V), visualisasi top-8 bobot attention (Fig. 3), serta studi parameter panjang window, ukuran blok gambar, dan rasio fusi (Tables VI-VIII).
- Section V: Conclusion & References (PDF p. 10-12, cetak 7548-7550): Kesimpulan, keterbatasan fitur MFCC/spektrogram tanpa model pralatih SSL, dan 58 referensi + biografi penulis.

## Tables & Figures Relevant to Thesis

- **Fig. 1** (PDF p. 4, cetak 7542): Diagram arsitektur lengkap `MSMF-MIL` yang memperlihatkan 3 cabang berjalan paralel penuh pada 100% input audio (Frame CNN-MIL, Segment Pretrained ResNet-18, Utterance CNN-MIL) dan digabungkan di akhir (`Fuse & Softmax`).
- **Algorithm 1** (PDF p. 6, cetak 7544): Prosedur pelatihan 3 model secara terpisah (`Model_1`, `Model_2`, `Model_3`), termasuk baris 5 yang secara eksplisit mewariskan label utterance $y$ ke setiap segmen ResNet18 (`The emotional label of seg_i inherits from y`).
- **Table II** (PDF p. 6, cetak 7544): Distribusi 4 kelas pada IEMOCAP (`4,490`: Angry `1,103`, Happy `595`, Sad `1,084`, Neutral `1,708`), Emo-DB (`339`: `127/71/62/79`), URDU (`400`: `100` per kelas).
- **Table III** (PDF p. 7, cetak 7545): Ablasi per cabang dan fusi pada IEMOCAP, Emo-DB, dan URDU (mencatat bahwa pada URDU, `segment-level ResNet18` saja `97,00%` mengungguli `MSMF-MIL` `95,75%`).
- **Fig. 2 & Table IV** (PDF p. 8, cetak 7546): Confusion matrices (memperlihatkan recall `happy` IEMOCAP kolaps ke `0.12`, dengan `0.50` terklasifikasi `neutral` dan `0.23` `sad`) serta perbandingan dengan 10+ baseline.
- **Table V** (PDF p. 9, cetak 7547): Efisiensi komputasi pada IEMOCAP (`TIM-Net`: `0.51M` param, `0.952M` mem, `75.39 samples/s` GPU train, `3.18 ms/samples` test; `BLSTM-DSA`: `2.44M`, `4.9M`, `41.27 samples/s`, `3.89 ms/samples`; `MSMMF-MIL`: `14.0M`, `53.48M`, `26.82 samples/s`, `4.61 ms/samples`).
- **Fig. 3** (PDF p. 9, cetak 7547): Visualisasi pasca-pelatihan terhadap 8 instance dengan skor attention tertinggi per kelas pada cabang frame-level (bukan *hard top-K pruning*).
- **Tables VI, VII, VIII** (PDF p. 10, cetak 7548): Sweep panjang window frame (`0.255 s`, `0.335 s`, **`0.415 s`**, `0.495 s`), ukuran blok gambar spektrogram (`(480,40,3)`, **`(480,80,3)`**, `(480,160,3)`), dan rasio fusi (`0.33:0.33:0.33` terbaik).
