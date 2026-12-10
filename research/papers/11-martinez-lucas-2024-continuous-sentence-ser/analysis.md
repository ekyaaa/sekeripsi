# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Emosi dan penyebabnya tidak selalu statis di dalam sebuah kalimat atau terbatas pada satu momen semata. Banyak korpus hanya memiliki anotasi *sentence-level* (SL) tanpa konteks atau *continuous-time* (CT) per frame dengan konteks percakapan. Penulis memanfaatkan `2.884` segmen ucapan yang sama persis di `MSP-Podcast` (SL) dan `MSP-Conversation` (CT) untuk mengevaluasi seberapa valid agregasi jejak CT menjadi label SL dan dampaknya pada pemodelan SER dimensi (*arousal, valence, dominance*).

## Methodology & Experimental Setup

- **Korpus irisan (Author statement, PDF p. 3-4)**: `2.884` segmen ucapan (>4 jam audio) yang hadir di `MSP-Podcast` v1.9 (durasi speaking turn `2.7-11 s`, skala Likert 1-7 tanpa konteks) sekaligus di `MSP-Conversation` v1 (anotasi joystick kontinu CARMA skala `-100` s.d. `100`, minimal 6 anotator per percakapan).
- **Agregasi & *reaction lag* (Author statement, PDF p. 4-5)**: Enam fungsi agregasi (`min`, `Q1`, `median`, `mean`, `Q3`, `max`) dengan kompensasi *reaction lag* konstan $T \in \{0, 2.8, 3.0, 3.6, 4.08, 5.44, 5.6\}\text{ s}$.
- **Evaluasi SER (Author statement, PDF p. 8-11)**: Pembagian partisi resmi `MSP-Podcast` (`1.688` train / `293` dev / `903` test) plus validasi silang (CV) dengan model DNN & PCA-SVM pada fitur openSMILE, mengevaluasi metrik **CCC** (*Concordance Correlation Coefficient*) dalam kondisi label *matched* dan *mismatched* (10 pengulangan inisialisasi, *two-tailed t-test* $p < 0.05$).

## Dataset / Domain / Sample Size

- **MSP-Podcast v1.9 + MSP-Conversation v1 (spontaneous natural English podcasts, PDF p. 3-4)**: Irisan `2.884` segmen (`1.688` train, `293` dev, `903` test), durasi `2.7-11 s`, `197` penutur pada `MSP-Conversation` (`87` perempuan, `110` laki-laki), seluruhnya audio podcast berlisensi CC-BY/CC-0.

## Evaluation Metrics & Statistical Methods

- MSE, Pearson correlation ($\rho$), Krippendorff's alpha ($\alpha$), dan CCC dengan *two-tailed t-test* ($p < 0.05$) lintas 10 run.

## Key Findings (Author Statement Only)

