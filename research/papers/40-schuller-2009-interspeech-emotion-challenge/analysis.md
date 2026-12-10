# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Riset SER terdahulu menderita dua kelemahan kronis: (1) ketergantungan pada korpus kecil, prototipikal, dan diperankan (*acted*), serta (2) rendahnya komparabilitas dan reproduksibilitas karena pemisahan data acak (*random stratified CV*) yang masih membocorkan penutur target serta ketiadaan set fitur dan metrik evaluasi standar. *INTERSPEECH 2009 Emotion Challenge* menetapkan protokol evaluasi *speaker-independent* yang ketat, fitur standar 384 atribut (`IS09`), dan metrik primer **Unweighted Average Recall (UAR)** untuk data emosi yang tidak seimbang.

## Methodology & Experimental Setup

- **Protokol Split Speaker-Independent (Author statement, PDF p. 1, 3)**:
  - Menegaskan bahwa stratified $j$-fold CV acak masih membocorkan data penutur target; hanya **Leave-One-Subject-Out (LOSO)** atau **Leave-One-Subject-Group-Out (LOSGO)** (atau uji lintas korpus) yang menjamin *true subject independence* (`ev-schuller-40-01`).
  - Pada FAU Aibo, speaker independence dijamin dengan melatih pada satu sekolah (`OHM`, 26 anak: 13 pria, 13 wanita) dan menguji pada sekolah berbeda (`MONT`, 25 anak: 8 pria, 17 wanita) tanpa info ID penutur di test set (`ev-schuller-40-04`).
- **Unit Analisis Chunk & Set Fitur IS09 (Author statement, PDF p. 2-3)**:
  - Unit analisis optimal pada FAU Aibo ditemukan bukan kata maupun giliran (*turn*), melainkan **chunk antara** (*intermediate chunk*) yang menyeimbangkan panjang sinyal dan homogenitas emosi (`ev-schuller-40-03`).
  - Set fitur `IS09` diekstrak via `openSMILE`: 16 LLD (`ZCR`, `RMS Energy`, `F0`, `HNR`, `MFCC 1-12`) + 16 koefisien delta pertama ($\Delta$) x 12 fungsional statistik (*mean, std, kurtosis, skewness, min/max value, rel. position, range, linear regression offset/slope/MSE*) = **`384` atribut per chunk** (Table 3, `ev-schuller-40-05`).
- **Metrik Evaluasi & Penanganan Imbalance (Author statement, PDF p. 2, 4)**:
  - **Metrik primer**: **Unweighted Average (UA) recall** (= UAR = macro recall, rata-rata recall tiap kelas dengan bobot sama) karena distribusi kelas sangat tidak seimbang (`ev-schuller-40-02`).
  - **Metrik sekunder**: **Weighted Average (WA) recall**, yang secara eksplisit didefinisikan ekuivalen dengan **overall accuracy** (`"weighted average (WA) recall (i.e. accuracy)"`, `ev-schuller-40-02`), dilengkapi *confusion matrix* dan *UA/WA precision* (Tables 4-5).
  - Baseline: HMM dinamis (HTK, 1-5 state) dan SVM linear (WEKA SMO) dengan pengujian *SMOTE* (`B`) dan standardisasi (`S`) serta urutan penerapan keduanya (`SB` vs `BS`).

## Dataset / Domain / Sample Size

