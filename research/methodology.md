# Metodologi Eksperimen (`PROPOSED`)

Dokumen ini mendefinisikan rancangan awal eksperimen untuk menguji seleksi segmen audio berbasis *machine learning* sebelum inferensi `Emotion2Vec+ Large` pada lingkungan CPU terbatas. Seluruh keputusan teknis pada dokumen ini berstatus `PROPOSED` atau `PENDING` hingga diverifikasi melalui audit dataset, audit checkpoint, uji pilot, dan tinjauan pembimbing.

## 1. Formulasi Masalah dan Kerangka MIL (`PROPOSED`)

### 1.1 Representasi Bag dan Instance
- **Satu bag** = satu *utterance* audio utuh.
- **Instances** = himpunan *candidate chunks* yang dihasilkan dari utterance tersebut melalui *fixed-length chunking* terkontrol.
- **Bag label** = label emosi tingkat utterance (*utterance-level*) sesuai anotasi dataset.
- **Larangan propagasi label naif**: Dilarang menyalin label utterance menjadi *ground truth* setiap chunk, karena tidak semua segmen dalam utterance membawa sinyal emosi yang sama.

### 1.2 Pembentukan Candidate Chunks (`PROPOSED`, selaras Phase 4B)
- Grid awal: durasi non-overlap `w_c in {1,0; 1,5; 2,0} s` (bukan produk Cartesian penuh); `3,0 s` hanya pembanding historis atau stratum audio panjang (audit fisik: `65,4%` Emo-DB dan `83,2%` CREMA-D menjadi `N = 1` pada `3,0 s`). Overlap 50% hanya ablasi terbatas karena *overlap tax* (input `~1,0x` `B0`).
- Definisi integer: sample rate 16 kHz; `w` dan `h` dibulatkan ke sampel; `N = 1` jika `L <= w`, selain itu `N = 1 + ceil((L - w) / h)`; tail dipertahankan dengan `valid_len` tercatat; `K = min(N, max(1, ceil(r * N)))`. Implementasi referensi dan uji: [batches/design-alignment/scripts/](batches/design-alignment/scripts/bag_budget.py).
- Laporkan proporsi bag `N = 1`, `K = N`, `K = 1 < N`, dan eligible `1 < K < N` (stratum ditetapkan sebelum test dari `(N, K)`).
- *Fixed-length chunking* hanya merupakan pembangkit kandidat; kontribusi pembelajaran mesin berada pada pemeringkatan dan seleksi subset chunk, bukan segmentasi temporal kontinu.

### 1.3 Selector Utama: Lightweight Attention-Based MIL (`B5`, `PROPOSED`)
- **Ekstraksi fitur ringan**: Fitur akustik ringan per chunk (kandidat awal: MFCC, pitch/F0, RMS energy, *Zero-Crossing Rate* / ZCR, dan statistik temporal ringkas; himpunan fitur final `PENDING` pilot). Fitur selector wajib independen dari embedding/logits `Emotion2Vec+ Large` saat inferensi.
- **Pelatihan (*training*)**: Encoder ringan per instance dipadukan dengan *attention pooling* (skalar atau gated, softmax bertopeng atas instance valid, adaptasi multiclass dari `03` Ilse) dan dilatih *weakly supervised* dengan *bag-level cross-entropy* pada *train split*. Tidak ada label emosi chunk turunan dari label utterance.
- **Inferensi (*inference*)**: skor attention dipakai untuk *hard top-K* deterministik (skor turun, indeks naik; indeks terpilih diurutkan kronologis), lalu `Emotion2Vec+ Large` frozen dipanggil hanya pada chunk terpilih.
- **Tiga evaluasi terpisah**: (a) head internal soft vs hard pooling, (b) transfer ranking ke backbone (top-K vs bottom-K, `B2`, `B3`, `B4`, `B7`), (c) utilitas kontekstual diagnostik (LOO, train/val saja). Attention bukan probabilitas kebenaran label chunk dan bukan bukti kausal.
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
| **IEMOCAP** | Sangat direkomendasikan bila rilis akademik diperoleh (`PENDING` akses; 5 sesi, leave-one-session-out) | Verifikasi akses resmi & lisensi, himpunan kelas, ID sesi dan penutur, distribusi durasi, proporsi utterance dengan >= 2 chunk. |
| **Emo-DB** | Pendukung (`PROPOSED`); audit fisik `535` WAV, `10` penutur, `7` kelas | Diverifikasi ulang saat pilot. |
| **CREMA-D** | Primer sementara (`PROPOSED`); `7.442` WAV, `91` penutur, `6` kelas *intended*; setelah eksklusi deterministik 7 berkas (1 silent + 6 duplikat lintas label) menjadi `7.435` ([manifest](batches/design-alignment/crema-d-exclusion-manifest.csv)) | Provenance mirror vs distribusi resmi, label *intended* vs persepsi: `PENDING`. |
| **MSP-IMPROV** | Opsional (`PENDING` EULA) | Eksternal non-EmoBox (`NO_OVERLAP_FOUND_WITHIN_AUDITED_SOURCES`, bukan jaminan). |
| **IndoWaveSentiment / E-SERAVD** | Ditolak sebagai benchmark utama (Batch G: tanpa speaker ID, kebocoran augmentasi, taksonomi sentimen) | Hanya bila ada bukti baru. |

