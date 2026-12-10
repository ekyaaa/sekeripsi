# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1):** Dataset SER berukuran relatif kecil sehingga model deep learning kompleks dari awal kesulitan mencapai kenaikan besar sebagaimana di ASR. Paper bertujuan mengeksplorasi `wav2vec 2.0` sebagai *frozen feature extractor* untuk SER, memperkenalkan kombinasi *trainable weighted average* lintas lapisan, membandingkan `wav2vec 2.0` tanpa vs dengan fine-tuning ASR, serta menganalisis kontribusi tiap lapisan terhadap pengenalan emosi.

## Methodology & Experimental Setup

- **Backbone beku (*frozen feature extractor*, PDF pp. 1-2):** Memakai `wav2vec 2.0 base` (`768`-dim, `12` blok Transformer, stride `20 ms`, receptive field lokal `25 ms`), membandingkan `Wav2vec2-PT` (`wav2vec_small.pt`, LibriSpeech 960h) dan `Wav2vec2-FT` (`wav2vec_small_960h.pt`, ASR 960h). Penulis secara eksplisit tidak memakai `large` karena tidak melihat peningkatan performa signifikan sambil menurunkan kebutuhan komputasi (PDF p. 2). Seluruh bobot `wav2vec 2.0` tetap **tidak diubah (*unaltered/frozen*)** selama pelatihan downstream.
- **Representasi fitur & normalisasi (PDF pp. 2-3):** Membandingkan output *local encoder* (`f_0`), output *contextualized encoder* terakhir (`f_12`), dan *trainable weighted average* semua 13 lapisan (`f_0..f_12`, mirip ELMo), plus baseline magnitude spectrogram (window 25 ms, hop 10 ms) dan `eGeMAPS` LLDs (openSMILE, 10 ms dirata-rata per 2 frame menjadi 20 ms). Membandingkan **speaker normalization** (mean/std atas seluruh data penutur tersebut, termasuk saat test) versus **global normalization** (mean/std dihitung hanya dari data latih).
- **Arsitektur downstream & pemotongan durasi (PDF pp. 2-3):**
  - `Dense`: 2 *pointwise Conv1D* (128 filter, ReLU, dropout 0.2) per frame -> *global average pooling* -> softmax.
  - `LSTM`: mengganti lapisan dense kedua dengan LSTM.
  - `Fusion`: menggabungkan cabang `wav2vec 2.0` dan cabang `eGeMAPS` setelah dense pertama.
  - **Batasan komputasi panjang input:** Waveform IEMOCAP dipangkas maksimal **15 detik** saat ekstraksi fitur (hanya 2% > 15s), dan panjang sekuens input ke model downstream dibatasi **400 frame (8 detik)** untuk IEMOCAP dan **250 frame (5 detik)** untuk RAVDESS.
  - Pelatihan: batch 32, Adam LR `0.001`, early stopping patience 4, diulang pada **5 random seed**.
- **Pengukuran runtime/efisiensi (CPU/GPU latency, RTF, RAM, FLOPs):** `Not reported`.

## Dataset / Domain / Sample Size

- **IEMOCAP (PDF p. 3, Sec. 2.5):** ~12 jam total (5 sesi, 10 penutur); disaring menjadi 4 kelas (`anger, happiness+excitement, sadness, neutral`, membuang kelas lain dan *no-majority agreement*). Evaluasi **5-fold leave-one-session-out CV**, dengan 1 dari 4 sesi latih dipakai untuk early stopping. (Jumlah tepat `N` pasca-filter tidak disebutkan angkanya secara eksplisit di teks, merujuk konvensi standar.)
- **RAVDESS (PDF p. 3, Sec. 2.5):** 24 aktor (12M/12F), 2 kalimat, speech + song (`104` vokalisasi/aktor), `neutral` dan `calm` digabung menjadi **7 kelas**; split tetap: 20 aktor train, aktor 20-22 val, aktor 22-24 test (indeks batas agak ambigu di teks: "first 20 actors... actors 20-22... actors 22-24", seharusnya 20/2/2).

## Evaluation Metrics & Statistical Methods

- **Metrik utama (PDF pp. 3-4):** Average recall across emotion classes (`UAR`, %) dilaporkan sebagai **`mean ± std` lintas 5 random seed**. Tidak ada pelaporan WA, Macro F1, confusion matrix, atau uji signifikansi formal.

