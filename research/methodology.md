# Metodologi Eksperimen (`PROPOSED`)

Dokumen ini mendefinisikan rancangan awal eksperimen untuk menguji seleksi segmen audio berbasis *machine learning* sebelum inferensi `Emotion2Vec+ Large` pada lingkungan CPU terbatas. Seluruh keputusan teknis pada dokumen ini berstatus `PROPOSED` atau `PENDING` hingga diverifikasi melalui audit dataset, audit checkpoint, uji pilot, dan tinjauan pembimbing.

## 1. Formulasi Masalah dan Kerangka MIL (`PROPOSED`)

### 1.1 Representasi Bag dan Instance
- **Satu bag** = satu *utterance* audio utuh.
- **Instances** = himpunan *candidate chunks* yang dihasilkan dari utterance tersebut melalui *fixed-length chunking* terkontrol.
- **Bag label** = label emosi tingkat utterance (*utterance-level*) sesuai anotasi dataset.
- **Larangan propagasi label naif**: Dilarang menyalin label utterance menjadi *ground truth* setiap chunk, karena tidak semua segmen dalam utterance membawa sinyal emosi yang sama.

### 1.2 Pembentukan Candidate Chunks (`PROPOSED`)
- Durasi awal kandidat: **3 detik** sebagai *starting point*, bukan asumsi durasi optimal.
- Hyperparameter dan protokol yang wajib diuji dan didokumentasikan: durasi chunk, *stride*, *overlap*, strategi *padding*, serta penanganan utterance yang lebih pendek dari satu durasi chunk (termasuk pelaporan persentase bag berjumlah satu instance).
- *Fixed-length chunking* hanya merupakan pembangkit kandidat; kontribusi pembelajaran mesin berada pada pemeringkatan dan seleksi subset chunk, bukan segmentasi temporal kontinu.

### 1.3 Selector Utama: Lightweight Attention-Based MIL (`B5`, `PROPOSED`)
- **Ekstraksi fitur ringan**: Fitur akustik ringan per chunk (kandidat awal: MFCC, pitch/F0, RMS energy, *Zero-Crossing Rate* / ZCR, dan statistik temporal ringkas; himpunan fitur final `PENDING` pilot). Fitur selector wajib independen dari embedding/logits `Emotion2Vec+ Large` saat inferensi.
- **Pelatihan (*training*)**: Encoder ringan per instance dipadukan dengan *attention pooling* dan dilatih secara *weakly supervised* menggunakan *bag-level emotion classification loss* pada *train split*.
- **Inferensi (*inference*)**: Menggunakan skor attention dari selector terlatih untuk seleksi *hard top-K*, lalu memanggil `Emotion2Vec+ Large` frozen hanya pada chunk terpilih.
- **Validasi transfer ranking**: Wajib diverifikasi secara empiris apakah ranking chunk yang dipelajari oleh objective MIL ringan benar-benar bermanfaat bagi klasifikasi downstream `Emotion2Vec+ Large`. Bobot attention tidak boleh ditafsirkan sebagai *ground truth* relevansi emosional maupun bukti kausal.

### 1.4 Pembanding Learned Selector: Ablation-Guided Regressor (`B6`, `PROPOSED` / Opsional)
- **Model kandidat**: Regressor ringan (Random Forest, XGBoost, atau MLP) menggunakan fitur akustik ringan yang sama seperti `B5`.
- **Target *leave-one-segment-out* (LOO)**: Dihitung secara *offline* dari teacher `Emotion2Vec+ Large` frozen **hanya pada *train split*** sebagai perubahan *loss* kelas benar atau skor kelas yang ditentukan terhadap agregasi baseline ketika satu chunk dikeluarkan.
- **Disiplin interpretasi target LOO**:
  - Catat *signed importance* dan kasus bernilai negatif (penghilangan segmen tertentu dapat memperbaiki skor); target LOO bukan label faktual segmen.
  - LOO mengukur kontribusi marginal dalam konteks himpunan chunk tertentu dan tidak menangkap seluruh interaksi orde tinggi antar-chunk.
  - Jika feasible, gunakan *caching* keluaran backbone per chunk untuk mempercepat perhitungan target LOO pada *train split*, dengan catatan bahwa ablasi pada tahap agregasi tidak identik dengan penghilangan segmen dalam *forward pass* audio utuh.

## 2. Kandidat Dataset dan Protokol Audit Data (`PENDING`)

Tidak ada dataset yang diklaim sudah siap pakai pada tahap reset ini. Seluruh kandidat berikut berstatus `PENDING` verifikasi akses, lisensi, komposisi label, dan distribusi durasi:

