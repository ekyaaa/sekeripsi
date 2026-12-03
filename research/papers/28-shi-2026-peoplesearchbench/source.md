# Paper Source Notes

## Access Status

Full-text local PDF verified

## Total PDF Pages

12 (halaman fisik PDF 1-12 berkorespondensi dengan halaman cetak prosiding 1111-1122)

## Abstract (verified summary or excerpt)

Memperkenalkan *PeopleSearchBench*, benchmark sumber terbuka berisi 119 kueri multibahasa pada empat skenario dunia nyata: *corporate recruiting*, *B2B sales prospecting*, *expert search*, dan *influencer discovery*. Kontribusi utamanya adalah *Criteria-Grounded Verification* yang memecah tiap kueri menjadi kriteria eksplisit yang dapat diverifikasi independen melalui pencarian web langsung (`Cohen's kappa = 0.84` terhadap konsensus manusia), lalu mengevaluasi empat platform pencari profil (*Lessie*, *Exa*, *Juicebox*, *Claude Code*) pada tiga dimensi: *Relevance Precision*, *Effective Coverage*, dan *Information Utility*.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF pp. 1-2, cetak 1111-1112): Masalah pencarian profil manusia vs IR dokumen standar dan motivasi *Criteria-Grounded Verification*.
- Section 2-3 Benchmark & Methodology (PDF pp. 2-5, cetak 1112-1115): Komposisi 119 kueri (32 kueri B2B prospecting), dekomposisi kriteria, penilaian 3 tingkat (`met=1.0`, `partially_met=0.5`, `not_met=0.0`), *Relevance Precision* (padded nDCG@10), *Effective Coverage*, *Information Utility*, dan pembobotan setara 1/3 per dimensi (merujuk Dawes & Corrigan, 1974).
- Section 4-5 Main Results & Discussion (PDF pp. 5-7, cetak 1115-1117): Perbandingan 4 platform, kesimpulan, Limitations (bias terhadap profesional yang terlihat secara publik, batas top-15, jendela evaluasi Jan 2025), dan Ethics Statement (hanya data profesional publik, tidak melakukan scraping data privat, publikasi skor agregat).
- Appendix .1 / A-F (PDF pp. 8-12, cetak 1118-1122): Rincian per skenario (B2B Prospecting pada Table 4 p. 9), validasi manusia pada 200 pasangan (Table 5 p. 10), analisis error (Table 6 p. 10), uji sensitivitas threshold/top-K/bobot (Tables 7-11 pp. 10-11), biaya dan latensi (Tables 12-13 p. 11), serta studi kasus error (p. 12).

## Tables & Figures Relevant to Thesis

- Table 4 & Figure 4 (PDF p. 9): Perbandingan skor dan *task completion rate* (TCR) per skenario, termasuk B2B Prospecting.
- Table 5 (PDF p. 10): Validasi *LLM verifier* vs konsensus 2 anotator manusia pada 200 pasangan (`kappa = 0.84` untuk kecocokan kriteria 3-level; `kappa = 0.88` untuk status *qualified*).
- Table 6 (PDF p. 10): Rincian jenis galat (*false positive*, *false negative*, *incomplete profile*, *task failure*) antar-arsitektur.
- Tables 7-11 (PDF pp. 10-11): Analisis sensitivitas terhadap ambang *qualified*, batas `K`, skema bobot (equal vs precision/coverage/utility-heavy vs grid-search), dan ablasi *Information Utility*.
