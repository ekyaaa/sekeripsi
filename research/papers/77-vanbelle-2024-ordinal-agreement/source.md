# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 14), yang identik dengan pagination cetak *BMC Medical Research Methodology* (Page 1 of 14 sampai Page 14 of 14).

## Access Status

Full-text local PDF verified (`articles/proposal/77 - Vanbelle (2024) - A comprehensive guide to study the agreement and reliability of.pdf`)

## Total PDF Pages

14

## Abstract (verified summary or excerpt)

Tinjauan sistematis sebelumnya menemukan empat kesalahan berulang dalam studi *agreement* dan *reliability* data ordinal multi-observer: mencampuradukkan konsep *agreement* dan *reliability*, tidak menjustifikasi pilihan metrik, memakai tabel ambang subjektif (seperti Landis & Koch) tanpa memperhatikan metrik/CI, serta tidak menghitung ukuran sampel. Artikel ini menggeneralisasi proporsi kesepakatan (`p_o`), *mean absolute deviation* (`MAD`), *mean squared deviation* (`MSD`), dan *weighted kappa* (bobot nominal, linear, kuadratik x 3 definisi *chance*) untuk `R >= 2` penilai, menyajikan inferensi CI Wald berbasis *delta method* dan transformasi *Fisher-Z*, serta prosedur penentuan ukuran sampel berbasis simulasi (`orddata` & paket R `weightagree`).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Background (PDF pp. 1-2): Definisi tajam **agreement** (p. 1) vs **reliability** (p. 2) serta empat masalah umum literatur.
- Methods: Motivating example & Agreement/Disagreement measures for 2 observers (PDF pp. 2-6):
  - Contoh 3 ahli obstetri mengklasifikasikan 30 CTG ke 3 kategori ordinal (*Normal*, *Suspicious*, *Pathological*; Table 1 p. 3).
  - Tiga skema bobot (Table 3 p. 4): Nominal (0/1), Linear (`|j - k|`), Kuadratik (`(j - k)^2`).
  - Ukuran tidak terskala (*unscaled*): `p_o`, `q_o`, `MAD`, `MSD` (pp. 4-5).
  - Ukuran terskala (*scaled* / *weighted kappa*): tiga definisi *chance* (Table 4 p. 6): Def. 1 (dadu adil `1/K`: PABAK/Brennan-Prediger), Def. 2 (dadu tidak adil **berbeda** per observer: Cohen's weighted kappa, membolehkan gaya rating berbeda), Def. 3 (dadu tidak adil **sama** untuk semua observer: Scott's pi / intraclass kappa / Fleiss kappa pada bobot nominal).
- Extension to more than two observers (`R > 2`) & Link to Reliability (PDF pp. 7-8):
  - Generalisasi pairwise, tabel `K x K` simetris (Tables 5-6, p. 7), dan kesetaraan `kappa_w2` kuadratik dengan ICC *two-way ANOVA* (memperhitungkan perbedaan gaya rating penilai) vs `kappa_w3` kuadratik dengan ICC *one-way ANOVA* (penilai dapat dipertukarkan / berbeda per objek, p. 8).
  - Penjelasan *kappa paradox*: `kappa_w` bisa mendekati 0 meski `p_ow = 0,85` pada populasi homogen (p. 8).
- Statistical inference (PDF p. 8, Table 7): Wald 95% CI berbasis *delta method* (`Eq. 6`) dan CI transformasi *Fisher-Z* (lebih stabil untuk weighted kappa; valid ketika `N > 20`).
- Sample size calculation (PDF pp. 9-10, Tables 8-9): Simulasi via `orddata` untuk dua pendekatan: lebar CI (`w <= 0,20`, Table 8) dan uji hipotesis (`H0: rho <= rho0`, Table 9).
- Statistical software & General recommendations (PDF pp. 10-11, Table 10): Ringkasan kapabilitas SPSS/Stata/SAS/R (`irrCAC`, `magree`, `weightagree`), serta rekomendasi pelaporan pasangan *unscaled + scaled* beserta distribusi kategori dan CI.
- Discussion & Conclusions (PDF pp. 11-12): Kritik tiga alasan terhadap tabel ambang tetap Landis & Koch (p. 11), catatan teoretis bahwa reliabilitas skala ordinal berbasis model linear mengasumsikan interval/error simetris, serta perlakuan skala **nominal** (hanya `p_o` dan *nominal weighted kappa*; tidak ada ukuran reliabilitas kecuali dikotomisasi yang bermasalah, p. 12).
- References (PDF pp. 13-14).

## Tables & Figures Relevant to Thesis

- Table 3 (PDF p. 4) & Table 4 (PDF p. 6): Matriks bobot (nominal, linear, kuadratik) dan tiga definisi *chance* beserta hubungannya dengan gaya rating penilai.
- Table 6 (PDF p. 7) & Table 7 (PDF p. 8): Contoh nyata bagaimana nilai kappa dan 95% CI berubah drastis antar skema bobot (`0,48` nominal, `0,58` linear, `0,70` kuadratik) pada data CTG identik (`N = 30`, `R = 3`).
- Table 10 (PDF p. 10): Peta ketersediaan paket R (`weightagree`, `irrCAC`, `magree`) untuk multi-observer `R > 2`.
- General Recommendations & Discussion (PDF pp. 10-12): Checklist wajib pelaporan distribusi kategori + >=1 metrik *unscaled* + >=1 metrik *scaled*/reliabilitas + 95% CI + penolakan label kaku Landis & Koch.
