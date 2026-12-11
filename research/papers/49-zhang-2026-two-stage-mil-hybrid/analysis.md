# Paper Analysis

## Research Problem & Objective

Penulis mengangkat masalah *emotional ambiguity* pada SER kategorikal akibat anotasi kasar tingkat utterance yang mengasumsikan emosi terdistribusi seragam sepanjang ucapan (PDF p. 1-2). Metode MIL berbasis embedding sebelumnya dinilai rentan mengabaikan kontribusi instance lokal penting dan gagal menyaring fitur redundan antar segmen (PDF p. 2-3). Tujuannya adalah meningkatkan akurasi SER melalui arsitektur MIL dua tahap yang menggabungkan representasi akustik multi-level per segmen (Stage-1) dengan agregasi hibrida berbasis *instance selection* dan attention (Stage-2) (PDF p. 1-4).

## Methodology & Experimental Setup

- **Segmentasi Input**: Setiap utterance dibagi menjadi segmen-segmen tetap berdurasi **`3 detik`** (`48,000` sampel @ 16 kHz); utterance `< 3 s` di-zero-pad ke `3 s` (Sec. 4.2 p. 7; aturan stride/tail eksak untuk utterance `> 3 s` tidak dirinci).
- **Stage-1: Segment-Level Acoustic Feature Encoder (Dijalankan pada 100% Segmen)** (Sec. 3.3 p. 4-5, Fig. 1 p. 3, Algorithm 1 p. 5, Table 1 p. 8):
  - Untuk **setiap** segmen $r_k$ ($k = 1, \dots, n$) di dalam bag, diekstrak tiga cabang deep encoder berat secara paralel:
    1. **Raw waveform `r_a` -> Fine-tuned `Wav2vec2`** (`48,000 -> 149 x 768 -> Linear 128`).
    2. **RGB Spectrogram `r_s` (`40 ms` Hamming, `10 ms` hop, 800-pt DFT -> `300 x 200` -> citra RGB `3 x 256 x 384`) -> Fine-tuned `AlexNet`** (`256 x 6 x 6`).
    3. **40-dim MFCC `r_m` (`300 x 40`) -> 2-layer `Bi-LSTM`** (`hidden=128, dropout=0.5`).
  - Bidirectional **Cross-Attention** (`D=128, h=4`, Eq. 6-8) menyilangkan MFCC dan Spectrogram -> $x'_s, x'_m \in \mathbb{R}^{1 \times 128}$, diikuti **Co-Attention** (Eq. 9) yang memboboti ulang frame `Wav2vec2` -> $x'_a \in \mathbb{R}^{1 \times 128}$.
  - Menghasilkan dua keluaran untuk **seluruh $n$ segmen**: embedding bertumpuk $o_k = [x'_s; x'_m; x'_a] \in \mathbb{R}^{3 \times 128}$ (Eq. 10) dan skor prediksi segmen $y_k = \mathrm{MLP}(\mathrm{Concat}[x'_s, x'_m, x'_a])$ (Eq. 11).
- **Stage-2: MIL-Based Hybrid Aggregator (100% Pasca-Encoder, Nol Skipped Backbone Compute)** (Sec. 3.4 p. 5-7, Fig. 2 p. 6, Algorithm 2 p. 7):
  1. **Adaptive Aggregation (`y_ins`)**: Melakukan *sequence-wise softmax* (Eq. 12) atas **seluruh $n$ skor segmen** $\{y_1, \dots, y_n\}$ -> vektor skor instance-level $y_{\text{ins}}$.
  2. **Instance Selection (Post-Encoder & Non-Learned / Unsupervised Heuristic)**: Menghitung **standar deviasi (`std`)** pada embedding Stage-1 yang **sudah diekstrak dari 100% segmen**, lalu memilih tepat **`N = 3`** embedding untuk membentuk pseudo-bag:
     - `Std3top`: memilih 1 embedding ber-`std` tertinggi dari masing-masing dari 3 cabang (`wave`, `spectrogram`, `MFCC`).
     - `Stdtop3`: memilih 3 embedding ber-`std` tertinggi secara global dari seluruh `3n` embedding dalam bag (mengabaikan asal cabang).
  3. **Attention-Based Aggregation (`y_bag`)**: Melewatkan 3 embedding pseudo-bag ke 2-layer `Bi-LSTM` (`hidden=64`), membentuk `std_token` $x_{\text{std}} \in \mathbb{R}^{1 \times D}$, menerapkan `Self-Attention` (`D=128, h=1`) pada `Concat[x_std, x]` (Eq. 13-14), diikuti `f_aa` dan linear classifier (Eq. 15).
  4. **Hybrid Aggregation**: $\hat{y} = \beta y_{\text{bag}} + (1 - \beta) y_{\text{ins}}$ (Eq. 16), optimal pada **$\beta = 0.3$** (70% bobot tetap berasal dari seluruh $n$ segmen!).
