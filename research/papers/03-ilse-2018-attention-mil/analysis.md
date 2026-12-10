# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Penulis menargetkan masalah *Multiple Instance Learning* (MIL) biner di mana satu label kelas $Y \in \{0, 1\}$ diberikan hanya pada tingkat bag $X = \{x_1, \dots, x_K\}$, sedangkan label instance $y_1, \dots, y_K$ tidak diketahui saat pelatihan. Tujuannya adalah membangun operator MIL *pooling* berbasis jaringan saraf yang: (1) *permutation-invariant* dan fleksibel (dapat dilatih *end-to-end* dengan *backpropagation*), (2) mencapai akurasi klasifikasi bag setara atau lebih baik dari metode MIL terbaik (berbasis pendekatan *embedding-level*), sekaligus (3) mampu mengidentifikasi *key instances* (ROI) melalui bobot *attention*.

## Methodology & Experimental Setup

- **Formulasi MIL & Asumsi (Author statement, PDF p. 2-3)**:
  - Bag $X = \{x_1, \dots, x_K\}$ berisi instance tanpa urutan dan tanpa ketergantungan (*"neither dependency nor ordering among each other"*), dengan jumlah instance $K$ dapat bervariasi antar-bag.
  - Asumsi standar MIL biner: $Y = 0$ jika dan hanya jika $\sum_k y_k = 0$, dan $Y = 1$ selainnya, atau $Y = \max_k \{y_k\}$ (Eq. 1-2, PDF p. 2).
  - Mengoptimalkan *max* langsung atas skor instance bermasalah karena *vanishing gradients* dan hanya cocok untuk *instance-level classifier* (PDF p. 2).
  - Model melatih probabilitas bag $\theta(X) \in [0, 1]$ dengan memaksimalkan *Bernoulli log-likelihood* dari label biner $Y$ (PDF p. 2).
  - Berdasarkan Theorem 1 (Zaheer et al., 2017) dan Theorem 2 (Qi et al., 2017), fungsi skor simetris didekomposisi menjadi: (i) transformasi instance $h_k = f_\psi(x_k) \in \mathbb{R}^M$ (pendekatan *embedding-level*) atau $[0,1]$ (*instance-level*), (ii) agregasi *permutation-invariant* $\sigma$, dan (iii) klasifier bag $g_\phi(\cdot)$ (PDF p. 2-3).
- **Attention-Based MIL Pooling & Gated Attention (Author statement, PDF p. 3-4)**:
  - Untuk bag embedding $H = \{h_1, \dots, h_K\}$ ($h_k \in \mathbb{R}^{1 \times M}$ dalam notasi $V h_k^\top$), representasi bag adalah rata-rata berbobot:
    $$z = \sum_{k=1}^{K} a_k h_k \quad \text{(Eq. 7, PDF p. 3)}$$
  - **Attention standar** (Eq. 8, PDF p. 3):
    $$a_k = \frac{\exp\{w^\top \tanh(V h_k^\top)\}}{\sum_{j=1}^{K} \exp\{w^\top \tanh(V h_j^\top)\}}, \quad w \in \mathbb{R}^{L \times 1},\; V \in \mathbb{R}^{L \times M}$$
    Bobot dinormalisasi via softmax agar $\sum_{k=1}^K a_k = 1$, sehingga invarian terhadap ukuran bag $K$. Non-linearitas $\tanh(\cdot)$ dipilih untuk menyertakan nilai negatif dan positif demi aliran gradien.
  - **Gated attention** (Eq. 9, PDF p. 4):
    $$a_k = \frac{\exp\{w^\top (\tanh(V h_k^\top) \odot \operatorname{sigm}(U h_k^\top))\}}{\sum_{j=1}^{K} \exp\{w^\top (\tanh(V h_j^\top) \odot \operatorname{sigm}(U h_j^\top))\}}, \quad U \in \mathbb{R}^{L \times M}$$
    Penambahan gerbang sigmoid mengatasi linearitas $\tanh(x)$ pada $x \in [-1, 1]$ agar relasi kompleks antar-instance dapat dipelajari.
