# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Korpus SER umumnya tidak menyediakan label emosi tingkat segmen, sementara dalam utterance yang cukup panjang tidak semua segmen membawa informasi emosi yang relevan (sebagian bersifat netral atau menyerupai emosi lain). Penulis mengusulkan pendekatan dua tahap: (1) mempelajari *segment embeddings* menggunakan CNN di bawah kerangka MIL (*instance space* dengan SIL), dan (2) menerapkan tiga jaringan saraf *attention* pada *segment embeddings* tersebut agar keputusan utterance lebih terfokus pada segmen paling menonjol (*salient*).

## Methodology & Experimental Setup

- **Tahap 1: MIL-Based Segment Embedding Learning (Author statement, PDF p. 2-3)**:
  - Audio dibagi menjadi segmen 32 frame (window 25 ms, hop 10 ms -> durasi `335 ms`) dengan *segment shift* `60 ms` (~200.000 segmen pada CASIA, ~300.000 pada IEMOCAP). Fitur per segmen berupa 64-bin *log Mel filterbanks* (STFT FFT 512).
  - **Supervisi Tahap 1**: Tetap memakai **Single Instance Learning (SIL)** (*"each segment inherits the label of the utterance where it lies"*, PDF p. 2), persis seperti Mao et al. (2019).
  - Arsitektur CNN mengikuti `SegCNN` (Mao et al., 2019), dengan perubahan pada tiga lapisan FC terakhir menjadi `{256, 64, K}`. Keluaran lapisan *penultimate* berdimensi $M = 64$ disimpan sebagai *segment embeddings* $X \in \mathbb{R}^{T \times M}$ untuk masukan Tahap 2 (PDF p. 2-3).
- **Penanganan Panjang Variabel: Truncation & Zero-Padding Tanpa Masking (Author statement, PDF p. 3)**:
  - Karena model attention membutuhkan panjang sekuens input $T$ yang seragam, penulis secara heuristik menetapkan panjang maksimum utterance sama dengan **durasi rata-rata tiap korpus**: `2.07 s` untuk CASIA dan `4.55 s` untuk IEMOCAP. Utterance yang lebih panjang **dipotong (*cut*)**, sedangkan yang lebih pendek **diisi nol (*padded with zeros*)**.
  - **Masking padding**: `Not reported` (tidak ada mekanisme masking untuk mengeluarkan segmen zero-padding dari penyebut normalisasi Eq. 3 dan Eq. 5).
- **Tahap 2: Tiga Arsitektur Attention Neural Networks (Author statement, PDF p. 2-3 & Figure 3)**:
  - Input $X \in \mathbb{R}^{T \times M}$ ($M = 64$) diproses melalui dua lapisan FC bersama: `FC(M, H) + ReLU` -> `FC(H, H) + ReLU` dengan $H = 120$ (PDF p. 2, Figure 3 p. 3).
  - **1. Decision-level single attention (`D-Single-Att.`, Eq. 2-3, PDF p. 2, Figure 3a p. 3)**:
    - Cabang klasifier instance: `FC(H, K) + Sigmoid` menghasilkan $f(h) \in [0, 1]^K$.
    - Cabang bobot attention per kelas: `FC(H, K) + Softmax` menghasilkan $s(h)_k$, lalu dinormalisasi antar-segmen: $w(h)_k = s(h)_k / \sum_{h \in B} s(h)_k$.
    - Prediksi bag: $F(B)_k = \sum_{h \in B} w(h)_k f(h)_k$.
  - **2. Decision-level multiple attention (`D-Multi-Att.`, PDF p. 2, Figure 3b p. 3)**:
    - Dua modul `D-Single-Att.` dipasang pada dua kedalaman lapisan antara (setelah `FC(M, H)` dan setelah `FC(H, H)`), lalu keluarannya digabungkan (*concatenate*, dimensi $2K$) dan diproyeksikan via `FC(2K, K) + Sigmoid`.
  - **3. Feature-level attention (`Feature-Att.`, Eq. 4-6, PDF p. 2-3, Figure 3c p. 3)**:
    - Cabang bobot attention per dimensi fitur: `FC(H, D) + Sigmoid` menghasilkan $u(h)_d$, dinormalisasi antar-segmen: $v(h)_d = u(h)_d / \sum_{h \in B} u(h)_d$.
    - Cabang fitur tersembunyi: `FC(H, D) + Linear` menghasilkan $q(h) \in \mathbb{R}^D$.
    - Representasi bag: $U_d = \sum_{h \in B} v(h)_d q(h)_d$; prediksi akhir $F(B) = g(U)$ melalui `FC(D, K) + Sigmoid`.
    - **Nilai numerik dimensi $D$**: `Not reported` dalam teks maupun gambar.