| Kandidat Dataset | Peran Usulan | Syarat Audit Sebelum Ditetapkan |
| :--- | :--- | :--- |
| **IEMOCAP** | Kandidat utama (`PROPOSED`) | Verifikasi akses resmi & lisensi, himpunan kelas emosi (mis. 4 kelas standar vs seluruh label), ID sesi dan penutur, distribusi durasi utterance, serta proporsi utterance yang menghasilkan >= 2 chunk. |
| **Emo-DB** | Kandidat alternatif / evaluasi eksternal (`PROPOSED`) | Verifikasi distribusi durasi (sering pendek), jumlah penutur, dan kelayakan variasi budget K. |
| **CREMA-D** | Kandidat alternatif / evaluasi eksternal (`PROPOSED`) | Verifikasi distribusi durasi, ID penutur, variasi teks/emosi, dan proporsi bag satu instance. |
| **IndoWaveSentiment / E-SERAVD** | Kandidat tambahan opsional bahasa Indonesia (`PENDING`) | Hanya dipertimbangkan bila akses, lisensi, jenis label (emosi akustik vs sentimen teks/ujaran), variasi durasi, speaker ID, dan kecukupan ukuran data telah diverifikasi. Tidak diwajibkan pada rancangan awal. |

### Persyaratan Audit Kelayakan Dataset
- Cek bahwa utterance cukup panjang untuk menghasilkan beberapa candidate chunks; laporkan distribusi jumlah instance per bag, persentase bag dengan satu instance, serta implikasinya terhadap budget seleksi.
- Dilarang membuat label segmen sintetis atau menyambung utterance berbeda dengan label berbeda tanpa protokol metodologis yang valid dan terjustifikasi.

## 3. Kondisi Baseline dan Pembanding (`PROPOSED`)

Kondisi `B0` dan `B1` berfungsi sebagai **referensi tanpa pengurangan**, bukan baseline *budget-matched*. Seluruh metode seleksi (`B2` hingga `B6`) wajib memakai preprocessing, pembangkit candidate chunks, budget aktual, dan protokol agregasi/classifier yang setara. Aturan heuristik (`B3`) hanya berfungsi sebagai pembanding, bukan metode usulan.

| Kode | Kondisi | Kategori | Deskripsi & Catatan Kontrol |
| :---: | :--- | :--- | :--- |
| `B0` | Full utterance | Referensi (tanpa pengurangan) | Input utterance utuh langsung ke `Emotion2Vec+ Large` frozen, jika didukung batas panjang model dan RAM CPU. |
| `B1` | All chunks + aggregation | Referensi (tanpa pengurangan) | Seluruh candidate chunks diproses `Emotion2Vec+ Large` frozen lalu diagregasi dengan protokol identik. |
| `B2` | Random top-K | Baseline non-learned (*budget-matched*) | Pemilihan K chunk secara acak dengan pengulangan beberapa *random seed* tercatat untuk mengukur variabilitas. |
| `B3` | Rule-based energy top-K | Baseline heuristik (*budget-matched*) | Pemilihan K chunk berenergi akustik (RMS) tertinggi; sensitif terhadap bias arousal tinggi (anger/excitement). |
| `B4` | Clustering-based selection | Pembanding unsupervised ML (opsional) | Seleksi segmen representatif berbasis klasterisasi fitur akustik ringan pada budget K setara. |
| `B5` | Lightweight Attention-Based MIL | **Metode usulan (`PROPOSED`)** | Selector MIL ringan dari fitur akustik ringan; *hard top-K* saat inferensi. |
| `B6` | Ablation-guided regressor | Pembanding learned ML (opsional jika feasible) | Regressor ringan terlatih pada target LOO teacher frozen di *train split*; *hard top-K* saat inferensi. |

## 4. Protokol Budget Seleksi (`PROPOSED`)

