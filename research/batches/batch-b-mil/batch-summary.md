# Batch B Summary: MIL Foundation & Train/Inference Contract (`03`, `34`, `35`, `36`)

> **Status Batch**: `PARTIAL` secara assignment global (4/4 artikel inti `03`, `34`, `35`, `36` berstatus `COMPLETE`; manifest tambahan 02B `research/parallel-review-assignment.md` belum tersedia lokal sehingga berstatus `BLOCKED`, lihat [completion-report.md](completion-report.md)).
> **Disiplin Status**: Seluruh desain kontrak matematis, opsi pilot, dan daftar uji di bawah berstatus `PROPOSED` (belum diuji dan belum disahkan pembimbing). Dokumen ini **tidak** mengubah dokumen kanonis (`system-pipeline.md`, `methodology.md`, `research-gap.md`, `evidence-matrix.md`).

---

## 1. Tabel Perbandingan per Paper (`03`, `34`, `35`, `36`)

| Article ID & Paper | Supervision | Encoder | Pooling | Attention | Selection Position | Loss | Train/Inference Behavior | Data Split | Metrik | Implikasi terhadap Selector (`B5`) |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`03`** Ilse, Tomczak & Welling (2018) | Bag-level biner ($Y \in \{0,1\}$); label instance $y_k$ tidak diketahui (`ev-ilse-03-01`) | FC / LeNet5 / CNN histopatologi $h_k = f_\psi(x_k) \in \mathbb{R}^M$ | Trainable weighted average $z = \sum_k a_k h_k$, $\sum_k a_k = 1$ (`ev-ilse-03-05`) | Skalar 2-lapis $\tanh$ (Eq. 8) dan *Gated Attention* $\tanh \odot \operatorname{sigm}$ (Eq. 9; `ev-ilse-03-06`) | Pasca-encoder $f_\psi$ (soft pooling seluruh $K$ instance; tidak ada pruning keras) | Bernoulli log-likelihood biner (`ev-ilse-03-03`) | Identik train & inference: **soft attention** pada 100% instance; tidak ada *hard top-K* | 10-fold CV x 5 rep (klasik & histopatologi); fixed split 1.000 test bags (`MNIST-BAGS`) | Accuracy, Precision, Recall, F-score, AUC (+/- SEM) | Fondasi matematis utama *scalar embedding-level attention MIL*; perlu adaptasi eksplisit ke multiclass CE, *padding mask*, dan uji transfer *hard top-K* ke backbone berbeda |
| **`34`** Mao, Ching & Lee (2019) | Klaim MIL *instance space*, tetapi pelatihan DNN memakai **SIL** (pewarisan label utterance ke setiap segmen; `ev-mao-34-02`, `ev-mao-34-03`) | `SegMLP` (384 fitur IS09) & `SegCNN` (64-bin log-Mel $64 \times 32$, segmen 335 ms, shift 30 ms; `ev-mao-34-05`, `ev-mao-34-07`) | Statistik distribusi probabilitas segmen $14 \times K$ (mean, P1, P99, Q1-Q3, 8 threshold; `ev-mao-34-06`) -> ELM / RF / SVM | Tidak ada | Tidak ada seleksi segmen (100% segmen diproses; `ev-mao-34-09`) | `Not reported` secara tertulis (implisit softmax CE pada DNN) | Identik train & inference: 100% segmen melewati DNN, lalu statistik $14 \times K$ ke ELM/RF/SVM | CASIA: 5-fold SD & 4-fold LOSO SI; IEMOCAP (5.347 utt., 4 kelas): dilaporkan "10-fold leave-two-speaker-out" + 2nd CV | WA [%] (CASIA); UA & WA [%] (IEMOCAP) | Bukti awal heterogenitas segmen SER (`ev-mao-34-04`), sekaligus anti-pola SIL dan peringatan bahwa `SegCNN` (log-Mel) > `SegMLP` (manual IS09) (`ev-mao-34-08`) |
| **`35`** Mao et al. (2020) (`arXiv:2008.06667v1`) | 2-tahap: Tahap 1 **SIL** (label utterance diwariskan ke tiap segmen CNN; `ev-mao-35-03`); Tahap 2 bag-level pada *segment embeddings* | Tahap 1: `SegCNN` (64-bin log-Mel, 335 ms, shift 60 ms) -> penultimate $M=64$; Tahap 2: 2x FC ($H=120$) | Weighted sum keputusan (`D-Single/Multi-Att`) atau fitur (`Feature-Att`) vs baseline `MAX`/`AVG`/`MP`/`AP` | Vektor per kelas $w(h) \in [0,1]^K$ (Softmax) atau per dimensi $v(h) \in [0,1]^D$ (Sigmoid; `ev-mao-35-04`, `ev-mao-35-08`) | **Pasca-CNN**: semua segmen (hingga batas 2.07 s / 4.55 s) diproses CNN sebelum attention; tidak ada pruning (`ev-mao-35-05`, `ev-mao-35-09`) | `Not reported` secara tertulis (output layer Sigmoid; Adam LR 0.001) | Identik train & inference: **soft attention** pasca-CNN pada panjang tetap (dipotong di rata-rata durasi & zero-padded tanpa mask) | CASIA: 10-fold CV (SD); IEMOCAP (5.531 utt., happy+excited): 5-fold LOSO SI + 2nd CV | UA [%] & confusion matrix | Bukti SER bahwa attention > max/mean pooling pada IEMOCAP (`66.74%` vs `62.74%`), tetapi *truncate-at-mean* (`4.55 s`) + *unmasked zero-padding* + vektor attention bukan skalar adalah anti-pola bagi selector `B5` |
| **`36`** Mao, Ching & Lee (2022; `arXiv:2103.16456v1`) | *Learning with noisy labels*: inisialisasi SIL lalu pembaruan **pseudo-label** iteratif (`BDSL`, `WDSL`, `GSL`, `DHL/HDL`; `ev-mao-36-01`, `ev-mao-36-04`) | DCNN visi (`VGG19`, `DenseNet22`, `MobileNetV2`, `EfficientNet-B0`) pada 64-bin log-Mel (335 ms, hop 30 ms CASIA / 10 ms Emo-DB & SAVEE) | Statistik $8 \times K$ (mean, P1, P99, Q1-Q3, 2 threshold $\beta \in \{0.2, 0.3\}$; `ev-mao-36-11`) -> Random Forest | Tidak ada | Tidak ada seleksi segmen (100% segmen diproses DCNN saat deployment; biaya training justru berlipat) | Iter 0: CE; Iter $t \ge 1$: KL-divergence / CE terhadap target terbarui (Eq. 4-13; `ev-mao-36-03`) | Training: re-training DCNN penuh dari inisialisasi acak; Inference: 100% segmen ke $C_{\theta^T}$ -> RF | 10-fold stratified CV **tingkat utterance** (speaker-dependent!) pada CASIA, Emo-DB, SAVEE + 2nd CV RF (`ev-mao-36-07`) | WA [%], UA [%], akurasi per kelas | Peringatan kritis: label warisan = noisy (`ev-mao-36-01`), emosi tidak murni (`ev-mao-36-02`), self-training tanpa jangkar kolaps seragam (`ev-mao-36-05`), hard pseudo-label berosilasi (`ev-mao-36-06`), overlap terlalu rapat merusak generalisasi (`ev-mao-36-09`) |

