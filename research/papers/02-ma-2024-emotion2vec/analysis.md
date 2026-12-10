# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1):** Fitur tradisional seperti Filter Banks (FBanks) atau MFCCs kurang kaya informasi semantik untuk tugas emosi, sedangkan model speech SSL umum (wav2vec 2.0, HuBERT, WavLM) tidak sepenuhnya sesuai untuk tugas emosional dan membutuhkan biaya komputasi besar jika di-*fine-tune*. Tujuan paper adalah membangun `emotion2vec`, model representasi emosi suara universal pertama melalui pra-latih *self-supervised online distillation* agar fitur dari backbone beku dapat digunakan lintas tugas dan lintas bahasa hanya dengan melatih *linear layers* ringan.

## Methodology & Experimental Setup

- **Arsitektur & inisialisasi (PDF pp. 2-4, 11):** Jaringan *teacher-student* berarsitektur sama yang diinisialisasi dari bobot pra-latih `data2vec` (`audio_base_ls.pt`) atau `data2vec 2.0` (`base_libri.pt`, keduanya dipra-latih pada LibriSpeech 960 jam). Feature extractor `F` berupa 7-layer 1-D CNN (kernel `(5, 2, 2, 2, 2, 2, 2)`, stride `(10, 3, 3, 3, 3, 2, 2)`, downsampling `320x`) mengubah audio mentah `16,000 Hz` mono menjadi representasi `50 Hz` berdimensi `512`, lalu diproyeksikan linear ke `768`. Backbone Transformer terdiri dari 12 blok (`768` dim, `3072` bottleneck, `12` attention heads); varian `data2vec 2.0` menambahkan 4-layer 1-D CNN decoder (channel `384`, kernel `7`) untuk *MAE-style* encoding hanya pada bagian tidak termasker. Total parameter upstream: `93.79M`.
- **Objektif pra-latih (PDF pp. 2-4):** *Online distillation* (student diperbarui via backpropagation, teacher backbone via EMA dengan `tau` naik linear `0.999 -> 0.99999`, target adalah rata-rata top `k = 8` blok Transformer teacher). Total loss `L = L_Frm + alpha * L_Utt` (`alpha = 1`), menggabungkan MSE frame termasker (`p = 0.5`, panjang mask `l = 5`) dan MSE utterance-level (3 metode: *Token*, *Chunk*, *Global*; *Chunk* terbaik pada Table 10).
- **Komputasi pra-latih (PDF p. 4):** 4 NVIDIA A10 Tensor Core GPUs (simulasi 16 GPU via update frequency 4), 100 epoch, ~37 menit/epoch, dynamic batch max `1e6` token, Adam LR `7.5e-5`, cosine scheduler 5% warm-up.
- **Evaluasi downstream (PDF pp. 3-6, 12):** Backbone `emotion2vec` dibekukan (*frozen*), lalu melatih 2 *linear layers* (dimensi hidden `256`) dengan ReLU di antaranya (gaya SUPERB, `0.20M` parameter downstream) untuk SER/sentiment, atau 2-layer GRU untuk tugas sekuensial.
- **Efisiensi inferensi (CPU/GPU latency, RTF, RAM):** `Not reported` pada PDF ini.

## Dataset / Domain / Sample Size

- **Pra-latih SSL tidak berlabel (`Emo-262`, PDF pp. 5, 11):** 5 korpus bahasa Inggris dengan total `169,053` utterance / `262.0` jam:
  - `IEMOCAP`: 5,531 utt, 7.0 h, 10 spk, 5 emo (Act) - **`Pretrain = ✓` dan `Downstream = ✓`**
  - `MELD`: 13,847 utt, 12.2 h, 407 spk, 7 emo (Friends TV) - **`Pretrain = ✓` dan `Downstream = ✓`**
  - `CMU-MOSEI`: 44,977 utt, 91.9 h, 1,000 spk, 7 emo (YouTube) - **`Pretrain = ✓` dan `Downstream = ✓`**
  - `MEAD`: 31,792 utt, 37.3 h, 60 spk, 8 emo (Act) - `Pretrain = ✓`, `Downstream = ✗`
  - `MSP-Podcast (V1.8)`: 72,969 utt, 113.5 h, 10,000+ spk, 8 emo (Podcast) - `Pretrain = ✓`, `Downstream = ✗`
