# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Paper SER dengan penghapusan silence sebelum ekstraksi akustik dan BLSTM attention untuk agregasi representasi. PDF p. 3–5 (p. 1 sampul JAIST). Pemotongan berdasarkan amplitudo/silence, dengan 100 frame fitur sebagai bentuk input BLSTM. Attention tahap downstream. Tidak melatih scorer teacher berbasis hard budget dan tidak memakai encoder SSL besar.

## Dataset / Domain / Sample Size and Evaluation Metrics

IEMOCAP empat kelas dan perbandingan pipeline dengan/ tanpa silence removal, LSTM/BLSTM dan attention (PDF p. 2, 4–5). Weighted/unweighted accuracy sesuai Tabel. Tidak ada latency E2E CPU yang mendukung dugaan ekonomisnya segment removal.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Kandidat baseline aturan voiced/silence. Tahap prafitur dekat dengan audio input tetapi target seleksi dan kontrol head/durasi berbeda. Potensi menghapus informasi jeda perlu diperiksa pada speaker dan kelas SAD.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-atmaja-62-01` | `CLM-SER-62-01` | 3 | Sec. III | "silence removal before feature extraction" | `author statement` |
| `ev-atmaja-62-02` | `CLM-SER-62-02` | 5 | Sec. V | "we only use 100 frames of feature" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