---

## 2. Sintesis Tematik & Jawaban atas Pertanyaan Spesifik Batch B

### 2.1 Definisi Bag/Instance, Asumsi MIL Multiclass SER, Formulasi, Masking & Normalisasi

1. **Pergeseran dari Asumsi MIL Biner Klasik ke Multiclass SER**:
   - Pada Ilse et al. (2018), MIL dirumuskan secara ketat sebagai klasifikasi **biner** ($Y \in \{0, 1\}$, `ev-ilse-03-01`, `ev-ilse-03-03`) dengan asumsi standar $Y = \max_k \{y_k\}$ dan instance yang tidak memiliki urutan maupun ketergantungan (*neither dependency nor ordering*). Penulis secara eksplisit mengakui bahwa **multiclass MIL** dan **ketergantungan antar-instance** belum ditangani dan lebih menantang (`ev-ilse-03-09`).
   - Pada SER (`34`, `35`, `36`), satu utterance adalah satu bag dan potongan segmen audio adalah instances (`ev-mao-34-02`). Berbeda dari MIL biner "minimal satu instance positif", ketiga paper Mao menunjukkan bahwa dalam satu utterance emosional: (a) probabilitas kelas berubah-ubah sepanjang waktu, (b) banyak segmen dapat mendukung emosi utterance namun ada pula segmen netral/hening atau menyerupai emosi lain (`ev-mao-34-04`, `ev-mao-35-01`), dan (c) ekspresi manusia sering bersifat **tidak murni (*impure*)** alias campuran lebih dari satu emosi (`ev-mao-36-02`).
   - **Implikasi asumsi (`Analytical inference`)**: Kita **tidak boleh** mengasumsikan setiap bag SER hanya memiliki tepat satu chunk emosional, maupun bahwa setiap bag non-target bebas dari petunjuk emosional. Untuk SER multiclass dengan $C$ kelas, pendekatan *embedding-level attention MIL* (`ev-ilse-03-04`) dipadukan dengan *categorical cross-entropy* (bukan *max* biner) menafsirkan bobot $a_i$ sebagai **kontribusi relatif terhadap representasi bag diskriminatif** untuk $C$ kelas, bukan indikator biner keberadaan satu objek tunggal.

