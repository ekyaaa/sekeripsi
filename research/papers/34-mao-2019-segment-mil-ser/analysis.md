# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Korpus emosi ucapan umumnya hanya menyediakan label pada tingkat utterance karena anotasi tingkat segmen bersifat ambigu dan mahal, padahal segmen di dalam utterance berkontribusi secara berbeda terhadap keputusan emosi. Penulis memformulasikan SER berbasis segmen sebagai masalah *Multiple Instance Learning* (MIL) paradigma *instance space*, membandingkan fitur perseptual manual (`SegMLP`) vs fitur otomatis dari *log Mel filterbanks* (`SegCNN`) untuk klasifikasi segmen, lalu mengagregasi probabilitas segmen menjadi prediksi utterance.

## Methodology & Experimental Setup

- **Formulasi MIL & Supervisi (Author statement, PDF p. 2)**:
  - Mengikuti paradigma *instance space* (Amores, 2013): satu utterance = satu bag, segmen audio = instances.
  - Karena label segmen tidak tersedia, pelatihan klasifier segmen menggunakan **Single Instance Learning (SIL)** (Bunescu & Mooney, 2007): **setiap segmen mewarisi label utterance asalnya secara langsung** (*naive label inheritance*), lalu DNN dilatih pada dataset segmen hasil pewarisan label tersebut.
- **Segmentasi & Ekstraksi Fitur (Author statement, PDF p. 2-3)**:
  - Panjang segmen: 32 frame dengan frame window 25 ms dan frame hop 10 ms, sehingga durasi segmen $10\text{ ms} \times 32 + (25 - 10)\text{ ms} = 335\text{ ms}$, dengan *segment shift* `30 ms` (overlap sangat tinggi, ~91%). Pengujian variasi ukuran segmen 215-415 ms (shift 30 ms) dilaporkan menghasilkan performa utterance serupa (PDF p. 3).
  - Total segmen terkumpul: ~400.000 segmen (CASIA) dan ~600.000 segmen (IEMOCAP).
  - **Fitur manual (IS09)**: 384 fitur openSMILE (16 LLD: ZCR, RMS Energy, F0, HNR, MFCC 1-12 beserta delta-nya, dan 12 fungsional statistik per segmen, Table 1, PDF p. 2).
  - **Fitur spektrogram**: 64-bin *log Mel filterbanks* (STFT window 25 ms, hop 10 ms, FFT 512), membentuk matriks waktu-frekuensi $64 \times 32$ per segmen (PDF p. 2-3).
- **Arsitektur Encoder & Pelatihan (Author statement, PDF p. 3)**:
  - `SegMLP`: `{384, 512, 512, 512, 512, 256, K}` dengan aktivasi Sigmoid antar hidden layer dan softmax output $q = [p(e_1), \dots, p(e_K)]^T$ (Eq. 1, PDF p. 2).
  - `SegCNN`: input $64 \times 32$ -> Conv1 ($5 \times 5$, stride $1 \times 2$, 64 kernel, ReLU) -> MaxPool ($2 \times 2$, stride $2 \times 2$) -> Conv2 ($5 \times 5$, stride $1 \times 1$, 128 kernel, ReLU) -> MaxPool ($2 \times 2$, stride $2 \times 2$) -> Flatten ($8 \times 8 \times 128$) -> FC `{1024, 256, K}` (Sigmoid + softmax output) (Figure 3, PDF p. 3).
  - Optimisasi: mini-batch gradient descent dengan ukuran batch meningkat ($256 \to 1024$), dropout $p = 0.5$, batch normalization, TensorFlow. **Fungsi loss eksplisit**: `Not reported` secara tertulis (implisit categorical cross-entropy atas softmax).