- **Masking, Padding, dan Konfigurasi Pelatihan (Author statement / Unknown, PDF p. 5-7)**:
  - **Padding/masking**: `Not reported` secara eksplisit dalam teks utama (karena ukuran bag $K$ dapat bervariasi langsung per bag pada Eq. 7-9, kemungkinan diproses per bag tanpa batching ber-padding; detail implementasi batching di Appendix tidak tercakup dalam PDF 10 halaman).
  - Dimensi tersembunyi $L \in \{64, 128, 256\}$ dipilih lewat validation set dan hanya menghasilkan perubahan performa minor (PDF p. 5).
  - Inisialisasi bobot Glorot & Bengio (2010), bias diset nol; optimizer Adam pada `MNIST-BAGS` dan histopatologi; augmentasi data diterapkan pada kedua dataset histopatologi (PDF p. 5-7).
  - **Perilaku train vs inference**: Baik saat training maupun saat inference, seluruh $K$ instance dalam bag diproses melalui encoder $f_\psi$ dan digabungkan lewat *soft attention* (Eq. 7-9). Tidak ada pemangkasan keras (*hard top-K*) untuk menghemat komputasi encoder.

## Dataset / Domain / Sample Size

- **Domain**: Non-audio (aktivitas obat molekul, segmen citra hewan, citra digit sintetis, dan citra histopatologi medis).
- **Lima dataset MIL klasik (PDF p. 5)**: `MUSK1`, `MUSK2` (konformasi molekul obat), `FOX`, `TIGER`, `ELEPHANT` (segmen citra hewan) dengan fitur pra-komputasi (jumlah bag/instance detail dirujuk ke Appendix Section 6.3 yang tidak ada dalam PDF 10 halaman).
- **MNIST-BAGS (PDF p. 6)**: Bag berisi sejumlah acak citra grayscale $28 \times 28$ (rata-rata ukuran bag 10, 50, 100 dengan variansi 2, 10, 20); label positif jika bag memuat $\ge 1$ digit `'9'`. Jumlah bag latih divariasikan 50-500; evaluasi menggunakan 1.000 test bags tetap dari MNIST test set (split citra train/test terpisah).
- **BREAST CANCER (PDF p. 7)**: 58 citra H&E berlabel lemah ($896 \times 768$), dipotong menjadi patch $32 \times 32$ (672 patch per bag; patch dengan $\ge 75\%$ piksel putih dibuang).
- **COLON CANCER (PDF p. 7)**: 100 citra H&E, total 22.444 nuklei beranotasi (4 kelas nuklei), patch $27 \times 27$; label bag positif jika memuat $\ge 1$ nuklei kelas *epithelial*.

## Evaluation Metrics & Statistical Methods

