# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 8), berbeda dari nomor halaman cetak prosiding EMNLP 2021 (8932 sampai 8939, selisih +8931).

## Access Status

Full-text local PDF verified (`articles/proposal/66 - Howcroft (2021) - What happens if you treat ordinal ratings as interval data Human.pdf`)

## Total PDF Pages

8

## Abstract (verified summary or excerpt)

Evaluasi manusia pada *Natural Language Generation* (NLG) dikenal luas mengalami kekurangan *statistical power*. Artikel ini menunjukkan dua faktor yang memperburuk kondisi tersebut: (a) sebagian besar studi NLP memperlakukan data rating ordinal sebagai data interval, dan (b) studi beroperasi pada varians tinggi dengan selisih antar-sistem yang halus. Melalui simulasi *power* yang dikalibrasi dari 6 dataset evaluasi manusia NLG nyata, penulis membandingkan *linear mixed-effects model* (LME) vs *ordinal mixed-effects model* (*ordered probit* CLMM) dan membuktikan bahwa model ordinal selalu menghasilkan power lebih tinggi, terutama pada efek kecil, varians tinggi, dan ukuran sampel kecil.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Perbandingan asumsi model interval vs *ordered probit* (Figure 1, p. 1), rujukan debat Likert-sebagai-interval, dan tautan kode GitHub.
- Section 2: Current Reporting Practices (PDF p. 2): Temuan survei bahwa hanya sekitar sepertiga studi NLG melaporkan uji signifikansi, dan hingga 84% studi skala Likert memperlakukan data ordinal sebagai interval (Amidei et al., 2019).
- Section 3: Models of Ordinal Data (PDF pp. 2-3): Perbandingan LME `rating ~ system + (system|participant) + (system|item)` (Eq. 1) vs *ordered probit* CLMM `P(Y = i) = Phi(tau_i - X*beta - Z*u) - Phi(tau_{i-1} - X*beta - Z*u)` (Eq. 2) pada paket R `ordinal`.
- Section 4: Simulation Experiments (PDF pp. 3-5):
  - 4.1 Datasets (PDF p. 3): 6 dataset nyata NLG (`HUSE 1-3`, `PPLM`, `NEM 1-2`, `reNEM`; 5-point dan 6-point).
  - 4.2 Experiment Settings (PDF p. 4): 100 simulasi per kombinasi; 3 vs 10 penilai/item; 50, 100, 500 item/sistem; 4 ukuran efek (0,25x hingga 1,0x jarak ambang); tiap peserta melihat 25 item tanpa pengulangan item antar kondisi.
  - 4.3 Results (PDF pp. 4-5, Fig. 2): Keunggulan power CLMM atas LME di semua skenario, temuan 50 item CLMM ~ 100 item LME, dan meta-analisis ukuran efek riil NLG (`9/12` < 0,46).
- Section 5: Discussion & Section 6: Conclusion (PDF p. 5): Tiga strategi meningkatkan power (instruksi/pelatihan penilai yang jelas, penambahan item/penilai berpandu simulasi power, dan pemakaian model ordinal).
- References (PDF pp. 5-7).
- Appendices A, B, C (PDF pp. 7-8): Table 1 detail 6 dataset (p. 8), Figure 3 kurva power 5 skenario varians termasuk *Extreme Low* & *Extreme High* (p. 8), dan daftar paket perangkat lunak ordinal (`ordinal`, `brms`, `MASS::polr`, `statsmodels`, dll., p. 7).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 1): Perbedaan langsung antara distribusi kerapatan normal model interval vs probabilitas kategori kumulatif model ordinal pada skala kualitas teks 6 poin.
- Figure 2 (PDF p. 4) & Figure 3 (PDF p. 8): Kurva perbandingan *statistical power* `clm_re` (CLMM) vs `lme_re` (LME) lintas 3 dan 10 rating/teks, 50-500 item, serta tingkat varians.
- Table 1 (PDF p. 8): Statistik 6 dataset evaluasi manusia NLG nyata (`HUSE 1-3`, `PPLM`, `NEM 1-2`, `reNEM`), termasuk bukti penurunan varians antar-penilai pada `reNEM` berkat instruksi yang lebih rinci.