## Key Findings (Author Statement Only)

- (PDF p. 3, Table 1, speaker normalization, `Dense`):
  - **IEMOCAP UAR (%):** `eGeMAPS` `52.4 ± 0.1`, `Spectrogram` `49.8 ± 1.0`; `Wav2vec2-PT` Local enc `60.3 ± 0.7`, Cont. enc (lapisan akhir) `58.5 ± 0.6`, **All layers `67.2 ± 0.7`**; `Wav2vec2-FT` Local enc `57.3 ± 1.0`, Cont. enc `44.6 ± 1.0`, All layers `63.8 ± 0.3`.
  - **RAVDESS UAR (%):** `eGeMAPS` `57.0 ± 2.4`, `Spectrogram` `44.5 ± 0.8`; `Wav2vec2-PT` Local enc `65.4 ± 1.7`, Cont. enc `69.0 ± 0.2`, **All layers `84.3 ± 1.7`**; `Wav2vec2-FT` Local enc `58.8 ± 2.7`, Cont. enc `37.5 ± 3.0`, All layers `68.7 ± 0.9`.
- (PDF pp. 3-4, Sec. 3 & Fig. 2): `Wav2vec2-PT` mengungguli `Wav2vec2-FT` pada semua kondisi; lapisan akhir `Wav2vec2-FT` anjlok drastis (`44.6%` IEMOCAP, `37.5%` RAVDESS) karena fine-tuning ASR membuang informasi prosodi seperti *pitch* yang esensial bagi emosi. Lapisan tengah menerima bobot `alpha_i` tertinggi dan stabil lintas 5 seed.
- (PDF p. 4, Table 2, `Wav2vec2-PT All layers`):
  - Peralihan dari **Speaker Normalization** ke **Global Normalization (train-only)** menurunkan UAR IEMOCAP dari `67.2 ± 0.7%` ke **`65.8 ± 0.3%`**, dan menurunkan UAR RAVDESS tajam dari `84.3 ± 1.7%` ke **`75.7 ± 2.3%`**.
  - Mengganti `Dense` dengan `LSTM` pada global norm **tidak meningkatkan performa** (`64.8 ± 1.9%` IEMOCAP, `74.6 ± 3.7%` RAVDESS vs `65.8%` dan `75.7%`).
  - **`Fusion` (`wav2vec 2.0 + eGeMAPS`)** memberi peningkatan moderat pada global norm (`66.3 ± 0.7%` IEMOCAP, `77.5 ± 1.0%` RAVDESS), menunjukkan fitur `wav2vec 2.0` belum menangkap seluruh informasi prosodi dalam `eGeMAPS`.

## Explicit Limitations

Author statement:
- (PDF p. 3, Footnote 3): Membuang sampel tanpa kesepakatan mayoritas (*no-agreement*) dan kelas non-target bukanlah praktik ideal, namun dilakukan demi keterbandingan dengan literatur.
- (PDF p. 4): *Speaker normalization* mengasumsikan tersedianya banyak sampel tambahan dari penutur uji saat inferensi, yang lebih restriktif dibanding *global normalization*.
- (PDF p. 4): `wav2vec 2.0` tidak mengandung seluruh informasi prosodi yang dibutuhkan SER sehingga fusi dengan `eGeMAPS` masih memberi kenaikan.

Analytical observation:
- **Receptive field penuh saat pemotongan downstream (Analytical inference berdasarkan PDF p. 2):** Meskipun input downstream dipotong menjadi 8s/5s, ekstraksi fitur `wav2vec 2.0` tetap dijalankan pada keseluruhan waveform (hingga 15s), sehingga biaya komputasi Transformer penuh tidak benar-benar terhemat oleh pemotongan di tahap downstream saja.
- **Evaluasi RAVDESS berbasis split tunggal & gabungan speech+song:** Split tetap hanya 2 aktor test pada RAVDESS memiliki varians tinggi (terlihat dari std `±1.7%` sampai `±3.7%`), dan penggabungan speech + song membuat angkanya tidak dapat dibandingkan langsung dengan studi RAVDESS-speech-only.
- **Tidak ada pengukuran efisiensi sistem aktual:** Klaim penghematan komputasi dari memilih `base` dibanding `large` dan memangkas panjang 15s/8s tidak disertai angka latensi, RTF, RAM, atau FLOPs.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Paper ringkas, jelas, dan sangat jujur secara metodologis (melaporkan 5 seed `mean ± std`, memisahkan speaker-norm vs global-norm, dan menyoroti batas pembuangan *no-agreement* pada footnote). Temuan bahwa (1) lapisan tengah SSL umum paling informatif bagi SER, (2) fine-tuning ASR merusak fitur emosi, (3) normalisasi per-speaker memberi keuntungan realistis hanya jika multi-utterance penutur tersedia saat test, dan (4) `eGeMAPS` tetap membawa informasi prosodi komplementer, merupakan fondasi kuat dalam literatur SER berbasis SSL beku.

