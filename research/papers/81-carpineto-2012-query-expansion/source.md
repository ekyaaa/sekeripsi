# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

50

## Abstract (verified summary or excerpt)

Survei komprehensif mengenai Automatic Query Expansion (AQE) dalam information retrieval: mengapa dan kapan AQE bekerja atau gagal (termasuk query drift), hubungannya dengan interactive query refinement dan relevance feedback, kerangka 4 langkah AQE, taksonomi 5 sumber data perluasan, hasil evaluasi efektivitas dan Robustness Index (RI) pada koleksi TREC, biaya komputasi, serta isu kritis transparansi dan kendali pengguna.

## Structure & Key Sections (with 1-based PDF pages)

- Sections 1-4 Introduction, Ranking, Why & When AQE Works (PDF p. 1-8): vocabulary mismatch, query drift (p. 4-5), dan kondisi keberhasilan AQE.
- Section 5 Related Techniques (PDF p. 8-11): pemisahan Interactive Query Refinement / IQE (5.1), Relevance Feedback (5.2), WSD, dan clustering.
- Sections 6-7 Four Steps & Taxonomy of AQE (PDF p. 11-30): 4 tahap AQE (preprocessing, candidate generation/ranking, selection, reformulation), temuan ~1/3 istilah perluasan merugikan (Cao et al. 2008, p. 22), dan taksonomi 5 paradigma (Fig. 4 p. 25: linguistic, corpus-global, query-local/PRF, query logs, web data).
- Sections 8-9 Experimental Results & Efficiency (PDF p. 30-36): variasi performa lintas koleksi TREC, Robustness Index ~0,5 (~25% kueri dirugikan, p. 34), dan overhead eksekusi ~10x lebih lambat (p. 35).
- Sections 10-12 Critical Issues, Research Directions & Conclusions (PDF p. 36-41): penyetelan parameter pada korpus dinamis (10.1), efisiensi (10.2), transparansi & kendali pengguna dengan menampilkan istilah perluasan (10.3), selective/hybrid AQE, dan kesimpulan.
- References (PDF p. 42-50).

## Tables & Figures Relevant to Thesis

- Figure 4 (PDF p. 25): taksonomi 5 kelas sumber data AQE (linguistic, corpus-specific global, query-specific local, search logs, web data).
- Table I & Section 8.1 (PDF p. 31-34): efektivitas AQE pada koleksi TREC serta Robustness Index (RI ~0,5; sekitar seperempat kueri mengalami penurunan kinerja).
