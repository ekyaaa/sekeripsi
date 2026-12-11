# Paper Source Notes

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, Publisher Version of Record, IEEE Xplore; tidak untuk redistribusi publik)

## Total PDF Pages

6

## Abstract (verified summary or excerpt)

Penulis mengadaptasi model pralatih `YAMNet` (berbasis MobileNet v1 untuk klasifikasi audio event `0.96 s`) ke tugas SER tingkat kalimat melalui strategi *Adaptive Timeframe Segmentation* (ATS) yang membagi setiap kalimat menjadi jumlah jendela tetap $W$ secara merata tanpa memandang durasi kalimat, dengan faktor tumpang tindih dan pergeseran waktu yang disesuaikan secara deterministik. Dievaluasi pada Berlin Emotional Speech Database (Emo-DB, 528 sampel unik yang diaugmentasi 54x dengan derau AWGN, MUSAN, dan reverberasi `RT60 = 0.5 s`), ATS (`W = 8`, `K = 76` lapis) mencapai penurunan relatif tingkat kesalahan `2.76%` dengan pengurangan biaya komputasi teoretis `~29%` dibandingkan baseline *Standard Timeframe Segmentation* (STS) terbaik (`OF = 0.85`, `K = 64`), serta penurunan kesalahan `9.5%` pada kompleksitas setara (`STS OF = 0.75`, `K = 76`).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section I: Introduction (PDF p. 1-2): Tantangan durasi ujaran bervariasi, noise/reverberasi, keterbatasan YAMNet (`0.96 s`), dan ringkasan pendekatan non-uniform adaptive timeframe segmentation.
- Section II: Materials and Methods (PDF p. 2): Deskripsi arsitektur YAMNet (`MobileNet v1`, `0.96 s`, `64 x 96` log-Mel, 521 kelas AudioSet, transfer learning) dan formulasi matematis Standard Timeframe Segmentation (`STS`, Eq. 1-3).
- Section III: Proposed Adaptive Timeframe Segmentation with Variable Overlapping (PDF p. 2-3): Formulasi deterministik `ATS` (Eq. 4-6) dan ilustrasi perbandingan skema jendela `STS` vs `ATS` untuk 3 kalimat dengan panjang berbeda (Fig. 1).
- Section IV: Results (PDF p. 3-6): Deskripsi korpus Emo-DB (`528` sampel unik, augmentasi `54x`), skema validasi 10-fold LOSO diulang 10 kali, perbandingan proporsi sampel tidak terpakai dan jumlah jendela (Table I), probabilitas error lintas kedalaman lapisan YAMNet $K \in \{40,52,64,76,82\}$ (Table II), kurva Error vs FLOPs/kalimat (Fig. 2), dan ketahanan SNR (Fig. 3).
- Section V: Conclusions & References (PDF p. 6): Kesimpulan efisiensi/akurasi, pengakuan bahwa mekanisme pemfokusan pada wilayah ucapan yang secara emosional menonjol adalah *future work*, serta 17 referensi.

## Tables & Figures Relevant to Thesis

- **Fig. 1** (PDF p. 3): Diagram perbandingan `STS (OF=0.50)` vs `ATS (W=6)` untuk 3 panjang kalimat; menunjukkan bahwa pada kalimat pendek `OF_s` meningkat (`0.67`), pada kalimat sedang `0.42`, dan pada kalimat panjang `OF_s = -0.08` (muncul celah deterministik antar jendela seragam, bukan seleksi berbasis isi emosi).
- **Table I** (PDF p. 4): Proporsi sampel audio tidak terpakai menurut rentang durasi (`0<=T_s<2`, `2<=T_s<3`, `3<=T_s`, `All`), total jendela di database (`85,536` sampai `376,110`), dan rerata [SD] jendela per kalimat (`STS OF=0.50`: `4.34 [2.15]`; `STS OF=0.75`: `8.14 [4.28]`; `STS OF=0.80`: `10.02 [5.38]`; `STS OF=0.85`: `13.19 [7.15]`; `ATS W=3..9`: tetap `3.00` sampai `9.00 [0.00]`).
- **Table II** (PDF p. 4): Rerata [SD] probabilitas error (%) melintasi 5 level pemangkasan YAMNet (`K = 40, 52, 64, 76, 82`). Nilai terbaik `STS`: `25.30% [0.61]` (`OF=0.85, K=64`); nilai terbaik `ATS`: `24.60% [0.58]` (`W=8, K=76`); baseline kompleksitas setara `STS OF=0.75, K=76`: `27.19% [0.74]`.
- **Fig. 2** (PDF p. 5): Kurva *Probability of error (%) vs. Millions of floating point operations per sentence* (sumbu-X 0-1000 MFLOPs/kalimat), membuktikan bahwa metrik efisiensi paper ini murni **FLOPs teoretis per kalimat**.
- **Fig. 3** (PDF p. 5): Kurva *Probability of error vs. SNR (dB)* untuk `STS OF=0.75`, `STS OF=0.85`, dan `ATS W=8` (caption salah cetak `W=7`) pada `K=76` layers.