- **Optimisasi & Fungsi Loss (Author statement / Unknown, PDF p. 3)**:
  - Optimizer Adam (TensorFlow default), initial LR `0.001`, decay eksponensial `0.8` tiap 2 epoch, batch size `128`, *early stopping* patience 3 epoch.
  - **Fungsi loss eksplisit**: `Not reported` dalam teks (mengingat lapisan output memakai `Sigmoid` diadaptasi dari Kong et al. 2018/2019 AudioSet tagging, kemungkinan binary cross-entropy multi-label atau categorical cross-entropy, namun tidak dikonfirmasi teks).
- **Posisi Seleksi & Perilaku Train vs Inference**:
  - Attention diterapkan **pasca-encoder** (setelah `SegCNN` memproses seluruh segmen dalam batas 2.07 s / 4.55 s).
  - Baik training maupun inference menggunakan **soft attention** pada seluruh segmen dalam jendela tetap tersebut; tidak ada pemangkasan keras (*hard top-K*) sebelum encoder.

## Dataset / Domain / Sample Size

- **CASIA (PDF p. 3)**: 7.200 utterances (300 kalimat netral), 4 penutur (2 pria, 2 wanita), 6 emosi (*angry, fear, happy, neutral, sad, surprise*).
- **IEMOCAP (PDF p. 3)**: 5.531 utterances (majority agreement $\ge 2/3$), 5 sesi / 10 penutur, 4 emosi: *angry*, *happy* (digabung dengan *excited*), *neutral*, dan *sad*.

## Evaluation Metrics & Statistical Methods

- **Split data (PDF p. 3)**:
  - CASIA: *"leave-one-fold-out ten-fold cross-validation"* (tidak secara eksplisit menyatakan speaker-independent; pada 4 penutur, 10-fold CV berarti **speaker-dependent**).
  - IEMOCAP: 5-fold *leave-one-session-out* (LOSO) CV (speaker/session-independent).
  - Untuk kedua korpus, *"a second cross-validation is performed since we need to utilize the segment-level results to train the attention neural networks"* (PDF p. 3).
- **Metrik**: Unweighted Accuracy (`UA [%]`, setara UAR / macro recall) dan confusion matrix (Figure 4).
- **Uji statistik & efisiensi komputasi**: `Not reported` (tidak ada simpangan baku lintas fold, CI, p-value, latensi, RTF, atau RAM).

## Key Findings (Author Statement Only)

- (PDF p. 4, Table 1, CASIA 10-fold CV, UA [%]): `CNN-MAX-RF` `91.10%`, `CNN-AVG-RF` `91.75%`, `CNN-MP` `92.11%`, `CNN-AP` `92.36%`, `CNN-D-Single-Att.` `93.75%`, `CNN-D-Multi-Att.` `94.57%`, `CNN-Feature-Att.` `95.32%`.
- (PDF p. 4, Table 2, IEMOCAP 5-fold LOSO, UA [%], 5.531 utterances): `CNN-MAX-RF` `61.08%`, `CNN-AVG-RF` `61.40%`, `CNN-MP` `62.11%`, `CNN-AP` `62.74%`, `CNN-D-Single-Att.` `63.34%`, `CNN-D-Multi-Att.` `65.82%`, `CNN-Feature-Att.` `66.74%`.
- (PDF p. 4): Model attention melampaui seluruh baseline pooling tetap (`MAX`, `AVG`, `MP`, `AP`), dan `Feature-Att.` mengungguli attention tingkat keputusan (`D-Single-Att.` dan `D-Multi-Att.`) dengan margin signifikan (`+3.40` poin persen atas `D-Single-Att.` pada IEMOCAP), yang dijelaskan penulis karena dimensi perhatian fitur $D$ dapat dipilih bebas dibanding dimensi keputusan yang terkunci pada jumlah kelas $K$.
- (PDF p. 4): Baseline yang dioptimasi bersama (`CNN-MP`, `CNN-AP`) mengungguli baseline dua tahap terpisah berbasis RF (`CNN-MAX-RF`, `CNN-AVG-RF`).

## Explicit Limitations

