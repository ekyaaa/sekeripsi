# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-4)**: SER berbasis segmen mengatasi keterbatasan jumlah utterance latih pada korpus emosi, tetapi mewariskan label utterance ke seluruh segmen menimbulkan *label noise* karena sinyal emosi tidak seragam sepanjang utterance dan emosi manusia bersifat tidak murni (*impure*). Penulis merumuskan pelatihan model segmen sebagai masalah *learning with noisy labels* dan mengusulkan kerangka *Deep Self-Learning* (DSL) untuk memperbarui label segmen secara iteratif menggunakan *soft/hard pseudo-labels*, tanpa memerlukan anotasi segmen maupun sampel bersih tambahan.

## Methodology & Experimental Setup

- **Segmentasi & Fitur (Author statement, PDF p. 5-6)**:
  - Seluruh audio disamakan ke `16 kHz` (SAVEE di-resample dari 44.1 kHz via Librosa).
  - Fitur: 64-bin *log Mel filterbanks* (0.125-7.5 kHz, Hanning window 25 ms, hop 10 ms, FFT 512).
  - Ukuran segmen: 32 frame = `335 ms`; *segment hop length*: `30 ms` untuk CASIA (`418,722` segmen), dan `10 ms` untuk Emo-DB (`131,053` segmen) dan SAVEE (`51,027` segmen). Variasi ukuran segmen 215-415 ms dilaporkan memberi performa utterance serupa.
- **Arsitektur Backbone (Author statement, PDF p. 6)**:
  - Empat DCNN visi komputer diuji pada matriks spektrogram segmen $64 \times 32$: `VGG19`, `DenseNet22`, `MobileNetV2`, dan `EfficientNet-B0` (lapisan softmax akhir disesuaikan ke $K$ kelas emosi). Tidak ada mekanisme *attention* maupun *MIL bag-level pooling* di dalam DCNN.
- **Formulasi Iterative Self-Learning / Pseudo-Labeling (Author statement, PDF p. 4-5, Algorithm 1)**:
  - Iterasi $t = 0$: model $C_{\theta^0}$ dilatih dengan cross-entropy memakai label warisan awal (*noisy one-hot utterance labels* $y_i$).
  - Iterasi $t \ge 1$: model baru $C_{\theta^t}$ (diinisialisasi acak, bukan *fine-tuned*, PDF p. 6) dilatih meminimalkan KL-divergence (ekuivalen cross-entropy terhadap target tetap, Eq. 4-5) antara output $q(\theta^t, x_i)$ dan label terbarui $g(q(\theta^{t-1}, x_i))$:
    - **BDSL (Eq. 6-7)**: $g_{\text{BDSL}} = q(\theta^{t-1}, x_i)$ (hanya probabilitas lunak iterasi sebelumnya).
    - **WDSL (Eq. 8-9)**: $g_{\text{WDSL}} = (1 - \alpha) q(\theta^{t-1}, x_i) + \alpha y_i$, $\alpha \in [0, 1]$ (kombinasi konveks antara prediksi lunak sebelumnya dan label warisan awal).
    - **GSL (Eq. 10-11)**: rata-rata prediksi $q(\theta^{t-1}, x_i)$ di seluruh segmen dalam utterance $U$ (sama untuk seluruh segmen satu utterance).
    - **DHL / HDL (Eq. 12-13)**: *one-hot hard pseudo-label* dari $\arg\max_{k'} p_{k'}(\theta^{t-1}, x_i)$.
- **Agregasi Tingkat Utterance & Perilaku Inferensi (Author statement, PDF p. 3, 5)**:
  - **Tidak ada seleksi segmen keras (*hard top-K*) dan tidak ada *attention***: saat validasi/pengujian (Figure 2 blok biru, PDF p. 3), **seluruh segmen** dalam utterance tetap diproses oleh DCNN $C_{\theta^T}$.
  - Probabilitas segmen $p_k(x_i)$ di seluruh segmen $x_i \in U$ diagregasi menjadi $8 \times K$ fitur statistik (Eq. 14-18, PDF p. 5): mean, P1, P99, Q1-Q3, serta persentase segmen dengan $p_k(x_i) > \beta$ untuk $\beta \in \{0.2, 0.3\}$, lalu diklasifikasikan menggunakan **Random Forest (RF)** default Scikit-learn.
- **Training Hyperparameters (Author statement, PDF p. 6)**:
  - Adam (TensorFlow default), LR awal `0.001`, decay `0.8` tiap 2 epoch, batch size `128`, early stopping patience `3` epoch; max epoch `20` (CASIA), `12` (Emo-DB), `8` (SAVEE).
  - **Padding/masking**: Tidak diperlukan pada tingkat utterance karena agregasi berupa statistik atas himpunan $U$.

