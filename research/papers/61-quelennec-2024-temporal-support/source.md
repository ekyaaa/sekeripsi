# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/61%20-%20Quelennec%20%282024%29%20-%20temporal%20support.pdf) · [sumber resmi](https://hal.science/hal-04360221/document).

## Total PDF Pages

6 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Memisahkan temporal support encoder beku dan agregasi downstream. HAL wrapper di p. 1. Pada p. 2–4 segmen equal support mengalir ke BYOL-A, PaSST dan BEATs, lalu mean/attention pooling dan linear probe. Panjang support variabel sebagai konfigurasi eksperimen, tidak memilih segmen per utterance dan tidak memakai teacher rank.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 4 (Table 1) membahas frozen dan agregasi.
- PDF p. 5 (Conclusion) membahas panjang support bergantung tugas.

## Tables & Figures Relevant to Thesis

P. 4–5, OpenMIC instrument recognition (mAP) serta TAU Urban dan ESC-50 (akurasi), split baku / CV dataset. Table 1 menunjukkan panjang support terbaik spesifik model dan dataset. Kebutuhan komputasi dipertimbangkan, tetapi tidak tersedia timing E2E proxy SER.
