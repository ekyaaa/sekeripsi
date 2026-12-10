# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-3)**: Dalam satu utterance ucapan, beberapa interval bersifat hening atau netral tanpa sinyal emosi sementara segmen lain mengekspresikan emosi secara kuat. Metode *segment-wise* sebelumnya mengasumsikan seluruh segmen memiliki label yang sama dengan utterance atau memakai *average pooling* yang memberi bobot merata pada semua segmen. Penulis mengusulkan modul *attentive temporal pooling* (terdiri dari *auxiliary DNN* dan *GMM* terdiferensiasi) yang dilatih bersama DNN segmen hanya dengan label tingkat utterance untuk menonjolkan segmen emosional yang salien dan menekan segmen kurang relevan.

## Methodology & Experimental Setup

- **Fitur & segmentasi (Author statement, PDF p. 4-5, 7)**:
  - Ekstraksi `121` LLD frame-level (energi, spektral, voicing; Hamming window `25 ms`, shift `10 ms`) via **openSMILE 2.3.0** (z-normalized menggunakan mean/std *training fold* saja, tanpa *per-speaker normalization*, PDF p. 7).
  - Setiap utterance berpanjang $L$ frame dibagi menjadi **jumlah segmen tetap $N = 5$** dengan panjang segmen adaptif $M = \lfloor 2L/(N+1) \rfloor$ dan shift $S = \lfloor L/(N+1) \rfloor$ bila $L \ge 15(N+1)$, atau minimal $M = 30$ frame (`300 ms`) dengan $S = \lfloor (L-30)/(N-1) \rfloor$ bila lebih pendek (PDF p. 5).
  - Pada tiap segmen, 29 fungsional statistik diterapkan pada 121 LLD + 96 delta + 21 delta-delta menghasilkan vektor berdimensi **`6.902` fitur per segmen** ($V_n \in \mathbb{R}^{6902}$, PDF p. 5).
- **Arsitektur & posisi pembobotan (Author statement, PDF p. 5-6, Figures 1-2)**:
  - **Tahap 1 (Backbone `BBNet`)**: Seluruh $N = 5$ vektor $V_n \in \mathbb{R}^{6902}$ diproses oleh DNN berbobot bersama (*shared weights*) $F_1(V_n; W_1)$ (2-4 lapis dengan ReLU + BatchNorm, hidden nodes 128-1024) menghasilkan representasi padat $Y_n$ dan probabilitas emosi per segmen $S_n = \mathrm{Softmax}(Y_n)$ (Eq. 1-2).
  - **Tahap 2 (Attentive Temporal Pooling `AUNet` + GMM — PASCA-ENCODER, SOFT WEIGHTING)**:
    - *Auxiliary DNN* $F_2(Y; W_2)$ menerima gabungan representasi padat $Y$ dari **seluruh $N$ segmen** dan mengeluarkan parameter $\Theta = \{\pi_k, \mu_k, \sigma_k\}_{k=1}^K$ untuk GMM ($K = 3$ default, Eq. 3).
    - Bobot saliensi $w_n = \sum_{k=1}^K \pi_k \mathcal{N}(i_n \mid \mu_k, \sigma_k^2)$ disampel pada indeks posisi temporal ternormalisasi $i_n \in [0, 1]$ (Eq. 4), terdiferensiasi penuh (Eq. 5).
    - Skor segmen digabung lewat *weighted average* lalu dilewatkan ke lapisan softmax tambahan untuk prediksi akhir.
  - **Kritis — Tidak ada seleksi keras (*zero hard pruning*)**: Semua $N = 5$ segmen **selalu** melewati ekstraksi 6.902 fitur openSMILE dan DNN `BBNet` penuh; bobot $w_n$ hanya melakukan pembobotan lunak pasca-encoder!
