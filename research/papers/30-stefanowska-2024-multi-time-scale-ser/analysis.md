# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Metode SER klasik mengagregasi fitur audio dengan satu jendela waktu tetap sehingga berisiko mengabaikan perbedaan informasi mikroskopis (fonem/suku kata) dan makroskopis (kata/prosodi kalimat). Penulis mengusulkan agregasi fitur *multi-time-scale* (MTS) pada 14 jendela waktu serentak yang diklasifikasikan oleh ensemble 14 SVM dengan ekstraktor MFCC teroptimasi algoritma genetika (GA).

## Methodology & Experimental Setup

- **Prapemrosesan & fitur ringan (Author statement, PDF p. 5-6)**: Pemotongan hening awal/akhir (ambang 5% amplitudo puncak), z-standardisasi per rekaman, resampling `44.1 kHz`, frame `25 ms` (1102 sampel, overlap 827 sampel ~19 ms, jendela Hann), lalu `29` fitur primer per frame via Essentia (`20 MFCC + ZCR + F0 + spectral flux + delta/delta-delta ZCR/F0/flux`).
- **Agregasi MTS (bukan seleksi segmen / nol pruning, Author statement, PDF p. 5, 7-8)**: Setiap utterance (dipotong maks `7 s`) dianalisis **seluruhnya** pada **14 jendela serentak**: `1` *long-term* (`<= 7 s`), `3` *mid-term* (`<= 2.33 s`, overlap `0.1 s`), dan `10` *short-term* (`<= 0.7 s`, overlap `0.05 s`). Tiap jendela menghitung 203 fitur sekunder (mean, SD, min, max, Q1, Q3), diseleksi dengan ANOVA-F (`{25, 50, 90, 100}%`), lalu dikirim ke **14 klasifier SVM terpisah** yang digabung via *weighted soft voting* (`Eq. 1`).
- **Augmentasi *train-only* (Author statement, PDF p. 8)**: Pitch shift `+/-3` semitone dan time stretch `+/-25%` (`+4` salinan per rekaman), diterapkan **hanya pada training set** (test set murni rekaman asli).
- **Hardware & kode (Author statement, PDF p. 8, 13)**: Python (`github.com/antoninastefanowska/MTS-SVM-EmotionRecognition`), dieksekusi di **Intel Core i5 1.6 GHz (8 threads)**.

## Dataset / Domain / Sample Size

- **5 korpus bahasa Inggris (PDF p. 4-5, Table 2)**:
  - `CREMA-D`: 92*(catatan: teks p. 4-5 menulis 92 penutur / 7.441 utterance, berbeda tipis dari paper primer Cao 2014 yaitu 91 aktor / 7.442 klip)*, durasi `0.59-5.00 s` (mean `2.19 s`), diuji hanya pada subset acak **`996` sampel** (`166`/kelas) karena keterbatasan komputasi!
  - `RAVDESS`: 24 aktor, `1.248` utterance (tanpa *calm*), durasi `1.00-4.21 s` (mean `1.74 s`).
  - `SAVEE`: 4 laki-laki, `480` utterance, durasi `0.86-7.14 s` (mean `3.22 s`).
  - `TESS`: 2 perempuan, `2.800` utterance, durasi `1.13-2.86 s` (mean `1.90 s`).
  - `eNTERFACE`: 10 penutur (*elicited*), `1.287` utterance, durasi `0.71-6.30 s` (mean `2.11 s`).

## Evaluation Metrics & Statistical Methods

- Overall accuracy (mean & SD lintas 30 repetisi atau 10-fold CV), confusion matrix, *one-sample* / *dependent t-test* ($\alpha = 0.05$). Tidak melaporkan `UAR` atau `Macro F1` secara eksplisit (walau sebagian subset dibuat seimbang).

## Key Findings (Author Statement Only)

- (PDF p. 9-12): MTS mengungguli SVM tunggal secara signifikan pada hanya **2 dari 4 eksperimen** (TESS SD dan RAVDESS SI tanpa augmentasi); pada eNTERFACE SI dan subset CREMA-D SI, keunggulan MTS atas literatur (`Ghaleb 2019`) tidak signifikan secara statistik ($p = 0.0773$ dan $p = 0.2385$).
- (PDF p. 11-12): Pada RAVDESS SI, kelas *neutral* paling sulit (`26-33%`) dan paling sering tertukar dengan *sadness*.
- (PDF p. 12): Evaluasi **cross-corpus** (*leave-one-corpus-out*, 5 kelas bersama, 300 klip/korpus) anjlok tajam menjadi **`32.33%`** (masih di atas *chance* `20%`, $p=0.0035$).
- (PDF p. 13): Pada CPU Intel Core i5 1.6 GHz (8 thread), latensi inferensi MTS adalah **`16 ms/rekaman`** vs **`2.73 ms/rekaman`** untuk SVM tunggal (**`5.86x` lebih lambat**); training+tuning naik dari `8.37 s` ke `8 min 33 s`; tuning GA memakan `12 h 11 min 47 s`.

## Explicit Limitations