- **Evaluasi downstream tambahan (`Pretrain = ✗`, PDF pp. 5, 12):** 13 korpus (CMU-MOSI, RAVDESS-Speech, RAVDESS-Song, SAVEE, M3ED Mandarin, EmoDB Jerman, EMOVO Italia, CaFE Prancis, SUBESCO Bangla, ShEMO Persia, URDU, AESDD Yunani, RESD Rusia). Semua audio diseragamkan menjadi single-channel `16k Hz`.

## Evaluation Metrics & Statistical Methods

- **Metrik (PDF pp. 5-8):** Weighted Accuracy (`WA`), Unweighted Accuracy (`UA`), dan Weighted Average F1 (`WF1`) untuk SER/sentiment; `UAR` dan `MacroF1` pada tugas Emotion Prediction in Conversation (Table 6).
- **Protokol validasi (PDF pp. 6, 12):**
  - IEMOCAP (4 kelas: `happy + excited` digabung, 5,531 utt): 5-fold *leave-one-session-out* CV (20% train sebagai validasi) dan 10-fold *leave-one-speaker-out* CV (8 train / 1 val / 1 test), plus varian bertanda `*` di mana fold validasi sama dengan fold test.
  - MELD & RESD & CMU-MOSI/MOSEI: mengikuti split resmi.
  - RAVDESS, SAVEE, dan 8 dari 9 dataset lintas bahasa: **"random leave-one-out 10-fold CV"** (setiap fold seluruh sampel dibagi acak 80/10/10 train/val/test).
- **Uji signifikansi statistik / interval kepercayaan:** `Not reported` (tidak ada simpangan baku antar-fold, CI, maupun uji berpasangan).

## Key Findings (Author Statement Only)

- (PDF p. 6, Table 2): Pada IEMOCAP 4 kelas dengan protokol SUPERB linear probe (backbone frozen, `0.20M` downstream params), `emotion2vec` (`93.79M` upstream params) mencapai **WA `71.79%`** pada 5-fold LOSO (dengan val terpisah) dan **`72.94%`** pada 10-fold leave-one-speaker-out, melampaui `data2vec 2.0` (`68.58%`), `WavLM+` (`67.98%`), `Vesper-4` (`68.40%`), `Vesper-12` (`70.70%`), serta model large `wav2vec 2.0 large` (`65.64%`), `HuBERT large` (`67.62%`), dan `WavLM large` (`70.03%`). Ketika validasi=test (`*`), WA naik menjadi `74.48%` (5-fold) dan `77.64%` (10-fold).
- (PDF p. 6, Table 3 & Table 4): Pada MELD, RAVDESS, SAVEE, dan 9 korpus bahasa lain (termasuk EmoDB `84.34%` WA / `84.85%` UA), `emotion2vec` mengungguli `WavLM-base`, `WavLM-base+`, `data2vec`, dan `data2vec 2.0` pada seluruh korpus yang dilaporkan.
- (PDF p. 7-8, Table 5-7): Fitur `emotion2vec` beku juga meningkatkan performa pada RAVDESS-Song (`85.0%` WA), IEMOCAP EPC (`77.19%` UAR speech-only), dan sentiment analysis CMU-MOSI (`69.16%` WF1) / CMU-MOSEI (`76.56%` WF1).
- (PDF p. 13, Table 8-11): Inisialisasi dari `data2vec 2.0` (`71.79%` WA) jauh mengungguli cold start (`61.34%` WA); pra-latih hanya dengan utterance loss gagal (`28.96%` WA), kombinasi frame + utterance loss dengan fitur downstream frame-level mencapai `71.79%` WA (vs utterance embedding `62.77%` WA); metode *Chunk* (`71.79%` WA) mengungguli *Token* (`70.46%`) dan *Global* (`70.30%`); bobot `alpha = 1` terbaik (`72.14%` WA pada Table 11).

## Explicit Limitations