- **Agregasi Tingkat Utterance (Author statement, PDF p. 2-3)**:
  - Tidak ada *attention* dan tidak ada seleksi segmen. Seluruh segmen $i \in U$ dalam utterance diproses, lalu dihitung 14 statistik per kelas emosi $k$ (Eq. 2-6, PDF p. 3): rata-rata aritmetika ($f_1^k$), persentil ke-1 ($f_2^k$), persentil ke-99 ($f_3^k$), kuartil 1-3 ($f_{4-6}^k$), dan proporsi segmen dengan probabilitas melebihi ambang $\hat{\theta} \in \{0.1, 0.2, \dots, 0.8\}$ ($f_{7-14}^k$).
  - Menghasilkan vektor fitur berdimensi $14 \times K$ per utterance, yang diklasifikasikan oleh model tahap kedua: ELM, RF, atau SVM (PDF p. 3).
- **Padding/Masking & Train/Inference Behavior**:
  - Karena agregasi berupa statistik atas himpunan $U$ dengan panjang variabel, tidak diperlukan zero-padding pada tingkat utterance.
  - Baik training maupun inference memproses **100% segmen** tanpa pengurangan atau seleksi keras.

## Dataset / Domain / Sample Size

- **CASIA (Chinese, acted, PDF p. 3, Table 2)**: 7.200 utterances (dari total 9.600, memakai 300 kalimat netral linguistik), 4 penutur (2 pria, 2 wanita), 6 kelas emosi (*angry, fear, happiness, neutral, sadness, surprise*), seimbang antar kelas.
- **IEMOCAP (English, dyadic acted/elicited, PDF p. 3, Table 2)**: 5.347 utterances (majority agreement $\ge 2/3$ evaluator), 10 penutur (5 wanita, 5 pria) pada 5 sesi, 4 kelas emosi (*anger, happiness, neutral, sadness*; catatan: tidak menyebut penggabungan *excited* ke *happiness*, berbeda dari `5,531` utterance pada Mao et al., 2020).

## Evaluation Metrics & Statistical Methods

- **Split data (PDF p. 3-4)**:
  - CASIA SD (*speaker-dependent*): 5-fold CV seimbang per utterance & emosi.
  - CASIA SI (*speaker-independent*): 4-fold *leave-one-speaker-out* (LOSO) CV.
  - IEMOCAP SI: dilaporkan sebagai *"10-fold leave-two-speaker-out cross-validation"* (PDF p. 3).
  - Untuk melatih model keputusan tingkat utterance (ELM/RF/SVM) dari output segmen, penulis menyatakan *"a second cross-validation is performed for the decision model training"* (PDF p. 3-4).
- **Metrik**: Weighted Accuracy (`WA`, [%]) untuk CASIA; `UA` (Unweighted Accuracy, [%]) dan `WA` [%] untuk IEMOCAP (PDF p. 4).
- **Uji statistik & efisiensi komputasi**: `Not reported` (tidak ada interval kepercayaan, uji signifikansi, jumlah parameter, latensi, RTF, atau konsumsi RAM).

## Key Findings (Author Statement Only)

- (PDF p. 2, Figure 2): Probabilitas segmen berubah sepanjang utterance; sebagian besar segmen sesuai emosi utterance, namun ada segmen yang tidak memuat informasi emosi target atau lebih mengarah ke kelas lain (*confusing information*).
- (PDF p. 4, Table 3, CASIA): Baseline `Whole utterance-SVM` (IS09 384 fitur) memperoleh `80.02%` WA (SD) dan `41.37%` WA (SI). `SegMLP-ELM` mencapai `89.54%` (SD) / `50.19%` (SI); `SegMLP-RF` `89.34%` (SD) / `50.47%` (SI). `SegCNN-ELM` mencapai `94.31%` (SD) / `53.78%` (SI), dan `SegCNN-RF` mencapai `94.11%` (SD) / `54.12%` (SI).
- (PDF p. 4, Table 4, IEMOCAP SI, 4 kelas, 5.347 utterances): Baseline `Whole utterance-SVM` memperoleh `51.38%` UA / `50.55%` WA. `SegMLP-ELM` mencapai `61.74%` UA / `60.52%` WA; `SegCNN-ELM` mencapai `64.53%` UA / `62.34%` WA; `SegCNN-RF` `64.22%` UA / `62.43%` WA.
- (PDF p. 4): Pembelajaran fitur otomatis (`SegCNN` pada log-Mel) secara konsisten mengungguli fitur manual IS09 (`SegMLP`) pada semua kelas CASIA, khususnya membedakan *Fear* dan *Sadness*.