Author statement:
- (PDF p. 4, Section 5): Penulis menyatakan bahwa semua segmen tetap dipakai secara membabi-buta saat melatih klasifier segmen (*"Since we herein blindly used all segments to train the segment-level classifier, it is anticipated with proper segment selection strategy, better results are expected."*).

Analytical observation:
- **Pemotongan utterance pada durasi rata-rata sangat merusak sinyal panjang**: Memotong utterance IEMOCAP pada `4.55 s` (dan CASIA pada `2.07 s`) membuang seluruh bagian akhir dari sekitar separuh utterance panjang, yang justru bisa mengandung puncak emosi.
- **Zero-padding tanpa masking mencemari bobot attention**: Pada Eq. (3) dan Eq. (5), fungsi non-negatif `Softmax` atau `Sigmoid` atas vektor nol tetap menghasilkan nilai positif $> 0$, sehingga segmen padding ikut menerima bobot attention non-nol dan memengaruhi penyebut normalisasi $\sum_{h \in B} u(h)_d$.
- **Tidak cocok langsung untuk seleksi skalar hard top-K**: Bobot attention berbentuk vektor per kelas $w(h) \in [0, 1]^K$ atau per dimensi $v(h) \in [0, 1]^D$ (bukan skalar tunggal $a_i$ per segmen seperti Ilse et al., 2018), sehingga tidak langsung mendefinisikan urutan peringkat skalar untuk hard top-K tanpa reduksi tambahan.
- **Kelemahan evaluasi & reproduksibilitas**: Dimensi $D$ dan fungsi loss tidak dilaporkan; split CASIA 10-fold CV bersifat speaker-dependent (berbeda dengan 4-fold SI pada Mao 2019); mekanisme *"second cross-validation"* tidak merinci pencegahan kebocoran sesi/penutur antara tahap CNN dan tahap attention.
- **Posisi attention pasca-CNN (tidak hemat encoder)**: Semua segmen dalam jendela tetap sudah diproses `SegCNN` sebelum attention dihitung, dan tidak ada pengukuran latensi atau biaya komputasi.

## Critical Appraisal

1. **Bukti keunggulan attention atas max/mean pooling di SER**: Pada IEMOCAP 5-fold LOSO, peralihan dari `CNN-MP` (`62.11%` UA) dan `CNN-AP` (`62.74%`) ke `CNN-Feature-Att.` (`66.74%`, `+4.00` pp atas average pooling) memberikan dukungan empiris langsung di domain SER bahwa *attention pooling* adaptif lebih efektif daripada pooling non-trainable (`max`/`mean`), sejalan dengan temuan Ilse et al. (2018) di domain citra.
2. **Kelemahan arsitektur 2-tahap berbasis SIL**: Karena Tahap 1 masih melatih CNN dengan propagasi label naif (SIL), representasi *segment embeddings* sudah terkontaminasi oleh *label noise* segmen hening/netral sebelum attention bahkan diterapkan. Berbeda dengan rancangan kita yang melatih selector MIL secara langsung dengan *bag-level loss* tanpa melabeli segmen satu per satu.
3. **Pelajaran desain kritis soal padding & panjang utterance**: Heuristik *truncate-at-mean* (`4.55 s`) + *unmasked zero-padding* pada Mao et al. (2020) menjadi contoh anti-pola (*anti-pattern*) yang harus dihindari dalam kontrak matematis selector kita. Jika kita ingin mengevaluasi penghematan pada utterance panjang, memotong utterance pada `4.55 s` akan meniadakan skenario utama penelitian kita!
4. **Ketidaksesuaian arsitektur untuk pra-backbone**: Penulis berkonjektur (PDF p. 1) bahwa *learned segment embeddings* dari CNN lebih terkait tugas dibanding fitur mentah (MFCC, energi, pitch). Ini menjadi hipotesis tandingan yang penting diuji pada studi kita: apakah selector MIL berbasis fitur akustik ringan pra-backbone cukup kuat menghasilkan peringkat segmen yang berguna bagi `Emotion2Vec+ Large` frozen.

## Relevance to SER Segment Selection Study

Sangat relevan pada *G3/G4*: merupakan salah satu studi MIL + *attention* perintis untuk SER kategorikal pada IEMOCAP, membandingkan *decision-level* vs *feature-level attention* terhadap *max/mean pooling*, sekaligus menunjukkan secara konkret jebakan desain yang wajib kita hindari (SIL label inheritance, pemotongan pada durasi rata-rata, zero-padding tanpa masking, dan attention pasca-encoder tanpa pengurangan komputasi).