2. **Perbandingan Formulasi Encoder, Attention Pooling, Gated Attention, Loss, Masking & Normalisasi**:
   - **Instance encoder**: Ilse (`03`) memetakan $x_k \mapsto h_k = f_\psi(x_k) \in \mathbb{R}^M$ melalui MLP/CNN. Mao (`34`, `35`) menggunakan `SegMLP` (IS09 384 fitur) atau `SegCNN` (log-Mel $64 \times 32$), sementara Mao (`36`) menggunakan DCNN visi (hingga `EfficientNet-B0`).
   - **Attention vs Gated Attention (Ilse `03`)**:
     - *Standard attention* (Eq. 8): $a_k = \operatorname{softmax}_k(w^\top \tanh(V h_k^\top))$, menjamin $\sum_k a_k = 1$ agar invarian terhadap panjang bag (`ev-ilse-03-05`).
     - *Gated attention* (Eq. 9): $a_k = \operatorname{softmax}_k(w^\top (\tanh(V h_k^\top) \odot \operatorname{sigm}(U h_k^\top)))$, ditambahkan untuk mengatasi sifat kuasi-linear $\tanh(x)$ pada $x \in [-1, 1]$ (`ev-ilse-03-06`). Secara empiris unggul tipis di `BREAST CANCER` dan setara di `COLON CANCER` (`ev-ilse-03-10`).
   - **Attention Vektor vs Skalar (Mao `35` vs Ilse `03`)**:
     - Mao (`35`) memakai bobot attention **berbentuk vektor** per kelas $w(h) \in [0,1]^K$ (`D-Single-Att`, normalisasi Softmax antar-segmen) atau per dimensi $v(h) \in [0,1]^D$ (`Feature-Att`, normalisasi Sigmoid dibagi jumlah antar-segmen, `ev-mao-35-04`, `ev-mao-35-08`).
     - Meskipun `Feature-Att` memberi kapasitas ekspresif lebih besar saat *soft pooling* pasca-encoder, untuk **seleksi hard top-K pra-backbone** kita memerlukan **satu skor peringkat skalar** $a_i$ per chunk. Oleh karena itu, formulasi skalar Ilse (`03`, Eq. 8/9) jauh lebih natural sebagai dasar selector `B5` (`PROPOSED`).
   - **Objective / Loss**: Ilse (`03`) secara eksplisit memakai *Bernoulli log-likelihood* (`ev-ilse-03-03`); Mao (`34`, `35`) tidak menyatakan fungsi loss secara eksplisit (`Not reported`); Mao (`36`) memakai cross-entropy (iter 0) lalu KL-divergence yang direduksi menjadi soft cross-entropy (iter $t \ge 1$, `ev-mao-36-03`, `ev-mao-36-04`).
   - **Masking padding & normalisasi**: Ilse (`03`) tidak melaporkan batching ber-padding. Mao (`35`) memotong utterance di durasi rata-rata korpus (`2.07 s` CASIA, `4.55 s` IEMOCAP) dan melakukan *zero-padding* **tanpa masking** (`ev-mao-35-05`), yang secara matematis membocorkan bobot non-nol ke segmen padding. Untuk `B5` (`PROPOSED`), **masking pra-softmax ($-\infty$ pada padding)** adalah syarat wajib.

---

### 2.2 Fitur Ringan Pra-`Emotion2Vec+ Large` vs Embedding Pasca-Encoder & Mekanisme Belajar Mao

