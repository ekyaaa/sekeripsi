# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/55%20-%20Gibier%20%282026%29%20-%20segmentwise%20audio%20pruning.pdf) · [sumber resmi](https://arxiv.org/pdf/2511.14293).

## Total PDF Pages

5 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Pruning token audio setelah encoding, sebelum prefix masuk LLM. Fig. 1 dan Sec. 3 p. 1–3. Segmentwise Top-K membentuk kelompok temporal pada urutan token dan memilih dalam kelompok menurut attention audio encoder, dengan alokasi token per interval. Training-free pada model yang digunakan. Encoder audio untuk seluruh sinyal masih diperlukan. Retensi 100/50/25/10% dan Random/Bottom-K menguji mekanisme, bukan hard waveform crop.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 2 (Sec. 3.1) membahas strategi tanpa latihan selector.
- PDF p. 4 (Table 4) membahas hardware pengukuran.

## Tables & Figures Relevant to Thesis

Audio Flamingo 3 dan Qwen2-Audio, captioning/QA pada Clotho v2, AudioCaps, ClothoAQA dan MMAU. CIDEr dan accuracy sesuai task. Table 4 p. 4, Clotho v2 single A100, prefill AF3 162,54→29,55 ms pada 25% token, decode per token 26,97→25,59 ms. Ruang timing prefill/decode berbeda dari total waveform-to-label, dan tidak mendukung speedup encoder.
