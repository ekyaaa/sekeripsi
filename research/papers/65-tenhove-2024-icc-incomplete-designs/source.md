# Paper Source Notes

## Access Status

Full-text local PDF verified (versi terbit APA dengan 1 halaman sampul UvA-DARE)

## Total PDF Pages

14 (PDF p. 1 = sampul repositori UvA-DARE; PDF pp. 2-14 = halaman cetak jurnal 967-979)

## Abstract (verified summary or excerpt)

Menyediakan panduan terbaru berbasis *Generalizability Theory* (GT) untuk memilih *Intraclass Correlation Coefficient* (ICC) bagi *interrater reliability* (IRR), dengan fokus khusus pada desain observasional tidak lengkap (*incomplete observational designs*) di mana penilai hanya tumpang tindih sebagian antar-subjek. Membuktikan secara formal mengapa penilai jarang (jika pernah) layak diperlakukan sebagai efek tetap (*fixed*) untuk estimasi IRR, menyediakan diagram alir pemilihan 4 langkah (Figure 2), rumus galat dengan rata-rata harmonik `k_hat` dan proporsi non-overlap `q`, serta rekomendasi estimasi berbasis *mixed-effects* (`lme4`/`brms`) dan pelaporan komponen varians serta interval ketidakpastian.

## Structure & Key Sections (with 1-based PDF pages)

- Repository Cover Page (PDF p. 1): Metadata UvA-DARE.
- Abstract & Introduction (PDF pp. 2-4, cetak 967-969): Tiga kelemahan panduan ICC lama (Shrout & Fleiss, McGraw & Wong) dan Gambar 1 tiga desain observasional (one-way, complete two-way, incomplete two-way).
- Traditional ICCs & Insights From Generalizability Theory (PDF pp. 5-8, cetak 970-973): Table 1 ICC tradisional (p. 5), dekomposisi varians, galat absolut vs relatif, rumus desain tidak lengkap dengan `k_hat` (Eq. 16 p. 7), proporsi *nonoverlap* `q` (Eq. 17 p. 7), Eq. 18-19, dan argumen penolakan *fixed-rater* ICC (p. 8).
- Flowchart & Four Steps for ICC Selection (PDF pp. 9-12, cetak 974-977): Figure 2 flowchart 4 langkah (p. 9), definisi umum ICC desain tidak lengkap `ICC(Q, k_hat)` (Table 2 p. 11), serta 3 contoh empiris (termasuk desain *partial overlap* 20% / 80% pada Example 3 p. 12).
- Discussion: Applicability, Reporting & Future Directions (PDF pp. 12-13, cetak 977-978): Ekstensi ke data ordinal/biner via variabel laten (p. 12), larangan keras menghitung ICC pada skor hasil diskusi kalibrasi/konsensus (p. 12), kewajiban melaporkan komponen varians dan interval ketidakpastian (p. 13), serta kode R OSF (`https://osf.io/8j26u/`).
- References (PDF pp. 13-14, cetak 978-979).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 4): Ilustrasi visual desain *one-way*, *complete two-way*, dan *incomplete two-way* (*partial overlap*).
- Equations 16-19 (PDF p. 7) & Table 2 (PDF p. 11): Rumus `k_hat`, proporsi *nonoverlap* `q`, dan `ICC(Q, k_hat)` untuk desain tidak lengkap.
- Figure 2 (PDF p. 9): Diagram alir 4 langkah pemilihan galat dan ICC untuk IRR.