1. **Perbedaan Fundamental Posisi Encoder**:
   - Pada keempat paper Batch B (`03`, `34`, `35`, `36`), seluruh fitur/embedding diekstrak dari **100% instance** menggunakan encoder yang sama yang melakukan prediksi akhir; **tidak ada satu pun paper Batch B** yang melatih selector ringan pada fitur akustik terpisah lalu mentransfer rankingnya ke backbone besar *frozen* yang berbeda (`Emotion2Vec+ Large`).
   - Mao (`34`) membuktikan bahwa pada klasifier segmen tunggal, `SegCNN` (64-bin log-Mel) mengungguli `SegMLP` (fitur manual IS09 384-dim) secara konsisten (+2,8 pp UA di IEMOCAP; `ev-mao-34-08`). Mao (`35`) juga berkonjektur bahwa *learned segment embeddings* dari CNN lebih terkait tugas daripada fitur mentah MFCC/energi/pitch (`ev-mao-35-02`).
   - **Implikasi kritis (`Analytical inference`)**: Ada risiko nyata terjadinya **representation & ranking mismatch**: fitur akustik ringan (`MFCC, F0, RMS, ZCR`) memiliki kapasitas representasi lebih sempit daripada encoder SSL ~300M parameter (`Emotion2Vec+ Large`), sehingga segmen yang paling mudah memisahkan kelas bagi head MIL ringan $g_\phi$ belum tentu merupakan segmen yang paling informatif bagi representasi kontekstual `Emotion2Vec+ Large`. Hal ini **wajib** diuji secara empiris pada pilot, bukan diasumsikan otomatis berhasil.

2. **Bagaimana Mao Mempelajari Representasi Segmen, Self-Learning, dan Validasi Weak Supervision**:
   - Mao (`34`, `35`) tidak memecahkan masalah weak supervision saat melatih encoder segmen: keduanya memakai **SIL** (propagasi label utterance ke semua segmen, `ev-mao-34-03`, `ev-mao-35-03`) dan sama-sama mengakui di Kesimpulan bahwa pemakaian semua segmen secara naif adalah keterbatasan utama (`ev-mao-34-09`, `ev-mao-35-09`).
   - Mao (`36`) secara eksplisit mengganti SIL naif dengan *Deep Self-Learning* (`DSL`): memperlakukan label warisan sebagai *noisy labels* (`ev-mao-36-01`) lalu mengoreksinya secara iteratif. Temuan kunci yang terverifikasi:
     - Pembaruan label murni dari prediksi model (`BDSL`, `GSL`) mengalami **collapse ke distribusi seragam** pada iterasi ke-2 (`ev-mao-36-05`).
     - Pembaruan label keras (`DHL/HDL`) memicu **osilasi kontur** antar-segmen (`ev-mao-36-06`).
     - Kombinasi konveks lunak dengan jangkar label awal (`WDSL`, $\alpha = 0.2$) paling stabil dan akurat (`ev-mao-36-04`, `ev-mao-36-10`).
     - Namun, validasi weak supervision di ketiga paper Mao hanya bersifat **tidak langsung** (via akurasi klasifikasi utterance akhir; tanpa anotasi ground truth segmen), dan pada `36` masih menggunakan split **speaker-dependent** (`ev-mao-36-07`).

---

### 2.3 Gap Soft Attention saat Training vs Hard Top-K saat Inference & Opsi Pilot (`PROPOSED`)

- **Akar Masalah (*Train-Inference Mismatch*)**:
  - Dalam Ilse (`03`), *attention* melatih $f_\psi$ dan $g_\phi$ lewat *soft weighted sum* $z = \sum_{i=1}^N a_i h_i$, di mana *attention* bertindak sebagai *gradient update filter* (`ev-ilse-03-08`) namun seluruh $N$ instance tetap berkontribusi parsial. Selain itu, Ilse menegaskan bahwa bobot attention hanyalah *proxy* skor instance, bukan klasifier instance langsung (`ev-ilse-03-07`).
  - Sebaliknya, demi penghematan CPU aktual pada `Emotion2Vec+ Large`, inferensi harus melakukan **hard top-K selection** (membuang $N - K$ chunk sebelum memanggil backbone). Akibatnya muncul dua kesenjangan sekaligus: (1) *soft-to-hard truncation gap* (distribusi bobot yang datar/menyebar kehilangan informasi besar saat dipotong keras pada $K$), dan (2) *cross-backbone transfer gap* (selector dilatih untuk meminimalkan loss head MIL ringan $g_\phi$, bukan loss `Emotion2Vec+ Large` frozen).