- **Pelatihan & perangkat (Author statement, PDF p. 7-9)**:
  - PyTorch pada **1 NVIDIA 1080 Ti GPU (12 GB)**; SGD momentum 0.9, batch size 16, max 200 epoch dengan early stopping, *categorical cross-entropy*.
  - `BBNet` diinisialisasi dari model *average pooling* pra-latih (`lr = 1e-5`), sedangkan `AUNet` + GMM diinisialisasi acak (`lr = 1e-2`), dilatih bersama hanya memakai **label tingkat utterance** (*weakly supervised*).

## Dataset / Domain / Sample Size

- **RML (PDF p. 6)**: `720` sampel audio-visual (hanya audio digunakan), 8 subjek (6 bahasa), 6 emosi (*Anger, Disgust, Fear, Happiness, Sadness, Surprise*).
- **EMO-DB (PDF p. 6-7)**: `535` utterance, 10 aktor Jerman, 7 emosi (*Anger, Fear, Joy, Sadness, Disgust, Boredom, Neutral*).
- **IEMOCAP (PDF p. 7)**: 4 emosi (*Happy, Sad, Angry, Neutral*) dari **data *improvised* saja** (jumlah total pasti utterance tidak dicetak pada tabel).

## Evaluation Metrics & Statistical Methods

- **Protokol split (Author statement, PDF p. 7)**: Speaker-independent **LOSO** (Leave-One-Speaker-Out) pada RML (8 fold) & EMO-DB (10 fold), dan **LOSGO** (5-fold Leave-One-Session/Group-Out) pada IEMOCAP.
- **Metrik (PDF p. 7)**: Weighted Accuracy (`WA`, metrik utama penulis) dan Unweighted Accuracy (`UA`), serta confusion matrix (Figures 5-6).
- **Uji statistik & efisiensi komputasi**: **Tidak ada** uji signifikansi statistik, tidak ada standar deviasi antar-fold, dan **tidak ada pengukuran efisiensi komputasi** (0 angka FLOPs, 0 latency CPU/GPU, 0 RAM, 0 RTF).

## Key Findings (Author Statement Only)

- (PDF p. 8-9, Tables 3, 4, 5 [visual] & teks p. 9): Perbandingan bertingkat (Utterance Global -> Segment Average Pooling -> Segment Attentive Temporal Pooling, $N = 5, K = 3$):
  - **RML (LOSO)**: Utterance baseline (`2x256`) WA `69.44%` / UA `68.58%` -> Average pooling (`4x1024`) `70.30%` / `68.61%` -> **Attentive pooling** (`BBNet 4x1024, AUNet 3x16`) **`73.15%` / `71.97%`** (`+2.85%` WA atas avg pooling).
  - **EMO-DB (LOSO)**: Utterance baseline (`2x256`) WA `81.89%` / UA `81.20%` -> Average pooling (`3x256`) `83.82%` / `82.61%` -> **Attentive pooling** (`BBNet 3x256, AUNet 2x16`) **`85.73%` / `84.89%`** (`+1.91%` WA atas avg pooling; recall *Joy* naik dari `54.93%` ke `70.42%`).
  - **IEMOCAP (5-fold LOSGO, 4 kelas improvised)**: Utterance baseline (`3x512`) WA `64.52%` / UA `57.22%` -> Average pooling (`3x1024`) `67.51%` / `59.23%` -> **Attentive pooling** (`BBNet 3x1024, AUNet 2x16`) **`69.37%` / `60.66%`** (`+1.86%` WA atas avg pooling; akurasi *Happy* naik `+4.32%`).
- (PDF p. 9, Figure 4): Jumlah komponen GMM optimal adalah $K = 3$ pada ketiga dataset; pada $K = 4$ performa turun drastis.
- (PDF p. 9-10, Table 6 [visual]): Pada RML dan EMO-DB memperoleh WA/UA tertinggi dibanding pembanding yang dicantumkan, sedangkan pada IEMOCAP (`69.37%` WA / `60.66%` UA) sedikit di bawah FCN+Attention [22] (`70.4%` WA / `63.9%` UA).

## Explicit Limitations

