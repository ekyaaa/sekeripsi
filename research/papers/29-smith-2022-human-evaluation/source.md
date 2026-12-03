# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 21), berbeda dari nomor halaman cetak prosiding (77 sampai 97, selisih +76).

## Access Status

Full-text local PDF verified (`articles/proposal/29 - Smith (2022) - Human Evaluation of Conversations is an Open Problem comparing the.pdf`)

## Total PDF Pages

21

## Abstract (verified summary or excerpt)

Evaluasi manusia tetap menjadi standar emas evaluasi sistem percakapan, tetapi rancangan metode pengumpulan data evaluasi manusia itu sendiri merupakan masalah terbuka karena tiap metode memiliki tingkat kesepakatan penilai, sensitivitas statistik, dan biaya jam kerja anotasi yang berbeda. Penulis membandingkan lima metode evaluasi berbasis *crowdworker* (tiga metode berpasangan: `PW-Turn`, `PW-Dialog`, `PW-Dialog self-chat`; dua metode model tunggal: `SM-Turn` biner dan `SM-Dialog` skala Likert 1-5) pada tiga jenis perbandingan model (`Length`, `Size`, `Fine-tuning`) dan tiga metrik (`Preference`, `Humanness`, `Interestingness`). Temuan utama menunjukkan tidak ada satu metode yang unggul di semua skenario: tiap metode sensitif terhadap perbedaan model yang berbeda dan membawa trade-off tersendiri terkait efisiensi, bias panjang (*length bias*), bias per anotator, pergeseran distribusi (*drift*), dan efek urutan (*sequential effects*).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Masalah terbuka evaluasi manusia dan ringkasan karakteristik pairwise vs single-model Likert.
- Section 2: Existing Evaluation Methods & Section 3: Models and Evaluation Setup (PDF pp. 2-4): 4 model dialog (BB3B, BB3B-M0, BB90M, Reddit3B), 3 pasangan perbandingan (`Length`, `Size`, `Fine-tuning`), 5 metode evaluasi, dan kontrol eksperimen MTurk.
- Section 4: Experimental Results (PDF pp. 4-8):
  - 4.1-4.2 Analisis per-turn, pengaruh urutan, dan juxtaposisi 3 pertanyaan metrik side-by-side pada UI SM-Turn/SM-Dialog (PDF pp. 4-6).
  - 4.3 Direct comparison of all evaluation techniques (PDF pp. 6-8): Tabel perbandingan win rate (Table 3) dan analisis bias panjang serta efektivitas masing-masing metode.
  - 4.4 Interpretability of free-text explanations (PDF pp. 7-8).
- Section 5: Conclusion & Recommendations (PDF pp. 8-9).
- References (PDF pp. 9-11).
- Appendix A: Extended Literature Review (PDF pp. 12-13): Diskusi mendalam *crowdworkers vs experts vs organic users* (p. 12) dan *Likert scoring vs pairwise comparisons* (p. 13).
- Appendix B: Details of Evaluation Setup (PDF pp. 13-14): Onboarding test, retroactive quality checks, dan batasan pekerjaan per worker.
- Appendix C: Supplementary Results (PDF pp. 14-21): C.1 Annotation hours/cost (p. 14), C.2-C.3 Pairwise/SM breakdowns, C.4 Recency bias pada rating Likert akhir (p. 18), C.5 Inter-chunk variability Table 8 (p. 20), dan screenshot UI (pp. 16-21).

## Tables & Figures Relevant to Thesis

- Table 1 & Table 2 (PDF p. 3): Spesifikasi 4 model dan 3 pasangan perbandingan (`Length`, `Size`, `Fine-tuning`).
- Figure 4 (PDF p. 6 & Appendix): Tampilan antarmuka SM-Turn & SM-Dialog dengan tiga metrik berdampingan (*side-by-side*) untuk membantu penilai membedakan dimensi.
- Table 3 (PDF p. 7): Perbandingan sensitivitas (win rates) seluruh 5 metode lintas 3 perbandingan model dan 3 metrik (`PW-Dialog` terbaik pada `Length` 77-85%; `SM-Dialog` Likert 1-5 terbaik pada `Size` 60-66%; `PW-Turn` terbaik pada `Fine-tuning` 85-93%).
- Table 5 (PDF p. 14): Biaya jam kerja anotasi per metode (SM-Turn/SM-Dialog gabungan 4,39 jam/model vs PW-Turn 5,73 jam/pasangan/metrik dan PW-Dialog 6,03 jam/pasangan/metrik).
- Figure 7 (PDF p. 18): Bukti *recency bias* pada skor Likert holistik akhir percakapan.
- Table 8 (PDF p. 20): Variabilitas antar-chunk (SD 14-16% pada SM-Dialog vs 6-9% pada PW-Dialog self-chat).
