# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 22), berbeda dari nomor halaman cetak jurnal *Behavior Research Methods* (2175 sampai 2196, selisih +2174).

## Access Status

Full-text local PDF verified (`articles/proposal/76 - Taylor (2022) - Rating norms should be calculated from cumulative link mixed.pdf`)

## Total PDF Pages

22

## Abstract (verified summary or excerpt)

Studi yang menghitung norma rating skala Likert secara tradisional melaporkan rata-rata (*mean*) dan simpangan baku (*SD*) per item. Meskipun dapat menjaga urutan peringkat kasar, statistik ringkasan metrik ini mendistorsi jarak relatif antar-item dan menciptakan hubungan artifisial antara mean dan SD akibat sifat ordinal skala Likert serta pola respons non-linear peserta. Melalui empat seri simulasi dan analisis ulang dataset rating nyata (Simpson et al., 2013), penulis membuktikan bahwa *Cumulative Link Mixed Effects Models* (CLMM) mengestimasi lokasi dan variabilitas laten secara akurat sambil melepaskan diri dari bias gaya respons peserta dan efek batas skala.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Introduction (PDF pp. 1-4): Distorsi mean dan SD Likert pada 5 gaya respons (*equidistant*, *left-biased*, *right-biased*, *edge-biased*, *centre-biased*; Figs. 1-3).
- Simulation 1: Single-item CLMs across 5 response patterns (PDF pp. 4-6): Bukti CLM memulihkan lokasi laten secara linier di semua pola respons.
- Simulation 2 & 2b: CLMMs with `item` and `participant` random effects (PDF pp. 6-10): Perbandingan model hanya `(1|item_id)` vs `(1|item_id) + (1|participant_id)` lintas rasio varians peserta terhadap item (`ordinal` package, probit link).
- Simulation 3: Distributional CLMMs estimating latent variance (`brms`, `disc ~ 0 + (1|item_id) + (1|participant_id)`, PDF pp. 10-12): Perbandingan akurasi estimasi lokasi laten antara model *equal variance* vs *unequal variance* (Figs. 8-9).
- Simulation 4 (4a & 4b): Robustness of the normal assumption (PDF pp. 12-14): Uji ketahanan CLMM probit *equal variance* (`ordinal`) ketika variabel laten atau *item random effects* mengikuti distribusi non-normal (logistik, seragam, bimodal, *half-normal*; Figs. 10-11).
- Application to real data: Simpson et al. (2013) character similarity judgements (`2.704` pasangan karakter, `677` peserta, `81.199` rating, skala 7 poin; PDF pp. 14-18): Perbandingan `brms` Bayesian distributional CLMM vs `ordinal` frequentist equal-variance CLMM (`r = 0,997`, Fig. 14 p. 17; waktu komputasi menit vs jam).
- Discussion: Link functions, flexible thresholds, random slopes, binomial GLMM untuk norma biner, dan batas subjektivitas rating (ilusi Müller-Lyer, PDF pp. 18-21).
- References (PDF pp. 21-22).

## Tables & Figures Relevant to Thesis

- Figure 1 & Figure 2 (PDF pp. 2-3): Ilustrasi bagaimana 5 gaya respons non-linear mendistorsi mean dan menciptakan pola mean-SD artifisial pada data Likert.
- Figures 5-7 (PDF pp. 7-9): Bukti penurunan galat estimasi saat memasukkan *participant random effects* bersama *item random effects*, tanpa kerugian akurasi ketika varians item dominan.
- Figure 9 (PDF p. 12) & Figure 14 (PDF p. 17): Bukti bahwa CLMM *equal variance* frequentist (`ordinal`) dan Bayesian distributional CLMM (`brms`) memberikan estimasi lokasi laten yang hampir identik (`r = 0,997`) dengan waktu komputasi jauh lebih singkat.
- Section Discussion (PDF pp. 19-21): Rekomendasi *flexible thresholds*, perbandingan link function via *log-likelihood*, dan peringatan batas subjektivitas rating (ilusi Müller-Lyer).
