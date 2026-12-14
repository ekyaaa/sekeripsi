# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

VAD dan SER memakai fitur dari waveform penuh lewat frozen SSL encoder. Pembobot layer untuk VAD dan SER dapat berbeda. Argmax speech/non-speech frame membatasi fitur SER dan pelatihan gabungan memakai SER loss dengan estimator untuk keputusan diskret. PDF p. 2 Fig. 1 dan Sec. II. Pembanding VAD pretrained terpisah menguji dampak oracle segment dan eror deteksi.

## Dataset / Domain / Sample Size and Evaluation Metrics

PDF p. 2–5, IEMOCAP, utterance asli dan diperpanjang dengan konteks sebelum/sesudah dan kondisi noise, evaluasi UA/WA serta akurasi/precision/recall VAD. Wav2vec2, HuBERT dan WavLM. Table I mengecek apakah VAD deteksi ucapan saja membantu SER. Belum ada angka latency E2E CPU.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Bukti bahwa detector speech/non-speech dan kebutuhan SER dapat berbeda. Mask frame fitur setelah full SSL, sehingga dampak pada CPU encoder atau efek raw stitching belum menjawab B.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-yamashita-63-01` | `CLM-SER-63-01` | 2 | Sec. II | "Given an input waveform, the SSL encoder" | `author statement` |
| `ev-yamashita-63-02` | `CLM-SER-63-02` | 1 | Abstract | "Both the VAD and SER modules are jointly trained to optimize SER loss." | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
