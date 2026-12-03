# Paper Source Notes

## Access Status

Full-text local PDF verified

## Total PDF Pages

29 (halaman fisik PDF 1-29 berkorespondensi dengan halaman cetak jurnal 178-206)

## Abstract (verified summary or excerpt)

Survei komprehensif *automated fact-checking* berbasis NLP yang menyatukan definisi lintas disiplin ke dalam kerangka tiga tahap: *claim detection*, *evidence retrieval*, dan *claim verification* (*verdict prediction* dan *justification production*). Memetakan dataset natural vs artifisial, strategi pemodelan, serta tantangan riset utama termasuk kredibilitas sumber yang saling bertentangan, keusangan verifikasi seiring waktu, label komposit, artefak dataset sintetik, dan *faithfulness* penjelasan.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction (PDF pp. 1-2, cetak 178-179): Konteks *fact-checking* manual vs otomatis dan cakupan survei lintas domain.
- Section 2 Task Definition (PDF pp. 2-5, cetak 179-182): Kerangka 3 tahap (Figure 2 p. 3), *check-worthiness* vs *checkability*, *evidence retrieval*, *verdict prediction* (`supported/refuted` vs `true/false` p. 4), dan *justification production*.
- Section 3 Datasets (PDF pp. 5-8, cetak 182-185): Tabel ringkasan dataset *claim detection* (Table 1), verifikasi natural (Table 2), verifikasi artifisial (Table 3), jenis bukti (metadata, teks, KG, tabel semi-terstruktur), dan kelemahan asumsi sumber tunggal Wikipedia.
- Section 4 Modeling Strategies (PDF pp. 8-10, cetak 185-187): Pipeline retrieval + RTE, bukti multi-sumber, timestamp bukti (Allein et al., 2021 p. 9), serta masalah penjelasan berbasis perhatian dan abstraktif yang dapat berhalusinasi.
- Section 5-7 Related Tasks, Research Challenges & Conclusion (PDF pp. 10-13, cetak 187-190): Deteksi klaim yang sudah pernah diverifikasi dan keusangannya (p. 11), konflik & kredibilitas sumber (p. 11), masalah label komposit & *cherry-picking* (p. 11), artefak dataset sintetik (p. 11), dan tantangan *faithfulness* (p. 12).
- References (PDF pp. 13-29, cetak 190-206).

## Tables & Figures Relevant to Thesis

- Figure 2 (PDF p. 3): Diagram kerangka NLP 3 tahap (*Claim Detection* -> *Evidence Retrieval* -> *Verdict Prediction* + *Justification Production*).
- Tables 1-3 (PDF pp. 5-7): Taksonomi dataset verifikasi berdasarkan jenis input, bentuk bukti, dan skema label.