- **Supervisi, Loss, & Optimasi**: Adam `lr = 1e-5`, batch size `32`; **Cross-Entropy loss** pada IEMOCAP, **Focal loss** pada MELD (Sec. 4.2 p. 8). Detail pelatihan dua tahap (apakah Stage-1 dibekukan saat Stage-2 atau dilatih terpisah dengan label utterance diwariskan ke segmen pada Stage-1) tidak dirinci eksplisit dalam persamaan loss.
- **Hardware, Runtime, FLOPs, RAM, & Kode**: **Seluruhnya `Not reported`.** Tidak ada spesifikasi CPU/GPU, tidak ada jumlah parameter total, tidak ada FLOPs, tidak ada waktu inferensi, tidak ada konsumsi RAM, dan tidak ada tautan repositori kode.

## Dataset / Domain / Sample Size

- **IEMOCAP** (`5,531` utterance, 4 kelas dengan menggabungkan *happy* + *excited*: Anger `1,103`, Happy `1,636`, Neutral `1,708`, Sad `1,084`). Evaluasi: **5-fold leave-one-session-out (LOSO)** (Sec. 4.1-4.2 p. 7-8).
- **MELD** (`13,708` utterance dari `1,433` dialog sitkom *Friends*, 7 kelas: Neutral, Surprise, Fear, Sadness, Joy, Disgust, Anger). Evaluasi: split resmi train/val/test (Sec. 4.1-4.2 p. 7-8).

## Evaluation Metrics & Statistical Methods

- **IEMOCAP**: Weighted Accuracy (`WA`) dan Unweighted Accuracy (`UA`), rata-rata 5-fold LOSO (tanpa standar deviasi antar-fold dan tanpa uji signifikansi statistik).
- **MELD**: Weighted Average F1 (`WF1`), ditambah confusion matrix per kelas (Fig. 3 & Fig. 5). **Tidak melaporkan Macro F1 / UAR pada MELD** (di mana dominasi kelas `neutral` menutupi performa sangat rendah pada 6 kelas minoritas).

## Key Findings (Author Statement Only)

- (PDF p. 9, Table 2): Pada IEMOCAP (5-fold LOSO), model usulan mencapai `73.93% UA` dan `72.62% WA` (naik dari `Stage1` saja `72.18% UA / 71.17% WA`, serta unggul atas `Wav2vec2` tunggal `66.25% UA / 65.29% WA`, `SegCNN` `64.53% UA`, `CFA` `66.74% UA`, dan `MAINet` `71.10% UA / 69.80% WA`).
- (PDF p. 9, Table 2 & Fig. 3): Pada MELD, model meraih `45.36% WF1` (vs `Stage1` `44.82%`), dengan akurasi `88.5%` pada `neutral` tetapi `< 26.1%` pada seluruh 6 emosi lainnya akibat ketidakseimbangan kelas berat.
- (PDF p. 10, Table 3 & Fig. 4): Ablasi menunjukkan `Stdtop3` (`73.93% UA / 72.62% WA` IEMOCAP; `45.36% WF1` MELD) mengungguli `Std3top` (`73.42% / 72.14% / 45.32%`), `w/o selection` (`73.25% / 72.01% / 44.87%`), dan `w/o stage-2` (`72.18% / 71.17% / 44.82%`).
- (PDF p. 11, Fig. 6): Sapuan $\beta \in [0, 1]$ menunjukkan performa puncak di $\beta = 0.3$, sedangkan $\beta = 0$ (hanya `y_ins`) sedikit lebih rendah dan **$\beta = 1.0$ (hanya pseudo-bag `y_bag` tanpa seluruh instance) menghasilkan performa terburuk**.