Author statement:
- (PDF p. 11, Section V): Tidak memodelkan hubungan kontekstual antar-segmen berdekatan (*"investigate the relationship between adjacent segments within one utterance"* ditunda ke future work) dan hanya satu modalitas audio.

Analytical observation:
- **Posisi attention 100% pasca-encoder (bukan pre-selection hemat inferensi)**: `BBNet` harus memproses seluruh $N = 5$ segmen berdimensi `6.902` openSMILE terlebih dahulu sebelum `AUNet` + GMM menghitung bobot lunak $w_n$. Modul ini justru **menambah** parameter dan operasi (ekstraksi 6.902 fitur x 5 segmen + `BBNet` + `AUNet` + GMM), bukan mengurangi komputasi!
- **Klaim "efficient" tanpa satu pun bukti pengukuran**: Section IV-C3 (PDF p. 10) mengklaim *"our whole framework is much simpler and efficient, which is more suitable for applications in real life scenarios"*, namun **tidak ada satu pun angka waktu inferensi, biaya ekstraksi openSMILE 6.902-dim, FLOPs, atau RAM CPU/GPU** di seluruh makalah!
- **Pencarian arsitektur berpotensi bias seleksi**: Arsitektur `BBNet` (`N_layers x N_nodes`) dan `AUNet` dipilih yang terbaik per dataset (`4x1024` RML, `3x256` EMO-DB, `3x1024` IEMOCAP) tanpa melaporkan validation split terpisah atau variabilitas antar-fold.
- **Kesenjangan besar antara WA dan UA pada IEMOCAP (`69.37%` vs `60.66%`, selisih `8.71%`)**: Mengindikasikan performa sangat tidak seimbang antar kelas pada IEMOCAP meski WA terlihat kompetitif.

## Critical Appraisal

`Xia et al. (2020)` adalah bukti kanonis yang bersih dari kelas metode **post-encoder soft attentive temporal pooling** pada SER berbasis segmen:
1. **Bukti positif untuk *utterance-level weak supervision***: Menunjukkan secara konsisten pada 3 korpus dengan protokol **speaker-independent (LOSO/LOSGO)** yang baik (termasuk z-norm strictly train-only) bahwa pembobotan saliensi segmen terlatih (*attentive pooling*) mengungguli *average pooling* segmen maupun fitur global utterance tanpa memerlukan label tingkat segmen.
2. **Kontras arsitektural langsung dengan metode usulan kita**: Berbeda dari rancangan kita (`B5`), Xia et al. (a) memakai vektor fungsional berat (`6.902` dimensi openSMILE per segmen) — yang sangat mahal diekstrak di CPU — (b) menghitung bobot perhatian **setelah** encoder `BBNet` memproses **semua** segmen, (c) menerapkan *soft weighting* atas probabilitas segmen (bukan *hard top-K* sebelum backbone SSL besar), dan (d) tidak mengukur biaya komputasi CPU maupun GPU.
3. **Keterbatasan fitur berat 6.902-dim sebagai pengingat overhead**: Jika ekstraksi fitur selector kita memakai terlalu banyak fungsional ala openSMILE 6.902-dim, maka `feature_ms` di CPU `2 vCPU / 4 GB` akan menghilangkan seluruh penghematan `backbone_ms`.

## Relevance to SER Segment Selection Study

Relevan untuk *G3/G4/G5*: memperjelas batas antara *post-encoder soft attentive pooling* (Xia 2020 — seluruh segmen diproses encoder demi akurasi, nol pengurangan komputasi) dan *pre-backbone hard top-K MIL selection* (`PROPOSED` — fitur ringan sebelum backbone besar `Emotion2Vec+ Large` demi efisiensi CPU), sekaligus menjadi contoh praktik *train-only z-normalization* dan *LOSO/LOSGO* yang bersih.

## Implications for Proposed Study