## Implications for Proposed Study

- **Disiplin normalisasi fitur anti-leakage (`PROPOSED`):** Menguatkan `methodology.md` bahwa seluruh scaler fitur akustik ringan (untuk MIL selector `B5` dan `B6`) wajib memakai **global normalization dari *train split* saja**, bukan *test-time per-speaker normalization* (karena pada inferensi utterance tunggal per panggilan tidak tersedia kumpulan audio penutur uji).
- **Peran fitur akustik ringan komplementer:** Bukti bahwa `eGeMAPS` melengkapi fitur SSL umum mendukung rasionalitas penggunaan fitur akustik/prosodi ringan (MFCC, F0/pitch, RMS, ZCR, atau subset eGeMAPS) sebagai input selector MIL ringan sebelum backbone.
- **Kesederhanaan kepala klasifikasi & pemotongan durasi:** Temuan bahwa `Dense` sederhana + *global average pooling* mengungguli `LSTM` pada representasi SSL beku mendukung penggunaan head agregasi/klasifikasi ringan yang terkontrol antar baseline `B0-B6`. Selain itu, pemangkasan naif 15s/8s di Pepino memperlihatkan bahwa memproses penuh lalu memotong di akhir tidak menghemat biaya Transformer, berbeda dengan seleksi *hard top-K* sebelum backbone.

## Relevance to SER Segment Selection Study

Referensi klasik *frozen SSL feature extraction* untuk SER (G2): mendokumentasikan perilaku lapisan SSL beku, bahaya *speaker normalization* saat test, komplementaritas fitur prosodi (`eGeMAPS`), serta keterbatasan pemangkasan durasi naif untuk efisiensi komputasi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-pepino-10-01` | `CLM-SER-10-01` | 2 | Section 2.2 | "In both cases, we used the base model as we did not see significant performance improvements when using the large one, and it allowed us to reduce computational requirements." | `author statement` |
| `ev-pepino-10-02` | `CLM-SER-10-02` | 2 | Section 2.4 | "During the training of the downstream model, the weights of the wav2vec 2.0 model remain unaltered, so it serves as a feature extractor." | `author statement` |
| `ev-pepino-10-03` | `CLM-SER-10-03` | 2 | Section 2.4 | "For computational reasons, we used a maximum sequence length of 400 for IEMOCAP and 250 for RAVDESS, as input to the network. This is equivalent to 8 seconds and 5 seconds, respectively." | `author statement` |
| `ev-pepino-10-04` | `CLM-SER-10-04` | 3 | Section 3 | "We can also see that the wav2vec2-PT features perform better than wav2vec2-FT features in all cases. In particular, the model using only the contextualized encoder outputs for the wav2vec2-FT model has the worst results in the table." | `author statement` |
| `ev-pepino-10-05` | `CLM-SER-10-05` | 3 | Section 3 | "Further, Table 1 shows that using a weighted average of the transformer blocks outputs along with the local encoder outputs (rows labelled \"All layers\") results in better performance than using only the local or the contextual encoder outputs." | `author statement` |
| `ev-pepino-10-06` | `CLM-SER-10-06` | 4 | Section 3 | "Comparing the first and the second line in Table 2, we can see that results significantly degrade when doing global normalization. This is expected since normalization by speaker helps the model focus on the emotion characteristics by eliminating part of the speaker information." | `author statement` |
| `ev-pepino-10-07` | `CLM-SER-10-07` | 4 | Section 4 | "Further, we found that the combination of the wav2vec 2.0 features with a set of prosodic features gave additional gains, suggesting that the wav2vec 2.0 model does not contain all the prosodic information needed for emotion recognition." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