- **Protokol evaluasi (PDF p. 5-6)**: 10-fold cross-validation dengan 5 repetisi untuk dataset MIL klasik dan histopatologi; split tetap train/test (1.000 test bags) untuk `MNIST-BAGS`.
- **Metrik**: Classification Accuracy, Precision, Recall, F-score, dan AUC (PDF p. 5).
- **Pelaporan ketidakpastian**: Rata-rata +/- *standard error of the mean* (SEM) lintas 5 repetisi (Tables 1-3, PDF p. 5, 8). Tidak ada uji hipotesis formal (*p-value* / *paired test*) maupun pengukuran *latency*/*throughput* CPU (hanya catatan kaki 3 di PDF p. 5 bahwa melatih satu `MI-SVM` pada histopatologi memakan waktu sekitar satu minggu).

## Key Findings (Author Statement Only)

- (PDF p. 5-6, Table 1): Pada lima dataset MIL klasik, `Attention` dan `Gated-Attention` sebanding dengan metode MIL klasik terbaik (mis. `MUSK1`: `0.892 +/- 0.040` dan `0.900 +/- 0.050` dibanding `miFV` `0.909 +/- 0.040`; `ELEPHANT`: `0.868 +/- 0.022` dan `0.857 +/- 0.027` dibanding `MI-Net with DS` `0.872 +/- 0.032`).
- (PDF p. 6-7, Figures 1-3): Pada `MNIST-BAGS`, pendekatan *attention-based deep MIL* unggul jauh pada rezim sampel kecil (50-150 bag latih dengan rata-rata 10 instance/bag atau 50-100 bag dengan rata-rata 50 instance/bag), dan model *embedding-based* lebih unggul dibanding *instance-based*.
- (PDF p. 7): Penulis menyatakan bahwa *attention* berfungsi sebagai *gradient update filter* saat *backpropagation*, sehingga instance berbobot tinggi berkontribusi lebih besar dalam melatih encoder instance.
- (PDF p. 7-8, Table 2): Pada `BREAST CANCER` (58 citra), `Gated-Attention` mencapai Accuracy `0.755 +/- 0.016`, Recall `0.731 +/- 0.042`, F-score `0.725 +/- 0.023`, AUC `0.799 +/- 0.020`, mengungguli `Attention` (Accuracy `0.745 +/- 0.018`, AUC `0.775 +/- 0.016`), `Embedding+mean` (`0.741 +/- 0.023`, AUC `0.796 +/- 0.012`), dan `Embedding+max` (`0.607 +/- 0.015`, AUC `0.650 +/- 0.013`).
- (PDF p. 7-8, Table 3): Pada `COLON CANCER` (100 citra), `Attention` (Accuracy `0.904 +/- 0.011`, F-score `0.901 +/- 0.011`, AUC `0.968 +/- 0.009`) dan `Gated-Attention` (Accuracy `0.898 +/- 0.020`, F-score `0.893 +/- 0.022`, AUC `0.968 +/- 0.010`) berperforma serupa dan mengungguli seluruh baseline *max*/*mean*.
- (PDF p. 7-8, Figures 4-5): Secara visual pada satu bag positif `MNIST-BAGS` dan satu citra `COLON CANCER`, bobot attention tinggi jatuh pada instance positif (digit `'9'` dan nuklei *epithelial*), sementara klasifier *instance-based* cenderung hanya memilih sebagian kecil patch positif.

## Explicit Limitations

Author statement:
- (PDF p. 4): Jaringan *attention* tidak menghasilkan skor probabilitas kelas instance seperti klasifier *instance-based*, melainkan hanya dapat dianggap sebagai *proxy*.
- (PDF p. 8, Section 5): Studi ini terbatas pada masalah **MIL biner**; penulis menyatakan secara eksplisit bahwa **multi-class MIL** lebih menarik dan menantang, dan meninggalkan *repulsion points* serta pemodelan ketergantungan antar-instance (*dependencies among instances within a bag*) untuk riset mendatang.

Analytical observation:
- **Tidak ada evaluasi kuantitatif lokalisasi instance**: Bukti kemampuan menemukan *key instances* hanya ditunjukkan lewat contoh kualitatif/visual (Figures 4-5), tanpa metrik kuantitatif instance-level (mis. IoU, precision@K, atau instance AUC) pada seluruh test set.
- **Tidak ada seleksi keras (hard top-K) maupun efisiensi inferensi**: Seluruh instance tetap melewati $f_\psi$ saat inferensi; tidak ada pengujian pengurangan komputasi, latensi, atau *transfer* skor attention ke model downstream yang berbeda.
- **Ketidaksesuaian asumsi i.i.d. terhadap audio SER**: Asumsi bahwa instance tidak memiliki urutan maupun ketergantungan tidak berlaku penuh pada sinyal ucapan emosional yang memiliki kontur prosodi lintas waktu.
- **Ketidaksesuaian asumsi biner `max` terhadap SER multiclass**: Di SER, tidak ada "kelas negatif murni" di mana semua chunk bebas emosi selain kelas target; satu utterance dapat memuat chunk netral/hening, chunk transisi, dan beberapa chunk dengan campuran emosi berbeda.