### Persyaratan Audit Kelayakan Dataset
- Cek bahwa utterance cukup panjang untuk menghasilkan beberapa candidate chunks; laporkan distribusi jumlah instance per bag, persentase bag dengan satu instance, serta implikasinya terhadap budget seleksi.
- Dilarang membuat label segmen sintetis atau menyambung utterance berbeda dengan label berbeda tanpa protokol metodologis yang valid dan terjustifikasi.

## 3. Kondisi Baseline dan Pembanding (`PROPOSED`)

Kondisi `B0` dan `B1` berfungsi sebagai **referensi tanpa pengurangan**, bukan baseline *budget-matched*. Seluruh metode seleksi (`B2` hingga `B7`) wajib memakai preprocessing, pembangkit candidate chunks, budget `K`, bentuk input padded, dan protokol agregasi setara; selisih sampel valid dilaporkan. Head: `B0` dilatih pada representasi full-utterance (bobot berbeda); `B1` sampai `B7` memakai satu head frozen per fold yang dilatih train-only pada embedding `B1`; retraining per metode adalah eksperimen pelengkap. `B0` vs `B1` mengukur efek gabungan fragmentasi, normalisasi per input, dan agregasi.

| Kode | Kondisi | Kategori | Deskripsi & Catatan Kontrol |
| :---: | :--- | :--- | :--- |
| `B0` | Full utterance | Referensi | Utterance utuh ke `Emotion2Vec+ Large` frozen jika batas panjang dan RAM mengizinkan. |
| `B1` | All chunks + aggregation | Referensi | Seluruh chunk diproses lalu diagregasi. |
| `B2` | Random top-K tanpa pengembalian | Non-learned (*budget-matched*) | >= 5 seed untuk eksperimen final (bukan kewajiban smoke test); seed tidak diperlakukan sebagai replikasi independen. |
| `B3` | RMS top-K | Heuristik (*budget-matched*) | Sensitif bias arousal tinggi. |
| `B4` | Clustering fitur ringan, K terkontrol | Unsupervised (*adaptation* konsep `04`) | Representatif = chunk terdekat centroid, unik; definisikan perilaku `K = 1`, fitur duplikat, klaster kosong. |
| `B5` | Lightweight Attention-Based MIL, hard top-K | **Metode usulan (`PROPOSED`)** | Termasuk kontrol negatif diagnostik `B5-bottom-K`. |
| `B7` | *Same-scorer contiguous constraint* | Learned contiguous (*adaptation* konsep `01`) | Skor `B5` sama; pilih blok `K` indeks berurutan dengan jumlah skor maksimum; setiap chunk diproses identik dengan `B5`. Bukan reproduksi `01`. Waveform kontigu tunggal = baseline terpisah. |
| `B_uniform` | `K` indeks merata deterministik | Kontrol ringan (konsep `05`/`48`) | Tanpa training. |
| `B6` | Ablation-guided LOO regressor (teacher-aligned) | Opsional / aktif jika Opsi B | Target train-only dengan cross-fitting; bukan ground truth emosi chunk; signed utility tidak langsung ke NDCG. |

