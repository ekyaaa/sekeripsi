# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-3)**: Studi persepsi emosi sering memerlukan kalimat dengan isi leksikal tetap lintas emosi, tetapi pembacaan kalimat terisolasi (*read speech*) menghasilkan emosi stereotipikal yang kurang alami. Penulis memperkenalkan `MSP-IMPROV`, korpus audio-visual improvisasi diadik (`12` aktor, `6` sesi, `8.438` turns) yang menyisipkan 15 kalimat target ke dalam skenario improvisasi serta merekam seluruh giliran dialog dan obrolan sela istirahat.

## Methodology & Experimental Setup

- **Struktur korpus & durasi (Author statement, PDF p. 4-7, Table 3)**: `12` aktor mahasiswa teater UT Dallas (6 laki-laki, 6 perempuan, usia 18-21) dalam **6 sesi diadik** (2 aktor/sesi), audio 2 mikrofon kerah `48 kHz` 32-bit PCM. Terdiri atas 4 subset: `Target - improvised` (`652` turns, durasi bicara SAD mean `1.9 s`, SD `0.7 s`), `Target - read` (`620` turns, mean `1.9 s`, SD `0.8 s`), `Other - improvised` (`4.381` turns, mean `3.0 s`, SD `2.1 s`), dan `Natural interaction` (`2.785` turns, mean `3.0 s`, SD `2.4 s`). Total `7.818` non-read + `620` read = `8.438` turns (>9 jam).
- **Anotasi & kesepakatan (Author statement, PDF p. 6-9)**: *Crowdsourcing* Amazon Mechanical Turk (*out-of-context video*, minimal 5 penilai/turn; `28.2` untuk target-improvised) dengan kontrol kualitas *online* berbasis himpunan referensi, menaikkan Fleiss' Kappa 5 kelas dari `0.40` ke **`0.487`** (`555` turn / `6.6%` tanpa kesepakatan mayoritas). Mencakup label primer (4 kelas + *other*), label sekunder multi-pilih, atribut SAM (valence, activation, dominance), dan skor kealamian (1-5).
- **Evaluasi baseline SER (Author statement, PDF p. 11-13)**: Klasifikasi 4 kelas (*anger, sadness, happiness, neutral*; membuang *other* & 555 tanpa kesepakatan -> `7.796` / `7.798` sampel), **12-fold leave-one-speaker-out (LOSO) CV**, fitur `384` IS09 openSMILE + RBF-SVM (WEKA).

## Dataset / Domain / Sample Size

- **MSP-IMPROV (acted improvised dyadic + natural breaks American English, PDF p. 2, 6-8)**:
  - `8.438` total turns (`7.798` dengan konsensus 4 kelas: `Anger 792`, `Sadness 885`, `Happiness 2.644`, `Neutral 3.477`; **sangat tidak seimbang**, terutama *Natural interaction* hanya memiliki `38` *Anger* dan `66` *Sad* dibanding `1.372` *Happy* dan `1.164` *Neutral*!).
  - **12 aktor / 6 sesi** (mendukung 6-fold leave-one-session-out seperti di `05` Lin & Busso atau 12-fold LOSO speaker seperti di paper primer ini).
  - **Akses & lisensi**: Memerlukan penandatanganan EULA akademik non-komersial UT Dallas MSP Lab (akses terbatas; terpisah dari status `LOCAL_ONLY` PDF manuskrip ini).

## Evaluation Metrics & Statistical Methods

- Overall Accuracy, average Precision ($\bar{P}$), average Recall ($\bar{R}$ / UAR), F-score ($2\bar{P}\bar{R}/(\bar{P}+\bar{R})$), uji beda proporsi populasi ($p < 0.05$), one-way ANOVA dan z-test untuk kealamian.

## Key Findings (Author Statement Only)

- (PDF p. 7, Table 3): Durasi aktif bicara (setelah SAD) relatif singkat: rata-rata `1.9 s` (SD `0.7-0.8 s`) untuk kalimat target dan `3.0 s` (SD `2.1-2.4 s`) untuk *Other-improvised* & *Natural interaction* (dengan variansi lebih tinggi pada giliran non-target).
- (PDF p. 9, Table 5): Emosi paling sulit dipicu dan paling sering tertukar dengan *neutral* adalah *sadness*.
- (PDF p. 12, Table 7): Baseline speech-only 12-fold LOSO mencapai Acc `54.4%`, macro Recall `41.4%`, F-score `44.0%` (jauh lebih rendah daripada visual `65.4%` / `54.5%`). Pada subset *Natural interaction*, **Accuracy justru paling tinggi (`64.2%`) namun F-score paling rendah (`39.2%`)** akibat ketidakseimbangan kelas ekstrem (`Anger = 38`, `Sad = 66`), membuktikan secara empiris bahaya mengandalkan overall accuracy semata!
- (PDF p. 12, Table 8): Ketika evaluasi dibatasi pada kalimat berkesepakatan penuh `100%` (`2.372` kalimat), kinerja speech melonjak `+5-8%` (Acc `60.7%`, F-score `49.1%`), menunjukkan dampak besar ambiguitas label pada batas akurasi SER.

