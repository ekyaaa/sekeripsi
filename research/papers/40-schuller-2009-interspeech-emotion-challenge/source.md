# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/40 - Schuller (2009) - The INTERSPEECH 2009 Emotion Challenge.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1-4`, disertai padanan halaman cetak prosiding `312-315`.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, ISCA Copyright, free-to-read non-CC, 4 halaman lengkap)

## Total PDF Pages

4 (printed proceedings pages 312-315)

## Abstract (verified summary or excerpt)

Makalah ini memperkenalkan *INTERSPEECH 2009 Emotion Challenge* untuk menjembatani rendahnya komparabilitas dan reproduksibilitas evaluasi SER akibat penggunaan *cross-validation* acak tanpa pemisahan penutur yang jelas serta ketergantungan pada data akting yang kecil. Tantangan ini menggunakan *FAU Aibo Emotion Corpus* dengan partisi latih/uji yang ketat dan independen penutur (dua sekolah berbeda), menetapkan set fitur standar 384 atribut (IS09 via openSMILE), menetapkan *Unweighted Average Recall* (UAR) sebagai metrik utama untuk kelas tidak seimbang, serta menyajikan baseline HMM dan SVM (PDF p. 1-2 / printed p. 312-313).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Motivation** (PDF p. 1-2 / printed p. 312-313): Kritik terhadap split acak/speaker-dependent, tuntutan LOSO/LOSGO, tiga sub-challenge (`Open Performance`, `Classifier`, `Feature`), penetapan **UA recall** (primer) dan **WA recall = accuracy** (sekunder) beserta confusion matrix.
- **Section 2: Emotional Speech Data** (PDF p. 2-3 / printed p. 313-314): Evolusi korpus SER, FAU Aibo (51 anak di 2 sekolah `OHM` vs `MONT`, 18.216 chunk sintaktik-prosodik, 5-class & 2-class, Tables 1-2), justifikasi unit chunk di antara kata dan giliran (*turn*).
- **Section 3: Acoustic Features** (PDF p. 3 / printed p. 314): Set fitur standar **IS09** (`16 LLD x 2 x 12 functionals = 384 attributes` via openSMILE, Table 3).
- **Section 4: Realism and Classification Performance** (PDF p. 3 / printed p. 314): Dampak penggunaan seluruh korpus realistis (tanpa menyaring hanya kasus prototipikal) terhadap penurunan angka akurasi dibanding korpus akting.
- **Section 5: Baseline Results** (PDF p. 4 / printed p. 315): Tingkat *majority-class* (`WA`) vs *chance-level* (`UA`), baseline HMM dinamis (Table 4) dan SVM statis dengan SMOTE & standardisasi (Table 5).
- **Section 6-7: Conclusions & References** (PDF p. 4 / printed p. 315): 10 referensi.

## Tables & Figures Relevant to Thesis

- **Table 1 & Table 2** (PDF p. 2): Distribusi kelas sangat tidak seimbang pada FAU Aibo (5-class: 18.216 chunk, Neutral = 10.967; 2-class: 5.823 NEG vs 12.393 IDL).
- **Table 3** (PDF p. 3): Komposisi resmi fitur akustik ringan **IS09** (384 atribut: ZCR, RMS Energy, F0, HNR, MFCC 1-12 + delta + 12 functionals).
- **Table 4 & Table 5** (PDF p. 4): Hasil baseline HMM dan SVM dalam **UA Recall [%]**, **WA Recall [%]**, **UA Precision [%]**, dan **WA Precision [%]**, memperlihatkan gap dramatis antara `WA` (terdistorsi kelas mayoritas) dan `UA` (unweighted).