## 4. Protokol Budget Seleksi (`PROPOSED`)

- Kandidat spesifikasi budget: rasio `r in {0,25; 0,50; 0,75; 1,00}` dengan `K = min(N, max(1, ceil(r * N)))`. `r = 0,50` utama; `r = 0,25` stress test (pada `w_c = 1,0 s` memberi `K = 1` pada `90,8%` Emo-DB dan `98,9%` CREMA-D bersih, sehingga menguji ranking, bukan kontiguitas); `r = 0,75` eksploratif pada bag yang benar-benar dapat dipangkas (`ceil(0,75 N) = N` untuk `N <= 3`); `r = 1,00` kontrol. Ini kandidat, bukan kewajiban menjalankan seluruh kombinasi ([experiment-matrix.md](batches/design-alignment/experiment-matrix.md)).
- Aturan pembulatan `ceil` dengan batas bawah `K >= 1`. Untuk `N = 1` atau `K = N` fallback identik antar selector (dilaporkan).
- Pelaporan wajib per kondisi: `r` nominal, `K/N`, sampel valid terpilih, sampel padded, durasi unik (overlap), item encoder, jumlah forward call, overhead selector. `K` sama tidak otomatis berarti budget durasi sama; kontras utama memakai bentuk input padded yang sama dan melaporkan selisih sampel valid.
- Catatan koreksi: simulasi Phase 5A kolom `unpadded` memakai `min(K*w, L)`, yaitu batas atas berdasarkan jumlah chunk, bukan estimasi pemilihan aktual ([methodology-corrections.md](batches/design-alignment/methodology-corrections.md) C4).

## 5. Protokol Split Data dan Anti-Leakage (`PROPOSED`)

- **Split independen penutur/sesi**: Gunakan *speaker-independent* atau *session-independent split* sesuai struktur dataset (contoh pada IEMOCAP bila memakai 5 sesi: *5-fold leave-one-session-out*, dibedakan secara eksplisit dari *leave-one-speaker-out*).
- **Split sebelum chunking**: Seluruh utterance dipisahkan ke *train/validation/test* **sebelum** pembentukan candidate chunks. Seluruh chunk dan augmentasi yang berasal dari satu utterance atau penutur/sesi terkait wajib berada pada split yang sama.
- **Isolasi fitting**: Scaler fitur, seleksi fitur, parameter selector (`B5`/`B6`), target teacher LOO, tuning durasi chunk dan budget K, serta *classifier head* atau parameter agregasi tidak boleh belajar dari *test set*. Gunakan *validation split* terpisah atau *nested cross-validation* jika diperlukan untuk pemilihan hyperparameter.
- **Development-only dan holdout terkunci**: speaker/fold yang dipakai pemilihan metode selama pilot ditetapkan sebelum pilot (manifest fold dengan seed, group, dukungan kelas, hash); sisanya holdout terkunci hingga protokol disetujui. Data yang pernah dipakai tuning tidak disebut *test* yang tidak tersentuh; bila nested CV memakai penutur development, hasilnya eksploratif. Detail: [batches/design-alignment/pilot-contract.md](batches/design-alignment/pilot-contract.md) Sec. 7.
- **Lineage backbone**: status `POTENTIAL_OVERLAP` EmoBox/Emo-262 dipertahankan (keanggotaan korpus bukan bukti overlap sampel; head baru dan split penutur tidak menghapus paparan). Klaim terbatas pada perbandingan relatif pada backbone frozen; tanpa *zero-shot*.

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
