# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 43) dari draf SSRN *Draft of November 6, 2017* (sama dengan nomor halaman cetak manuskrip 1-43, berbeda dari pagination jurnal *JESP* 2018 pp. 328-348).

## Access Status

Full-text local PDF verified (`articles/proposal/68 - Liddell (2018) - Analyzing ordinal data with metric models What could possibly go wrong.pdf`, salinan draf SSRN Nov 6, 2017)

## Total PDF Pages

43

## Abstract (verified summary or excerpt)

Survei terhadap seluruh artikel yang menyebut istilah "Likert" pada tiga jurnal psikologi terkemuka tahun 2016 (*JPSP*, *PS*, *JEP:G*) menemukan bahwa 100% artikel yang menganalisis variabel dependen ordinal (68 dari 68) memakai model metrik. Artikel ini membuktikan melalui simulasi Monte Carlo dan data empiris nyata (ELS 2002) bahwa perlakuan ordinal-sebagai-metrik memicu tingkat deteksi benar (*power*) yang rendah, distorsi ukuran efek, inflasi tingkat *false alarm* (galat Tipe I) yang tajam, serta prediksi probabilitas kategori yang buruk, dan merata-ratakan banyak item menjadi "Likert scale" tidak menyelesaikan masalah tersebut. Penulis mengusulkan model *ordered probit* dengan estimasi Bayesian (dengan varians laten boleh berbeda antarkelompok dan aturan keputusan 95% HDI + ROPE) yang memulihkan parameter dan probabilitas kategori secara akurat.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract (PDF p. 1) & Reviewer Table of Contents (PDF p. 2).
- Ordinal data and approaches to modeling them (PDF pp. 3-13):
  - Survei literatur 2016 *JPSP*, *PS*, *JEP:G*: 78 artikel ditemukan, 68 relevan, 68/68 (100%) memakai model metrik (PDF pp. 4-5).
  - Metric vs Ordered Probit Model (Fig. 1, PDF pp. 5-7).
  - Formal specification of ordered probit model: single item, multi-group unequal variance (`Eqs. 1-3`, pp. 7-8), quadratic trend (`Eq. 4`, p. 8), multi-item Likert scale (`Eq. 5`, p. 9), serta estimasi Bayesian, 95% HDI, ROPE, dan priors (`Eqs. 6-10`, JAGS/`runjags`, pp. 9-12).
- Examples of errors when treating ordinal data as metric (PDF pp. 13-34):
  - Two groups, single item: false rejection (`d = 0`, Welch `p = 0,004`, Fig. 2 pp. 13-14); failure to detect (`d = 0,21`, Welch `p = 0,854`, Fig. 3 pp. 14-15); Monte Carlo 10.000 simulasi (`N = 100/grup`, `mu = 5`, `sigma = 4` vs `2`, false alarm rate Welch = `0,182` vs Bayesian ordered probit = `0,047`, bias effect size `0,148` vs `-0,007`, Fig. 4 pp. 16-18); penjelasan mekanisme *floor/ceiling asymmetry* dan *unequal bin width* + *unequal variances* (pp. 18-19); dua kasus data nyata ELS 2002 (Figs. 5-6, pp. 19-22).
  - Two groups, average of multiple items (Likert "scale"): 4 item berkorelasi 0,8 (Figs. 7-8, pp. 22-25); simulasi `Q = 1, 2, 4, 8` item (Fig. 9, pp. 26-28) menunjukkan bias mean bertahan (`~4,55` vs `5,0`) sementara SD mengecil sehingga false alarm rate justru **naik** ke `0,201` pada `Q = 8`.
  - Linear regression: perbandingan akurasi probabilitas prediksi via *KL divergence* (10.000 simulasi: mean KL `0,355` metrik vs `0,033` ordered probit, Figs. 10-11 pp. 28-30; data nyata ELS School 1141: mean KL `0,246` vs `0,100`, Fig. 12 pp. 30-31).
  - Quadratic regression: kelengkungan semu dan kelengkungan tersembunyi walau varians sama (Figs. 13-14, pp. 32-34).
- General discussion & Conclusions (PDF pp. 34-41):
  - Detecting differences in variances (Figs. 15-16, pp. 34-37): perbedaan varians laten tidak selalu tampak pada SD ordinal teramati.
  - Other analysis methods: Metric Bayesian (p. 37) dan Frequentist ordinal model (`MASS::polr`, Fig. 17, pp. 37-40): asumsi *equal variance* pada `polr` memicu false alarm `0,100` dan bias effect size `0,288` saat `sigma = 4` vs `2`.
  - Conclusions (PDF pp. 40-41) & References (PDF pp. 41-43).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 6): Perbandingan visual densitas normal model metrik vs interval probabilitas kumulatif model *ordered probit*.
- Figure 4 (PDF p. 17): Distribusi sampling estimasi *effect size* dari 10.000 simulasi (`0,148` metrik vs `-0,007` ordered probit saat nilai sejati `0,0`).
- Figure 9 (PDF p. 26): Bukti bahwa merata-ratakan `Q = 1, 2, 4, 8` item Likert tidak menghilangkan bias *floor/ceiling asymmetry*.
- Figures 15-16 (PDF pp. 35-36): Bukti visual bahwa varians teramati pada skor ordinal tidak dapat diandalkan untuk mendiagnosis apakah varians laten antar kelompok sama atau berbeda.
- Figure 17 (PDF p. 38): Perbandingan `MASS::polr` (asumsi *equal variance*, tanpa CI ambang) vs Bayesian *ordered probit* dengan varians terpisah.
