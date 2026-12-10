# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, ACL Anthology VoR)

## Total PDF Pages

14 (nomor halaman cetak: 15747-15760; offset: `printed_page = pdf_page + 15746`)

## Abstract (verified summary or excerpt)

Paper ini mengusulkan `emotion2vec`, model representasi emosi suara universal berbasis *self-supervised online distillation* yang dipra-latih pada 262 jam data emosi tidak berlabel dengan menggabungkan *utterance-level loss* dan *frame-level loss*. Dengan hanya melatih *linear layers* pada backbone beku, `emotion2vec` mengungguli model SSL universal dan model spesialis SER pada IEMOCAP, menunjukkan perbaikan konsisten pada 10 bahasa, serta menggeneralisasi ke *song emotion recognition*, *emotion prediction in conversation*, dan *sentiment analysis* (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors & Abstract (PDF p. 1 / printed p. 15747): klaim kontribusi utama dan tautan repositori resmi `https://github.com/ddlBoJack/emotion2vec`.
- Section 1 Introduction (PDF p. 1 / printed p. 15747): keterbatasan FBank/MFCC, biaya fine-tuning SSL, perbandingan konseptual terhadap `Vesper`, serta ringkasan 262 jam pra-latih dan 13 dataset / 10 bahasa.
- Section 2 Related Work (PDF p. 2 / printed p. 15748): taksonomi speech SSL (*offline targets* vs *online targets*) dan *speech emotion representation*.
- Section 3 Methods (PDF pp. 2-4 / printed pp. 15748-15750): arsitektur teacher-student (`3.1`), *Utterance-level Loss* dengan 3 varian *Token / Chunk / Global* (`3.2`), *Frame-level Loss* (`3.3`), dan *Online Distillation* EMA (`3.4`).
- Section 4 Experiments Setup (PDF pp. 4-5 / printed pp. 15750-15751): model inisialisasi `data2vec` dan `data2vec 2.0`, 7-layer CNN 320x downsampling (16 kHz -> 50 Hz, 512 -> 768 dim) (`4.1`), detail pra-latih pada 4x NVIDIA A10 GPU dan downstream linear/GRU (`4.2`), serta ringkasan 18 dataset (`4.3`).
- Section 5 Results (PDF pp. 5-8 / printed pp. 15751-15754): metrik WA/UA/WF1 (`5.1`), hasil utama IEMOCAP/MELD/RAVDESS/SAVEE (`5.2`), generalisasi bahasa pada 9 korpus non-Inggris (`5.3`), generalisasi tugas (`5.4`), dan visualisasi UMAP (`5.5`).
- Section 6 Conclusion, Acknowledge & Limitation (PDF pp. 8-9 / printed pp. 15754-15755): rencana *scaling law* masa depan, keterbatasan perlunya melatih model downstream terpisah dan belum dieksplorasinya penghilangan informasi penutur.
- References (PDF pp. 9-11 / printed pp. 15755-15757).
- Appendix A Initial Model (PDF pp. 11-12 / printed pp. 15757-15758): arsitektur `data2vec` (12-layer Transformer, 768 dim, 3072 FFN, 12 head) dan `data2vec 2.0` (+ 4-layer CNN decoder).
- Appendix B Experimental Configurations on Different Datasets (PDF pp. 11-13 / printed pp. 15757-15759): rincian 5 dataset pra-latih (`IEMOCAP`, `MELD`, `MEAD`, `CMU-MOSEI`, `MSP-Podcast`) dan protokol split CV per korpus (termasuk random 10-fold CV pada RAVDESS, SAVEE, dan mayoritas korpus lintas bahasa).
- Appendix C Ablation Study (PDF p. 13 / printed p. 15759): inisialisasi (`C.1`), kombinasi loss & fitur downstream (`C.2`), metode utterance loss (`C.3`), bobot alpha (`C.4`).
- Appendix D Visualization for discrete emotion classes (PDF pp. 13-14 / printed pp. 15759-15760): UMAP pada SUBESCO.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): skema pra-latih *online distillation* (kiri) dan evaluasi downstream dengan `emotion2vec` **frozen** + downstream trainable ringan (kanan).
- Table 1 (PDF p. 5): daftar 18 dataset beserta kolom `Pretrain` dan `Downstream` (memperlihatkan bahwa IEMOCAP, MELD, dan CMU-MOSEI berstatus `Pretrain = ✓` sekaligus `Downstream = ✓`; total pra-latih `169,053` utterance / `262.0` jam bahasa Inggris).
- Table 2 (PDF p. 6): perbandingan SSL small/base/large dan specialist SER pada IEMOCAP (WA%), termasuk perbedaan 5-fold LOSO (`71.79%`) vs 10-fold leave-one-speaker-out (`72.94%`) serta skor berlabel `*` saat fold validasi = fold test (`74.48%` dan `77.64%`).
- Table 3 & Table 4 (PDF p. 6): performa pada MELD/RAVDESS/SAVEE dan 9 korpus non-Inggris (EmoDB, EMOVO, CaFE, AESD, RESD, M3ED, SUBESCO, ShEMO, URDU).
- Table 8-11 (PDF p. 13): ablasi inisialisasi (`data2vec 2.0` > `data2vec` > cold start), ablasi loss & fitur (frame-level features `71.79%` WA mengungguli utterance token `62.77%`), ablasi `Chunk` vs `Token` vs `Global`, dan rasio bobot `alpha = 1`.