- Kandidat spesifikasi budget: jumlah chunk absolut `K` dan/atau rasio segmen dari candidate chunks (mis. `25%`, `50%`, `75%`, `100%`, `PROPOSED`).
- Aturan pembulatan dan batas bawah: wajib menetapkan aturan pembulatan yang konsisten (mis. `ceil` atau `round`) dengan syarat minimum **1 chunk** (`selected_chunks >= 1`) agar tidak terjadi bag kosong.
- Pelaporan wajib per kondisi budget: budget nominal, jumlah candidate chunks, jumlah selected chunks aktual, jumlah panggilan/*forward batch* backbone, total durasi audio input ke backbone (detik), serta jumlah token/frame input jika tersedia. Ketika *overlap* digunakan, bedakan hitungan durasi total chunk dari durasi unik audio asli.

## 5. Protokol Split Data dan Anti-Leakage (`PROPOSED`)

- **Split independen penutur/sesi**: Gunakan *speaker-independent* atau *session-independent split* sesuai struktur dataset (contoh pada IEMOCAP bila memakai 5 sesi: *5-fold leave-one-session-out*, dibedakan secara eksplisit dari *leave-one-speaker-out*).
- **Split sebelum chunking**: Seluruh utterance dipisahkan ke *train/validation/test* **sebelum** pembentukan candidate chunks. Seluruh chunk dan augmentasi yang berasal dari satu utterance atau penutur/sesi terkait wajib berada pada split yang sama.
- **Isolasi fitting**: Scaler fitur, seleksi fitur, parameter selector (`B5`/`B6`), target teacher LOO, tuning durasi chunk dan budget K, serta *classifier head* atau parameter agregasi tidak boleh belajar dari *test set*. Gunakan *validation split* terpisah atau *nested cross-validation* jika diperlukan untuk pemilihan hyperparameter.

## 6. Kontrol Benchmark CPU Terbatas (`PROPOSED`)

- **Target kondisi deployment awal**: `2 vCPU / 4 GB RAM` (`PROPOSED`). Training dapat memanfaatkan GPU/Colab bila tersedia tanpa mengasumsikan sumber daya tanpa batas; biaya training dilaporkan terpisah dari biaya inferensi deployment.
- **Variabel konfigurasi CPU yang wajib dicatat**: nama/versi checkpoint, tipe data (`dtype`), jumlah *thread* CPU (mis. `OMP_NUM_THREADS`, `torch.set_num_threads`), ukuran *batch* dan tingkat konkurensi, jumlah iterasi *warm-up*, kondisi *cold-start* vs *warm-start*, jumlah pengulangan benchmark, spesifikasi hardware, sistem operasi, serta versi Python/PyTorch/library audio.
- **Larangan komparasi silang perangkat**: Dilarang membandingkan *latency* GPU secara langsung terhadap *latency* CPU.
- **Penanganan kegagalan eksekusi**: Kejadian *Out-Of-Memory* (OOM) atau *timeout* dicatat sebagai hasil kegagalan terpisah, bukan diganti angka *latency* rekaan.

## 7. Risiko Metodologis Utama dan Mitigasi Awal

| Risiko | Dampak Potensial | Mitigasi Awal yang Diusulkan |
| :--- | :--- | :--- |
| Attention bukan importance kausal | Skor attention tinggi belum tentu merepresentasikan segmen paling informatif bagi Emotion2Vec | Evaluasi langsung performa downstream Emotion2Vec pada hard top-K dibanding B1, B2, B3, dan B6; hindari klaim kausal. |
| Bias energi terhadap arousal tinggi | Baseline energi (atau fitur akustik tertentu) memihak kelas *anger/excitement* dan mengabaikan *sadness/neutral* | Wajib laporkan metrik per kelas, confusion matrix, dan UAR (macro recall), bukan hanya accuracy. |
| Hilangnya konteks temporal | Pemotongan chunk dan hard top-K dapat memutus transisi prosodi lintas segmen | Uji variasi durasi chunk dan overlap (RQ3), serta bandingkan terhadap B0 (full utterance) dan B1 (all chunks). |
| Utterance terlalu pendek | Banyak bag hanya memiliki 1 chunk sehingga seleksi tidak memberi pengurangan komputasi | Audit distribusi durasi dan jumlah candidate chunks per dataset sebelum finalisasi; laporkan evaluasi terstratifikasi berdasarkan durasi. |
| Overhead selector > penghematan backbone | Waktu ekstraksi fitur + selector meniadakan penghematan pemanggilan backbone | Profil waktu per tahap (`preprocess`, `feature`, `selector`, `backbone`, `aggregation`) dan laporkan total *end-to-end latency* serta RTF. |
| Label mismatch / protokol classifier tidak adil | Perbedaan performa akibat mapping label atau overfitting classifier, bukan selector | Audit dokumentasi checkpoint resmi dan kunci protokol classifier/aggregation yang identik antar baseline pada *train split*. |
| Data leakage | Estimasi kualitas terlalu optimistis | Split speaker/session-independent sebelum chunking; seluruh fitting dan tuning terisolasi dari *test split*. |
| Generalisasi lintas bahasa & korpus | Performa pada korpus Inggris belum tentu bertahan pada bahasa lain atau kondisi rekam berbeda | Nyatakan batas generalisasi secara eksplisit; lakukan evaluasi lintas korpus hanya jika dataset eksternal lolos audit. |
| Salah kaprah ruang lingkup klinis/aplikasi | Interpretasi berlebihan sebagai diagnosis psikologis atau evaluasi produk | Batasi output pada klasifikasi label emosi akustik sesuai dataset; posisikan Luna/EVA hanya sebagai motivasi deployment. |
