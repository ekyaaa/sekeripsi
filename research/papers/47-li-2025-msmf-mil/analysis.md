# Paper Analysis

## Research Problem & Objective

Penulis mengangkat masalah distribusi informasi emosi yang tidak seragam dalam ucapan alami (sebagian besar segmen bersifat netral atau mengandung derau, sedangkan isyarat emosi utama terpusat pada momen singkat) dan keterbatasan metode MIL SER sebelumnya yang hanya bekerja pada satu skala temporal tunggal (PDF p. 1-2). Tujuannya adalah meningkatkan akurasi dan ketangguhan SER melalui kerangka `MSMF-MIL` yang memadukan representasi multi-skala (frame, segmen, dan utterance) menggunakan CNN-MIL berbobot attention dan ResNet18 pralatih (PDF p. 2, 4).

## Methodology & Experimental Setup

- **Kontrak Input/Output & Tiga Cabang Paralel (100% Audio Diproses, Nol Pruning)** (PDF p. 4-7, Fig. 1, Eq. 1-7, Algorithm 1):
  1. **Frame-level CNN-MIL (`Model_1`)**: Sinyal mentah dipotong menjadi instance `0.415 s` dengan overlap `0.385 s` (hop `30 ms`; sweep Table VI: `0.255/0.335/0.415/0.495 s`). Tiap instance diekstrak MFCC 39-dim (`13` statis + `13` delta + `13` delta-delta; window `25 ms`, overlap `10 ms`) -> tensor `(n, 1, 40, 39)`. Seluruh $N_f$ instance melewati CNN 2 lapis (`32` ch `3x3` stride `2x1`, `64` ch `3x3` stride `1x1`) + FC `512` untuk menghasilkan embedding $B_e = [I_1, \dots, I_{N_f}] \in \mathbb{R}^{N_f \times 512}$. Modul **class-specific soft gated attention** (Eq. 2, diadaptasi dari Ilse et al. 2018) menghitung bobot $a_{ki} = \frac{\exp(w_k^\top(\tanh(VI_i) \odot \sigma(UI_i)))}{\sum_{j=1}^{N_f}\exp(w_k^\top(\tanh(VI_j) \odot \sigma(UI_j)))}$ pada tiap ruang kelas $k \in \{1,\dots,N_e\}$, lalu menjumlahkan **seluruh $N_f$ instance** $E_k = \sum_{i=1}^{N_f} a_{ki} I_i$ (Eq. 1) menuju classifier linear per kelas (Eq. 3-4) dan loss Cross-Entropy (Eq. 5). Training: batch size `1`, Adam `lr = 1e-4`, `100` epoch.
  2. **Utterance-level CNN-MIL (`Model_2`)**: Spektrogram seluruh kalimat (`25 ms` win, `10 ms` overlap) disimpan sebagai citra `(480, 480, 3)` dan dipotong non-overlapping di domain frekuensi menjadi `6` blok `(480, 80, 3)` ($N_u = 6$; sweep Table VII). Seluruh `6` blok melewati CNN 4 lapis (`32, 64, 128, 128`, `3x3`, stride `1x2, 1x2, 1x1, 1x1`) + FC `512` + modul soft gated attention MIL identik -> probabilitas $p_3$.
  3. **Segment-level ResNet18 (`Model_3` - BUKAN MIL)**: Utterance `< 3 s` di-pad ke `3 s`, lalu dibagi menjadi segmen `2 s` dengan overlap `1.6 s` (hop `0.4 s`). **Setiap segmen secara eksplisit mewarisi label kelas utterance induknya** (Algorithm 1 baris 5 & Sec. IV.B p. 6: *"The labels assigned to these segmented segments were inherited from the parent speech"*), disimpan sebagai citra log Mel-spectrogram `(640, 480, 3)`, lalu seluruh segmen dilatih pada pretrained `ResNet18` (batch size `8`, Adam `lr = 1e-4`, `50` epoch). Output utterance dihitung sebagai $p_2 = \mathrm{softmax}(\sum_{i=1}^{N_s} v_i)$ (Eq. 6).
  4. **Late Weighted Probability Fusion**: Prediksi akhir $p = \arg\max(w_1 p_1 + w_2 p_2 + w_3 p_3)$ dengan $w_1 + w_2 + w_3 = 1$ (Eq. 7); rasio optimal `0.33:0.33:0.33` (Table VIII).
