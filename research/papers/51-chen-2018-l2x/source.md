# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/51%20-%20Chen%20%282018%29%20-%20l2x.pdf) · [sumber resmi](https://proceedings.mlr.press/v80/chen18j/chen18j.pdf).

## Total PDF Pages

10 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

L2X belajar subset fitur per input untuk menjelaskan respons model. PDF p. 2–4, variabel Y didistribusikan mengikuti model yang dijelaskan, memaksimalkan mutual information I(X_S;Y), dengan lower bound variational conditional predictor dan relaksasi Gumbel-softmax yang dapat dilatih. Top-k keras pada fase penjelasan menurut skor sampler; satu forward sampler tanpa mengevaluasi semua subset dengan black box. Relaksasi sampling dengan pengulangan tidak menjamin k indeks berbeda pada setiap draw saat train; pemilihan test memakai k skor tertinggi.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 4 (Sec. 3.2) membahas relaksasi subset.
- PDF p. 2 (Sec. 2) membahas distribusi subset kondisional.

## Tables & Figures Relevant to Thesis

PDF p. 4–8, sintetik dengan fitur informatif yang diketahui, kata/kalimat IMDB dan piksel MNIST. Metrik pemulihan fitur dan post-hoc agreement/accuracy. Figure 2 membandingkan waktu menghasilkan penjelasan (Tesla K80), bukan latensi classifier audio setelah membuang sampel. Tidak ada aturan temporal atau head SER.