Author statement:
- (PDF p. 9, Limitation): `emotion2vec` masih memerlukan pelatihan model downstream terpisah untuk tiap tugas emosi yang berbeda.
- (PDF p. 9, Limitation): Belum dieksplorasi apakah informasi identitas penutur (*speaker information*) terhapus dari representasi `emotion2vec` (kritis untuk TTS emosional).
- (PDF p. 8, Conclusion): Penskalaan ke data dan parameter lebih besar (*scaling law*) masih merupakan pekerjaan masa depan pada saat paper ini ditulis.

Analytical observation:
- **Paparan data hulu pada evaluasi in-domain (Analytical inference berdasarkan Table 1 PDF p. 5 & Appendix B.1 PDF p. 11):** Seluruh audio `IEMOCAP` (5,531 utt), `MELD`, dan `CMU-MOSEI` ikut dipakai selama pra-latih SSL tidak berlabel (`Pretrain = ✓` dan `Downstream = ✓`). Meskipun tanpa label emosi, encoder telah terpapar distribusi akustik, mikrofon, dan penutur test set IEMOCAP sebelum evaluasi downstream.
- **Speaker-dependent CV pada dataset non-IEMOCAP (Analytical inference berdasarkan Appendix B.2-B.3 PDF p. 12):** Penggunaan *"random leave-one-out 10-fold CV"* (80/10/10 acak) pada RAVDESS, SAVEE, EmoDB, dan 7 korpus lain berarti penutur yang sama dapat muncul di train dan test, berpotensi menggelembungkan skor lintas bahasa dibandingkan protokol *speaker-independent*.
- **Inkonsistensi angka kecil pada ablasi (Analytical inference):** Tabel 2, 8, 9, dan 10 melaporkan `71.79%` WA untuk konfigurasi `data2vec 2.0 + Chunk + alpha=1`, sedangkan Tabel 11 melaporkan `72.14%` WA untuk `alpha=1` (selisih 0.35% tanpa penjelasan variasi seed).
- **Tidak ada evaluasi efisiensi inferensi maupun seleksi segmen:** Paper sama sekali tidak melaporkan latency, RTF, RAM, atau pemrosesan subset segmen.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Paper menyediakan bukti kuat bahwa pra-latih SSL lanjutan pada data emosi (262 jam) dengan kombinasi *frame-level* dan *utterance-level chunk distillation* menghasilkan representasi beku `768`-dim yang sangat kompetitif untuk SER hanya dengan probe linear. Namun, klaim keunggulan atas baseline SSL pada IEMOCAP harus dibaca dengan kehati-hatian karena (1) IEMOCAP audio ikut masuk korpus pra-latih SSL (`Emo-262`), (2) evaluasi lintas bahasa memakai split acak *speaker-dependent*, dan (3) tidak ada uji signifikansi atau variasi multi-seed.
- **Batas atribusi untuk skripsi:** Paper ACL 2024 ini **tidak boleh** dikutip sebagai bukti spesifikasi, ukuran (~300M), dimensi (`1024`), kelas emosi (9 kelas), atau performa checkpoint `Emotion2Vec+ Large`. Kedua artefak ini memiliki arsitektur, korpus latih, dan status peer-review yang berbeda (detail `Emotion2Vec+ Large` hanya berasal dari model card/config resmi).

## Implications for Proposed Study

- **Pemisahan sitasi wajib (`PROPOSED`):** Sitasi Ma et al. (2024, ID `02`) digunakan untuk fondasi konseptual keluarga `emotion2vec` (online distillation frame+utterance, 16 kHz -> 50 Hz, efektivitas representasi beku + head linear), sedangkan spesifikasi teknis `Emotion2Vec+ Large` dicatat terpisah sebagai dokumentasi checkpoint teknis resmi (bukan klaim paper ACL).
- **Implikasi risiko kontaminasi hulu:** Karena bahkan `emotion2vec` dasar sudah memaparkan audio IEMOCAP dan MELD saat SSL pre-training (dan `emotion2vec+ seed` selanjutnya di-fine-tune pada EmoBox), skripsi tidak boleh mengklaim evaluasi pada IEMOCAP sebagai *unseen domain/zero-shot*. Desain eksperimen sebaiknya menggunakan perbandingan relatif berpasangan pada backbone yang sama (`B0/B1` vs `B2-B6`) dengan linear/MLP classifier terlatih per fold, serta melengkapi dengan validasi korpus eksternal di luar `Emo-262`/EmoBox jika feasible.
- **Implikasi representasi fitur (`PROPOSED`):** Temuan Appendix C.2 bahwa representasi frame-level (`71.79%`) jauh melampaui utterance-token (`62.77%`) mendukung kehati-hatian dalam memilih *granularity* dan strategi agregasi output chunk dari backbone beku.

