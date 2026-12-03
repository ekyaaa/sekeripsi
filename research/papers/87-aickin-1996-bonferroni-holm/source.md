# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

3

## Abstract (verified summary or excerpt)

Catatan metodologis singkat yang membandingkan koreksi multiple testing Bonferroni dan Holm (1979), membuktikan secara elementer bahwa prosedur step-down Holm mengendalikan batas galat Tipe I keseluruhan pada taraf alpha namun secara seragam lebih bertenaga (uniformly more powerful), serta menyajikan rumus praktis nilai-P teradjustasi Holm (Holm-adjusted P values, q_i) disertai contoh perbandingan 3 kelompok eksperimen.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Introduction (PDF p. 1-2; cetak p. 726-727): bagian atas PDF p. 1 adalah akhir artikel sebelumnya; bagian bawah memulai Aickin & Gensler mengenai inflasi galat Tipe I pada pengujian banyak hipotesis (termasuk koefisien model linear/logistik).
- Methods (PDF p. 2; cetak p. 727): perbandingan Bonferroni (P_i <= alpha/n; n*P_i) dengan prosedur Holm (P_(j) <= alpha/(n-j+1) untuk semua j <= i), bukti elementer kontrol FWER pada alpha, dan definisi Holmed P value: q_i = min(1, max_{1 <= j <= i} (n - j + 1) P_(j)).
- Results (PDF p. 2; cetak p. 727): Table 1 contoh vitamin E (3 perbandingan; Bonferroni hanya meloloskan 1, Holm meloloskan ketiganya pada alpha = 0,05) serta catatan bahwa bila kontras antarkelompok spesifik menjadi target interpretasi, uji omnibus ANOVA F-test tidak memberi petunjuk kelompok mana yang berbeda dan berdaya kecil saat sedikit mean berbeda sehingga lebih baik langsung ke prosedur Holm.
- Discussion, Acknowledgments & Reference (PDF p. 2-3; cetak p. 727-728): tidak ada alasan metodologis mempertahankan Bonferroni dibanding Holm; merujuk Holm (1979, Scand J Statistics 6:65-70); bagian bawah PDF p. 3 adalah awal artikel lain yang tidak terkait.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 2): perbandingan Bonferroni-adjusted P (.001, .070, .082) vs Holm-adjusted P (.001, .047, .047) pada 3 kontras kelompok (n = 5 ekor mencit/kelompok).
