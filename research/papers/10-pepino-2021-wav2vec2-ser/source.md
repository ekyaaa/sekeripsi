# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0 via arXiv:2104.03502v1)

## Total PDF Pages

5 (halaman fisik 1-5)

## Abstract (verified summary or excerpt)

Paper ini mengeksplorasi *transfer learning* untuk SER dengan mengekstrak fitur dari model `wav2vec 2.0` pra-latih yang dibekukan (*frozen*) dan memodelkannya dengan jaringan saraf sederhana. Penulis mengusulkan kombinasi *trainable weighted average* dari seluruh lapisan Transformer dan *local encoder*, serta membandingkan model tanpa fine-tuning ASR (`Wav2vec2-PT`) versus yang di-fine-tune ASR (`Wav2vec2-FT`) pada IEMOCAP dan RAVDESS (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section 1 Introduction (PDF p. 1): tantangan ukuran kecil dataset SER, tinjauan transfer learning audio, dan 3 kontribusi utama.
- Section 2 Methods (PDF pp. 1-3):
  - `2.1 Wav2vec 2.0 model architecture` (PDF p. 1): local encoder stride 20 ms / receptive field 25 ms, base (12 blok, 8 head, 768 dim) vs large (24 blok, 16 head, 1024 dim), kuantisasi.
  - `2.2 Wav2Vec 2.0 pretraining and finetuning` (PDF p. 2): perbandingan `Wav2vec2-PT` (`wav2vec_small.pt`, LibriSpeech 960h) vs `Wav2vec2-FT` (`wav2vec_small_960h.pt`, ASR CTC), alasan memilih `base` daripada `large`.
  - `2.3 Features` (PDF p. 2): local encoder, contextualized encoder, weighted average 13 lapisan, baseline spektrogram & eGeMAPS (openSMILE, downsampled 10 ms -> 20 ms), serta normalisasi per-speaker vs global train-only.
  - `2.4 Downstream models` (PDF pp. 2-3): `Dense` (2 pointwise Conv1D 128 unit, ReLU, dropout 0.2, global average pooling, softmax; bobot wav2vec 2.0 tetap beku), `LSTM`, dan `Fusion` (+ eGeMAPS); pemangkasan panjang sekuens (`400` frame / 8s IEMOCAP, `250` frame / 5s RAVDESS) dan pembobotan lapisan `alpha_i`.
  - `2.5 Datasets` (PDF p. 3): RAVDESS (24 aktor, 7 kelas neutral+calm, 20 train / 2 val / 2 test) dan IEMOCAP (4 kelas happy+excited, 5-fold LOSO, trimming waveform ke 15s).
- Section 3 Results and discussion (PDF pp. 3-4): analisis Table 1, Figure 2 (bobot lapisan), dan Table 2 (speaker vs global norm, Dense vs LSTM vs Fusion).
- Section 4 Conclusions & Section 5 Acknowledgements (PDF p. 4); Section 6 References (PDF p. 5).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): diagram arsitektur downstream `Dense`/`LSTM` dan `Fusion` (+ eGeMAPS).
- Table 1 (PDF p. 3): Average recall / UAR (%) lintas 5 seed pada IEMOCAP dan RAVDESS untuk eGeMAPS, Spectrogram, `Wav2vec2-PT` (Local / Cont. / All layers), dan `Wav2vec2-FT` (Local / Cont. / All layers) dengan speaker normalization.
- Figure 2 (PDF p. 4): distribusi bobot `alpha_i` terpelajari per kedalaman lapisan (0-12), menunjukkan lapisan tengah diberi bobot tertinggi dan lapisan akhir `Wav2vec2-FT` kehilangan informasi emosi.
- Table 2 (PDF p. 4): dampak *Speaker Normalization* vs *Global Normalization* serta `Dense` vs `LSTM` vs `Fusion` (`eGeMAPS + wav2vec 2.0`) pada IEMOCAP dan RAVDESS.