- (PDF p. 6): Korelasi terbaik antara SL agregasi CT dan SL asli tercapai pada `mean` / `Q3` dengan *reaction lag*: $\rho = 0.555$ untuk arousal ($T=2.8\text{ s}$), $\rho = 0.498$ untuk valence ($T=3.6\text{ s}$), dan $\rho = 0.421$ untuk dominance ($T=2.8\text{ s}$). Namun rentang nilai absolut CT-SL lebih sempit (jarang mencapai ekstrem) dan bergeser ke sisi positif arousal/dominance.
- (PDF p. 7, Table I): Kesepakatan antar-anotator (Krippendorff's $\alpha$) lebih tinggi pada SL asli untuk arousal (`0.308` vs `0.129`) dan dominance (`0.228` vs `0.086`), namun justru **lebih tinggi pada CT-SL untuk valence** (`0.410` vs SL asli).
- (PDF p. 10, Table III): Model SER dimensi memperoleh hasil terbaik pada valence saat dilatih dan diuji dengan CT-SL (`CCC = 0.185` matched), sedangkan dominance terbaik pada SL asli (`CCC = 0.483`).
- (PDF p. 11-12): Analisis *low-context* (`<= 60 s`) vs *high-context* (`> 3 min`) menunjukkan perbedaan CT vs SL tidak hanya disebabkan konteks percakapan, melainkan juga perbedaan antara reaksi instan (*instantaneous reactions*) dan penilaian reflektif (*thoughtful questionnaire ratings*).

## Explicit Limitations

Author statement:
- (PDF p. 13-14): Ukuran irisan terbatas (`2.884` segmen); studi **hanya membahas atribut emosional dimensional** (arousal, valence, dominance) dan **belum mencakup label kategorikal**; belum memisahkan sepenuhnya efek konteks karena belum ada SL *in-context*.

Analytical observation:
- Seluruh temuan berlaku pada **SER regresi dimensional (CCC)** di ucapan spontan podcast, sehingga tidak dapat ditransfer langsung secara numerik ke klasifikasi kategorikal 4-7 kelas (`Macro F1` / `UAR`).
- Tidak ada eksperimen seleksi segmen, MIL, maupun pengukuran latensi CPU.

## Critical Appraisal

Paper ini memberikan landasan psikometrik dan anotasi yang sangat kuat mengenai **mengapa label tingkat utterance (`SL`) merupakan bentuk supervisi lemah (*weak supervision*) yang tidak mencerminkan kestabilan emosi di setiap sub-segmen**: bahkan pada segmen berdurasi `2.7-11 s`, dinamika emosi berubah sepanjang kalimat, anotasi lokal vs kontinu tidak *interchangeable* (`ev-martinezlucas-11-05`), dan batas atas durasi `11 s` di `MSP-Podcast` sendiri sengaja dipilih untuk memitigasi perubahan emosi di dalam satu giliran bicara (`ev-martinezlucas-11-03`).

## Relevance to SER Segment Selection Study

Relevan untuk *G1/G4/G7*: mendukung premis bahwa emosi tidak statis di dalam utterance dan label utterance hanyalah ringkasan global (bukan label ground truth setiap chunk), sekaligus memperingatkan bahaya mencampur korpus dengan skema anotasi berbeda (CT vs SL, in-context vs out-of-context, dimensional vs kategorikal).

## Implications for Proposed Study

- **Justifikasi weak supervision (`PROPOSED`)**: Memperkuat larangan mewariskan label utterance menjadi label ground truth tiap chunk; ketidakseragaman emosi temporal dalam satu kalimat adalah fenomena empiris yang terdokumentasi di korpus alami.
- **Peringatan pemisahan dimensional vs kategorikal**: Gunakan temuan paper ini hanya sebagai motivasi sifat dinamis emosi dan keterbatasan label SL, bukan sebagai bukti performa klasifikasi kategorikal SER.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-martinezlucas-11-01` | `CLM-SER-11-01` | 1 | Section I | "SL annotations are easier and quicker to create than CT annotations. However, emotions and their causes are not always static in a sentence or limited to the moment they occur, since they are affected by what is taking place around the speaker." | `author statement` |
| `ev-martinezlucas-11-02` | `CLM-SER-11-02` | 3 | Section III-A | "The selected segments have durations between 2.7 s and 11 s and are annotated in a random order." | `author statement` |
| `ev-martinezlucas-11-03` | `CLM-SER-11-03` | 4 | Section III-A | "speaking turns is selected to have speaking turns that are long enough to covey emotional cues that can be reliably annotated by human raters, and short enough to mitigate long sentences where the emotional content changes within the speaking turn." | `author statement` |
| `ev-martinezlucas-11-04` | `CLM-SER-11-04` | 6 | Section IV-A | "The best ρ values for each attribute were: ρ=0.555 for arousal (mean aggregation function and a time shift of 2.8 s), ρ=0.498 for valence (mean aggregation function and a time shift of 3.6 s), and ρ=0.421 for dominance (third quartile aggregation function and a time shift of 2.8 s)." | `author statement` |
| `ev-martinezlucas-11-05` | `CLM-SER-11-05` | 13 | Section VII | "However, it is important to be aware that the two types of labels have differences, as they are not interchangeable in all cases using the aggregation methods used in this study." | `author statement` |
| `ev-martinezlucas-11-06` | `CLM-SER-11-06` | 14 | Section VIII | "This study only considers emotional attributes. Some emotional corpora are annotated with CT annotations for emotional categories (e.g., the SEMAINE database [9]). A similar analysis may be conducted for categorical CT labels." | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