## Explicit Limitations

Author statement:
- (PDF p. 4, Section 5): Seluruh segmen digunakan secara naif untuk melatih klasifier tingkat segmen (*"Since we used all segments to train the segment-level classifier in this study, in our future work we aim to perform segment selection for better segment-level classifier training."*).

Analytical observation:
- **Bukan MIL *weakly supervised* sejati pada tahap pelatihan encoder**: Meski diklaim sebagai MIL, tahap pelatihan DNN memakai **SIL** (propagasi label utterance ke setiap segmen), yang justru bertentangan dengan prinsip anti-propagasi label naif pada studi kita dan menimbulkan *label noise* dari segmen hening/netral.
- **Ambiguitas protokol validasi silang IEMOCAP**: Deskripsi *"10-fold leave-two-speaker-out cross-validation"* pada korpus berjumlah 10 penutur (5 sesi) tidak menjelaskan bagaimana 10 fold dibentuk tanpa tumpang tindih penutur atau tanpa *session leakage* (pada 5 sesi disjoin, *leave-two-speaker-out* per sesi menghasilkan 5 fold, bukan 10 fold). Selain itu, *"a second cross-validation"* untuk melatih klasifier tahap kedua tidak menjelaskan secara rinci apakah prediksi segmen dihasilkan secara ketat *out-of-fold* tanpa kebocoran penutur.
- **Gap SD vs SI sangat lebar pada CASIA**: Performa `SegCNN-ELM` turun drastis dari `94.31%` (SD) menjadi `53.78%` (SI) (-40,53 poin persen), menegaskan tingginya sensitivitas antarpenutur pada korpus kecil (4 penutur) dan pentingnya evaluasi *speaker-independent*.
- **Ketidaksesuaian skala durasi & efisiensi**: Segmen `335 ms` dengan *hop* `30 ms` menghasilkan ratusan segmen per utterance (overlap ~91%); menjalankan backbone besar (`Emotion2Vec+ Large`) pada skema ini akan jauh lebih lambat dari full utterance.

## Critical Appraisal

1. **Nilai bukti empiris tentang heterogenitas temporal**: Mao et al. (2019) memberikan bukti empiris awal di domain SER (CASIA & IEMOCAP) bahwa representasi berbasis segmen jauh mengungguli statistik global seluruh utterance (+10-13% UA pada IEMOCAP dibanding whole-utterance SVM), sekaligus mengamati langsung (Figure 2) keberadaan segmen non-informatif dan membingungkan di dalam satu utterance.
2. **Kelemahan konseptual MIL**: Menyebut SIL + statistik probabilitas pasca-CNN sebagai MIL hanya memenuhi taksonomi *instance-space* paling sederhana; tidak ada mekanisme *bag-level loss* end-to-end maupun bobot relevansi *learnable* (*attention*), sehingga encoder tetap dipaksa mencocokkan label utterance pada segmen hening/transisi.
3. **Kontra-bukti ringan terhadap fitur manual murni**: Fakta bahwa `SegCNN` (log-Mel) mengungguli `SegMLP` (IS09 384 fitur) secara konsisten (+2,8% UA di IEMOCAP, +3,6% WA SI di CASIA) merupakan sinyal penting bagi studi kita: selector ringan berbasis fitur akustik terrekayasa (*handcrafted* seperti MFCC/F0/RMS/ZCR) mungkin memiliki batas kapasitas diskriminatif lebih rendah dibanding representasi spektrogram/CNN ringan, sehingga ablasi fitur selector pada pilot sangat disarankan.

## Relevance to SER Segment Selection Study

