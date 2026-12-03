# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

24

## Abstract (verified summary or excerpt)

Studi mengusulkan sistem kualifikasi prospek B2B yang menggabungkan data hasil web crawling multibahasa (fuzzy spherical k-means atas TF-IDF situs perusahaan) dan variabel pengetahuan pakar domain (keberadaan tautan media sosial dan formulir/detail kontak) dalam regresi logistik terawasi sebagai alternatif data komersial yang mahal dan banyak nilai hilang.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction (PDF p. 1-3): masalah kualifikasi prospek B2B dan kelemahan data komersial.
- Section 2 Related Work (PDF p. 3-5): tinjauan lead qualification, text mining, dan web data.
- Section 3 Methodology (PDF p. 5-12): Algorithm 1 pencocokan situs web (p. 6-7), ekstraksi HTML + variabel aktivitas pakar, TF-IDF & fuzzy spherical k-means (p. 8-11), dan logistic regression (p. 11-12).
- Section 4 Experimental Setup (PDF p. 12-13): data historis penawaran 2013-2014 perusahaan energi B2B, masalah kualitas data komersial, dan bias crawlability (22% situs gagal crawl).
- Section 5 Results & Field Test (PDF p. 13-18): evaluasi AUC/Recall/Precision/F1 (Table 1 p. 13), dampak jumlah klaster & expert knowledge (Fig. 3-7 p. 14-16), perbandingan LSA (Table 2 p. 17), dan uji lapangan 4 bulan (Table 3 p. 17).
- Section 6 Limitations, Conclusion & References (PDF p. 18-24): ketergantungan pada situs HTML yang dapat di-crawl, kelemahan Levenshtein tak ternormalisasi, dan daftar pustaka.

## Tables & Figures Relevant to Thesis

- Algorithm 1 (PDF p. 7): pencocokan nama perusahaan ke URL situs web via mesin pencari + Levenshtein < 10 + fallback direktori bisnis.
- Table 1 (PDF p. 13): kinerja model optimal (AUC = 0,62; Recall = 0,6316; Precision = 0,0202; F1 = 0,0388).
- Figure 7 (PDF p. 16): kontra-bukti bahwa tambahan expert knowledge menaikkan AUC hanya sampai ~40-50 klaster, lalu justru menambah noise di atas 50 klaster.
- Table 2 & Table 3 (PDF p. 17): spherical k-means mengungguli LSA (LSA mengelompokkan bahasa alih-alih konsep); uji lapangan 4 bulan menunjukkan kuartil atas 6,4% konversi penawaran vs 2,8% kelompok pembanding dan 1,37% baseline (p < 0,05).
