# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 2):** Riset SER terhambat oleh dua masalah utama: (1) jarangnya partisi dataset yang masuk akal dan seragam sehingga perbandingan antar model sulit dilakukan, dan (2) belum adanya benchmark lintas banyak korpus dan bahasa sehingga reproduksi membebani peneliti. Paper memperkenalkan `EmoBox` sebagai toolkit dan benchmark standar untuk evaluasi *intra-corpus* (32 dataset, 14 bahasa) dan *cross-corpus* (4 dataset Inggris dengan test set tersaring dan seimbang).

## Methodology & Experimental Setup

- **Standardisasi audio (PDF p. 3, Sec. 2.1):** Seluruh rekaman dari 32 dataset dikonversi secara seragam ke format mono `16,000 Hz`.
- **Aturan partisi *intra-corpus* (PDF p. 3, Sec. 2.2):**
  1. Setiap dataset dibagi menjadi train dan test (single atau multi-fold).
  2. Jika tersedia split resmi, split asli diikuti (contoh: IEMOCAP 5 fold, 2 penutur unik per fold; MELD train/dev/test).
  3. Jika jumlah penutur `< 4` (mis. PAVOQUE 1 penutur, EMNS 1 penutur, TESS 2 penutur) **atau** penutur `>= 4` tetapi distribusi emosi antar penutur tidak seimbang (mis. M3ED), digunakan **split *speaker-dependent*** dengan 25% data per emosi untuk test.
  4. Jika jumlah penutur `>= 4` dengan distribusi emosi seimbang: bila penutur dalam `{4, 5, 6}`, digunakan *leave-one-out* `n`-fold CV (`n = jumlah penutur`); bila penutur `> 6` (mis. CREMA-D 91 penutur, EmoDB 10 penutur), `n` ditetapkan menjadi **`4`** dengan menggabungkan beberapa penutur ke dalam tiap fold.
- **Konstruksi test set *cross-corpus* (PDF p. 3, Sec. 2.3):** Memilih 4 korpus bahasa Inggris (`IEMOCAP`, `MELD`, `RAVDESS`, `SAVEE`) dan menerapkan **"the fine-tuned version of the emotion2vec model... with iterative fine-tuning on over 10,000 hours of speech data"** untuk memberi pseudo-label; hanya sampel yang label aslinya cocok dengan prediksi `emotion2vec` yang dipertahankan, lalu disampel 240 utterance seimbang per korpus (4 kelas: `angry, happy, neutral, sad`, 60 per kelas).
- **Model & downstream probe (PDF pp. 3, 5, Sec. 3.1):** 10 model pra-latih dibekukan (*frozen*): `wav2vec 2.0 base` (~95M), `HuBERT base/large`, `WavLM base/large`, `data2vec base/large`, `data2vec 2.0 base/large` (~315M untuk large), dan `Whisper large v3` encoder (~635M). Fitur diambil **hanya dari lapisan Transformer terakhir** diikuti LayerNorm, 1 hidden linear layer (`{128, 256}` disapu), ReLU, pooling, dan classification head (LR `{1e-3, 1e-4}`, 20% train sebagai val, 100 epoch, 10 warmup). **Catatan penting:** `emotion2vec` maupun `emotion2vec+` tidak termasuk dalam 10 model yang dievaluasi pada Tabel 4 dan Tabel 5.
- **Efisiensi inferensi (CPU/GPU latency, RTF, RAM):** `Not reported`.

## Dataset / Domain / Sample Size

