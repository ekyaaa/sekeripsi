# Paper Source Notes

## Access Status

Full-text local PDF verified (`PUBLIC_ALLOWED`, CC BY 4.0)

## Total PDF Pages

16 (jurnal pp. 153-168)

## Abstract (verified summary or excerpt)

Mengusulkan agregasi fitur akustik multi-skala waktu (*multi-time-scale / MTS*) secara bersamaan pada jendela jangka panjang, menengah, dan pendek, dikombinasikan dengan optimisasi 13 parameter ekstraktor MFCC berbasis algoritma genetika, augmentasi pitch-shift/time-stretch, dan ensemble 14 klasifier SVM (*soft voting*) yang dievaluasi pada 5 korpus bahasa Inggris.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1-2 Introduction & Related Work (PDF p. 1-5): Motivasi MTS, 5 korpus evaluasi (`CREMA-D`, `RAVDESS`, `SAVEE`, `TESS`, `eNTERFACE`).
- Section 3 Method (PDF p. 5-8): Ekstraksi 29 fitur primer (Essentia, `44.1 kHz`), optimisasi GA 13 parameter MFCC pada RAVDESS, 14 jendela MTS (`<=7 s`, `<=2.33 s`, `<=0.7 s`), ANOVA-F feature selection, ensemble 14 SVM *soft voting*, augmentasi *train-only*.
- Section 4 Results (PDF p. 8-12): Uji *speaker-dependent* (`TESS`, `RAVDESS`), *speaker-independent* (`eNTERFACE`, subset `CREMA-D`, `RAVDESS`), dan *cross-corpus* (`32.33%` pada 5 kelas).
- Section 5-6 Discussion & Conclusions (PDF p. 12-14): Pengukuran biaya CPU (`Intel Core i5 1.6 GHz`, 8 thread: `2.73 ms` SVM tunggal vs `16 ms` MTS = `5.86x` lebih lambat), keterbatasan (subset CREMA-D, bias tuning RAVDESS, pemotongan 7 s).

## Tables & Figures Relevant to Thesis

- Table 2 (PDF p. 4): Statistik durasi min/mean/max 5 korpus (`CREMA-D` mean `2.19 s`, max `5.00 s`; `RAVDESS` mean `1.74 s`, max `4.21 s`; `SAVEE` mean `3.22 s`, max `7.14 s`; `TESS` mean `1.90 s`; `eNTERFACE` mean `2.11 s`).
- Fig. 1 (PDF p. 5): Arsitektur 14 jendela paralel (`1 LT + 3 MT + 10 ST`) -> 14 SVM -> *soft voting*.
- Table 3-4 (PDF p. 6-7): 13 parameter MFCC hasil optimisasi GA.
- Fig. 5 & 12 (PDF p. 10, 12): Perbandingan SD vs SI vs *cross-corpus* dan kebingungan `neutral <-> sadness`.
