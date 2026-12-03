# Paper Source Notes

## Access Status

Full-text local PDF verified (arXiv v1, 4 Jun 2026)

## Total PDF Pages

20 (halaman fisik PDF 1-20; naskah utama pp. 1-10, referensi pp. 10-12, lampiran pp. 13-20)

## Abstract (verified summary or excerpt)

Mempelajari kesenjangan evaluasi personalisasi LLM antara data sintetik dan data manusia nyata sepanjang tiga tahap pipeline: (1) ekstraksi atribut pengguna (5.949 penilaian manusia), (2) pencocokan relevansi atribut terhadap prompt baru (11.919 penilaian), dan (3) generasi respons terpersonalisasi (1.101 penilaian) dari 550 percakapan nyata (50 pengguna). Menunjukkan bahwa pada data nyata, LLM kesulitan mengekstraksi atribut akurat (58% disetujui manusia vs 80% sintetik), memilih terlalu banyak atribut relevan (>60% ditolak manusia), dan menghasilkan respons terpersonalisasi yang pada 54,6% kasus dinilai manusia tidak lebih baik dari respons generik meski *LLM-as-judge* terus menggelembungkan skor.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Sections 1-3 (PDF pp. 1-3): Kesenjangan data sintetik vs manusia nyata dan arsitektur pipeline 3 tahap (Figure 1 p. 3).
- Section 4 Stage 1 Attribute Extraction (PDF pp. 3-5): Perbandingan ekstraksi atribut pada data nyata vs sintetik (58% vs 80% disetujui manusia; kategori galat utama pada Table 5 p. 14: 53,9% *overgeneralization*, 20,3% *missing evidence*, 16,1% *task-context confusion*).
- Section 5 Stage 2 Attribute Relevance Matching (PDF pp. 5-7): LLM menandai 40-60% atribut sebagai relevan vs sekitar 20% oleh manusia (`kappa LLM-manusia = 0.300` vs `kappa antar-manusia = 0.426`); BM25 (`F1 0.243`) dan kesamaan semantik (`F1 0.384`) berkinerja rendah; lebih dari 60% atribut pilihan LLM tidak dianggap relevan manusia (p. 7).
- Section 6 Stage 3 Personalized Response Generation (PDF pp. 7-9): 54,6% respons terpersonalisasi dinilai `<= 3.0` (tidak lebih baik dari generik, p. 8); *LLM-as-judge* menggelembungkan skor dan korelasi Spearman dengan manusia rendah (`0.111-0.376`, Table 6 p. 15); korelasi `Spearman r = 0.90 (p = 0.04)` antara frekuensi penyebutan atribut eksplisit oleh generator dan bias penghargaan saat menjadi hakim (Figure 7 p. 8-9).
- Sections 7-9 Conclusion, Limitations & Ethical Considerations (PDF pp. 9-10): Larangan memperlakukan atribut inferensi sebagai memori andal tanpa verifikasi dan kendali pengguna (p. 10).
- References & Appendices (PDF pp. 10-20).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): Ringkasan kegagalan di ketiga tahap pipeline personalisasi pada data nyata vs sintetik.
- Figures 5-7 (PDF p. 8): Rata-rata rating manusia per generator, sensitivitas hakim terhadap penyebutan atribut eksplisit, dan bias *self-rewarding* (`r = 0.90`).
- Table 5 (PDF p. 14) & Table 6 (PDF p. 15): Taksonomi kegagalan ekstraksi atribut (53,9% *overgeneralization*, 20,3% *missing evidence*) dan korelasi rendah *LLM judges* vs manusia.