- **Inventaris EmoBox (PDF p. 2, Table 1):** **32 dataset** dalam **14 bahasa** (12 Inggris, 3 Mandarin, 2 Prancis, 2 Jerman, 2 Italia, masing-masing 1 Amharic, Bangla, Yunani, Persia, Polandia, Rusia, Spanyol, Turki, Urdu, serta 2 korpus campuran `ASVP-ESD` dan `ESD`), total `3,510` penutur, `262,020` utterance, `294.4` jam.
- **Keanggotaan kandidat dataset skripsi dalam EmoBox Table 1:**
  - **Tercantum di EmoBox:** `IEMOCAP` (5,531 utt, 7.0 h, 10 spk), `CREMA-D` (7,442 utt, 5.3 h, 91 spk), `EmoDB` (535 utt, 0.4 h, 10 spk), `MSP-Podcast` (73,042 utt, 113.6 h, 1,273 spk), `MELD`, `MEAD`, `RAVDESS`, `SAVEE`.
  - **Tidak tercantum di EmoBox Table 1:** `MSP-IMPROV`, `IndoWaveSentiment`, `E-SERAVD`, dan tidak ada satupun korpus berbahasa Indonesia di antara 14 bahasa EmoBox.

## Evaluation Metrics & Statistical Methods

- **Metrik (PDF pp. 4-5):** Intra-corpus melaporkan `UA (%)` (*Unweighted Average Accuracy*), `WA (%)` (*Weighted Average Accuracy*), dan `Macro F1 (%)`. Cross-corpus melaporkan `Accuracy (%)` (setara UA karena test set seimbang 60 sampel per kelas) dan rata-rata akurasi lintas 12 pasangan train-test non-diagonal (Eq. 1).
- **Uji signifikansi statistik / deviasi standar antar-fold:** `Not reported`.

## Key Findings (Author Statement Only)

- (PDF p. 5, Sec. 3.2 & Table 4): Pada benchmark *intra-corpus* 32 dataset, `Whisper large v3` encoder (635M) menempati Top-1 pada `23/32` dataset dan Top-3 pada `30/32` dataset. Di antara model SSL murni, `WavLM large` menempati Top-3 pada `31/32` dataset, diikuti `HuBERT large` (`14/32`) dan `data2vec 2.0 large` (`12/32`).
- (PDF p. 4, Table 4, contoh pada kandidat dataset skripsi):
  - `IEMOCAP`: `Whisper large v3` `73.54` UA / `72.86` WA / `73.11` F1; `WavLM large` `69.47 / 69.07 / 69.29`; `data2vec 2.0 large` `57.30 / 56.23 / 56.70`.
  - `CREMA-D`: `Whisper large v3` `76.75 / 76.48 / 76.60`; `WavLM large` `74.50 / 74.32 / 74.39`; `data2vec 2.0 large` `69.55 / 69.27 / 69.25`.
  - `EmoDB`: `WavLM large` `92.58 / 92.67 / 92.57`; `Whisper large v3` `91.26 / 92.43 / 91.84`; `data2vec 2.0 large` `79.36 / 80.41 / 79.96`.
- (PDF p. 5, Sec. 3.3, Table 5 & Fig. 1): Pada evaluasi *cross-corpus*, akurasi rata-rata turun drastis dibanding *intra-corpus*: tertinggi `Whisper large v3` (`52.01%`, Top-1 pada 9/12 pasangan), `WavLM large` (`44.48%`), `HuBERT large` (`42.52%`), `data2vec 2.0 large` (`40.55%`), hingga `wav2vec 2.0 base` (`33.44%`).
- (PDF p. 5, Footnote 3): Fitur lapisan terakhir `wav2vec 2.0 large` gagal menjalankan tugas SER pada sebagian besar korpus sehingga tidak dilaporkan.

## Explicit Limitations

Author statement:
- (PDF p. 5, Section 4): Karena beban kerja besar, penulis hanya mengevaluasi fitur dari **lapisan terakhir** (*last layer*) model pra-latih (bukan kombinasi *weighted sum* semua lapisan seperti Pepino et al. atau SUPERB).