## Implications for Proposed Study

- **Pilih bobot attention skalar (Ilse Eq. 8/9) untuk selector `B5` (`PROPOSED`)**: Untuk kebutuhan *hard top-K* sebelum `Emotion2Vec+ Large`, bobot attention skalar $a_i \in [0,1]$ (Ilse) lebih langsung menyediakan peringkat segmen dibanding attention vektor $v(h) \in [0,1]^D$ (Mao 2020) yang membutuhkan agregasi lintas dimensi $d$.
- **Wajib terapkan *masking* & jangan potong pada durasi rata-rata (`PROPOSED`)**: Pertahankan seluruh *candidate chunks* dari utterance utuh (tanpa *truncate-at-mean*) saat ekstraksi fitur ringan, dan terapkan *masking* ketat $-\infty$ pada padding sebelum softmax.
- **Konjektur fitur ringan vs CNN embeddings (`Pilot test`)**: Uji secara empiris apakah fitur akustik ringan (MFCC/F0/RMS/ZCR) pada selector MIL `B5` cukup kompetitif dibanding encoder spektrogram ringan, mengingat konjektur Mao (2020) dan hasil `SegCNN > SegMLP` Mao (2019).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-mao-35-01` | `CLM-SER-35-01` | 1 | Abstract | "Also, for a sufficiently long utterance, not all of the segments contain relevant emotional information. In this regard, three attention-based neural network models are then applied to the learned segment embeddings to attend the most salient part of a speech utterance." | `author statement` |
| `ev-mao-35-02` | `CLM-SER-35-02` | 1 | Section 1 | "Compared to the raw features such as MFCC, energy, or pitch, the learned segment embeddings are more tied to the task of interest, thus naturally highlighting salient portions of the data, which we conjecture would offer an advantage in the final classification." | `author statement` |
| `ev-mao-35-03` | `CLM-SER-35-03` | 2 | Section 2.1.2 | "To address this problem, we follow the most straightforward approach, called Single Instance Learning (SIL) [12], i.e., each segment inherits the label of the utterance where it lies. A CNN is then trained on the resulting dataset. The outputs of the penultimate layer of the trained CNN, which we refer to as segment embeddings in this work, are stored and will be employed as inputs to the subsequent recognition part." | `author statement` |
| `ev-mao-35-04` | `CLM-SER-35-04` | 2 | Section 2.2.3 | "The limitation of the above decision-level attention neural networks is that the attention function w(.) is only applied to the prediction of the instances f(h). To address this constraint, we also investigate the effect of applying the attention function to the outputs of the hidden layers, which we refer to as the feature-level attention" | `author statement` |
| `ev-mao-35-05` | `CLM-SER-35-05` | 3 | Section 4.1 | "Moreover, since the input length for our attention neural networks has to be equal for all samples, we heuristically set the maximal length for each speech utterance to the average duration of each dataset, i.e., 2.07 s for CASIA and 4.55 s for IEMOCAP, respectively. Longer speech utterances are cut at the maximal length, and shorter ones are padded with zeros." | `author statement` |
| `ev-mao-35-06` | `CLM-SER-35-06` | 3 | Section 3 | "We consider only the utterances with majority agreement (i. e., at least two out of three evaluators assigned the same emotion label) over the emotion classes of angry, happy (combined with the \"excited\" category), neutral and sad, which results in 5,531 utterances in total." | `author statement` |
| `ev-mao-35-07` | `CLM-SER-35-07` | 3 | Section 4.1 | "For the IEMOCAP database, the leave-one-session-out five-fold cross-validation method is carried out. For both datasets, a second cross-validation is performed since we need to utilize the segment-level results to train the attention neural networks. The results are presented in terms of unweighted accuracy (UA)." | `author statement` |
| `ev-mao-35-08` | `CLM-SER-35-08` | 4 | Section 4.3 | "the feature-level attention modeling outperformed the decision-level attention neural networks by a significant margin. This is due to the fact that the dimension of v(h) (i.e., D) can be any value, while the dimension of w(h) is fixed to be the number of emotion classes K." | `author statement` |
| `ev-mao-35-09` | `CLM-SER-35-09` | 4 | Section 5 | "Since we herein blindly used all segments to train the segment-level classifier, it is anticipated with proper segment selection strategy, better results are expected." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
