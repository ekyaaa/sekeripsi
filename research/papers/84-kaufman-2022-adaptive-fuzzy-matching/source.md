# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

7

## Abstract (verified summary or excerpt)

Artikel memperkenalkan Adaptive Fuzzy String Matching (AFSM), algoritma meta-learner human-in-the-loop (HITL) yang menggabungkan beberapa metrik jarak string (edit distance, substring, dan komposisi n-gram) untuk menggabungkan dua dataset yang hanya memiliki satu kolom pengenal berantakan, serta mendemonstrasikan kinerja dan mode kegagalannya pada data organisasi, kota, dan individu.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction (PDF p. 1-2): keterbatasan probabilistic record linkage multi-kolom saat hanya ada satu kolom nama berantakan.
- Section 2 Adaptive Fuzzy String Matching (PDF p. 2-4): kelemahan tiap metrik string tunggal (Levenshtein, Jaro-Winkler, Jaccard, cosine), alur HITL (Algorithm 1 p. 4), dan catatan kaki mode kegagalan (fn. 2 p. 3).
- Section 3 Applications and Validation (PDF p. 4-5): pencocokan nama organisasi (3.1, p. 4-5), kota salah ketik data PPP (3.2, p. 5), dan individu (3.3, p. 5).
- Section 4 Discussion & Bibliography (PDF p. 6-7): peran komplementer manusia dan model serta tautan replikasi.

## Tables & Figures Relevant to Thesis

- Algorithm 1 (PDF p. 4): iterasi human-in-the-loop (urutkan prediksi tertinggi -> koreksi manual n pasang -> latih ulang model hingga FPR < 1% atau konvergen).
- Figure 1 (PDF p. 5): kurva presisi vs skor keyakinan untuk HITL AFSM (88,0% presisi pada rentang 0,95-1,0) vs Jaccard (85,0% pada 0,95-1,0 dan 53,0% pada 0,9-0,95) dan Jaro-Winkler (76,3%).
