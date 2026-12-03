# Paper Analysis

## Research Problem & Objective

Menyatukan formulasi tugas, definisi, dataset, dan arsitektur pemodelan dalam *automated fact-checking* ke dalam satu kerangka kerja tiga tahap serta mengidentifikasi tantangan penelitian yang belum terselesaikan untuk verifikasi berbasis bukti di dunia nyata.

## Methodology & Experimental Setup

Kajian survei sistematis terhadap literatur *automated fact-checking* berbasis NLP (meliputi >50 dataset pada Tables 1-3 dan arsitektur deteksi klaim, *evidence retrieval*, *verdict prediction*, serta *justification production*). Tidak menjalankan eksperimen baru.

## Dataset / Domain / Sample Size

Survei lintas domain (politik, berita, sains, kesehatan publik, forum, Wikipedia, tabel semi-terstruktur) dengan perbandingan 13 dataset *claim detection*, 24 dataset verifikasi natural, dan 16 dataset verifikasi artifisial.

## Evaluation Metrics & Statistical Methods

Diskusi skema pelabelan biner vs 3 kelas (`supported`, `refuted`, `not enough information`) vs multi-kelas, metrik evaluasi bukti vs justifikasi (*readability*, *plausibility*, *faithfulness*), serta deteksi artefak dataset sintetik.

## Key Findings (Author Statement Only)

- (PDF p. 2): Kerangka *automated fact-checking* terdiri atas tiga tahap: *claim detection*, *evidence retrieval*, dan *claim verification* (*verdict prediction* dan *justification production*).
- (PDF p. 4): Saat verifikasi memakai bukti korpus tertentu, label `supported`/`refuted (by evidence)` lebih tepat dibanding `true`/`false` absolut karena kualitas sumber bukti itu sendiri sering tidak diverifikasi menyeluruh.
- (PDF p. 9): Mengandalkan parameter memori model bahasa tanpa *evidence retrieval* eksplisit berisiko menyebarkan bias pelatihan dan menggagalkan produksi justifikasi yang dapat diaudit; sementara *timestamp* bukti penting untuk akurasi verifikasi.
- (PDF p. 11): Tidak semua sumber informasi sama kredibelnya dan sumber yang kredibel sekalipun dapat saling bertentangan, sehingga asumsi satu sumber otoritatif tunggal tidak realistis di dunia nyata.
- (PDF p. 11): Verifikasi terdahulu dapat menjadi usang (*outdated*) dan menyesatkan seiring waktu ketika fakta baru muncul.
- (PDF pp. 11-12): Klaim komposit harus dipecah menjadi klaim elementer agar label tidak menjadi *meta-rating* yang bising, dan justifikasi abstraktif dapat tampak meyakinkan (*plausible*) namun tidak *faithful*.

## Explicit Limitations

Author statement:
- (PDF pp. 11-12): Survei menyoroti keterbatasan bidang *fact-checking* saat itu, termasuk dominasi bahasa Inggris, ketergantungan berlebih pada satu sumber (Wikipedia), bias artefak dataset sintetik, serta sulitnya mengevaluasi *faithfulness* penjelasan.

Analytical observation:
- Terbit awal 2022 (pra-era LLM instruksi modern seperti GPT-4/Claude/Gemini), sehingga bagian pemodelan belum mencakup LLM generatif modern; namun kerangka tugas 3 tahap, semantik label `supported/refuted`, penanganan konflik multi-sumber, dan keusangan temporal tetap berlaku lintas era dan langsung melengkapi Batch 3 (ID `33, 35, 43, 44, 47, 54`).

## Relevance to Context Ablation Study

Menjadi fondasi lintas domain bagi dua bagian penting di `business-logic.md` dan `methodology.md`: (1) tahap **Evidence Verification** dalam pipeline enrichment multi-sumber NexLeads (penanganan konflik antarsumber, tingkat kepercayaan sumber, pembedaan `supported/not_verified` dibanding klaim kebenaran absolut, serta kewajiban mencatat `retrieval_date` dan `event_date` agar fakta tidak usang); dan (2) penguatan justifikasi pemisahan klaim elementer serta pemisahan *verdict* berbasis bukti vs kebenaran absolut pada protokol audit faktualitas.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-guo-01` | `CLM-PIPE-03` | 2 | Section 2 Task Definition | "Figure 2 shows a NLP framework for automated fact-checking consisting of three stages: (i) claim detection to identify claims that require verification; (ii) evidence retrieval to find sources supporting or refuting the claim; and (iii) claim verification to assess the veracity of the claim based on the retrieved evidence." | `author statement` |
| `ev-guo-02` | `CLM-PIPE-03b` | 4 | Section 2.3 Verdict Prediction | "When evidence is used to verify the claim, it is often preferable to use supported/refuted (by evidence) instead of true/false respectively, as in many cases the evidence itself is not assessed by the systems." | `author statement` |
| `ev-guo-03` | `CLM-PIPE-03c` | 11 | Section 6 Research Challenges | "Not all information is equally trustworthy, and sometimes trustworthy sources contradict each other. This challenges the assumptions made by most current fact-checking research relying on a single source considered authoritative, such as Wikipedia." | `author statement` |
| `ev-guo-04` | `CLM-PIPE-03d` | 11 | Section 5 Related Tasks | "Previous fact-checks can be useful, but they can become outdated and potentially misleading over time." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