## Explicit Limitations

Author statement:
- (PDF p. 9): Ketidakseimbangan kelas ekstrem pada MELD membuat 6 emosi non-netral hanya dikenali `< 26.1%`.
- (PDF p. 12): Eksplorasi metode seleksi fitur yang lebih maju untuk memfokuskan fitur emosional dicatat sebagai *future work*.

Analytical observation:
- **100% Pasca-Encoder & Nol Efisiensi Komputasi**: Dugaan awal bahwa `49` beroperasi pasca-encoder **terverifikasi 100% oleh full-text (Fig. 1, Sec. 3.2-3.4, Algorithm 1-2)**. Setiap segmen `3 s` wajib melewati **tiga encoder berat paralel** (`Wav2vec2` fine-tuned + `AlexNet` fine-tuned + `Bi-LSTM` MFCC + cross-attention + co-attention + MLP) sebelum seleksi `std` dijalankan! Stage-2 justru menambah beban komputasi tambahan (`Bi-LSTM` + `Self-Attention` + `f_aa`), dengan **nol** pengurangan pemanggilan backbone dan **nol** pelaporan metrik efisiensi/runtime/CPU.
- **Seleksi `std` Non-Learned & Gain Moderat Tanpa Uji Statistik**: Modul seleksi tidak dilatih secara end-to-end berbasis attention MIL (melainkan heuristik `std` embedding pasca-encoder), dan peningkatan `Stdtop3` atas `w/o selection` pada Table 3 relatif kecil (`+0.68 pp UA`, `+0.61 pp WA` IEMOCAP; `+0.49 pp WF1` MELD) tanpa SD fold maupun uji signifikansi.
- **Kontradiksi Prosa vs Tabel di Paper Asli**: Prosa p. 9 menyebut `Std3top` mencapai `73.93%/72.62%/45.36%`, bertentangan langsung dengan kalimat berikutnya, Fig. 4, dan Table 3 (p. 10) yang jelas menunjukkan `Stdtop3`.
- **Risiko Utterance Pendek pada Chunk `3 s`**: Menggunakan chunk `3 s` + zero-padding pada IEMOCAP dan MELD (di mana banyak utterance MELD `< 3 s`, berarti $N = 1$ segmen -> `3n = 3` embedding -> `Stdtop3` memilih **100% embedding tanpa membuang apa pun**!).

## Critical Appraisal

`49` Zhang et al. (2026) adalah arsitektur akurasi tinggi berbasis fusi multi-encoder berat (`Wav2vec2` + `AlexNet` + `Bi-LSTM`) yang secara konseptual **berlawanan arah tujuan** dengan optimasi inferensi CPU pra-backbone. Meski judul dan abstraknya memuat istilah *"two-stage MIL"* dan *"instance selection"*, pembacaan full-text membuktikan bahwa "instance selection" di sini adalah **penyaringan embedding pasca-encoder berbasis heuristik standar deviasi** untuk membentuk pseudo-bag berukuran tetap 3 setelah seluruh 100% segmen selesai di-encode oleh 3 jaringan besar, sementara 70% skor akhir ($\beta = 0.3$) tetap bergantung pada seluruh $n$ segmen.

## Implications for Proposed Study

- **Konfirmasi Posisi Novelty terhadap `B5` (`PROPOSED`)**: Dugaan pra-telaah terkonfirmasi tuntas: `49` beroperasi **100% pasca-encoder** (nol *skipped compute* pada backbone SSL, tidak *frozen*, tidak ringan, tidak menggunakan seleksi pra-backbone, tidak mengukur CPU). Tidak ada tumpang tindih dengan mekanisme *pre-backbone hard top-K* `B5` untuk menghemat pemanggilan `Emotion2Vec+ Large` *frozen*.
- **Peringatan Desain Krusial bagi `B5` (Bukti Kontra-Risiko)**: Temuan Fig. 6 (p. 11) bahwa **$\beta = 1.0$ (hanya memakai subset pseudo-bag terpilih dan membuang konteks seluruh instance) menghasilkan akurasi terburuk** adalah peringatan ilmiah penting! Hal ini memperingatkan bahwa pada `B5`, *hard top-K* yang terlalu agresif ($r$ terlalu kecil atau $K$ terlalu kecil) berisiko memangkas konteks global dan menurunkan akurasi secara nyata, sehingga sweep budget $r \in \{25\%, 50\%, 75\%, 100\%\}$ serta evaluasi *Pareto accuracy-latency trade-off* wajib menjadi inti rancangan eksperimen Phase 4.

