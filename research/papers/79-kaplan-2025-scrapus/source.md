# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

21

## Abstract (verified summary or excerpt)

Artikel meninjau metode AI untuk B2B lead generation dan memperkenalkan studi kasus sistem Scrapus yang memadukan focused crawling berbasis reinforcement learning (RL) dan multi-armed bandit, ekstraksi informasi (NER berbasis BERT yang di-fine-tune, relation extraction ringan, topic modeling), kualifikasi prospek berbasis Siamese network dan ensemble (XGBoost/LR/RF), entity resolution pada Neo4j knowledge graph, serta ringkasan lead berbasis GPT-4/Gemini 1.5.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction (PDF p. 1-3): tantangan otomatisasi B2B lead generation dari web terbuka dan posisi Scrapus.
- Section 2 Related Work / Background (PDF p. 3-7): tinjauan web mining, focused crawling, IE/NER, lead qualification, KG/entity resolution, dan LLM summarization.
- Section 3 Scrapus System Architecture (PDF p. 7-13): arsitektur 5 lapis (Figure 1 p. 8), RL/bandit crawler, fine-tuned BERT NER + RE ringan, Siamese/XGBoost qualification, Neo4j KG + hybrid ER + DBpedia/Wikidata, dan LLM lead brief generator.
- Section 4 Experimental Evaluation (PDF p. 13-17): crawling efficiency (4.1, p. 14), extraction quality (4.2, p. 14-15), lead matching & qualification (4.3, p. 15-16), dan evaluasi manusia ringkasan lead (4.4, p. 16-17).
- Section 5 Discussion, Limitations & Future Work (PDF p. 17-19): latensi/skalabilitas, domain adaptation, bahasa Inggris saja, halusinasi residual, keterbatasan proxy metrics tanpa konversi aktual, dan kesimpulan.
- Conflict of Interest & References (PDF p. 19-21): pengungkapan afiliasi OptiWisdom Inc. (RY) dan daftar pustaka.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 8): diagram arsitektur end-to-end 5 lapis Scrapus.
- Figure 2 (PDF p. 14): hasil harvest rate RL crawler (~15%, ~7.500 halaman dari 50.000) vs baseline (~5%, ~2.500 halaman).
- Section 4.2-4.4 (PDF p. 14-17): NER F1 92,3% pada ~500 halaman; spot-check 100 fakta RE (~80% presisi); kualifikasi 89,7% presisi / 86,5% recall / ~88,0% F1 (AUPRC 0,92); evaluasi manusia 100 ringkasan oleh 12 praktisi (mean 4,6 vs 3,9, p < 0,01 Wilcoxon; 3/100 halusinasi minor).
