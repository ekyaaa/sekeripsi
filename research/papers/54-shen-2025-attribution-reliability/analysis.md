# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Audit reliabilitas attribution lintas fine-tuning seed pada wav2vec2-base. PDF p. 2–3. Attribution gradient (saliency dan integrated gradients) serta perturbasi (LIME dan feature ablation) dibandingkan pada raw waveform atau latent extractors di beberapa granularitas. Top-p dan Jaccard antar model digunakan untuk mengukur inter-seed agreement. Analisis tidak melatih selector ringan dan tidak menetapkan hard inference budget.

## Dataset / Domain / Sample Size and Evaluation Metrics

Common Voice (gender/speaker ID) dan Fluent Speech Commands (intent dengan subtask). Sembilan seed, akurasi dan Fleiss kappa untuk prediksi, distribusi ISA untuk penjelasan. PDF p. 3–4, agregasi frame membantu beberapa metode, LIME sering tidak stabil, terutama granularitas yang diuji, dan integrated gradients sering lebih stabil. Hardware/latensi target tidak dilaporkan.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Kesepakatan prediksi tidak cukup menjamin ranking attribution stabil. Cek overlap indeks antar seed teacher dan konfigurasi tiap kelas/durasi. Eksperimen tersebut tidak mengukur validitas kausal utility pilot maupun SER.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-shen-54-01` | `CLM-SER-54-01` | 2 | Sec. 1 | "agreement between pairs of separate training runs trained on the same data" | `author statement` |
| `ev-shen-54-02` | `CLM-SER-54-02` | 4 | Sec. 5 | "a more direct measure of alignment with the target model will be needed" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
