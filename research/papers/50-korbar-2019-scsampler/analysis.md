# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Memotong biaya klasifikasi video panjang dengan memilih cuplikan sebelum jaringan visual 3D. PDF p. 3–5, Fig. 1 dan Eq. 1–4. Skor SAL-RANK dilatih dari perbandingan confidence label video yang benar pada sepasang klip menurut classifier aksi pralatih. Loss pasangan memakai margin. Alternative AC memakai label aksi secara langsung. Sampler visual memanfaatkan RGB resolusi rendah dan motion vectors, sampler audio memakai mel-spectrogram audio terkait klip. Inference memberi skor seluruh kandidat dengan sampler saja lalu mengirim K klip ke classifier dan merata prediksi; tidak menyambung input dan tidak membutuhkan teacher pada klip yang dibuang.

## Dataset / Domain / Sample Size and Evaluation Metrics

Sports1M video panjang dan Kinetics video pendek, K=10 pada tabel utama, akurasi kelas aksi dan waktu kumulatif evaluasi GPU. Table 1 p. 6, ir-CSN-152 84,0%/0,9 hari vs 77,0%/14 hari dense. Table 2 dan 5 memperlihatkan sensitivitas durasi dan pilihan sampler. Table 4 p. 8 memakai 32 GPU. Random, uniform, posisi empiris dan oracle tersedia.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Preseden paling kuat untuk student yang belajar ranking teacher dari audio dan menghindari classifier mahal. Unit yang diproses sesudah seleksi adalah klip visual, metrik aksi, bukan waveform SER. Label, skor tunggal dan hinge berbeda dari cached LOO serta ranking logistic B. Tidak menguji head0/head_matched atau CPU target.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-korbar-50-01` | `CLM-SER-50-01` | 4 | Sec. 3.2.2 | "clips that produce a higher classification score under f for the correct label" | `author statement` |
| `ev-korbar-50-02` | `CLM-SER-50-02` | 5 | Sec. 3.3.2 | "The audio sampler is trained with the saliency ranking loss" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
