# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Kerangka penjelasan removal memisahkan operasi penghilangan, perilaku yang ingin dijelaskan dan ringkasan pengaruh fitur. PDF p. 6–9 membedakan metode subset dan nilai individual, p. 10–13 membahas subset extension melalui substitusi, marginalization, missingness, feature dependence dan distribusi. Sec. 5–6 membedakan skor output, loss per input atau global, dan agregator game-theoretic. Perbedaan full dengan without-i mengukur marginal contribution pada satu koalisi, berbeda dari ringkasan yang merata atas subset.

## Dataset / Domain / Sample Size and Evaluation Metrics

Artikel metodologis dengan taksonomi 26 metode dan ilustrasi/eksperimen eksplanasi. Tidak menetapkan ukuran hard budget waveform, evaluasi SER, head benchmark atau perangkat CPU B.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Cached embedding removal, masking bin dan waveform deletion mendefinisikan subset extension berbeda. Pergantian extension mengubah hasil meskipun loss sama. Redundansi dan interaksi membuat LOO satu koalisi tidak menjamin subset top-K terbaik. Publikasi 2021; 2020 adalah tahun unggah preprint.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-covert-52-01` | `CLM-SER-52-01` | 1 | Abstract | "how the method removes features" | `author statement` |
| `ev-covert-52-02` | `CLM-SER-52-02` | 1 | Abstract | "what model behavior the method explains" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
