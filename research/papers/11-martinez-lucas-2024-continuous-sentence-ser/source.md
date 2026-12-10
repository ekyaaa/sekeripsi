# Paper Source Notes

## Access Status

Full-text local PDF verified (`PUBLIC_ALLOWED`, CC BY-NC-ND 4.0)

## Total PDF Pages

15 (jurnal pp. 1754-1768)

## Abstract (verified summary or excerpt)

Studi ini menguji validitas pengubahan anotasi *continuous-time* (CT) dari `MSP-Conversation` menjadi label *sentence-level* (SL) dan membandingkannya dengan label SL asli pada `MSP-Podcast` di atas `2.884` segmen ucapan yang tumpang tindih pada kedua korpus. Analisis mencakup metrik statistik (MSE, korelasi Pearson), kesepakatan antar-anotator (Krippendorff's alpha), dan dampak pada kinerja model SER dimensi (arousal, valence, dominance).

## Structure & Key Sections (with 1-based PDF pages)

- Section I Introduction (PDF p. 1-3): Perbedaan anotasi SL vs CT, sifat non-statis emosi dalam kalimat, dan 4 pertanyaan riset.
- Section II Related Work (PDF p. 3): Pengaruh konteks terhadap label emosi (`Cauldwell`, `Jaiswal`, `Metallinou & Narayanan`).
- Section III Resources (PDF p. 3-5): `MSP-Podcast` v1.9 (`86.389` turns, durasi `2.7-11 s`), `MSP-Conversation` v1 (`74` percakapan, `197` penutur), irisan `2.884` segmen, metode agregasi CT->SL dan kompensasi *reaction lag* (`2.8-5.6 s`).
- Section IV Statistical Analysis (PDF p. 5-8): Perbandingan MSE, korelasi Pearson $\rho$, normalisasi netral, dan Krippendorff's alpha.
- Section V Evaluation With SER Models (PDF p. 8-10): Model DNN & PCA-SVM (fitur openSMILE) pada kondisi *matched* dan *mismatched*.
- Section VI Context Analysis (PDF p. 10-12): Analisis *low-context* (60 detik pertama, 514 kalimat) vs *high-context* (>3 menit, 514 kalimat).
- Section VII-VIII Discussion & Conclusion (PDF p. 12-14): Non-interchangeability CT vs SL, keuntungan CT untuk valence, batasan dimensional-only.

## Tables & Figures Relevant to Thesis

- Fig. 1-2 (PDF p. 2, 4): Ilustrasi agregasi jejak CT menjadi label SL dan pergeseran *reaction lag* $T$.
- Fig. 4-6 (PDF p. 5-6): Distribusi, MSE, dan korelasi Pearson ($\rho=0.555$ arousal, $0.498$ valence, $0.421$ dominance).
- Table I (PDF p. 7): Krippendorff's alpha (`MSP-Podcast` lebih tinggi pada arousal `0.308` & dominance `0.228`; `MSP-Conversation` lebih tinggi pada valence `0.410`).
- Table III-IV (PDF p. 10-11): Hasil CCC kondisi *matched/mismatched* dan analisis konteks rendah vs tinggi.
