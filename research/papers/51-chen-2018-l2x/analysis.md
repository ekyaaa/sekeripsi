# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

L2X belajar subset fitur per input untuk menjelaskan respons model. PDF p. 2–4, variabel Y didistribusikan mengikuti model yang dijelaskan, memaksimalkan mutual information I(X_S;Y), dengan lower bound variational conditional predictor dan relaksasi Gumbel-softmax yang dapat dilatih. Top-k keras pada fase penjelasan menurut skor sampler; satu forward sampler tanpa mengevaluasi semua subset dengan black box. Relaksasi sampling dengan pengulangan tidak menjamin k indeks berbeda pada setiap draw saat train; pemilihan test memakai k skor tertinggi.

## Dataset / Domain / Sample Size and Evaluation Metrics

PDF p. 4–8, sintetik dengan fitur informatif yang diketahui, kata/kalimat IMDB dan piksel MNIST. Metrik pemulihan fitur dan post-hoc agreement/accuracy. Figure 2 membandingkan waktu menghasilkan penjelasan (Tesla K80), bukan latensi classifier audio setelah membuang sampel. Tidak ada aturan temporal atau head SER.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Preseden amortisasi pemilihan hard subset untuk mempertahankan keluaran model. Objective sufficiency proksi berbeda dari efek leave-one-out. Feature interactions dan generalisasi ke domain akustik perlu diuji sendiri.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-chen-51-01` | `CLM-SER-51-01` | 4 | Sec. 3.2 | "We apply the Gumbel-softmax trick to approximate weighted subset sampling." | `author statement` |
| `ev-chen-51-02` | `CLM-SER-51-02` | 2 | Sec. 2 | "returns a distribution over the subset of features given the input vector" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
