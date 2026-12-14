# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/56%20-%20Park%20%282026%29%20-%20triage.pdf) · [sumber resmi](https://arxiv.org/pdf/2609.38878).

## Total PDF Pages

43 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Triage menurunkan biaya prefill LALM dengan prior ridge regression atas fitur keluaran audio encoder. Target training adalah attention internal LLM, tanpa label task untuk prior. Fig. 4 p. 7. Stage 1 memangkas N→K1 sebelum layer pertama LLM setelah audio encoder selesai, stage 2 memakai attention layer 2 untuk memperkecil K1→K. Kebijakan prior menguji top-K/bin coverage. Audio encoder/LLM dibekukan. Transkripsi hanya memakai stage 1 dengan bin coverage. Multiple choice memakai top-K dan pemotongan kedua di layer 2.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 4 (Sec. 3.2) membahas ridge pada keluaran encoder.
- PDF p. 7 (Sec. 4) membahas pemangkasan kedua dalam llm.

## Tables & Figures Relevant to Thesis

PDF p. 8–10 dan appendix C/I, WER untuk ASR dan akurasi QA pada beberapa LALM. GPU GH200/A100; Sec. 4.3 memisahkan prefill dari total encoder + prefill. Yang terakhir dilaporkan 1,28–1,51x untuk 5–40 menit pada A100. C.2 menjalankan timing audio sintetis dengan jumlah token disepadankan.
