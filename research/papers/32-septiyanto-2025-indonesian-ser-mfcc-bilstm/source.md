# Paper Source Notes

## Access Status

Full-text local PDF verified (`PUBLIC_ALLOWED`, CC BY 4.0)

## Total PDF Pages

8 (jurnal pp. 244-251)

## Abstract (verified summary or excerpt)

Melatih klasifier BiLSTM dua lapis (`324.869` parameter) di atas 40 koefisien MFCC rata-rata temporal pada dataset `IndoWaveSentiment` (`300` rekaman dari 10 responden, 5 kelas: *neutral, happy, surprised, disgusted, disappointed*) yang diperbanyak 2:1 via 5 metode augmentasi menjadi `900` sampel, melaporkan akurasi `93.33%` pada split `80:20` berstrata (`180` sampel uji).

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction (PDF p. 1-2): Konteks SER bahasa Indonesia dan tinjauan `IndoWaveSentiment` (Bustamin et al., 2024).
- Section 2 Research Method (PDF p. 2-5): Korpus `IndoWaveSentiment` (10 responden x 1 kalimat tunggal x 5 emosi x 2 intensitas x 3 ulangan = 300 berkas), prapemrosesan `16 kHz` & `top_db=20`, augmentasi 2:1 (`300 -> 900`), ekstraksi 40 MFCC rata-rata temporal, arsitektur BiLSTM input `(40, 1)`.
- Section 3 Result and Discussion (PDF p. 5-8): Statistik MFCC per kelas (900 sampel), kurva latih/validasi (132 epoch), confusion matrix `180` sampel uji (`36`/kelas, 12 salah -> `93.33%`), perbandingan dengan Random Forest (`90%`).
- Section 4 Conclusion (PDF p. 8): Ringkasan hasil.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 3): Komposisi `IndoWaveSentiment` (`300` berkas, 5 kelas x 2 intensitas x 15M/15F).
- Table 2-3 (PDF p. 4): Arsitektur BiLSTM (`324.869` param, input shape `(40, 1)`).
- Table 4-5 & Fig. 6 (PDF p. 6-7): Statistik MFCC pada 900 sampel dan confusion matrix 180 sampel (`36`/kelas = 20% dari 900 sampel teraugmentasi!).