## Dataset / Domain / Sample Size

- **CASIA (Chinese, acted, PDF p. 5, Table I)**: 7.200 utterances (300 kalimat netral), 4 penutur (2 wanita), 6 kelas emosi, 16 kHz.
- **Emo-DB (German, acted, PDF p. 5, Table I)**: 535 utterances, 10 penutur (5 wanita), 7 kelas emosi (126 anger, 81 boredom, 46 disgust, 69 fear, 71 happiness, 79 neutral, 62 sadness; catatan: jumlah rincian = 534 vs total tabel 535), 16 kHz.
- **SAVEE (British English, acted, PDF p. 5, Table I)**: 480 utterances, 4 penutur pria, 7 kelas emosi, 44.1 kHz (di-resample ke 16 kHz).
- **Catatan**: Berbeda dari Mao (2019) & Mao (2020), preprint 2021 ini **tidak** mengevaluasi IEMOCAP.

## Evaluation Metrics & Statistical Methods

- **Split data (Author statement, PDF p. 6)**:
  - **10-fold stratified cross-validation pada tingkat utterance** (*"the fold split is done at the utterance level and not at the segment level"*) untuk menghasilkan prediksi segmen *out-of-sample*, diikuti **10-fold stratified CV kedua** untuk melatih RF tingkat utterance.
  - **KRITIS (Analytical observation)**: Split tingkat utterance pada korpus dengan 4-10 penutur (CASIA 4, SAVEE 4, Emo-DB 10) bersifat **speaker-dependent** (penutur yang sama muncul di train dan test).
- **Metrik**: Weighted Accuracy (`WA [%]`) dan Unweighted Accuracy (`UA [%]`), serta akurasi per kelas emosi (Figures 7-9, PDF p. 9).
- **Uji statistik & efisiensi komputasi**: `Not reported` (tidak ada simpangan baku, CI, uji signifikansi, latensi, RTF, FLOPs, atau RAM).

## Key Findings (Author Statement Only)

- (PDF p. 6-7, Table II, `DSL-BDSL`, 10-fold utterance-level CV): Satu iterasi re-training (`iter 1`) meningkatkan akurasi lintas 4 backbone pada 3 korpus (mis. `EfficientNet-B0`: CASIA `95.17% -> 95.61%`, Emo-DB `83.36% -> 91.78%` WA / `82.54% -> 91.37%` UA, SAVEE `73.75% -> 84.79%` WA / `72.26% -> 83.93%` UA), tetapi iterasi ke-2 (`iter 2`) menyebabkan penurunan tajam (kolaps pada VGG19 SAVEE dari `71.88%` ke `26.04%` WA; MobileNetV2 SAVEE dari `73.29%` ke `26.67%` WA; Emo-DB EfficientNet-B0 turun dari `91.78%` ke `85.42%`).
- (PDF p. 7-8, Figures 3 & 5): Tanpa jangkar ke label awal, `DSL-BDSL` dan `DSL-GSL` pada iterasi ke-2 mendorong output ke solusi trivial **distribusi seragam** (~17% untuk 6 kelas CASIA).
- (PDF p. 7-8, Table III & Figure 4): `DSL-HDL` (hard pseudo-labeling) menimbulkan osilasi kontur probabilitas yang makin kuat antar-segmen dan berada di bawah `DSL-BDSL` / `DSL-WDSL` (mis. SAVEE UA: `HDL` `79.76%` vs `BDSL` `83.93%` vs `WDSL` `85.71%`).
- (PDF p. 10, Table III & Table V): Seluruh metode pembaruan label dinamis tingkat segmen (`BDSL`, `WDSL`, `HDL`) melampaui `DSL-GSL` (label lunak seragam se-utterance; mis. Emo-DB UA: `GSL` `84.15%` vs `WDSL` `93.02%`), mengindikasikan label perlu dibedakan pada tingkat segmen.
- (PDF p. 10, Table IV & V, `EfficientNet-B0`): `DSL-WDSL` dengan $\alpha = 0.2$ mencapai hasil terbaik di ketiga korpus: CASIA `96.82%` WA/UA (baseline `95.17%`), Emo-DB `92.90%` WA / `93.02%` UA (baseline `83.36%` / `82.54%`), SAVEE `86.46%` WA / `85.71%` UA (baseline `73.75%` / `72.26%`). *Deterministic annealing* $\alpha$ dilaporkan hanya memberi peningkatan terbatas.
- (PDF p. 10): Hop length kecil (`10 ms` pada Emo-DB dan SAVEE vs `30 ms` pada CASIA) menghasilkan lebih banyak segmen tetapi juga **homogenitas ekstrem antar-segmen** yang memperberat trade-off overfitting pada dataset kecil.

