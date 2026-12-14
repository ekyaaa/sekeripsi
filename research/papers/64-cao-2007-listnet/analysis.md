# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Ranking dokumen sebagai distribusi atas ranking, menyediakan permutation probability dan top-one probability. PDF p. 3–5, Eq. 3–5. ListNet memakai cross-entropy antara distribusi top-one target dan prediksi dengan skor teacher eksternal berupa relevansi dokumen. Inference mengurutkan skor per kandidat tanpa menghitung seluruh permutasi.

## Dataset / Domain / Sample Size and Evaluation Metrics

PDF p. 5–7, retrieval TREC, OHSUMED dan data web dengan MAP/NDCG. Membandingkan RankNet, RankBoost dan Ranking SVM. Tanpa audio, seleksi temporal atau benchmark CPU inference.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

KL terhadap target tetap memiliki gradien yang sama dengan cross-entropy distribusi target. Dalam B distribusi dibentuk dari utility dalam bag dan punya temperatur serta class weights eksploratif, sehingga hanya adaptasi ListNet-style.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-cao-64-01` | `CLM-SER-64-01` | 4 | Sec. 5 | "use any metric to represent the distance (listwise loss function)" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
