# Paper Source Notes

## Access Status

Full-text local PDF verified (`PUBLIC_ALLOWED`, CC BY 4.0)

## Total PDF Pages

13 (jurnal pp. 6734-6746)

## Abstract (verified summary or excerpt)

Memperkenalkan *EEPIS's Speech Emotion Recognition Audio Video Dataset* (`E-SERAVD`), dataset SER bahasa Indonesia berisi 4 kelas emosi dasar (*Happy, Angry, Neutral, Sad*) yang dipotong dari 6 film Indonesia berdasarkan timestamp subtitle SRT, dibersihkan dengan Adobe Audition, divalidasi oleh 3 penilai (*Fleiss' Kappa* `0.611`), dan diuji pada subset seimbang `1.000` berkas (250/kelas) memakai MFCC + CNN.

## Structure & Key Sections (with 1-based PDF pages)

- Section I-II Introduction & Related Methods (PDF p. 1-3): Kelangkaan korpus SER bahasa Indonesia, ringkasan EMO-DB/RAVDESS/IEMOCAP dan korpus Indonesia sebelumnya.
- Section III Proposed Method (PDF p. 3-6): Desain dataset 6 film Indonesia (`ATOL`, `AADC`, `DHB`, `HSL`, `HA3`, `D1990`), pemotongan berbasis subtitle SRT, pembersihan Adobe Audition (denoising, normalisasi `-3 dB`, Center Channel Extractor `300-3000 Hz`), Fleiss' Kappa, ekstraksi MFCC, evaluasi CNN `80:20`.
- Section IV Result and Discussion (PDF p. 6-12): Statistik durasi (`1.0-5.6 s`, puncak `1.8-2.0 s`), distribusi kelas film mentah (63% neutral), evaluasi 3 rater (`Fleiss' Kappa = 0.611`), evaluasi baseline CNN (`1.000` berkas), dan perbandingan dengan RAVDESS/TESS/SAVEE.
- Section V Conclusion (PDF p. 12): Ringkasan capaian dan rencana perluasan dialek/noise/psikolog.

## Tables & Figures Relevant to Thesis

- Fig. 8-9 (PDF p. 8): Distribusi durasi klip (`1.0-2.5 s` dominan, puncak `1.8-2.0 s`, `>3.0 s` jarang, maks `5.6 s`) dan proporsi kelas mentah film (Neutral `0.63`, Angry `0.16`, Sad `0.11`, Happy `0.10`).
- Table 2-3 (PDF p. 7, 9): Durasi per kelas (mean Happy `2.45 s`, Angry `2.3 s`, Neutral `2.33 s`, Sad `2.93 s`) dan confusion matrix persepsi manusia.
- Fig. 12-13 & Table 4-5 (PDF p. 10-12): Kurva akurasi latih/validasi (~78% / ~73%), confusion matrix (`860/1000` benar), F1 (`86%`), dan tabel perbandingan lintas korpus.