- **Posisi Seleksi, Hard Discard, & Kontrol Budget**: **TIDAK ADA *hard selection*, TIDAK ADA *top-K pruning*, dan TIDAK ADA *budget control*.** Seluruh instance di ketiga cabang dieksekusi 100% baik saat pelatihan maupun inferensi. Klaim Consensus terdahulu tentang seleksi `"top-K pooling 30% frame"` berstatus **`NOT_SUPPORTED_BY_REVIEWED_FULLTEXT`** (nol kemunculan `"30%"`, `"top-k"`, atau `"prun"` di seluruh PDF; frasa `"top eight instances"` pada p. 9 murni untuk visualisasi kualitatif Fig. 3 pasca-pelatihan).
- **Hardware & Runtime**: Table V (p. 9) melaporkan `Params`, `Memory`, `Throughput- GPU (Train)`, dan `Inference Time (Test)` untuk `MSMMF-MIL` (typo penulis), `TIM-Net`, dan `BLSTM-DSA`. Spesifikasi model GPU/CPU, pengukuran CPU aktual, RTF, Peak RSS, dan overhead penyimpanan citra `(480,480,3)` / `(640,480,3)` **Not reported**. Kode sumber resmi **Not reported**.

## Dataset / Domain / Sample Size

- **IEMOCAP** (`4,490` utterance, 4 kelas: Angry `1,103`, Happy `595`, Sad `1,084`, Neutral `1,708`; *excited* **tidak** digabung dengan *happy*; Table II p. 6). Split: **10-fold leave-one-speaker-out (LOSO) CV** (p. 7).
- **Emo-DB** (`339` utterance dari `535` total, hanya 4 kelas: Angry `127`, Happy `71`, Sad `62`, Neutral `79`; Table II p. 6). Split: **10-fold LOSO CV** (p. 7).
- **URDU** (`400` utterance spontan talk show, 4 kelas seimbang `100` per kelas, 38 penutur; Table II p. 6). Split untuk URDU **Not reported** secara eksplisit.

## Evaluation Metrics & Statistical Methods

- Metrik utama: **Weighted Accuracy (WA)** (Eq. 8) dan **Unweighted Accuracy / UAR (UA)** (Eq. 9), ditambah confusion matrix per kelas (Fig. 2). Tidak melaporkan Macro F1 dan **tidak** melakukan uji signifikansi statistik maupun melaporkan standar deviasi antar-fold.
- Metrik efisiensi (Table V, IEMOCAP): jumlah parameter (`14.0M`), konsumsi memori (`53.48M`), throughput training GPU (`26.82 samples/s`), dan waktu inferensi test (`4.61 ms/samples`).

## Key Findings (Author Statement Only)

- (PDF p. 1, 7, Table III): `MSMF-MIL` mencapai `67.76% WA / 58.39% UA` pada IEMOCAP, `93.80% WA / 91.92% UA` pada Emo-DB (4 kelas), dan `95.75% WA/UA` pada URDU.
- (PDF p. 7, Table III): Cabang `frame-level CNN-MIL` (`62.52% WA / 56.28% UA` IEMOCAP) mengungguli `utterance-level CNN-MIL` (`61.64% WA / 52.09% UA`) dan `frame-level CNN-attention` non-gated (`58.28% WA / 50.92% UA`). Menggabungkan `segment-level ResNet18` (`65.17% WA / 56.74% UA`) dengan `frame-level CNN-MIL` naik menjadi `66.41% WA / 58.00% UA`, lalu fusi tiga cabang menjadi `67.76% WA / 58.39% UA`.
- (PDF p. 8, Fig. 2): Pada IEMOCAP, kelas `happy` sering salah terklasifikasi sebagai `neutral` (`49.75%`) dan `sad` (`22.52%`); pada Fig. 2(a) recall `happy` hanya `0.12`.
- (PDF p. 9, Table V): `MSMF-MIL` memiliki `14.0M` parameter, memori `53.48M`, throughput GPU training `26.82 samples/s`, dan waktu inferensi `4.61 ms/samples`, dibandingkan `TIM-Net` (`0.51M`, `0.952M`, `75.39 samples/s`, `3.18 ms/samples`) dan `BLSTM-DSA` (`2.44M`, `4.9M`, `41.27 samples/s`, `3.89 ms/samples`).
- (PDF p. 10, Tables VI-VIII): Panjang window frame `0.415 s`, ukuran blok citra `(480, 80, 3)`, dan rasio fusi seimbang `0.33:0.33:0.33` menghasilkan skor terbaik di ketiga dataset.

