# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Pruning token audio setelah encoding, sebelum prefix masuk LLM. Fig. 1 dan Sec. 3 p. 1–3. Segmentwise Top-K membentuk kelompok temporal pada urutan token dan memilih dalam kelompok menurut attention audio encoder, dengan alokasi token per interval. Training-free pada model yang digunakan. Encoder audio untuk seluruh sinyal masih diperlukan. Retensi 100/50/25/10% dan Random/Bottom-K menguji mekanisme, bukan hard waveform crop.

## Dataset / Domain / Sample Size and Evaluation Metrics

Audio Flamingo 3 dan Qwen2-Audio, captioning/QA pada Clotho v2, AudioCaps, ClothoAQA dan MMAU. CIDEr dan accuracy sesuai task. Table 4 p. 4, Clotho v2 single A100, prefill AF3 162,54→29,55 ms pada 25% token, decode per token 26,97→25,59 ms. Ruang timing prefill/decode berbeda dari total waveform-to-label, dan tidak mendukung speedup encoder.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Bukti tentang meratakan cakupan temporal dan redundansi pada token. Perbandingan urutan ranking vs waktu pada MMAU tidak mendukung klaim tentang audio seam. Urutan penulis pada arXiv v1 berbeda dari metadata VoR.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-gibier-55-01` | `CLM-SER-55-01` | 2 | Sec. 3.1 | "We propose a pruning method that requires no training" | `author statement` |
| `ev-gibier-55-02` | `CLM-SER-55-02` | 4 | Table 4 | "using Audio Flamingo 3 with a single A100 GPU." | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