Relevan pada *G1/G3/G5*: mendukung premis bahwa informasi emosi tidak merata sepanjang utterance dan sebagian segmen membingungkan, mendokumentasikan kegagalan pendekatan propagasi label naif (SIL) yang secara eksplisit dihindari dalam rancangan kita (`methodology.md` Section 1.1), serta membandingkan fitur perseptual manual (IS09) vs log-Mel CNN pada segmen pendek.

## Implications for Proposed Study

- **Hindari SIL (*naive label inheritance*)**: Jangan melatih selector dengan menyalin label utterance sebagai ground truth tiap chunk; latih selector menggunakan *bag-level objective* (*attention MIL*) agar model bebas memberi bobot rendah pada segmen non-informatif.
- **Uji fitur selector pada pilot (`PROPOSED`)**: Mengingat `SegCNN` (log-Mel) mengungguli `SegMLP` (IS09) di Mao (2019), uji apakah selector MIL ringan berbasis fitur akustik ringkas (MFCC/prosody/RMS/ZCR) memadai atau perlu pembanding encoder ringan berbasis log-Mel kecil (tetap terukur *overhead* CPU-nya).
- **Waspadai overlap ekstrem**: Hindari *hop* mikro ala 30 ms yang menciptakan ratusan instance redundan; jaga jumlah *candidate chunks* tetap hemat untuk target CPU `2 vCPU / 4 GB RAM`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-mao-34-01` | `CLM-SER-34-01` | 1 | Section 1 | "Meanwhile, because detailed annotation of the speech utterance is often an ambiguous and expensive task, most of the existing emotional corpus do not give ground truth labels for each segment; instead, we only have labels for the whole utterances." | `author statement` |
| `ev-mao-34-02` | `CLM-SER-34-02` | 2 | Section 2 | "We formulate our segment-based approach for utterance-level speech emotion recognition as a MIL problem following the instance space paradigm [19]. Figure 1 shows the diagram of the MIL framework for our methods. Each utterance (bag) is first divided into a sequence of segments (instances)." | `author statement` |
| `ev-mao-34-03` | `CLM-SER-34-03` | 2 | Section 2.2 | "In order to solve this issue, we follow the simplest approach called Single Instance Learning (SIL) [27], i.e., each segment inherits the label of the utterance where it lies. A DNN is then trained on the resulting dataset." | `author statement` |
| `ev-mao-34-04` | `CLM-SER-34-04` | 2 | Section 2.2 | "not all the segments are necessarily relevant, i.e., there are also segments within one utterance that do not convey any information about the target emotion class, or that are more related to other classes, providing confusing information." | `author statement` |
| `ev-mao-34-05` | `CLM-SER-34-05` | 2 | Section 2.1.1 | "For the perceptual features, we extract 384 perceptual features as used in the Interspeech 2009 Emotion Challenge [24] (IS09) using openSMILE toolkit [25]." | `author statement` |
| `ev-mao-34-06` | `CLM-SER-34-06` | 3 | Section 2.3 | "This aggregation step results in a feature representation with a dimension of 14×K for each utterance. With this collection of utterance-level feature representations, we can train a second relatively simple classifier to make the utterance-level decision." | `author statement` |
| `ev-mao-34-07` | `CLM-SER-34-07` | 3 | Section 4 | "the size of each speech segment is set to 32 frames, i.e., the total length of a segment is 10 ms × 32 + (25 - 10) ms = 335 ms, shifting 30 ms each time." | `author statement` |
| `ev-mao-34-08` | `CLM-SER-34-08` | 4 | Section 4 | "the segment-based methods substantially boosted the performance of the baseline system, demonstrating that the aggregation of segment-level decisions provides richer information than the statistics across the entire utterance; (2) the automatic feature learning using SegCNN significantly outperforms the manual features." | `author statement` |
| `ev-mao-34-09` | `CLM-SER-34-09` | 4 | Section 5 | "Since we used all segments to train the segment-level classifier in this study, in our future work we aim to perform segment selection for better segment-level classifier training." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