- **Opsi Implementasi untuk Tahap Pilot (Seluruhnya `PROPOSED`, belum tervalidasi)**:
  1. **Opsi 1 (Baseline Utama `B5-SoftTrain-HardInfer`, `PROPOSED`)**: Latih *lightweight attention-based MIL* (varian standar Eq. 8 dan gated Eq. 9) menggunakan *soft attention pooling* + *multiclass cross-entropy* pada fitur akustik ringan, lalu terapkan *hard top-K* saat inferensi sebelum `Emotion2Vec+ Large`.
     - *Dukungan literatur Batch B*: Formulasi *soft attention* & *gated attention* didukung langsung oleh Ilse (`03`); *hard top-K* dan transfer lintas-backbone **belum** didukung oleh Batch B (`PROPOSED`).
  2. **Opsi 2 (Eksplorasi Opsional `B5-BudgetAware / Sparsity-Regularized / Distilled`, `PROPOSED`)**:
     - *Varian 2a (Sparsity / Temperature / Straight-Through Top-K)*: Menambahkan regularisasi entropi rendah pada $a_i$, suhu softmax $\tau < 1$, atau *straight-through top-K estimator* saat training agar distribusi $a_i$ lebih tajam sesuai budget $K$. **Catatan kejujuran**: Tidak didukung langsung oleh `03`, `34`, `35`, `36` (`PROPOSED`, butuh rujukan di luar Batch B jika diadopsi).
     - *Varian 2b (Teacher-Anchored Soft Distillation)*: Menyelaraskan skor selector dengan sinyal utilitas dari teacher `Emotion2Vec+ Large` frozen (hanya pada *train split*), menggunakan target lunak dengan jangkar loss bag asli (mengambil pelajaran anti-collapse dari `WDSL` `ev-mao-36-04`, `ev-mao-36-05`, bukan hard pseudo-label yang berosilasi `ev-mao-36-06`). **Status**: `PROPOSED`.
  3. **Opsi 3 (Pembanding `B6` Ablation-Guided LOO Regressor Train-Only, `PROPOSED`)**: Melatih regressor ringan pada fitur akustik yang sama dengan target *leave-one-segment-out* (LOO) dari `Emotion2Vec+ Large` frozen khusus pada *train split* (`methodology.md` Section 1.4). Berfungsi sebagai pembanding diagnostik langsung untuk mengukur seberapa besar *cross-backbone transfer gap* dari `B5` dibanding selector yang melihat langsung sinyal teacher saat training. **Status**: `PROPOSED` (belum ada dukungan langsung di Batch B).

---

### 2.4 Analisis Mekanika Hard Top-K & Aturan Deployment (`PROPOSED`)

| Aspek Desain | Risiko jika Diabaikan | Ketentuan Kandidat (`PROPOSED`) |
| :--- | :--- | :--- |
| **Basis Budget: Jumlah Chunk $K$ vs Durasi Aktual** | Jika utterance pendek vs panjang disamakan secara naif, $K$ tetap tidak proporsional (100% pada audio pendek, 10% pada audio panjang); sebaliknya rasio $\rho \in (0, 1]$ tanpa batas bawah bisa menghasilkan $K = 0$. | Dukung dua mode terdefinisi eksplisit: budget absolut $K_{\text{abs}} \in \mathbb{Z}_{\ge 1}$ dan budget rasio $\rho \in (0, 1]$ dengan $K = \max(1, \min(N, \lceil \rho N \rceil))$ (atau `round` yang dikunci sebelum test). Wajib laporkan keduanya: jumlah chunk terpilih $K$, total durasi input ke backbone (detik), dan durasi unik audio asli bila *overlap* $> 0$. |
| **Rounding $K$ & Bag Satu Instance ($N = 1$)** | Utterance lebih pendek dari durasi chunk (mis. $< 3\text{ s}$) menghasilkan $N = 1$; `floor` dapat menghasilkan $K = 0$ (crash / bag kosong), dan $N = 1$ membuat seleksi tidak memberi pengurangan komputasi. | Invarian mutlak: $1 \le K \le N$. Jika $N = 1$, *bypass* ranking (atau langsung pilih indeks $\{1\}$ dengan $a_1 = 1.0$) dan **wajib** catat persentase bag $N = 1$ per dataset serta evaluasi terstratifikasi untuk $N = 1$ vs $N \ge 2$. |
| **Tie Handling** | Skor $a_i$ identik (mis. dua chunk hening atau presisi float16) menyebabkan urutan non-deterministik antar-run atau antar-perangkat keras. | Gunakan *deterministic stable tie-breaker*: urutkan menurun berdasarkan $(a_i, -i)$ (indeks temporal lebih awal menang), atau nyatakan aturan deterministik tunggal yang identik lintas semua kondisi dan seed. |
| **Zero-Padding Masking** | Seperti terlihat pada anti-pola Mao (`35`, `ev-mao-35-05`), padding tanpa mask menerima bobot positif dan bahkan bisa masuk top-K pada bag pendek. | Terapkan masker validitas biner $m_i \in \{0, 1\}$: set logit attention $e_i \leftarrow -\infty$ ketika $m_i = 0$ **sebelum** softmax dan **sebelum** operasi `topK`, sehingga $a_i = 0$ eksak dan chunk padding mustahil terpilih. |
| **Urutan Temporal & Seleksi Non-Kontigu** | `topK` mengembalikan indeks terurut berdasarkan skor $a_i$ (bukan urutan waktu), sedangkan beberapa agregator atau analisis prosodi sensitif urutan; selain itu seleksi non-kontigu memutus kontinuitas sinyal jika chunk disambung mentah menjadi satu gelombang audio. | Setelah memilih himpunan indeks $S = \operatorname{TopK}(\{a_i\}_{i=1}^N, K)$ ($|S| = K$), urutkan kembali indeks secara kronologis $i_1 < i_2 < \dots < i_K$. **Kirim setiap chunk terpilih secara terpisah ke `Emotion2Vec+ Large` frozen** (batch $K$ chunk terpisah, bukan *waveform concatenation* yang menciptakan artefak diskontinuitas batas), lalu agregasikan representasi/prediksinya dengan protokol yang identik dengan `B1`. |
| **Kontrak Pemanggilan Backbone saat Deployment** | Memanggil `Emotion2Vec+ Large` pada seluruh $N$ chunk sebelum seleksi membatalkan seluruh penghematan CPU. | Invarian deployment: `Emotion2Vec+ Large` **hanya** menerima $\{w_i : i \in S\}$ ($|S| = K \le N$). Verifikasi otomatis melalui *call counter* bahwa `backbone_chunks_processed == K` untuk setiap utterance pada kondisi `B2`–`B6`. |
| **Larangan Propagasi Label Naif** | Mao (`34`, `35`, `36`) membuktikan pewarisan label utterance ke segmen menimbulkan *label noise* (`ev-mao-36-01`) dan `HDL` memicu osilasi (`ev-mao-36-06`). | Dilarang keras membuat label ground-truth per chunk dari label utterance $y$. Pelatihan `B5` hanya menggunakan loss tingkat bag $\mathcal{L}(\hat{p}(X), y)$. |