Author statement:
- (PDF p. 13): Hanya menguji 5 korpus; `CREMA-D` disubsampling ke `996` sampel karena keterbatasan komputasi; GA MFCC hanya di-tuning pada `RAVDESS` (berisiko bias korpus); batas atas `7 s` berpotensi memotong prosodi akhir kalimat panjang.

Analytical observation:
- **Agregasi penuh, bukan seleksi segmen**: Seluruh 14 jendela memproses 100% durasi audio (tanpa *pruning*), sehingga biaya inferensi CPU justru **naik 5.86x lipat** (`2.73 -> 16 ms`).
- **Bukti empiris pendeknya durasi korpus standar**: Table 2 mengonfirmasi bahwa 4 dari 5 korpus populer (`CREMA-D` `2.19 s`, `RAVDESS` `1.74 s`, `TESS` `1.90 s`, `eNTERFACE` `2.11 s`) memiliki rerata durasi di bawah `2.5 s`! Ini peringatan langsung bahwa chunk `3.0 s` akan membuat mayoritas utterance pada korpus pendek menjadi bag berkapasitas $N=1$.
- **Batas transfer**: Memakai SVM klasik + 29 fitur Essentia di `44.1 kHz`, bukan backbone SSL besar (`Emotion2Vec+ Large` 16 kHz).

## Critical Appraisal

Studi ini jujur melaporkan hasil negatif/campuran (MTS hanya unggul di 2/4 eksperimen, *cross-corpus* jatuh ke `32.33%`, dan biaya CPU melonjak `5.86x`). Hal ini menguatkan dua prinsip utama riset kita: (1) pemrosesan multi-jendela tanpa *hard pruning* menambah latensi CPU secara substansial, dan (2) fitur akustik ringan (`MFCC + ZCR + F0 + spectral flux`, `29` dimensi) sangat cepat dihitung di CPU sehingga cocok menjadi input *selector*, namun tidak cukup kuat sendirian untuk generalisasi lintas korpus (`32.33%`).

## Relevance to SER Segment Selection Study

Relevan untuk *G5/G6/G7*: menyediakan referensi fitur akustik ringan (`29` fitur), bukti empiris pendeknya rerata durasi `CREMA-D` (`2.19 s`), bukti bahwa multi-window *pooling* tanpa *pruning* meningkatkan latensi CPU `5.86x`, serta kontras praktik augmentasi *train-only* yang bersih (dibanding `32` Septiyanto).

## Implications for Proposed Study

- **Perkuat urgensi uji durasi chunk `< 3 s` (`PROPOSED`)**: Rerata `CREMA-D` `2.19 s` menuntut evaluasi chunk `1.0-1.5 s` pada audit dataset Phase 5A dan RQ3.
- **Jangan tiru pemrosesan paralel semua jendela pada backbone besar**: Hanya *selector* ringan yang boleh melihat semua chunk; `Emotion2Vec+ Large` wajib dipanggil hanya pada `top-K` terpilih.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-stefanowska-30-01` | `CLM-SER-30-01` | 5 | Section 3 | "The distinct aspect of the proposed method is that the feature extraction procedure is concurrently undertaken using long-term, mid-term, and short-term time windows, as depicted in the figure. Their duration is adjusted adaptively, depending on the duration of the original excerpts, although it does not exceed 7 s for long-term windows, 2.33 s for mid-term windows, and 0.7 s for short-term windows." | `author statement` |
| `ev-stefanowska-30-02` | `CLM-SER-30-02` | 6 | Section 3.1 | "The following features have been taken into account: MFCC (20 coefficients), ZCR coefficient, fundamental frequency, and spectral flux, yielding 23 features in total. Additionally, the delta and delta-delta values were computed for ZCR, fundamental frequency, and spectral flux, respectively, as they provide information on abrupt changes and transitions of those features. Ultimately, for each audio frame, a primary feature vector of size 29 was computed." | `author statement` |
| `ev-stefanowska-30-03` | `CLM-SER-30-03` | 8 | Section 3.6 | "All the augmented recordings were further used only in the training sets (the test sets comprised solely the original recordings)." | `author statement` |
| `ev-stefanowska-30-04` | `CLM-SER-30-04` | 12 | Section 4.3 | "Even with the reduced number of emotional classes, the corpus-independent test turned out to give the lowest overall accuracy so far, being equal to 32.33%. Nevertheless, this value was still statistically greater than the chance level, which in the experiment amounted to 20% (p = 0.0035)." | `author statement` |
| `ev-stefanowska-30-05` | `CLM-SER-30-05` | 13 | Section 5 | "For example, it took 2.73 ms for a single SVM model to classify one recording. Compared to that, using the MTS model for classification took about 5.86 times longer (16 ms)." | `author statement` |
| `ev-stefanowska-30-06` | `CLM-SER-30-06` | 13 | Section 5 | "Fourthly, the duration of the long-term window applied for the feature aggregation was limited to 7 s. In retrospect, the above constraint could be too short for some applications, potentially causing the method to discard important information conveyed by the prosodic characteristics at the ending parts of the sentences." | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
