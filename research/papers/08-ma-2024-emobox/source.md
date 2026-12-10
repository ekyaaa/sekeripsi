# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, White Rose Research Online acceptedVersion)

## Total PDF Pages

6 (PDF p. 1 = sampul White Rose OA; PDF pp. 2-6 = 5 halaman isi naskah Interspeech 2024, hal. cetak 1580-1584)

## Abstract (verified summary or excerpt)

Paper ini memperkenalkan `EmoBox` (`https://github.com/emo-box/EmoBox`), toolkit dan benchmark SER multibahasa dan multi-korpus untuk evaluasi *intra-corpus* dan *cross-corpus*. EmoBox menetapkan protokol partisi data bagi 32 dataset emosi dalam 14 bahasa (total 262.020 utterance / 294,4 jam) dan mengevaluasi 10 model speech pra-latih. Untuk pengaturan *cross-corpus* pada 4 dataset (IEMOCAP, MELD, RAVDESS, SAVEE), penulis memakai model `emotion2vec` yang di-fine-tune guna memitigasi galat anotasi dan membentuk test set seimbang berjumlah 240 utterance per korpus (PDF p. 2).

## Structure & Key Sections (with 1-based PDF pages)

- Repository Cover Page (PDF p. 1): metadata White Rose Research Online, tautan DOI, dan lisensi CC BY 4.0.
- Title, Authors, Abstract & Section 1 Introduction (PDF p. 2): latar belakang ketiadaan split universal dan benchmark luas, kontribusi EmoBox, serta Table 1 seluruh 32 korpus.
- Section 2 Data Preparation and Partitioning (PDF p. 3):
  - `2.1 Datasets`: sebaran 32 dataset / 14 bahasa, konversi seragam mono `16,000 Hz`.
  - `2.2 Intra-corpus SER`: 4 kriteria partisi data (termasuk split resmi, speaker-dependent 25% test untuk `<4` penutur atau tidak seimbang, dan 4-fold/n-fold multi-speaker CV).
  - `2.3 Cross-corpus SER`: pemilihan IEMOCAP, MELD, RAVDESS, SAVEE (Table 2-3) serta penyaringan pseudo-label menggunakan `emotion2vec` versi fine-tuned (>10.000 jam).
- Section 3 Benchmark (PDF pp. 3-5):
  - `3.1 Experiments Setup` (PDF pp. 3, 5): 10 model pra-latih (95M base, 315M large, 635M Whisper large v3), ekstraksi lapisan Transformer terakhir + LayerNorm + head linear (hidden 128/256, ReLU, pooling), 20% train sebagai validasi, 100 epoch, metrik UA/WA/Macro F1.
  - `3.2 Intra-corpus SER Results` (PDF pp. 4-5): Table 4 penuh untuk 32 dataset x 10 model.
  - `3.3 Cross-corpus SER Results` (PDF p. 5): Table 5 dan Figure 1 (rata-rata akurasi cross-corpus).
- Section 4 Conclusion, Limitation and Future Work & Section 5 Acknowledgements (PDF p. 5): batasan hanya mengevaluasi lapisan terakhir (catatan kaki 3: `wav2vec 2.0 large` gagal pada sebagian besar korpus).
- Section 6 References (PDF p. 6): 43 referensi (termasuk Antoniou [3] dan Ma emotion2vec [5]).

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 2): inventaris lengkap 32 korpus EmoBox (`AESDD`, `ASED`, `ASVP-ESD`, `CaFE`, `CASIA`, `CREMA-D`, `EMNS`, `EmoDB`, `EmoV-DB`, `EMOVO`, `Emozionalmente`, `eNTERFACE`, `ESD`, `IEMOCAP`, `JL-Corpus`, `M3ED`, `MEAD`, `MELD`, `MER2023`, `MESD`, `MSP-Podcast`, `Oreau`, `PAVOQUE`, `Polish`, `RAVDESS`, `RESD`, `SAVEE`, `ShEMO`, `SUBESCO`, `TESS`, `TurEV-DB`, `URDU`; total `3,510` penutur, `262,020` utterance, `294.4` jam).
- Table 2 & Table 3 (PDF p. 3): meta informasi dan statistik test set seimbang *cross-corpus* (4 kelas `angry, happy, neutral, sad`, 240 sampel per dataset = 60 sampel/kelas).
- Table 4 (PDF p. 4): hasil *intra-corpus* UA/WA/Macro F1 untuk 10 model pada 32 korpus (termasuk CREMA-D, EmoDB, IEMOCAP, MELD, MSP-Podcast).
- Table 5 & Figure 1 (PDF p. 5): matriks akurasi *cross-corpus* 12 pasangan train-test dan rata-rata akurasi (`Whisper large v3` 52.01%, `WavLM large` 44.48%, `HuBERT large` 42.52%, `data2vec 2.0 large` 40.55%).