---

## 3. Kandidat Kontrak Matematis Selector MIL (`PROPOSED`)

> Kontrak ini bersifat **kandidat (`PROPOSED`)** untuk tahap pilot dan **tidak** mengubah spesifikasi kanonis di `research/system-pipeline.md` maupun `research/methodology.md`.

### 3.1 Notasi & Dimensi

- **Bag (Utterance)**: Satu utterance audio $u$ dipecah oleh pembangkit *candidate chunks* menjadi $N \ge 1$ chunk valid $\{c_1, \dots, c_N\}$. Dalam mini-batch dengan panjang padding $N_{\max} \ge N$, definisikan masker biner $m_i = 1$ untuk $1 \le i \le N$ dan $m_i = 0$ untuk $N < i \le N_{\max}$.
- **Fitur Akustik Ringan**: $x_i \in \mathbb{R}^{d_x}$ adalah vektor fitur akustik ringan untuk chunk ke-$i$ (diekstrak tanpa `Emotion2Vec+ Large`, distandardisasi hanya memakai statistik *train split*). Untuk padding ($m_i = 0$), $x_i = \mathbf{0}$.
- **Bag Label**: $y \in \{1, \dots, C\}$ adalah label kelas emosi tingkat utterance (multiclass, $C$ kelas sesuai dataset). Tidak ada label ground-truth per chunk $y_i$.
- **Instance Encoder Ringan ($f_\psi$)**: MLP ringan (mis. 1-2 blok Linear + LayerNorm/BatchNorm + aktivasi + Dropout) yang memetakan setiap chunk secara independen:
  $$h_i = f_\psi(x_i) \in \mathbb{R}^{M}, \quad i = 1, \dots, N_{\max}$$

### 3.2 Masked Attention Pooling (Adaptasi Multiclass dari Ilse et al., 2018)

- **Varian A: Standard Attention (adaptasi Eq. 8 Ilse `03`)**:
  $$e_i = w^\top \tanh(V h_i + b_v), \quad V \in \mathbb{R}^{L \times M},\; w \in \mathbb{R}^{L}$$
- **Varian B: Gated Attention (adaptasi Eq. 9 Ilse `03`)**:
  $$e_i = w^\top \Big(\tanh(V h_i + b_v) \odot \sigma(U h_i + b_u)\Big), \quad U \in \mathbb{R}^{L \times M}$$