## Critical Appraisal

1. **Kekuatan fondasi matematis**: Paper ini menyediakan landasan paling bersih dan terverifikasi untuk *embedding-level attention MIL* (Eq. 7-9), membuktikan secara teoretis (via Theorem 1) mengapa rata-rata berbobot dengan $\sum a_k = 1$ bersifat *permutation-invariant* dan invarian terhadap ukuran bag $K$, serta mengapa *gating* ($\tanh \odot \operatorname{sigm}$) membantu saat $\tanh$ beroperasi di wilayah kuasi-linear.
2. **Batas generalisasi ke multiclass SER (`Analytical inference`)**: Memindahkan Eq. (7)-(9) langsung dari klasifikasi biner (Bernoulli) ke SER multiclass (Categorical Cross-Entropy) menuntut pergeseran asumsi yang eksplisit: bobot skalar $a_k$ tunggal per instance tidak lagi membedakan *instance positif vs negatif* untuk satu kelas biner, melainkan menilai *saliensi/kontribusi diskriminatif umum* suatu chunk terhadap distribusi kelas $C$ pada klasifier bag $g_\phi$. Akibatnya, untuk kelas *low-arousal* (mis. *neutral* atau *sadness* yang mungkin tersebar merata), bobot attention bisa merata (mendekati *mean pooling*) atau justru bias ke segmen berenergi tinggi yang mudah dipisahkan secara akustik.
3. **Ketiadaan bukti *hard top-K* dan *cross-backbone transfer***: Ilse et al. melatih $f_\psi$, attention $(V, U, w)$, dan $g_\phi$ secara *end-to-end* untuk *satu* jaringan yang sama menggunakan *soft pooling*. Paper ini **tidak** memberikan bukti bahwa ranking dari $a_k$ yang dipelajari pada fitur akustik ringan tetap optimal saat dipakai sebagai *hard top-K* untuk memilih input bagi backbone eksternal yang dibekukan (`Emotion2Vec+ Large`).
4. **Ketidaklengkapan lampiran lokal**: Karena berkas PDF PMLR v80 (10 hal.) tidak memuat Appendix 6.x, detail hyperparameter arsitektur LeNet5/histopatologi dan tabel penuh MNIST-BAGS tidak dapat diverifikasi langsung dari berkas lokal ini.

## Relevance to SER Segment Selection Study

Menjadi landasan matematis utama (*G3*) bagi perumusan selector *lightweight attention-based MIL* (`B5`, `PROPOSED`): khususnya definisi bag-instance, arsitektur *embedding-level* vs *instance-level*, formulasi *attention* (Eq. 7-8) dan *gated attention* (Eq. 9), sifat *sum-to-one* untuk panjang bag bervariasi, serta peringatan eksplisit bahwa bobot attention hanyalah *proxy* (bukan probabilitas ground-truth instance) dan belum mencakup dinamika temporal maupun formulasi multiclass.

## Implications for Proposed Study