## Explicit Limitations

Author statement:
- (PDF p. 11): Ekstraksi bag MIL masih bergantung pada fitur MFCC dan spektrogram; model belum memasukkan fitur prosodik maupun model pralatih (*pre-trained models*) untuk representasi fitur yang lebih tangguh.
- (PDF p. 8, 11): Kelas `happy` mengalami misklasifikasi berat akibat ketidakseimbangan data dan kemiripan akustik dengan `neutral`; kategori emosi masih dibatasi 4 kelas.

Analytical observation:
- **Nol penghematan komputasi / justru memperbesar beban**: Alih-alih memangkas segmen untuk efisiensi, `MSMF-MIL` adalah ensemble 3 cabang penuh (`14.0M` param, `~27x` lebih besar dan hampir `3x` lebih lambat saat training dibanding `TIM-Net`, serta paling lambat saat inferensi di Table V).
- **Klaim Consensus `30% top-K` terbantahkan total**: Tidak ada seleksi keras maupun rasio 30% di seluruh paper (`NOT_SUPPORTED_BY_REVIEWED_FULLTEXT`).
- **Kontradiksi hasil pada URDU (Table III p. 7)**: `segment-level ResNet18` tunggal mencapai `97.00% WA/UA`, mengalahkan `MSMF-MIL` penuh (`95.75%`), namun penulis tetap menyimpulkan fusi selalu unggul tanpa membahas penurunan `-1.25 pp` pada URDU.
- **Kelemahan metodologis**: Cabang segmen ResNet18 memakai pewarisan label utterance ke setiap segmen `2 s` (melanggar asumsi *weak supervision* MIL); tidak ada uji signifikansi statistik; hardware GPU/CPU dan biaya pembuatan citra `(640,480,3)` per segmen tidak dilaporkan; split eksperimen URDU tidak dijelaskan.

## Critical Appraisal

`MSMF-MIL` mengonfirmasi bahwa menggabungkan beberapa skala temporal (khususnya `frame-level` `0.415 s` gated attention MIL dengan `segment-level` `ResNet18`) dapat menaikkan akurasi di atas cabang tunggal pada IEMOCAP dan Emo-DB. Namun paper ini **tidak** dirancang untuk optimasi inferensi CPU maupun pengurangan segmen sebelum backbone berat: ketiga cabangnya memproses 100% ucapan (bahkan dengan overlap sangat rapat `0.385/0.415 = 92.8%` dan `1.6/2.0 = 80%`, serta menyimpan spektrogram sebagai file citra RGB) dan bobot perhatiannya bersifat *class-specific soft pooling* pasca-CNN tanpa *hard discard*. Dengan demikian, penyebutan efisiensi "resource-constrained consumer electronic devices" pada p. 9 tidak didukung oleh benchmark CPU, tidak menyertakan biaya ekstraksi fitur/citra, dan lebih lambat daripada kedua pembanding di Table V.

## Implications for Proposed Study

- **Klarifikasi Novelty terhadap `B5` (`PROPOSED`)**: `47` Li et al. (2025) **tidak** tumpang tindih dengan mekanisme seleksi keras pra-backbone `B5` (`lightweight features -> attention MIL -> hard top-K -> frozen Emotion2Vec+ Large`). `47` adalah *accuracy-oriented multi-scale soft-attention ensemble* tanpa *skipped compute*, tanpa kontrol budget $K$, tanpa backbone SSL ~300M *frozen*, dan tanpa benchmark CPU.
- **Pelajaran Teknis bagi `B5`**: (1) Keunggulan `gated attention` (`tanh * sigmoid`) dibanding attention biasa pada `Table III` (`+4.24 pp WA / +5.36 pp UA` pada IEMOCAP frame-level) selaras dengan kandidat formulasi Ilse Eq. (9) di Batch B; (2) `47` menunjukkan *class-specific attention* ($A \in \mathbb{R}^{N_e \times N_f}$), berbeda dengan *scalar attention* tunggal pada `B5` yang diperlukan agar ranking top-$K$ bersifat *class-agnostic* sebelum backbone dipanggil; (3) kolapsnya recall `happy` (`12%`) saat *excited* tidak digabung menjadi peringatan langsung untuk pelaporan metrik per kelas dan pemilihan skema label IEMOCAP di Phase 4.