- **Masked Softmax Normalization (menjamin invarian panjang bag & bebas bocor padding)**:
  $$\tilde{e}_i = \begin{cases} e_i / \tau, & \text{jika } m_i = 1 \\ -\infty, & \text{jika } m_i = 0 \end{cases}, \qquad a_i = \frac{\exp(\tilde{e}_i)}{\sum_{j=1}^{N_{\max}} \exp(\tilde{e}_j)}$$
  dengan suhu default $\tau = 1$ (opsional diuji $\tau \in (0, 1]$ pada pilot). Invarian: $a_i \in [0, 1]$, $a_i = 0$ untuk semua $m_i = 0$, dan $\sum_{i=1}^{N} a_i = 1$.

### 3.3 Kontrak Fase Training vs Fase Inference

- **Fase Training (`B5`, *Weakly Supervised Soft Attention MIL*)**:
  1. Representasi bag (soft pooling): $z = \sum_{i=1}^{N_{\max}} a_i h_i = \sum_{i=1}^{N} a_i h_i \in \mathbb{R}^{M}$.
  2. Klasifier bag sementara: $\hat{p} = \operatorname{softmax}(g_\phi(z)) \in \Delta^{C-1}$.
  3. Fungsi loss tingkat bag: *Multiclass Cross-Entropy* (dengan bobot kelas opsional terkalibrasi *train split* jika *imbalanced*):
     $$\mathcal{L}_{\text{MIL}}(\psi, V, U, w, \phi) = -\log \hat{p}_y + \lambda_{\text{reg}} \Omega(\psi, V, U, w, \phi)$$
     *(Catatan: `Emotion2Vec+ Large` **tidak** dipanggil selama training `B5`.)*
- **Fase Inference / Deployment (`B5`, *Hard Top-K Pre-Backbone Selection*)**:
  1. Ekstrak $x_i$ untuk $i = 1, \dots, N$, hitung $h_i = f_\psi(x_i)$ dan skor $a_i$ (dengan masker $m_i$).
  2. Tentukan budget aktual $K \in \{1, \dots, N\}$ (dari $K_{\text{abs}}$ atau $\lceil \rho N \rceil$, diklip ke $[1, N]$).
  3. Pilih himpunan indeks top-$K$ secara deterministik (tie-breaker indeks terkecil):
     $$S = \operatorname{TopK}_{\text{det}}\big(\{(a_i, -i)\}_{i=1}^{N},\; K\big), \quad |S| = K, \quad S_{\text{ord}} = \operatorname{sort}_{\text{asc}}(S)$$
  4. Panggil `Emotion2Vec+ Large` **frozen hanya pada subset terpilih**:
     $$E_i = \operatorname{Emotion2Vec}_{\text{frozen}}(c_i), \quad \forall i \in S_{\text{ord}}$$
  5. Agregasikan $\{E_i\}_{i \in S_{\text{ord}}}$ (menggunakan protokol agregasi/classifier yang **identik** dengan `B1`–`B4`, mis. mean pooling embedding + linear/MLP head terlatih pada *train split*; opsi bobot ulang $\tilde{a}_i = a_i / \sum_{j \in S} a_j$ dicatat terpisah sebagai ablasi agar tidak mengacaukan perbandingan `B1`–`B5`).

---

## 4. Rencana Uji Pilot & Matriks Failure Modes (`PROPOSED`)

### 4.1 Daftar Uji Pilot Wajib (`PROPOSED`)

1. **Uji Transfer Ranking ke `Emotion2Vec+ Large` Frozen**:
   - Bandingkan performa downstream (`Macro F1`, `UAR`) pada `B5` (top-$K$ berdasarkan $a_i$), `B5-bottom-K` (kontrol negatif: pilih $K$ chunk dengan $a_i$ **terendah**), `B2` (random top-$K$, multi-seed), `B3` (RMS energy top-$K$), dan `B1` (all chunks).
   - *Kriteria keberhasilan diagnostik*: `B5 (top-K) > B2 (random) > B5 (bottom-K)` pada budget setara. Jika `B5 (top-K) <= B5 (bottom-K)` atau `<= B2`, terjadi kegagalan transfer ranking.
   - Uji korelasi peringkat (Spearman $\rho$ / NDCG@$K$) antara skor $a_i$ dari `B5` dan skor utilitas LOO dari `Emotion2Vec+ Large` frozen (`B6`) khusus pada *validation fold*.
