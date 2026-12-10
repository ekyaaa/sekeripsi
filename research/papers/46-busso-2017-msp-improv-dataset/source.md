# Paper Source Notes

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, UT Dallas MSP Lab official author manuscript `Busso_2017.pdf`)

## Total PDF Pages

16 (manuskrip penulis pp. 1-16; VoR IEEE TAFFC 2017 pp. 67-80)

## Abstract (verified summary or excerpt)

Memperkenalkan `MSP-IMPROV`, korpus audio-visual berlakon dengan improvisasi diadik dari `12` aktor dalam `6` sesi (`7.818` giliran non-baca + `620` kalimat baca = `8.438` giliran bicara, >9 jam) untuk memicu emosi lebih alami namun tetap mengendalikan isi leksikal 15 kalimat target pada 4 kelas (*anger, sadness, happiness, neutral*), dianotasi melalui *crowdsourcing* terkontrol kualitas (`Fleiss' Kappa = 0.487`) dan dievaluasi dengan 12-fold LOSO SVM.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1-2 Introduction & Related Work (PDF p. 1-3): Motivasi improvisasi diadik untuk mengontrol isi leksikal sekaligus menjaga kealamian emosi.
- Section 3 The MSP-IMPROV Database (PDF p. 3-6): 15 kalimat target (Table 1), 12 aktor UT Dallas (6M/6F, usia 18-21, 6 sesi), 2 mikrofon kerah `48 kHz` 32-bit PCM, 4 subset (`Target-improvised` 652, `Other-improvised` 4.381, `Natural interaction` 2.785, `Target-read` 620), dan rata-rata durasi bicara via SAD (`1.9 s` target, `3.0 s` non-target).
- Section 4 Emotional Content (PDF p. 6-11): *Crowdsourcing* AMT dengan pemantauan kualitas *online* (`>=5` penilai/turn, `28.2` untuk target-improvised; `Fleiss' Kappa = 0.487`), distribusi 4 kelas (Table 4), kealamian (`78.8%` skor >3), dan emosi sekunder (Fig. 5).
- Section 5 Evaluation of Emotion Recognition (PDF p. 11-13): Klasifikasi 4 kelas SVM (RBF) atas 384 fitur IS09 openSMILE dengan **12-fold LOSO speaker-independent CV**, pelaporan Accuracy, macro Precision, macro Recall (UAR), dan F-score; analisis menurut tingkat kesepakatan penilai (Table 8) dan kealamian (Table 9).
- Section 6 Conclusions (PDF p. 13): Ringkasan, emosi campuran, dan rilis melalui situs UT Dallas MSP Lab.

## Tables & Figures Relevant to Thesis

- Table 3 (PDF p. 7): Statistik penilai dan durasi turn per subset (`Target-improvised` mean `1.9 s` SD `0.7 s`; `Target-read` `1.9 s` SD `0.8 s`; `Other-improvised` `3.0 s` SD `2.1 s`; `Natural interaction` `3.0 s` SD `2.4 s`).
- Table 4 (PDF p. 8): Distribusi kelas total `8.438` turns (`A=792`, `S=885`, `H=2.644`, `N=3.477`, `O=85`, `WA=555`).
- Table 7-9 (PDF p. 12-13): Kinerja 12-fold LOSO speech vs face (Speech all: Acc `54.4%`, macro Rec `41.4%`, F-score `44.0%`; kontras *Natural interaction* Acc `64.2%` tinggi namun F-score terendah `39.2%` akibat ketidakseimbangan kelas!).