- **FAU Aibo Emotion Corpus (German, spontaneous children's speech, PDF p. 2-3, Tables 1-2)**: `51` anak (usia 10-13, 2 sekolah `OHM` & `MONT`), `~9.2` jam bicara tanpa jeda, `16 kHz`, `18,216` chunk (`9,959` train + `8,257` test).
  - 5-class (*Anger, Emphatic, Neutral, Positive, Rest*): sangat tidak seimbang (`Neutral` = `10,967 / 18,216` = `60.2%`, `Positive` = `889` = `4.9%`; di test set `Neutral` = `5,377 / 8,257` = `65.1%`).
  - 2-class (*NEGative* vs *IDLe*): `5,823` vs `12,393` (`70.1%` majority di test set).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `UA Recall [%]` (primer), `WA Recall [%]` (= overall accuracy, sekunder), `UA Precision [%]`, `WA Precision [%]`, dan *confusion matrix* (disebut sebagai umpan balik sistem evaluasi challenge, PDF p. 2).
- **Tidak tercakup**: `Macro F1`, `Weighted F1`, uji signifikansi statistik ($p$-value / CI), *non-inferiority*, dan efisiensi *latency/RTF/RAM*.

## Key Findings (Author Statement Only)

- (PDF p. 4, Section 5): Memprediksi kelas mayoritas secara konstan pada test set FAU Aibo menghasilkan `WA recall (accuracy)` setinggi **`70.1%`** (2-class) dan **`65.1%`** (5-class), padahal `UA recall` tetap pada *chance level* **`50%`** dan **`20%`** (`ev-schuller-40-06`).
- (PDF p. 4, Table 5, SVM 5-class): Tanpa SMOTE/standardisasi (`--`), `WA recall` tampak tinggi di `65.6%` namun `UA recall` hanya `28.9%` (nyaris *majority-class guessing*!). Setelah standardisasi + SMOTE (`SB`), `UA recall` melonjak ke **`38.2%`** meski `WA recall` turun ke `39.2%`. Pada 2-class, `BS` mencapai `67.7%` UA (`65.5%` WA).
- (PDF p. 4, Table 4, HMM 5-class): 5-state HMM mencapai `35.9%` UA / `37.2%` WA (2-class: `66.1%` UA / `65.3%` WA).
- (PDF p. 3, Section 4): Memakai seluruh korpus spontan (tanpa menyaring hanya kasus prototipikal) secara drastis menurunkan angka UAR dibanding subset prototipikal (`> 65%` s.d. `~80%` untuk 4 kelas) dan menuntut ekspektasi performa yang lebih realistis (`ev-schuller-40-07`).

## Explicit Limitations

Author statement:
- (PDF p. 2, 4): Baseline tidak dioptimasi untuk performa maksimum; evaluasi terbatas pada satu bahasa (Jerman) dan domain bicara anak-robot, sehingga evaluasi lintas korpus, lintas budaya, dan multibahasa diserahkan pada tantangan lanjutan.

Analytical observation:
- **Tidak ada Macro F1 maupun uji signifikansi**: Sebagai paper standar klasik tahun 2009, Schuller et al. menetapkan standar **UAR vs WA (accuracy)** dan **speaker-independence**, tetapi **tidak** membahas **Macro F1** (keseimbangan presisi & recall antar kelas) dan **tidak** menyajikan uji signifikansi statistik untuk membandingkan perbedaan UAR antar-peserta/baseline.
- **Standardisasi "of the whole sets, individually" (PDF p. 4)**: Menstandardisasi test set memakai statistik test set itu sendiri (transduktif) dapat memengaruhi generalisasi pada skenario inferensi utterance tunggal; di studi kita standardisasi wajib hanya memakai statistik *train split*.

## Critical Appraisal

1. **Bukti tak terbantahkan mengapa `WA (accuracy)` menyesatkan pada SER tidak seimbang**: Contoh konkret pada Table 5 (`--`: `WA = 65.6%` vs `UA = 28.9%`, nyaris identik dengan *majority-class* `65.1%` WA / `20%` UA!) adalah ilustrasi primer terbaik bagi BAB II/III mengapa `accuracy` / `WA` saja tidak boleh menjadi metrik utama SER (terutama ketika kelas `neutral` mendominasi atau kelas *low-arousal* diabaikan).
2. **Klarifikasi terminologi WA vs Weighted F1**: Schuller et al. secara eksplisit mendefinisikan **WA (Weighted Average recall) = overall accuracy** (`ev-schuller-40-02`), yaitu rata-rata recall tiap kelas yang ditimbang proporsi kelas $\sum_c \frac{n_c}{N} \text{Recall}_c = \frac{\sum_c \text{TP}_c}{N}$. **Jangan pernah menyamakan `Weighted F1` dengan `Weighted Accuracy (WA)`**, karena `Weighted F1` menimbang harmonik presisi-recall tiap kelas $\sum_c \frac{n_c}{N} F_{1,c}$ yang secara matematis berbeda dari akurasi keseluruhan!
3. **Batas cakupan metrik korpus Batch F**:
   - `UAR` & `WA (accuracy)` & *speaker-independence* & *confusion matrix* didukung penuh oleh Schuller (`40`).
   - `Macro F1` digunakan secara aktual pada SER modern oleh Leygue (`37`, Interspeech 2025 Challenge), dan F-score dibahas secara statistik oleh Dror (`22`) & Berg-Kirkpatrick (`23`), tetapi **definisi formal perbandingan `Macro F1` vs `Weighted F1` vs `UAR` pada ketidakseimbangan kelas** (mis. Sokolova & Lapalme 2009 atau Opitz & Burst 2019) belum tersedia sebagai PDF primer di korpus saat ini; dicatat jujur sebagai kebutuhan sumber tambahan bila ingin mengutip teori komparatif F1 secara formal.

## Relevance to SER Segment Selection Study

Fondasi klasik *G7/G8* (`statistical-analysis.md` & `methodology.md`): mematenkan **UAR (macro recall)** sebagai metrik primer SER untuk data tak seimbang, mendefinisikan **WA = accuracy**, memandatkan **LOSO / LOSGO speaker-independent validation**, serta memperkenalkan set fitur akustik ringan **IS09 (384 fitur)** yang juga menjadi salah satu referensi fitur ringan (`G5`).

## Implications for Proposed Study

- **Kunci `UAR` + `Macro F1` sebagai pasangan metrik kualitas primer (`PROPOSED`)**, dengan `WA (overall accuracy)`, *per-class Precision/Recall/F1*, dan *confusion matrix* sebagai pelengkap wajib; jangan pernah menukar `Weighted F1` dengan `WA`.
- **Kunci split *speaker/session-independent*** (LOSO/LOSGO sebelum chunking) mengikuti prinsip Schuller (`40`, `ev-schuller-40-01`) dan hindari standardisasi transduktif pada test set.
- **Catat perbedaan korpus akting vs naturalistik**: Jika memakai IEMOCAP/Emo-DB/CREMA-D, laporkan keterbatasan bahwa performa pada korpus akting/prototipikal tidak otomatis mencerminkan performa SER naturalistik *in the wild* (`ev-schuller-40-07`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-schuller-40-01` | `CLM-SER-40-01` | 1 | Section 1 | "However, only Leave-One-Subject-Out (found e. g. on the AVIC [3] and the Berlin Emotional Speech (EMO-DB) [4] databases) or Leave-One-Subject-Group-Out (as with the FAU AIBO corpus) cross-validation would ensure true subject independence." | `author statement` |
| `ev-schuller-40-02` | `CLM-SER-40-02` | 2 | Section 1 | "As classes are unbalanced, the primary measure to optimise will be unweighted average (UA) recall, and secondly the weighted average (WA) recall (i. e. accuracy)." | `author statement` |
| `ev-schuller-40-03` | `CLM-SER-40-03` | 2 | Section 2 | "showed that the best unit of analysis is neither the word nor the turn, but some intermediate chunk being the best compromise between the length of the unit of analysis and the homogeneity of the different emotional/emotion-related states within one unit." | `author statement` |
| `ev-schuller-40-04` | `CLM-SER-40-04` | 3 | Section 2 | "Speaker independence is guaranteed by using the data of one school (OHM, 13 male, 13 female) for training and the data of the other school (MONT, 8 male, 17 female) for testing." | `author statement` |
| `ev-schuller-40-05` | `CLM-SER-40-05` | 3 | Section 3 | "Thus, the total feature vector per chunk contains 16 · 2 · 12 = 384 attributes." | `author statement` |
| `ev-schuller-40-06` | `CLM-SER-40-06` | 4 | Section 5 | "Constantly picking the majority class would result in an accuracy (WA recall) of 70.1 % for the two-class problem and 65.1 % for the five-class problem, while the chance level for UA recall is simply 50 % and 20 %, respectively." | `author statement` |
| `ev-schuller-40-07` | `CLM-SER-40-07` | 3 | Section 4 | "In emotion processing, normally a subset of the full database is taken consisting of somehow clear, i. e. more or less prototypical cases. This is not only a clever move to push classification performance, it simply has grown out from the problem of class assignment in emotion processing: there is no simple and unequivocal ground truth." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
