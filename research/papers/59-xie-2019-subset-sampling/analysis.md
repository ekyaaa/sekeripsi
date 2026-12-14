# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Reparameterization subset menggunakan weighted sampling without replacement dan Gumbel top-k. PDF p. 2–4, algoritme relaksasi mendekati subset diskret saat temperatur menuju nol dan menyediakan gradien pelatihan. Ranking bobot deterministik digunakan saat test untuk explainer. Tidak menggunakan label emosi atau teacher CE-gap sebagai metode utama.

## Dataset / Domain / Sample Size and Evaluation Metrics

P. 4–6, contoh distribusi subset sintetik, subset untuk menjelaskan review teks dan nearest-neighbor differentiable. Metrik fidelity predictive dan klasifikasi; tidak ada latency CPU SER.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Alternatif bila hard selection perlu optimisasi end-to-end. Pilot B melatih ranking secara offline dan tidak membutuhkan relaksasi ini. Distribusi subset berbobot dapat tetap mengabaikan komplementaritas urutan audio.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-xie-59-01` | `CLM-SER-59-01` | 5 | Sec. 4.2 | "deterministically choose subsets based on the highest weights instead of sampling." | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
