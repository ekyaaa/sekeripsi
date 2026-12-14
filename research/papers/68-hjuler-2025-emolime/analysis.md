# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

EmoLIME memecah audio ke delapan bin spektral 0–8 kHz, menghilangkan komponen pada perturbasi, lalu fit ridge surrogate lokal berbobot kedekatan terhadap prediksi black box. PDF p. 2–3, Eq. 1 dan Fig. 1. Model SVC atas ComParE atau frozen wav2vec2 melakukan inference pada perturbasi. Tidak menetapkan hard budget waktu atau student pre-encoder.

## Dataset / Domain / Sample Size and Evaluation Metrics

P. 3–4, Emo-DB, RAVDESS, IEMOCAP dan empat kelas. LOSO untuk classifier, hanya utterance terprediksi benar dimasukkan dalam audit, 10 ujaran per emosi. Cramer test multivariat antar model/dataset, lebih sering gagal menolak pada model berbeda di dataset sama (8/12) daripada dataset berbeda (9/24). Nonrejection tidak membuktikan kesetaraan, dan tidak ada pengukuran CPU latency.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Membatasi klaim stabilitas proksi lintas dataset serta memberi alasan melaporkan conditioning (prediksi benar, speaker, kelas). Distribution shift di studi ini terkait perbandingan korpus; sensitivitas terhadap wave stitching tetap pertanyaan baru.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-hjuler-68-01` | `CLM-SER-68-01` | 4 | Sec. V | "EmoLIME is less robust to distribution shifts." | `author statement` |
| `ev-hjuler-68-02` | `CLM-SER-68-02` | 4 | Sec. V | "Only true predictions are included" | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