## Relevance to SER Segment Selection Study

Pembanding P0 wajib pada kelompok `G3/G4` (MIL SER & instance selection). Mengonfirmasi secara definitif dari full-text bahwa instance selection di `49` bersifat pasca-encoder (`Wav2vec2 + AlexNet + Bi-LSTM` berjalan pada 100% segmen) berbasis heuristik `std` tanpa penghematan komputasi backbone.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-zhang-49-01` | `CLM-SER-49-01` | 1 | Abstract | "Each instance is then processed with two stages: segment-level acoustic feature encoder in stage-1, and MIL-based hybrid aggregator in stage-2." | `author statement` |
| `ev-zhang-49-02` | `CLM-SER-49-02` | 4 | Section 3.3.1 | "For input wave signals ra, we fine-tune the pre-trained Wav2vec2 (Baevski et al., 2020) model on target data to extract deep acoustic features" | `author statement` |
| `ev-zhang-49-03` | `CLM-SER-49-03` | 4 | Section 3.2 | "First, we concatenate instance-level feature embeddings of all divided segments into a whole feature vector" | `author statement` |
| `ev-zhang-49-04` | `CLM-SER-49-04` | 4 | Section 3.2 | "Second, we design an instance selection module to retain potential key emotion-related features across all instance-level feature embeddings in an utterance, resulting in a pseudo bag" | `author statement` |
| `ev-zhang-49-05` | `CLM-SER-49-05` | 5 | Section 3.4.1 | "The prediction scores for all instances within a bag will be aggregated through an adaptive aggregation strategy to produce instance-level prediction scores yins." | `author statement` |
| `ev-zhang-49-06` | `CLM-SER-49-06` | 6 | Section 3.4.2 | "Inspired by the statistical properties of the embeddings, our method incorporates the standard deviation (std) to assess instance relevance." | `author statement` |
| `ev-zhang-49-07` | `CLM-SER-49-07` | 6 | Section 3.4.2 | "Stdtop3. It aggregates the top three instances within a bag in terms of the sorted std values." | `author statement` |
| `ev-zhang-49-08` | `CLM-SER-49-08` | 7 | Section 3.4.4 | "Since the prediction results based on the pseudo bags easily overlook the effect of latent local instances, we combine the obtained results of instance-based and embedding-based approaches for improving performance." | `author statement` |
| `ev-zhang-49-09` | `CLM-SER-49-09` | 7 | Section 4.2 | "Each utterance was divided into a number of 3-second segments. For long utterances exceeding 3 s, multiple 3-second segments were obtained. Those utterances shorter than 3 s were padded with zeros to reach a 3-second duration." | `author statement` |
| `ev-zhang-49-10` | `CLM-SER-49-10` | 8 | Section 4.2 | "On the IEMOCAP dataset, we employ a 5-fold leave-one-session-out strategy for experiments and take the average results as the final reported results." | `author statement` |
| `ev-zhang-49-11` | `CLM-SER-49-11` | 9 | Section 4.3 | "As shown in Table 2, on the IEMOCAP dataset, our proposed method achieves the best performance of 73.93%, and 72.62% in terms of UA and WA for the leave-one-session-out validation strategy. On the MELD dataset, our method obtains the highest WF1 of 45.36%." | `author statement` |
| `ev-zhang-49-12` | `CLM-SER-49-12` | 10 | Section 4.4.2 | "As shown in Table 3, our method without the instance selection module (i.e., w/o selection) achieves lower performance than the two instance-selection schemes used ('Std3top' and 'Stdtop3')." | `author statement` |
| `ev-zhang-49-13` | `CLM-SER-49-13` | 11 | Section 4.4.3 | "In contrast, when β is set to 1, only the pseudo bag-level prediction is performed, and our method obtains the worst performance." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-10
