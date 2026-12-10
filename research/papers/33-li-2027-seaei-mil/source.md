# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/33 - Li (2027) - SEAEI-MIL Sub-Emotion Aggregation and Emotion Interaction.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1` sampai `11`, yang identik dengan nomor halaman cetak artikel `1` sampai `11` (`Speech Communication 186 (2027) 103506`).

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, Elsevier Copyright — tidak untuk publikasi/redistribusi ulang).

## Total PDF Pages

11

## Abstract (verified summary or excerpt)

Penulis mengusulkan `SEAEI-MIL` (*Sub-Emotion Aggregation and Emotional Interaction-based Multiple Instance Learning*), kerangka MIL dua cabang yang memproses seluruh segmen fitur hasil ekstraksi `WavLM Base Plus` menggunakan: (1) cabang *sub-emotion aggregation* berbasis *multi-layer gated attention* (segmen -> 64 representasi sub-emosi laten -> 4 representasi kelas), dan (2) cabang *emotion interaction* berbasis *gated attention* + *scaled dot-product attention* lintas kategori emosi, lalu menggabungkan prediksi keduanya melalui *linear fusion head*.

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Authors, Abstract, Section 1. Introduction** (PDF p. 1-2): Motivasi distribusi emosi non-uniform, keterbatasan agregasi MIL satu lapis dan kurangnya pemodelan relasi antar-emosi, 4 kontribusi utama.
- **Section 2. Related Work** (PDF p. 2-3): Tinjauan SER klasik/DL, attention, dan MIL untuk SER (mengutip Ilse 2018, Mao 2019/2020, Fu 2021, Li 2025b `MSMF-MIL`); Figure 1 (PDF p. 3).
- **Section 3. Proposed Framework** (PDF p. 3-5):
  - **3.1 Sub-emotion aggregation model** (PDF p. 3-4): Ekstraksi frame-level `WavLM Base Plus` atas raw audio penuh -> pengelompokan segmen overlap -> CNN 3 blok -> *multi-layer gated attention* (Eq. 1-2); Figure 2 (PDF p. 4).
  - **3.2 Emotion interaction model** (PDF p. 4-5): CNN kedua -> *gated attention* menghasilkan matriks skor $A \in \mathbb{R}^{N_e \times N}$ -> *scaled dot-product attention* pada dimensi emosi $AA^\top / \sqrt{d_k}$ (Eq. 3).
  - **3.3 Fusion method** (PDF p. 5): Fusi berbobot belajar $\alpha p_1 + (1-\alpha)p_2$ + 2 lapis FC (Eq. 4) dan **Algorithm 1** (PDF p. 5).
- **Section 4. Experiments** (PDF p. 5-10):
  - **4.1 Datasets** (PDF p. 5): IEMOCAP (4 kelas) dan Emo-DB (4 kelas, resampled 16 kHz); Table 1 (shared experimental settings).
  - **4.2 Feature extraction and model parameters** (PDF p. 5): `WavLM Base Plus` (rata-rata semua hidden layer), segmen `415 ms`, shift `30 ms`, baseline `CNN-MIL`.
  - **4.3 Experimental result** (PDF p. 6-8): WA/UA (Eq. 5-6), Table 2 (ablasi + average ranks), uji Friedman & Nemenyi post-hoc, Table 3 (Params, FLOPs, Memory MB, CPU/GPU samples/s, Train time s), Figure 3 (interaction heatmaps), Table 4 (perbandingan literatur), Figures 4-5 (confusion matrices).
  - **4.4 Discussion on training parameters** (PDF p. 8-10): Jumlah lapis attention (Table 5), jumlah sub-emosi (Table 6), analisis `SECC` (Eq. 7-8, Figure 6), jumlah attention heads $h \in \{1, 2, 4\}$ (Table 7).
- **Section 5. Conclusion, CRediT, Declarations, Acknowledgments, References** (PDF p. 10-11).

## Tables & Figures Relevant to Thesis

- **Figure 2** (PDF p. 4, diinspeksi visual): Diagram lengkap `SEAEI-MIL` yang mengonfirmasi bahwa ekstraksi `WavLM` berjalan pada **seluruh ucapan sebelum pembentukan bag segmen**, dan **tidak ada hard selection/pruning**.
- **Algorithm 1** (PDF p. 5): Prosedur pelatihan berurutan 3 tahap (`SEA-Model`, `EI-Model`, `Fusion-Head`) di atas fitur `WavLM Base Plus` yang sudah diekstrak dari seluruh utterance.
- **Table 1** (PDF p. 5): Pengaturan eksperimen bersama (`WavLM Base Plus`, segmen `415 ms`, shift `30 ms`, 3 blok CNN 16/32/64, emb `512`, Adam lr `1e-4`, batch size `1`, 100 epoch, 10-fold LOSO CV).
- **Table 2** (PDF p. 6): Hasil ablasi WA/UA dan average ranks pada IEMOCAP & Emo-DB.
- **Table 3** (PDF p. 7): Skalabilitas & efisiensi komputasi pada IEMOCAP (`Params`, `FLOPs`, `Memory MB`, `CPU samples/s`, `GPU samples/s`, `Train time s`).
- **Table 4** (PDF p. 7): Perbandingan terhadap baseline literatur.
- **Tables 5-7** (PDF p. 8-10): Sensitivitas lapis attention, jumlah sub-emosi, dan jumlah head.
