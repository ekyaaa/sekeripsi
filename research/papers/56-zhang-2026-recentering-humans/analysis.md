# Paper Analysis

## Research Problem & Objective

Mengukur seberapa besar kesenjangan kinerja sistem personalisasi LLM ketika dievaluasi pada data percakapan dan penilaian manusia nyata dibanding data sintetik dan *LLM-as-judge*, secara terpisah pada tahap ekstraksi atribut, seleksi relevansi atribut, dan generasi respons terpersonalisasi.

## Methodology & Experimental Setup

Membangun dataset 550 percakapan nyata (50 pengguna) dengan total 18.969 penilaian manusia (Prolific, 3 anotator per item) lintas 3 tahap pipeline pada 5 LLM (`Llama-3.3-70B`, `Qwen3.5-27B`, `Gemma-4-31B`, `Claude-Sonnet-4.6`, `GPT-5.4`). Menguji intervensi berbasis pelatihan (verifikator atribut, klasifier RoBERTa, dan Qwen3-4B GRPO) untuk tahap 1-2 serta *reward models* (`ModernBERT`, `Qwen2.5-1.5B`, `Llama-3.2-1B`) untuk tahap 3.

## Dataset / Domain / Sample Size

50 pengguna nyata, 550 percakapan, 18.969 penilaian manusia (5.949 pada tahap ekstraksi atribut, 11.919 pada pencocokan relevansi atribut-prompt, dan 1.101 pada preferensi respons skala Likert 1-5 *blinded* generik vs terpersonalisasi).

## Evaluation Metrics & Statistical Methods

Persentase persetujuan manusia, precision/recall/F1 seleksi atribut, Cohen's kappa (dan *weighted Cohen's kappa* = `0.310` untuk preferensi subjektif tahap 3), korelasi Spearman antara hakim LLM/reward model dan manusia, serta gap rating penyebutan atribut eksplisit vs implisit (`p < 0.05`, `p < 0.01`).

## Key Findings (Author Statement Only)

- (PDF pp. 1, 3, 14): Data sintetik meremehkan kesulitan ekstraksi atribut: hanya `58%` atribut hasil ekstraksi LLM dari data nyata yang disetujui manusia dibanding `80%` pada data sintetik, dengan kegagalan utama berupa *overgeneralization* (`53.9%`), *missing evidence* (`20.3%`), dan *task-context confusion* (`16.1%`).
- (PDF pp. 6-7): Lebih dari `60%` atribut yang ditandai relevan oleh LLM tidak dianggap relevan oleh manusia (`LLM-human kappa = 0.300`), sementara pengambilan leksikal (BM25 F1 `0.243`) dan kemiripan semantik (F1 `0.384`) juga berkinerja rendah.
- (PDF p. 8): Sebanyak `54.6%` respons terpersonalisasi dinilai manusia tidak lebih baik dari respons generik (`rating <= 3.0`), dan sebagian model *open-weight* bahkan menurunkan kualitas respons setelah personalisasi karena *mechanical attribute invocation* yang terasa robotik atau intrusif.
- (PDF pp. 8-9, 15): Semua *LLM-as-judge* menggelembungkan skor dibanding manusia dengan korelasi Spearman lemah (`0.111-0.376`); model yang sering menyebut atribut secara eksplisit saat generasi juga cenderung memberi hadiah lebih besar pada penyebutan eksplisit saat menilai (`Spearman r = 0.90, p = 0.04`).
- (PDF p. 10): Sistem personalisasi tidak boleh memperlakukan atribut inferensi sebagai memori yang andal tanpa verifikasi dan kendali pengguna.

## Explicit Limitations

Author statement:
- (PDF pp. 9-10): Agregasi penilaian manusia ke konsensus/rata-rata dapat mereduksi variasi preferensi subjektif antarindividu; data didominasi bahasa Inggris dan norma percakapan Barat; serta studi belum mencakup pembaruan memori lintas waktu atau resolusi atribut yang saling bertentangan/usang.

Analytical observation:
- Berstatus preprint (Jun 2026) dan menggunakan percakapan personal umum (bukan email B2B). Meski demikian, struktur 3 tahapnya (*extraction -> relevance selection -> generation*) sejajar langsung dengan pipeline NexLeads (*enrichment -> context selection -> drafting*), dan temuan empirisnya menjadi bukti pendukung yang sangat tajam untuk menolak ketergantungan pada data sintetik maupun *LLM-as-judge*.

## Relevance to Context Ablation Study

Menghubungkan secara kuat `business-logic.md` dan `methodology.md`: (1) menjustifikasi tahap **Evidence Verification** pasca-ekstraksi di NexLeads karena ekstraksi LLM atas data nyata rawan *overgeneralization* (`53.9%`) dan *missing evidence* (`20.3%`) (`ev-zhangl-01`, `ev-zhangl-05`); (2) memperkuat larangan memperlakukan inferensi/pain point hipotetis sebagai fakta terverifikasi (`ev-zhangl-05`); (3) menyediakan kontra-bukti penting bahwa memasukkan lebih banyak atribut tidak otomatis meningkatkan kualitas di mata manusia (`54.6% <= 3.0`, `ev-zhangl-02`, `ev-zhangl-03`), sehingga ablation per blok konteks sangat dibutuhkan; dan (4) memperkuat keputusan memakai **evaluator praktisi manusia**, bukan *LLM-as-judge*, sebagai evaluasi utama (`ev-zhangl-04`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-zhangl-01` | `CLM-PIPE-06` | 1 | Abstract | "Incorporating human data reveals system limitations at each stage. Models struggle to extract attributes from human conversations, disagree with human judgments on relevant attributes, and generate personalized responses that humans judge no better than generic responses (though that LLM judges widely rate as better)." | `author statement` |
| `ev-zhangl-02` | `CLM-PIPE-06b` | 7 | Section 5.3 Analysis | "more than 60% of the attributes that LLMs mark as relevant are not considered relevant by humans, which can introduce unnecessary or distracting personalization." | `author statement` |
| `ev-zhangl-03` | `CLM-PIPE-06c` | 8 | Section 6.2 Results | "54.6% of personalized responses are judged by humans as no better than their generic counterparts (rating ≤ 3.0)." | `author statement` |
| `ev-zhangl-04` | `CLM-PIPE-06d` | 9 | Section 6.2 Results | "Overall, these results suggest that surface-level personalization behaviors may carry over from generation to evaluation, making LLM judges unreliable proxies for human preferences." | `author statement` |
| `ev-zhangl-05` | `CLM-DATA-03` | 10 | Section 9 Ethical Considerations | "personalization systems should not treat inferred attributes as reliable memories without verification and user control." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