- **Desain selector `B5` (`PROPOSED`)**: Gunakan skema *embedding-level attention MIL* (Eq. 7-8) dan uji *gated attention* (Eq. 9) sebagai ablasi arsitektur pada fitur akustik ringan per chunk, digabungkan dengan *multiclass categorical cross-entropy* (menggantikan Bernoulli log-likelihood biner Ilse).
- **Wajib menambahkan *padding mask* (`PROPOSED`)**: Karena Ilse et al. tidak mendokumentasikan *masking* untuk mini-batch ber-padding, implementasi batch SER wajib menerapkan masker biner $m_i \in \{0, 1\}$ dengan mengisi logit pra-softmax sebesar $-\infty$ pada chunk padding agar $\sum_{i : m_i=1} a_i = 1$ persis.
- **Disiplin klaim**: Jangan menyitasi Ilse et al. (2018) sebagai bukti bahwa *hard top-K* efektif, bahwa *attention* berlaku tanpa penyesuaian untuk SER multiclass, atau bahwa bobot *attention* adalah *ground truth* kausal; gunakan paper ini secara jujur sebagai fondasi matematis *soft attention MIL* biner yang diadaptasi dan harus diuji empiris pada pilot SER.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-ilse-03-01` | `CLM-SER-03-01` | 2 | Section 2.1 | "In the case of the MIL problem, however, instead of a single instance there is a bag of instances, X = {x1, ..., xK}, that exhibit neither dependency nor ordering among each other. We assume that K could vary for different bags. There is also a single binary label Y associated with the bag." | `author statement` |
| `ev-ilse-03-02` | `CLM-SER-03-02` | 2 | Section 2.1 | "Learning a model that tries to optimize an objective based on the maximum over instance labels would be problematic at least for two reasons. First, all gradient-based learning methods would encounter issues with vanishing gradients. Second, this formulation is suitable only when an instance-level classifier is used." | `author statement` |
| `ev-ilse-03-03` | `CLM-SER-03-03` | 2 | Section 2.1 | "In order to make the learning problem easier, we propose to train a MIL model by optimizing the log-likelihood function where the bag label is distributed according to the Bernoulli distribution with the parameter θ(X) ∈ [0, 1], i.e., the probability of Y = 1 given the bag of instances X." | `author statement` |
| `ev-ilse-03-04` | `CLM-SER-03-04` | 3 | Section 2.1 | "Since the individual labels are unknown, there is a threat that the instance-level classifier might be trained insufficiently and it introduces additional error to the final prediction. The embedding-level approach determines a joint representation of a bag and therefore it does not introduce additional bias to the bag-level classifier." | `author statement` |
| `ev-ilse-03-05` | `CLM-SER-03-05` | 3 | Section 2.4 | "We propose to use a weighted average of instances (low-dimensional embeddings) where weights are determined by a neural network. Additionally, the weights must sum to 1 to be invariant to the size of a bag." | `author statement` |
| `ev-ilse-03-06` | `CLM-SER-03-06` | 4 | Section 2.4 | "Our concern follows from the fact that tanh(x) is approximately linear for x ∈ [-1, 1], which could limit the final expressiveness of learned relations among instances. Therefore, we propose to additionally use the gating mechanism (Dauphin et al., 2016) together with tanh(·) non-linearity" | `author statement` |
| `ev-ilse-03-07` | `CLM-SER-03-07` | 4 | Section 2.4 | "In fact, the attention network does not provide scores as the instance-based classifier does but it can be considered as a proxy to that. The attention-based MIL pooling bridges the instance-level approach and the embedding-level approach." | `author statement` |
| `ev-ilse-03-08` | `CLM-SER-03-08` | 7 | Section 4.2 | "Since attention serves as a gradient update filter during backpropagation (Wang et al., 2017), instances with higher weights will contribute more to learning the encoder network of instances." | `author statement` |
| `ev-ilse-03-09` | `CLM-SER-03-09` | 8 | Section 5 | "Here we focused on a binary MIL problem, however, the multi-class MIL is more interesting and challenging (Feng & Zhou, 2017). Moreover, in some applications it is worth to consider repulsion points (Scott et al., 2005), i.e., instances for which a bag is always negative, or assume dependencies among instances within a bag (Zhou et al., 2009)." | `author statement` |
| `ev-ilse-03-10` | `CLM-SER-03-10` | 7 | Section 4.3 | "We also notice that the gated-attention mechanism performs better than the plain attention mechanism on BREAST CANCER while these two behave similarly on COLON CANCER." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
