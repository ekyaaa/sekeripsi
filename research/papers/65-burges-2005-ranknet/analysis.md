# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Probabilitas ranking pasangan sigmoid atas selisih skor. PDF p. 2–3, Sec. 2, cross-entropy dengan target preferensi; untuk target keras i>j loss menjadi softplus dari selisih negatif. Skor scalar per dokumen bisa langsung diurutkan ketika inferensi.

## Dataset / Domain / Sample Size and Evaluation Metrics

P. 4–7, data sintetik dan web retrieval. Pairwise accuracy dan NDCG, studi label target keras vs campuran dan timing pelatihan Table 6. Tidak mengukur kualitas klasifikasi waveform atau timing selector pada proxy.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Dasar pairwise logistic; clamp selisih utility, threshold near-tie, class weighting dan pencampuran KL adalah konfigurasi B. Nilai teacher tidak diperlakukan sebagai preferensi pasti.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-burges-65-01` | `CLM-SER-65-01` | 1 | Abstract | "we propose a simple probabilistic cost function" | `author statement` |
| `ev-burges-65-02` | `CLM-SER-65-02` | 5 | Sec. 5 | "hard target probabilities (1 or 0) were used throughout" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
