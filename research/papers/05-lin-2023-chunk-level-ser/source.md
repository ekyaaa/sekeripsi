# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/05 - Lin (2023) - Chunk-Level Speech Emotion Recognition.pdf`. **Nomor halaman fisik PDF (1-based)** adalah `1` sampai `13`, berkorespondensi dengan halaman cetak jurnal `1215` sampai `1227`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY-NC-ND 4.0). Seluruh teks utama, Table 1, Table 2, Table 4 terekstrak via text layer; Table 3 dan Figures 4-6 diinspeksi visual dari render halaman PDF.

## Total PDF Pages

13 (halaman cetak jurnal 1215-1227)

## Abstract (verified summary or excerpt)

Penulis mengusulkan skema *dynamic chunking* yang memetakan utterance ucapan berdurasi bervariasi ke dalam **jumlah chunk tetap $C$** berdurasi tetap $w_c$ dengan menyesuaikan *overlap/step size* $\Delta c_i$ secara dinamis per utterance, tanpa pemotongan (*cropping*) atau *zero-padding*. Kerangka empat blok ini memadukan ekstraksi LLD (IS13 130 fitur), *dynamic chunk segmentation*, representasi per chunk (Functional, LSTM, atau 1D-CNN), dan agregasi temporal tingkat kalimat (`NonAtten`, `GatedVec`, `RNN-AttenVec`, `Self-AttenVec`), dievaluasi untuk regresi atribut emosi (arousal, valence, dominance) pada MSP-Podcast, IEMOCAP, dan MSP-IMPROV.

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract, Section 1. Introduction** (PDF p. 1-2; cetak 1215-1216): Permasalahan *sequence-to-one* untuk panjang variabel, kelemahan cropping/zero-padding, 4 blok kerangka, 2 kontribusi utama.
- **Section 2. Background** (PDF p. 2-3; cetak 1216-1217): 2.1 *Segmentation Approaches in SER*, 2.2 *Attention Models in SER*.
- **Section 3. Proposed Framework** (PDF p. 3-5; cetak 1217-1219):
  - **3.1 Feature Extraction** (PDF p. 3): Frame-level LLDs ($X \in \mathbb{R}^{M \times d}$).
  - **3.2 Chunk-Based Segmentation Process** (PDF p. 3-4): Eq. (1) $C = \lceil T_{\max} / w_c \rceil$ dan Eq. (2) $\Delta c_i = (T_i - w_c)/(C - 1)$; Figures 1-2.
  - **3.3 Chunk-Level Feature Representation** (PDF p. 4-5): Functional (15 HLD), LSTM (2 lapis), 1D-CNN (5 blok); Table 1.
  - **3.4 Sentence-Level Temporal Aggregation** (PDF p. 5): `NonAtten` (Eq. 3), `GatedVec` (Eq. 4-5), `RNN-AttenVec` (Eq. 6-7), `Self-AttenVec` (Eq. 8-11).
- **Section 4. Experimental Settings** (PDF p. 5-6; cetak 1219-1220): MSP-Podcast v1.6 (`50.362` turns), IEMOCAP, MSP-IMPROV; 130 LLDs IS13 openSMILE (window 32 ms, hop 16 ms); $w_c = 1\text{ s}, C = 11$; metrik CCC & 15-subset two-tailed t-test.
- **Section 5. Experimental Results and Analysis** (PDF p. 6-11; cetak 1220-1225):
  - **5.1 Preliminary Study** (PDF p. 6-7): `entire` vs `nonOverlap`, `30%`, `50%`, `dynamicOverlap` tanpa agregasi; Figure 3.
  - **5.2 Proposed Chunk-Level SER Results** (PDF p. 7-8): Table 2 (Functional/LSTM/CNN x 6 varian).
  - **5.3 Analysis of Chunk-Level Attention Weights** (PDF p. 8-9): Figure 4 (profil bobot attention across 11 chunks).
  - **5.4 Results as a Function of Sentence Duration** (PDF p. 9-10): Short ($\le 5\text{ s}$), medium ($5\text{--}8\text{ s}$), long ($\ge 8\text{ s}$); Table 3.
  - **5.5 Analysis of Computational Benefits** (PDF p. 9-10): Reduksi langkah BPTT ($M \to m$), Table 4 (params, train s/epoch, online ms/uttr pada NVIDIA RTX 2080 Ti GPU).
  - **5.6 Effect of the Window Size for the Chunks** (PDF p. 10-11): Uji $w_c \in \{0.5, 1.0, 1.5, 2.0\}\text{ s}$; Figure 5.
- **Section 6. Generalization of Proposed Approach** (PDF p. 11; cetak 1225): Evaluasi pada IEMOCAP (5-fold LOSO) dan MSP-IMPROV (6-fold LOSO) dengan $T_{\max} = 17\text{ s}, w_c = 1\text{ s}, C = 17$; Figure 6.
- **Section 7. Conclusion, Acknowledgments (GitHub), References** (PDF p. 11-13; cetak 1225-1227).

## Tables & Figures Relevant to Thesis

- **Table 1** (PDF p. 4): Arsitektur model Functional, LSTM, dan 1D-CNN per chunk.
- **Table 2** (PDF p. 8): Hasil CCC (Arousal, Valence, Dominance) untuk seluruh kombinasi encoder x agregator pada MSP-Podcast.
- **Figure 4** (PDF p. 9, diinspeksi visual): Distribusi bobot attention/gate lintas $C = 11$ chunk (menurun sepanjang waktu untuk valence & LSTM; datar untuk arousal/dominance pada GatedVec).
- **Table 3** (PDF p. 10, gambar raster, diinspeksi visual): CCC terstratifikasi berdasarkan durasi (`short <= 5 s`, `medium 5-8 s`, `long >= 8 s`).
- **Table 4** (PDF p. 10): Efisiensi komputasi (`# Params`, `Train sec/epoch`, `Online ms/uttr` pada NVIDIA GeForce RTX 2080 Ti GPU).
- **Figure 5** (PDF p. 11, diinspeksi visual): Pengaruh ukuran jendela chunk $w_c \in \{0.5, 1, 1.5, 2\}\text{ s}$ terhadap valence CCC (puncak pada 0.5-1 s, turun pada 1.5-2 s).
- **Figure 6** (PDF p. 11, diinspeksi visual): Generalisasi `CNN GatedVec` vs `CNN entire` pada IEMOCAP & MSP-IMPROV.
