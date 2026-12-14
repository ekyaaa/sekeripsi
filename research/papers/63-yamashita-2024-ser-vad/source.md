# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/63%20-%20Yamashita%20%282024%29%20-%20ser%20vad.pdf) · [sumber resmi](https://arxiv.org/pdf/2410.13282).

## Total PDF Pages

6 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

VAD dan SER memakai fitur dari waveform penuh lewat frozen SSL encoder. Pembobot layer untuk VAD dan SER dapat berbeda. Argmax speech/non-speech frame membatasi fitur SER dan pelatihan gabungan memakai SER loss dengan estimator untuk keputusan diskret. PDF p. 2 Fig. 1 dan Sec. II. Pembanding VAD pretrained terpisah menguji dampak oracle segment dan eror deteksi.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 2 (Sec. II) membahas ssl sebelum vad.
- PDF p. 1 (Abstract) membahas training gabungan.

## Tables & Figures Relevant to Thesis

PDF p. 2–5, IEMOCAP, utterance asli dan diperpanjang dengan konteks sebelum/sesudah dan kondisi noise, evaluasi UA/WA serta akurasi/precision/recall VAD. Wav2vec2, HuBERT dan WavLM. Table I mengecek apakah VAD deteksi ucapan saja membantu SER. Belum ada angka latency E2E CPU.