## Relevance to SER Segment Selection Study

Landasan utama keluarga backbone `emotion2vec` (G2): menjelaskan mekanisme pra-latih SSL *online distillation*, format input 16 kHz -> 50 Hz, paradigma *frozen feature extraction*, serta membuktikan secara eksplisit bahwa korpus IEMOCAP dan MELD sudah termasuk dalam korpus pra-latih `Emo-262`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-ma-02-01` | `CLM-SER-02-01` | 1 | Introduction | "Self-supervised pre-training is performed on 262 hours of open-source emotion data with an online distillation paradigm to obtain emotion2vec." | `author statement` |
| `ev-ma-02-02` | `CLM-SER-02-02` | 3 | Figure 1 | "When a specific downstream task is performed (right), the pre-trained emotion2vec is frozen and a lightweight downstream model is trained." | `author statement` |
| `ev-ma-02-03` | `CLM-SER-02-03` | 4 | Section 4.1 | "Given the raw audio input X at a 16000 Hz sample rate, the output representations Z are 50 Hz with dimension 512. Then a linear projection for dimension transformation from 512 to 768 is applied, followed by the mask operation to construct the input for the backbone network B." | `author statement` |
| `ev-ma-02-04` | `CLM-SER-02-04` | 5 | Section 4.3 | "Speech data is extracted from these datasets and uniformly processed into a single channel of 16k Hz." | `author statement` |
| `ev-ma-02-05` | `CLM-SER-02-05` | 6 | Table 2 | "Models are tested using leave-one-session-out five-fold cross-validation with 20% from the training set used as the validation set for each session. Models with underline are leave-one-speaker-out ten-fold cross-validation with 8 speakers for training, 1 speaker for validation, and 1 speaker for testing within each fold. Models with * imply the same fold for both validation and testing, for a fair comparison as some work uses this principle." | `author statement` |
| `ev-ma-02-06` | `CLM-SER-02-06` | 8 | Section 6 | "In the future, we will explore the scaling law of emotion representation models, namely how to provide a better representation with more data and larger parameters." | `author statement` |
| `ev-ma-02-07` | `CLM-SER-02-07` | 9 | Limitation | "While emotion2vec provides a universal emotion representation, it requires training separate downstream models when testing different emotion-related tasks. In addition, whether speaker information is removed exists not explored, which is critical for training emotional TTS systems with the emotion2vec representations." | `author statement` |
| `ev-ma-02-08` | `CLM-SER-02-08` | 11 | Appendix B.1 | "In the pre-training phase, we utilize five large-scale English datasets, including IEMOCAP (Busso et al., 2008), MELD (Poria et al., 2019), MEAD (Wang et al., 2020a), CMU-MOSEI (Zadeh et al., 2018), and MSP-Podcast (Martinez-Lucas et al., 2020), resulting in a total of 262 hours." | `author statement` |
| `ev-ma-02-09` | `CLM-SER-02-09` | 12 | Appendix B.2 | "Moreover, we report results on MELD under its original split setup, and RAVDESS (Livingstone and Russo, 2018), SAVEE (Jackson and Haq, 2014) datasets under a random leave-one-out 10-fold CV setup, which implies at each fold, all samples within the dataset are randomly split into 80%, 10%, and 10% samples in training, validation, and testing sets." | `author statement` |
| `ev-ma-02-10` | `CLM-SER-02-10` | 13 | Appendix C.2 | "As shown in Table 9, if only utterance-level loss is adopted during pre-training, the model almost does not work. If pre-trained with frame-level loss, the model obtains reasonable results whether utterance-level loss exists or not. When pre-trained with both utterance-level loss and frame-level loss, the model achieves good results." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