## Explicit Limitations

Author statement:
- (PDF p. 7, Section VIII.B): Re-training murni tanpa jangkar label awal (`BDSL`, `GSL`) jatuh ke solusi optimal global trivial berupa prediksi distribusi seragam.
- (PDF p. 10, Section VIII.F): *Hop length* terlalu kecil (overlap besar) meningkatkan homogenitas antar-segmen latih dan menyulitkan generalisasi pada korpus kecil.
- (PDF p. 6, Section VII): Arsitektur jaringan tidak dioptimasi secara mendalam karena fokus hanya pada kerangka DSL.

Analytical observation:
- **Evaluasi speaker-dependent (bukan speaker-independent)**: 10-fold stratified CV tingkat utterance pada CASIA/Emo-DB/SAVEE memungkinkan identitas penutur bocor antara train dan test; angka `92.90%` Emo-DB dan `86.46%` SAVEE tidak dapat dibandingkan langsung dengan protokol *speaker-independent*.
- **Tidak melakukan seleksi segmen maupun efisiensi inferensi**: Meskipun diklasifikasikan di G3/G4 sebagai pengayaan segmen, DSL **tidak membuang segmen**; saat inferensi seluruh segmen (dengan hop 10-30 ms -> ratusan segmen per utterance!) tetap diproses DCNN penuh, dan bahkan biaya pelatihan berlipat ganda karena melatih ulang DCNN penuh berulang kali.
- **Tidak ada ground truth segmen untuk memverifikasi akurasi koreksi label**: Perbaikan label hanya divalidasi secara tidak langsung lewat akurasi utterance RF, bukan akurasi anotasi segmen.
- **Inkonsistensi angka Table V vs Tables II-IV**: Table V (PDF p. 10) mencetak `DSL-BDSL` CASIA = `96.67%`, bertentangan dengan `95.61%` pada Table II (p. 6), Table III (p. 7), dan Table IV (`α = 0`, p. 10).
- **Preprint vs VoR**: PDF lokal adalah `arXiv:2103.16456v1` (2021, *Deep Self-Learning*), belum mencakup perubahan potensial pada VoR IEEE/ACM TASLP (2022, *Iterative Self-Learning*).

## Critical Appraisal

1. **Kontribusi paling berharga bagi tesis kita (peringatan terhadap pseudo-label & overlap)**: Meskipun bukan metode *segment selection* pra-backbone, Mao et al. (2022/preprint 2021) menyumbang tiga pelajaran empiris yang sangat kuat untuk rancangan MIL kita:
   - Pertama, membuktikan bahwa **pewarisan label utterance ke semua segmen (SIL) menciptakan label noise serius** dan emosi bersifat *impure* (campuran), sehingga *hard labeling* naif (`DHL/HDL`) memicu osilasi dan kalah dari representasi lunak.
   - Kedua, membuktikan risiko **mode collapse ke distribusi seragam** saat pseudo-labeling/self-distillation dilakukan tanpa jangkar supervisi bag/utterance asli (penting bila pilot mempertimbangkan *self-training* atau *distillation*).
   - Ketiga, mengungkap **trade-off hop length / overlap**: overlap terlalu rapat (10 ms) menciptakan homogenitas tinggi antar-instance yang merugikan generalisasi pada korpus kecil, mendukung keputusan kita untuk menguji *stride/overlap* secara terkontrol di RQ3.
2. **Bukan pembanding efisiensi pra-backbone**: DSL justru **meningkatkan biaya komputasi** (multi-round training DCNN penuh + inferensi 100% segmen di deployment), sehingga bukan pesaing efisiensi CPU langsung melainkan metode mitigasi *label noise* pada paradigma *all-segments*.
3. **Risiko kebocoran evaluasi**: Penggunaan 10-fold CV tingkat utterance (speaker-dependent) ditambah CV kedua untuk RF wajib dicatat sebagai kelemahan metodologis bila menyitasi angka akurasi paper ini.

## Relevance to SER Segment Selection Study

Relevan pada *G3/G4*: menjustifikasi secara langsung larangan *naive label propagation* (`methodology.md` Section 1.1), menjelaskan mengapa segmen dalam satu utterance tidak seragam dan tidak selalu berlabel tunggal (*emotional impurity*), memperingatkan risiko *hard pseudo-labeling* dan *self-training collapse* bila opsi distillation/budget-aware training dieksplorasi, serta mendokumentasikan efek negatif overlap ekstrem (*homogeneity trade-off*).