Analytical observation:
- **Implikasi langsung terhadap rantai kontaminasi `Emotion2Vec+ Large` (Analytical inference):** Gabungan bukti dari PDF ini (Table 1 PDF p. 2 memuat IEMOCAP, CREMA-D, EmoDB, MSP-Podcast dalam 32 dataset EmoBox) dan dokumentasi resmi HF/GitHub `emotion2vec+` (menyatakan `emotion2vec+ seed` di-fine-tune menggunakan data emosi akademik dari EmoBox sebesar 201 jam, lalu dipakai membangkitkan pseudo-label bagi `base` 4.788 jam dan `large` 42.526 jam) membuktikan **keanggotaan tingkat korpus (*dataset membership*)** IEMOCAP, CREMA-D, dan EmoDB dalam ekosistem EmoBox yang menjadi sumber seed `emotion2vec+`. Namun, paper EmoBox **tidak** merinci daftar sampel/split eksak yang dipakai untuk melatih `emotion2vec+ seed` (201 jam vs total EmoBox 294.4 jam).
- **Sirkularitas penyaringan test set *cross-corpus* (Analytical inference berdasarkan PDF p. 3 Sec. 2.3):** Memakai `emotion2vec` fine-tuned untuk menyaring sampel uji (membuang sampel yang tidak disetujui `emotion2vec`) membuat test set *cross-corpus* EmoBox mengandung **bias seleksi menguntungkan keluarga `emotion2vec`** dan tidak sah dipakai mengevaluasi `emotion2vec+` secara independen.
- **Kelemahan evaluasi lapisan terakhir saja (Analytical inference):** Seperti dibuktikan Pepino (ID `10`) dan Chen/Vesper (ID `42`), model SSL umum seperti `wav2vec 2.0` dan `data2vec` menyimpan fitur prosodi/akustik pada lapisan tengah, sehingga evaluasi lapisan terakhir saja di EmoBox dapat menekan skor `data2vec`/`wav2vec 2.0` secara tidak proporsional (terlihat dari kegagalan total `wav2vec 2.0 large` pada footnote 3).
- **Rule 3 *speaker-dependent* pada korpus tertentu:** Meskipun EmoBox bertujuan menstandarkan split, Rule 3 (PDF p. 3) tetap memakai split *speaker-dependent* 25% untuk beberapa korpus (`<4` penutur atau tidak seimbang seperti M3ED), sehingga pengguna toolkit harus memverifikasi apakah korpus target benar-benar *speaker-independent*.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Sangat berguna sebagai peta komprehensif 32 korpus SER (bahasa, penutur, jumlah utterance, durasi, aturan split) serta bukti empiris bahwa generalisasi *cross-corpus* SER masih jauh lebih rendah (`33%-52%`) daripada *intra-corpus*.
- **Peringatan penggunaan dalam skripsi:** (1) Jangan menyitasi skor Table 4 EmoBox untuk dibandingkan langsung dengan protokol SUPERB multi-layer karena EmoBox hanya mengambil *last layer* dan menyapu hyperparameter (LR/hidden dim) lalu melaporkan konfigurasi terbaik; (2) Jangan memakai test set *cross-corpus* tersaring EmoBox (`240` sampel/korpus) untuk mengevaluasi `Emotion2Vec+ Large` karena test set tersebut disaring menggunakan model keluarga `emotion2vec` itu sendiri.

## Implications for Proposed Study

- **Peta risiko kontaminasi hulu (`checkpoint-lineage-and-risk.md`):** EmoBox Table 1 memastikan bahwa ketiga kandidat korpus utama/alternatif (`IEMOCAP`, `CREMA-D`, `EmoDB`) adalah anggota resmi EmoBox. Karena `emotion2vec+ seed` di-fine-tune dari EmoBox (`201` jam), **klaim *zero-shot* atau *unseen-corpus generalization* pada IEMOCAP, CREMA-D, atau EmoDB tidak sah** ketika memakai `Emotion2Vec+ Large`.
- **Kandidat korpus eksternal di luar EmoBox:** Korpus yang tidak ada di Table 1 EmoBox (mis. `MSP-IMPROV` atau korpus bahasa Indonesia seperti `IndoWaveSentiment` / `E-SERAVD`, sebab bahasa Indonesia tidak ada di antara 14 bahasa EmoBox) menjadi kandidat lebih kuat untuk uji eksternal, dengan catatan tetap tidak dapat diklaim 100% bebas paparan tak langsung selama daftar 160 ribu jam korpus pseudo-label `emotion2vec+ large` belum dipublikasikan.
- **Audit protokol split:** Jika menggunakan CREMA-D atau EmoDB, pastikan tidak sekadar menyalin split 4-fold EmoBox tanpa memeriksa keseimbangan penutur dan durasi utterance (EmoDB hanya `0.4` jam / `535` utterance, rata-rata `~2.7` detik, sehingga banyak utterance mungkin hanya menghasilkan 1 chunk pada jendela 3 detik!).