## Relevance to SER Segment Selection Study

Pembanding P0 wajib pada kelompok `G3/G4` (MIL SER). Membuktikan secara tuntas melalui full-text bahwa rumor *30% top-K frame pruning* dari ringkasan sekunder tidak ada di `MSMF-MIL`, dan bahwa `MSMF-MIL` termasuk kelompok *all-instances soft-attention multi-scale ensemble* yang justru menambah biaya inferensi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-li-47-01` | `CLM-SER-47-01` | 1 | Abstract | "Inspired by MIL's capability to identify key instances within a set, our framework employs CNN-based MIL models at both the frame and utterance-levels, while a ResNet-based model extracts segment-level features." | `author statement` |
| `ev-li-47-02` | `CLM-SER-47-02` | 4 | Section III | "At the utterance-level, speech spectrogram features are extracted and processed through a similar CNN-based model, employing convolutional modules and attention mechanisms to learn global emotion features and highlight significant segments. At the segment-level, speech is segmented, and log Mel-spectrograms are used as features, which are processed by pretrained ResNet18 to learn segment-level speech information." | `author statement` |
| `ev-li-47-03` | `CLM-SER-47-03` | 4 | Section III.A.1 | "By using the weight of attention mechanism, all speech segments are weighted in each emotion space to predict speech emotions." | `author statement` |
| `ev-li-47-04` | `CLM-SER-47-04` | 4 | Section III.A.1 | "Each Bf is input into the convolution module and the output result of each instance is flattened for high-level abstract feature extraction to get an embedding set" | `author statement` |
| `ev-li-47-05` | `CLM-SER-47-05` | 5 | Section III.A.1 | "In contrast, gated attention incorporates gating mechanisms to enhance sparsity in the attention weights. This means that gated attention focuses only on a few key positions, making the attention weights more sparse and selective." | `author statement` |
| `ev-li-47-06` | `CLM-SER-47-06` | 5 | Section III.B | "To explore these different scales of speech features, we employed various processing methods to train specialized models for frame-level, segment-level (using ResNet18), and utterance-level speech emotion recognition. Each model produces output probabilities p1, p2 and p3 from their respective softmax layers, representing the probability distribution vectors." | `author statement` |
| `ev-li-47-07` | `CLM-SER-47-07` | 6 | Section IV.B | "Each speech was divided into 0.415-second instances with adjacent instances overlapping for 0.385 second." | `author statement` |
| `ev-li-47-08` | `CLM-SER-47-08` | 6 | Section IV.B | "if the duration of each speech segment was less than 3 seconds, it was filled to ensure a consistent duration of 3 seconds. Subsequently, each 3-second segment was further divided into 2-second segments with a 1.6-second overlap for segmentation. The labels assigned to these segmented segments were inherited from the parent speech." | `author statement` |
| `ev-li-47-09` | `CLM-SER-47-09` | 7 | Section IV.B | "Furthermore, this paper adopts a 10-fold leave-one-speaker-out cross-validation method for both the IEMOCAP and Emo-DB datasets in the experiment." | `author statement` |
| `ev-li-47-10` | `CLM-SER-47-10` | 7 | Section IV.C | "The model achieved 67.76% WA and 58.39% UA on the IEMOCAP dataset, while its performance further improved to 93.80% WA and 91.92% UA on the Emo-DB dataset." | `author statement` |
| `ev-li-47-11` | `CLM-SER-47-11` | 9 | Section IV.C | "The proposed MSMMF-MIL model, though involving a higher parameter count due to its multi-scale architecture, maintains reasonable memory consumption and achieves an inference time of 4.61 milliseconds per sample, with a throughput of 26.82 samples per second." | `author statement` |
| `ev-li-47-12` | `CLM-SER-47-12` | 9 | Section IV.C | "To better illustrate how the multiple instance speech emotion recognition model identifies emotionally salient regions, we visualized the attention scores by labeling the top eight instances with the highest attention weights for each emotion category." | `author statement` |
| `ev-li-47-13` | `CLM-SER-47-13` | 11 | Section V | "However, a limitation of the current framework is that MIL's bag extraction is primarily based on MFCCs and spectrogram features." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-10