- **Posisi di matriks gap & Tinjauan Pustaka (`PROPOSED`)**: Kelompokkan Xia et al. (2020) bersama Lin & Busso (2023) dan SEAEI-MIL (2027) dalam kuadran **post-encoder soft weighting / all-segments**, yang secara struktural tidak mengurangi beban forward-pass backbone SSL besar.
- **Batas dimensi fitur selector ringan (`PROPOSED`)**: Hindari set fitur brute-force berdimensi ribuan seperti 6.902 fitur openSMILE Xia et al. untuk selector pra-backbone; jaga fitur akustik selector tetap ringkas (`MFCC`, `F0`, `RMS`, `ZCR`, statistik ringkas) dan ukur `feature_ms` secara eksplisit di CPU.
- **Pertahankan disiplin normalisasi & evaluasi**: Tiru praktik *train-fold-only z-normalization* (PDF p. 7) dan tetap gunakan `Macro F1` + `UAR` sebagai metrik utama (bukan WA saja, mengingat gap `69.37%` WA vs `60.66%` UA pada Xia et al. IEMOCAP).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-xia-06-01` | `CLM-SER-06-01` | 1 | Abstract | "Notably, the attentive temporal pooling module and the DNN architecture for feature abstraction can be jointly trained using only the utterance-level labels, while without any frame-level or segment-level supervisory information." | `author statement` |
| `ev-xia-06-02` | `CLM-SER-06-02` | 3 | Section II-C | "Nevertheless, in both [26] and [27], the authors used the emotion label of the whole utterance as the label of each segment for training the models, whether the segment contains emotion information or not." | `author statement` |
| `ev-xia-06-03` | `CLM-SER-06-03` | 5 | Section III-A2 | "Finally, a 6902-dimensional feature vector is obtained for each segment. Therefore, each utterance of N segments can be represented by a temporal feature sequence {V1, · · · , Vn, · · · , VN}, where Vn ∈ R6902 is the segment-level global feature vector." | `author statement` |
| `ev-xia-06-04` | `CLM-SER-06-04` | 5 | Section III-C | "The auxiliary DNN with the input from the condensed features of all segments is firstly trained to learn the parameters of GMM, which are then used by the weights generator to sample the weights of the different temporal segments representing the emotional salience in each utterance." | `author statement` |
| `ev-xia-06-05` | `CLM-SER-06-05` | 6 | Section III-D | "Once the weights of the temporal segments are generated from (4), the weighted average is performed on the segment-level softmax scores in (2) to perform the utterance-level estimation aggregation." | `author statement` |
| `ev-xia-06-06` | `CLM-SER-06-06` | 7 | Section IV-B | "Z-normalization is performed to alleviate the impact of different feature scales, where the mean and standard deviation are calculated only on the training data and then used on all data, respectively in each fold of cross-validation experiment on all datasets." | `author statement` |
| `ev-xia-06-07` | `CLM-SER-06-07` | 7 | Section IV-B | "Specifically, the LOSO strategy is adopted on the RML and EMO-DB datasets, and the LOSGO strategy is adopted on the IEMOCAP dataset with five sessions." | `author statement` |
| `ev-xia-06-08` | `CLM-SER-06-08` | 9 | Section IV-C2c | "Compared to the results of average pooling in Table 4, one can see that the attentive temporal pooling module boosts the recognition accuracy from 70.3% to 73.15% on RML dataset, from 83.82% to 85.73% on EMO-DB dataset, and from 67.51% to 69.37% on IEMOCAP dataset." | `author statement` |
| `ev-xia-06-09` | `CLM-SER-06-09` | 9 | Section IV-C3 | "On the IEMOCAP dataset, it also achieves a competitive WA of 69.37% and an UA of 60.66%, which are higher than most state-of-the-art results but slightly lower than those of [22]." | `author statement` |
| `ev-xia-06-10` | `CLM-SER-06-10` | 10 | Section IV-C3 | "Although our proposed method obtains a slightly lower accuracy than that in [22], our whole framework is much simpler and efficient, which is more suitable for applications in real life scenarios." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