## Implications for Proposed Study

- **Konfirmasi kontrak weak supervision**: Jangan membuat *hard label* per chunk dari label utterance maupun dari prediksi iteratif (`HDL` berosilasi). Pertahankan *bag-level weak supervision* murni untuk `B5`.
- **Pelajaran untuk opsi pilot distilasi / `B6` (`PROPOSED`)**: Jika pilot menguji distilasi atau pembanding *teacher-guided* (`B6` LOO teacher `Emotion2Vec+ Large` frozen), jangkar ke sinyal objektif asli (seperti jangkar $\alpha$ pada `WDSL` atau *bag-level loss*) dan gunakan target lunak/kontinu, bukan *hard pseudo-label* murni yang mudah berosilasi atau kolaps.
- **Kontrol overlap pada RQ3 (`PROPOSED`)**: Saat memvariasikan *stride/overlap* candidate chunks (mis. 0% vs 50% overlap pada chunk 3 s), pantau tidak hanya biaya komputasi tetapi juga redundansi/homogenitas antar-chunk yang dapat melemahkan diskriminasi attention MIL.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-mao-36-01` | `CLM-SER-36-01` | 1 | Section I | "To supervisely train an emotion segment model, the most common way is to assign the utterance-level label to each segment [4, 8-10]. Such labeling practice, however, may introduce noisy (incorrect) labels, since emotional information are not uniformly distributed over all positions of an utterance [4, 7, 12]." | `author statement` |
| `ev-mao-36-02` | `CLM-SER-36-02` | 2 | Section I | "SER systems designed to output one hard label for each speech utterance (or segment) may perform poorly if the target expression cannot be well captured by a single emotion label [6]. A natural solution to the above problem is to perform soft labeling, which characterizes expressions as complex mixtures of possible emotions, rather than one-hot hard assignments." | `author statement` |
| `ev-mao-36-03` | `CLM-SER-36-03` | 4 | Section IV.B | "We train the first network Cθ0 using conventional cross-entropy loss. We train each of the subsequent network Cθt for t ≥ 1 by minimizing the KL-divergence between its output q(θt, xi) and the updated labels g(q(θt-1, xi)) from the backbone DCNN Cθt-1 for t ≥ 1 in the previous iteration." | `author statement` |
| `ev-mao-36-04` | `CLM-SER-36-04` | 4 | Section IV.B | "The WDSL method uses a convex combination of original noisy labels, e. g., yi, and the model predictions to update training labels as follows: gWDSL (q(θt-1, xi)) = (1 - α) q(θt-1, xi) + α yi" | `author statement` |
| `ev-mao-36-05` | `CLM-SER-36-05` | 7 | Section VIII.B | "As the self-learning process continues, we gradually lost useful information in the original noisy one-hot label, which encourages sharp 1-of-K (one-hot) code predictions. Finally, we arrived at a trivial global optimal solution for Eq. (7), where a backbone model always makes predictions to be near a uniform distribution." | `author statement` |
| `ev-mao-36-06` | `CLM-SER-36-06` | 7 | Section VIII.C | "self-training proceeds, the emotion prediction contour across the utterance oscillated in an increasingly strong manner." | `author statement` |
| `ev-mao-36-07` | `CLM-SER-36-07` | 6 | Section VIII.A | "The segment-level predictions are generated using 10-fold stratified cross-validation to ensure that the segment-level predictions are out-of-sample. Furthermore, the fold split is done at the utterance level and not at the segment level." | `author statement` |
| `ev-mao-36-08` | `CLM-SER-36-08` | 10 | Section VIII.F | "DSL-HDL consistently outperformed the static-based DSL-GSL method, indicating that labels should be defined at the segment-level rather than being identical across the whole utterance, which partly justified our motivation for this work." | `author statement` |
| `ev-mao-36-09` | `CLM-SER-36-09` | 10 | Section VIII.F | "Indeed, a smaller hop length (equivalent to larger overlapping) yields more segments for a given utterance, but it also results in more severe homogeneity among segments for training. This trade-off is more difficult for smaller datasets." | `author statement` |
| `ev-mao-36-10` | `CLM-SER-36-10` | 10 | Section VIII.E | "When α = 0.2, the model jointly trained using the original noisy label and the generated soft label achieved the best performance across all three databases." | `author statement` |
| `ev-mao-36-11` | `CLM-SER-36-11` | 5 | Section IV.C | "This step results in a feature vector with a dimension of 8×K for each utterance. With this collection of utterance-level feature vectors, we can train a second relatively simple classifier, i. e., random forest (RF) [39], to perform the utterance-level classification." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
