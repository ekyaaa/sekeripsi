# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/68%20-%20Hjuler%20%282025%29%20-%20emolime.pdf) · [sumber resmi](https://arxiv.org/pdf/2504.05368).

## Total PDF Pages

5 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

EmoLIME memecah audio ke delapan bin spektral 0–8 kHz, menghilangkan komponen pada perturbasi, lalu fit ridge surrogate lokal berbobot kedekatan terhadap prediksi black box. PDF p. 2–3, Eq. 1 dan Fig. 1. Model SVC atas ComParE atau frozen wav2vec2 melakukan inference pada perturbasi. Tidak menetapkan hard budget waktu atau student pre-encoder.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 4 (Sec. V) membahas shift korpus.
- PDF p. 4 (Sec. V) membahas kondisi sampel penjelasan.

## Tables & Figures Relevant to Thesis

P. 3–4, Emo-DB, RAVDESS, IEMOCAP dan empat kelas. LOSO untuk classifier, hanya utterance terprediksi benar dimasukkan dalam audit, 10 ujaran per emosi. Cramer test multivariat antar model/dataset, lebih sering gagal menolak pada model berbeda di dataset sama (8/12) daripada dataset berbeda (9/24). Nonrejection tidak membuktikan kesetaraan, dan tidak ada pengukuran CPU latency.