## Explicit Limitations

Author statement:
- (PDF p. 8-12): Ketidakseimbangan kelas berat pada `Other-improvised` dan `Natural interaction` (sangat sedikit *Anger* dan *Sad*); `6.6%` kalimat tidak mencapai kesepakatan mayoritas; banyak kalimat membawa emosi campuran (*secondary emotions*: rata-rata `0.54-0.84` emosi sekunder per turn); anotasi diberikan dari video (*audio-visual*), bukan *audio-only*.

Analytical observation:
- **Implikasi langsung terhadap ukuran chunk `3 s`**: Karena rerata durasi bicara aktif `Other-improvised` adalah `3.0 s` (SD `2.1 s`) dan `Target` hanya `1.9 s` (SD `0.7 s`), pada `MSP-IMPROV` jendela chunk `3.0 s` akan membuat sebagian besar kalimat target menjadi $N=1$, dan hanya ekor distribusi *Other-improvised* / *Natural* yang benar-benar panjang (`> 5 s`). Hal ini juga selaras dengan temuan `01` Zhao (2026) bahwa pada MSP-IMPROV performa `T_max` memuncak di ~3 s (berbeda dari IEMOCAP di ~6-7 s).
- **Akses korpus terbatas EULA & paparan hulu**: Membutuhkan persetujuan EULA UT Dallas; status paparan terhadap `Emotion2Vec+ Large` perlu diperiksa pada daftar 32 korpus `EmoBox` (`08` Ma 2024) di audit Phase 5A.

## Critical Appraisal

`MSP-IMPROV` merupakan korpus pembanding eksternal yang sangat informatif secara metodologis: selain menjadi korpus kedua yang dipakai oleh `01` Zhao (2026) dan `05` Lin & Busso (2023), paper primernya memberikan bukti empiris tajam mengenai **mengapa Accuracy menipu pada data tidak seimbang** (`Natural interaction`: Acc `64.2%` tertinggi vs F-score `39.2%` terendah, `ev-busso-46-06`) serta mengapa pemisahan 12-fold LOSO / 6-fold sesi wajib ditegakkan.

## Relevance to SER Segment Selection Study

Sangat relevan untuk *G7/G8*: mendukung pemakaian wajib `UAR` dan `Macro F1` di atas `Accuracy` pada korpus tidak seimbang, menjelaskan karakteristik korpus yang dipakai pembanding P0 `01` Zhao dan `05` Lin & Busso, serta mengonfirmasi bahwa rata-rata durasi `1.9-3.0 s` menuntut pengujian ukuran chunk `< 3 s`.

## Implications for Proposed Study

- **Posisi kondisional sebagai korpus eksternal (`PROPOSED`)**: Karena aksesnya memerlukan EULA UT Dallas, `MSP-IMPROV` tepat diposisikan sebagai kandidat korpus eksternal kondisional jika EULA disetujui (bukan prasyarat pemblokir Phase 4).
- **Justifikasi metrik `UAR` & `Macro F1`**: Kutip `ev-busso-46-06` bersama `40` Schuller (2009) untuk membuktikan bahwa *class imbalance* membuat *overall accuracy* menyesatkan pada percakapan lebih alami.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-busso-46-01` | `CLM-SER-46-01` | 2 | Section 1 | "We have recorded six sessions (three hours each) from 12 actors, collecting 652 target sentences containing lexical content that meets the aforementioned criteria." | `author statement` |
| `ev-busso-46-02` | `CLM-SER-46-02` | 6 | Section 3.3 | "Overall, the MSP-IMPROV database contains 7,818 non-read turns, including Target - improvised, Other - improvised, and Natural interaction, plus 620 Target - read sentences." | `author statement` |
| `ev-busso-46-03` | `CLM-SER-46-03` | 6 | Section 3.3 | "The average duration of the target sentences (Target - improvised, and Target - read) is shorter than the duration for the other dialog turns at 1.9 seconds and 3 seconds, respectively." | `author statement` |
| `ev-busso-46-04` | `CLM-SER-46-04` | 7 | Section 4.1 | "The approach significantly improves the inter-evaluator agreement, achieving a Fleiss’ Kappa statistic of κ=0.487 for a five class emotion problem (happy, angry, sad, neutral and other)." | `author statement` |
| `ev-busso-46-05` | `CLM-SER-46-05` | 11 | Section 5 | "We implement the classification experiments with leave-one-speaker-out (LOSO) 12-fold cross-validation. For each fold, the samples of one of the 12 subjects are used for testing, and the sentences from the remaining 11 subjects are used for training the classifiers." | `author statement` |
| `ev-busso-46-06` | `CLM-SER-46-06` | 12 | Section 5.1 | "For Natural interaction, the accuracy is higher than the accuracy on other portions of the data (both acoustic and facial features). However, this dataset provides the lowest F-scores. These results are due to unbalanced emotional classes, where there are very few sentences for anger" | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
