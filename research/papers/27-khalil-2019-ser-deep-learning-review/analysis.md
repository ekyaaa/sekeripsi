# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1):** Penerapan SER dari pengujian laboratorium ke aplikasi nyata menghadapi berbagai kendala karena sifat sinyal bicara yang non-stasioner, subjektivitas ekspresi manusia, serta keterbatasan fitur buatan tangan dan model tradisional (GMM/HMM). Survei ini meninjau teknik *deep learning* (DBM, DBN, CNN, RNN, RvNN, AE) untuk SER beserta database dan keterbatasannya dibanding metode konvensional.

## Methodology & Experimental Setup

- **Sifat studi:** Survei literatur naratif (tahun 2019) tanpa eksperimen sendiri.
- **Alur fitur & model yang ditinjau (PDF pp. 2-9):**
  - Alur tradisional: preprocessing/denoising -> segmentasi -> ekstraksi fitur *short-term* (energy, formants, pitch) dan *long-term* (mean, std) + fitur spektral (MFCC, LPC, MEDC, PLP) -> seleksi fitur -> klasifikasi linear/non-linear (SVM, GMM, HMM, kNN, BN).
  - Alur deep learning: pembelajaran representasi bertingkat via DBM/RBM, DBN, CNN, RNN/LSTM, RvNN, AE/VAE tanpa rekayasa fitur manual yang ekstensif.
- **Celah cakupan (Observed gap):** Terbit tahun 2019 sehingga **belum mencakup** *Transformers*, *self-supervised speech pre-training* (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`), **MIL**, maupun metode **segment selection** hemat CPU modern (hanya menyebut singkat *salient features* via CNN oleh Huang/Mao et al. `[121]` pada PDF p. 14 dan kebutuhan sistem real-time pada PDF pp. 6, 14-15).

## Dataset / Domain / Sample Size

- Mengklasifikasikan korpus SER ke dalam 3 kategori dengan spektrum kesulitan (`Easy` -> `Difficult`, Fig. 3 PDF p. 4): *Simulated/Acted* (~60% korpus, misalnya EmoDB), *Induced/Elicited* (memerlukan perhatian etika perekaman), dan *Natural/Real-life* (percakapan publik/call center, paling sulit dikenali).

## Evaluation Metrics & Statistical Methods

- Tidak melakukan eksperimen atau uji statistik; merangkum akurasi yang dilaporkan studi primer di Table 5 & Table 7 (dengan variasi kelas emosi dan protokol yang tidak distandardisasi antar studi).

## Key Findings (Author Statement Only)

- (PDF p. 1): Model emosi dalam SER umumnya menggunakan dua pendekatan utama: model diskrit (*anger, boredom, disgust, surprise, fear, joy, happiness, neutral, sadness*) dan ruang kontinu 3D (*arousal, valence, potency*).
- (PDF pp. 3-4): Emosi dalam interaksi manusia-komputer alami umumnya spontan, lemah, bercampur, dan sulit dibedakan dibanding emosi akting yang cenderung dilebih-lebihkan; kontinum kesulitan beranjak dari *acted/read* (mudah) menuju *real-life* (sulit).
- (PDF pp. 5-6): Metode deep learning meningkatkan performa SER dibanding teknik tradisional, tetapi **secara komputasi kompleks**, dan aplikasi *real-time* dari model DL menjadi jauh lebih rumit.
- (PDF p. 15, Conclusion): Keterbatasan utama teknik deep learning SER meliputi arsitektur berlapis-lapis yang besar, efisiensi yang masih kurang untuk data masukan bervariasi secara temporal (*less efficiency for temporally-varying input data*), dan kecenderungan *over-learning* / memorisasi informasi antar lapisan.

## Explicit Limitations

Author statement:
- (PDF pp. 6, 15): Model DL memiliki kompleksitas komputasi tinggi untuk skenario *real-time*, arsitektur internal besar, kurang efisien pada input bervariasi secara temporal, serta rentan *over-learning* (memorisasi).

Analytical observation:
- **Keterbatasan historis (2019):** Tidak relevan sebagai rujukan perkembangan mutakhir Transformer/SSL/MIL (2020-2026), sehingga peran utamanya di BAB II hanya sebagai referensi pendukung historis transisi ML tradisional -> DL awal (2019), definisi *short-term vs long-term features*, serta perbedaan korpus *simulated vs induced vs natural*.
- **Catatan kehati-hatian tabel sekunder:** Pada Table 5 (PDF p. 6) angka seperti `99%` dari `[56]` merupakan hasil kasus spesifik 3 emosi dari satu studi lama; jangan dikutip sebagai patokan benchmark SER modern.

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Memberikan definisi yang jernih mengenai model emosi diskrit vs ruang 2D/3D, perbedaan emosi akting vs spontan dalam HCI nyata, dikotomi alur tradisional vs DL (Fig. 4), serta kritik dini bahwa DL berskala besar mahal secara komputasi dan kurang efisien pada data temporal panjang (`ev-khalil-27-04`, `ev-khalil-27-05`).
- **Keterbatasan:** Tabel 4, 6, dan 7 berupa grafis tersemat dan survei bersifat deskriptif sebelum era SSL/attention modern.

## Implications for Proposed Study

- **Latar belakang masalah komputasi & panjang temporal (`ev-khalil-27-04`, `ev-khalil-27-05`):** Kutipan langsung bahwa model DL besar berkompleksitas tinggi untuk *real-time* dan kurang efisien menangani sinyal bervariasi secara temporal dapat dipakai secara tepat sebagai konteks historis mengapa efisiensi inferensi model besar pada input ucapan tetap menjadi tantangan di era modern `Emotion2Vec+ Large`.
- **Justifikasi perbedaan data akting vs spontan (`ev-khalil-27-02`):** Memperkuat kehati-hatian generalisasi saat menguji pada korpus akting/semi-akting (`CREMA-D`, `EmoDB`, `IEMOCAP` scripted).

## Relevance to SER Segment Selection Study

Survei pendahuluan era DL awal untuk SER (G1): mendukung BAB II pada aspek taksonomi model emosi, jenis korpus (*simulated/induced/natural*), perbedaan sifat emosi spontan vs akting, serta kendala historis kompleksitas komputasi DL pada sinyal temporal bervariasi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-khalil-27-01` | `CLM-SER-27-01` | 1 | Section I | "It uses various emotions such as anger, boredom, disgust, surprise, fear, joy, happiness, neutral and sadness [12], [13]. Another important model that is used is a three-dimensional continuous space with parameters such as arousal, valence, and potency." | `author statement` |
| `ev-khalil-27-02` | `CLM-SER-27-02` | 3 | Section II-C | "In HCI, emotions are usually spontaneous and are generally not the prototypical discrete emotions, rather they are often weakly expressed, mixed, and hard to distinguish from each other [34]." | `author statement` |
| `ev-khalil-27-03` | `CLM-SER-27-03` | 3 | Section II-C | "Other experiments show that the listener-based acted emotions are much stronger and accurate than natural emotions, which may suggest that actors exaggerate the expression of emotions." | `author statement` |
| `ev-khalil-27-04` | `CLM-SER-27-04` | 5 | Section III | "These methods provide accurate results as compared to traditional techniques but are computationally complex." | `author statement` |
| `ev-khalil-27-05` | `CLM-SER-27-05` | 15 | Section VI | "Limitations of deep learning techniques include their large layer-wise internal architecture, less efficiency for temporally-varying input data and over-learning during memorization of layer-wise information." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