2. **Uji Ablasi Arsitektur & Train-Inference Gap**:
   - Bandingkan *Standard Attention* (Eq. 8) vs *Gated Attention* (Eq. 9).
   - Ukur *soft-vs-hard gap* pada head MIL internal ($g_\phi$ dengan soft pooling vs hard top-$K$) secara terpisah dari *cross-backbone gap* (downstream `Emotion2Vec+ Large`).
   - Bandingkan fitur akustik ringan manual (MFCC/F0/RMS/ZCR) vs encoder log-Mel super-ringan (menguji peringatan `SegCNN > SegMLP` dari Mao `34` sambil memantau `feature_ms + selector_ms`).
3. **Budget Sweep & Sensitivitas Chunking (RQ3)**:
   - Sapuan rasio budget $\rho \in \{0.25, 0.50, 0.75, 1.00\}$ (dan/atau $K \in \{1, 2, 3\}$) disertai kurva Pareto `Macro F1 / UAR` vs `end-to-end latency (p50/p95)` dan `RTF` pada CPU target.
   - Stratifikasi wajib berdasarkan panjang utterance ($N = 1$ vs $N \in \{2, 3\}$ vs $N \ge 4$) serta uji *overlap* (0% vs 50%) untuk mengecek efek homogenitas Mao (`36`, `ev-mao-36-09`).
4. **Audit Kelas Low-Arousal (`sadness`, `neutral`)**:
   - Laporkan *per-class recall*, *F1*, dan *confusion matrix* untuk kelas low-arousal vs high-arousal (`anger`, `happy/excited`).
   - Audit apakah distribusi $a_i$ pada kelas `neutral`/`sadness` kolaps ke seragam atau justru menyamai bias energi (`B3`) yang memilih segmen berenergi tinggi secara keliru.

### 4.2 Matriks Failure Modes & Diagnostik

| Failure Mode | Indikator Terukur di Pilot | Penyebab Mekanistik | Mitigasi Kandidat (`PROPOSED`) |
| :--- | :--- | :--- | :--- |
| **Attention Collapse ke Uniform (Mean Pooling)** | Entropi $H(a) \approx \log N$; `B5` setara `B2` (random) dan `top-K` $\approx$ `bottom-K`. | Di multiclass SER, bobot merata cukup baik bagi head $g_\phi$ tanpa harus selektif; atau overlap terlalu besar sehingga chunk hampir identik (`ev-mao-36-09`). | Uji *gated attention*, kurangi overlap, uji suhu $\tau < 1$ atau regularisasi entropi ringan (validasi pada *val fold*). |
| **Cross-Backbone Ranking Mismatch** | `B5` akurat pada head internal $g_\phi$, tetapi turun tajam saat masuk `Emotion2Vec+ Large` dibanding `B2` atau `B6`. | Fitur akustik ringan memisahkan kelas memakai petunjuk berbeda dari fitur SSL `Emotion2Vec+ Large`. | Diagnosa lewat korelasi dengan `B6` (LOO teacher); pertimbangkan perbaikan set fitur ringan atau opsi distilasi lunak berjangkar (`PROPOSED`). |
| **Energy / High-Arousal Bias** | Recall `anger`/`happy` bertahan tetapi recall `sadness`/`neutral` jatuh tajam, meniru profil kegagalan `B3`. | Selector terlalu mengandalkan RMS energy / F0 tinggi karena sinyal mudah memisahkan kelas high-arousal. | Normalisasi fitur per-utterance atau *class-balanced bag loss*, evaluasi wajib memakai `UAR` & *per-class recall*. |
| **Single-Instance Dominance ($N = 1$)** | Sebagian besar dataset (mis. Emo-DB/CREMA-D dengan chunk 3 s) memiliki $N = 1$, sehingga *segment reduction rate* mendekati 0%. | Durasi chunk 3 s terlalu panjang dibanding distribusi durasi korpus. | Audit distribusi durasi sebelum kunci chunk (Batch dataset); uji durasi chunk lebih pendek (mis. 1.0-2.0 s) di RQ3. |
| **Overhead Selector > Penghematan Backbone** | `feature_ms + selector_ms` melampaui penurunan `backbone_ms` pada utterance pendek-sedang. | Ekstraksi fitur (mis. openSMILE/pitch lambat) terlalu berat di CPU 2 vCPU. | Profil waktu 5 tahap secara terpisah; ganti ekstraktor ke operasi NumPy/torchaudio vektorisasi cepat. |
| **Padding Leakage** | Bobot $a_i > 0$ pada indeks padding $i > N$ atau chunk kosong terpilih di top-$K$. | Bug implementasi mask (menyerupai anti-pola Mao `35`). | Unit test otomatis asserting $\sum_{i > N} a_i = 0$ dan $\max(S) \le N$ pada seluruh batch. |