## Relevance to SER Segment Selection Study

Kunci utama audit kontaminasi hulu `EmoBox -> emotion2vec+ seed -> base -> large` (G2/G7): menyediakan katalog eksak 32 dataset dan aturan partisi EmoBox, menunjukkan jurang performa intra-corpus vs cross-corpus, dan menjelaskan mengapa test set cross-corpus tersaring EmoBox mengandung bias seleksi model.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-ma-08-01` | `CLM-SER-08-01` | 2 | Abstract | "Based on EmoBox, we present the intra-corpus SER results of 10 pre-trained speech models on 32 emotion datasets with 14 languages, and the cross-corpus SER results on 4 datasets with the fully balanced test sets." | `author statement` |
| `ev-ma-08-02` | `CLM-SER-08-02` | 3 | Section 2.1 | "The speech data extracted from these datasets undergoes a uniform processing protocol, being converted into a monophonic format with a sampling rate of 16, 000 Hz." | `author statement` |
| `ev-ma-08-03` | `CLM-SER-08-03` | 3 | Section 2.2 | "In cases where datasets come with officially predefined splits, these original partitions are adhered to. For instance, the IEMOCAP dataset is organized into 5 folds, featuring 2 distinct speakers per fold, whereas the MELD dataset is split into train, dev, and test splits." | `author statement` |
| `ev-ma-08-04` | `CLM-SER-08-04` | 3 | Section 2.2 | "For datasets whose speaker number is greater than or equal to 4 with a balanced emotion distribution among speakers, the leave-one-out n-fold cross-validation manner is adopted. More specifically, if the number of speakers ∈{4, 5, 6}, n is set the same as the number of speakers; If the number of speakers exceeds 6, n is taken to be 4 and multiple speakers are merged within each fold." | `author statement` |
| `ev-ma-08-05` | `CLM-SER-08-05` | 3 | Section 2.3 | "To address potential errors in annotation, we leverage the fine-tuned version2 of the emotion2vec [5] model, a foundation speech emotion recognition model with iterative fine-tuning on over 10, 000 hours of speech data. Our methodology involves an initial application of emotion2vec to assign pseudo-labels to our datasets. Subsequently, we refine our dataset by retaining only those instances where there is congruence between the original annotations and those generated by emotion2vec." | `author statement` |
| `ev-ma-08-06` | `CLM-SER-08-06` | 5 | Section 3.1 | "Speaking of the parameters, the base SSL model is about 95M, the large SSL model is about 315M, and the Whisper encoder is the largest, for about 635M. We extract features of the pre-trained models from the last Transformer layer 3 and conduct layer normalization uniformly to speed up convergence." | `author statement` |
| `ev-ma-08-07` | `CLM-SER-08-07` | 5 | Section 3.2 | "The experimental results show that the Whisper large v3 encoder performs significantly better than other SSL models, ranking top1 on 23/32 datasets and top3 on 30/32 datasets." | `author statement` |
| `ev-ma-08-08` | `CLM-SER-08-08` | 5 | Section 4 | "Due to the huge workload, we only evaluate the last layer of features from the pretrained model." | `author statement` |
| `ev-ma-08-09` | `CLM-SER-08-09` | 5 | Footnote 3 | "We found that the last layer features from wav2vec 2.0 large fail to conduct SER task on the most corpus, so we did not report them." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
