# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Menyalin perilaku ensemble atau model besar ke student melalui distribusi probabilitas atas kelas. PDF p. 2–3, suhu tinggi pada logits guru dan student saat dilatih dan suhu 1 pada deployment, optional ground-truth CE. Soft-target CE ekuivalen KL sampai entropi target konstan dan scaling gradien bergantung T. Student beroperasi sendiri saat deployment.

## Dataset / Domain / Sample Size and Evaluation Metrics

P. 3–5, MNIST dan ASR DNN-HMM; frame accuracy serta WER. Juga ensemble specialist pada klasifikasi citra p. 5–8. Tidak melaporkan ranking segmen, hard budget atau kontrol SER CPU.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Dasar soft supervision dan pembobotan loss. Dalam B, distribusi berada pada instance dalam satu bag dan suhu hanya pada target teacher; CE label dinonaktifkan dalam konfigurasi pilot.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-hinton-58-01` | `CLM-SER-58-01` | 2 | Sec. 2 | "the same high temperature" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
