# Rencana Analisis Evaluasi dan Statistik (`PROPOSED` / `PENDING`)

Dokumen ini menetapkan kerangka awal metrik kualitas SER, metrik efisiensi komputasi CPU, unit analisis, serta pendekatan perbandingan statistik yang diusulkan. Prosedur uji statistik final berstatus `PENDING` hingga audit distribusi data, jumlah fold, dan jumlah penutur pada dataset terpilih selesai dilakukan.

## 1. Metrik Kualitas Klasifikasi Emosi (`PROPOSED`)

- **Metrik utama**:
  - **Macro F1** (endpoint kualitas primer, `PROPOSED`): keseimbangan presisi dan recall antar kelas emosi tanpa bias dominasi kelas mayoritas.
  - **UAR (*Unweighted Average Recall* / Macro Recall)** (pelengkap kunci): rata-rata recall per kelas untuk memastikan kelas ber-arousal rendah (seperti *sadness* atau *neutral*) tidak tertutup kelas dominan.
- **Metrik pelengkap**:
  - *Overall Accuracy* (= WA pada literatur; bukan *Weighted F1*, keduanya tidak boleh disamakan).
  - *Confusion matrix* per kondisi dan per kelas emosi.
  - Performa per kelas (*per-class Precision, Recall, F1*) serta stratifikasi performa berdasarkan rentang durasi utterance (pendek vs sedang vs panjang).
- **Kontrol definisi label (`PENDING`)**: Himpunan kelas final, pemetaan label dari dataset maupun checkpoint, serta strategi penanganan ketidakseimbangan kelas (*class imbalance*) dikunci sebelum pengujian pada *test set*.

## 2. Metrik Efisiensi Komputasi CPU (`PROPOSED`)

Seluruh metrik efisiensi dilaporkan dengan satuan eksplisit pada lingkungan CPU terkontrol:

| Metrik | Definisi & Satuan | Catatan Interpretasi |
| :--- | :--- | :--- |
| **End-to-end latency (`p50`, `p95`)** | Waktu total dari input audio hingga prediksi label akhir (`ms` atau `s`), mencakup `preprocess + feature + selector + backbone + aggregation` | Dilaporkan bersama rincian waktu tiap tahap agar *overhead* selector transparan. |
| **RTF (*Real-Time Factor*)** | $\text{RTF} = \frac{\text{waktu pemrosesan total (s)}}{\text{durasi audio asli (s)}}$ (tanpa satuan; lebih kecil lebih efisien) | Memungkinkan perbandingan efisiensi lintas durasi utterance yang berbeda. |
| **Peak RSS / RAM** | Penggunaan memori residen puncak selama inferensi (`MB` atau `GB`) | Pengurangan chunk tidak otomatis menurunkan *peak RAM* karena bobot backbone tetap dimuat di memori. |
| **CPU Utilization** | Persentase pemakaian CPU aktual (`%` terhadap alokasi vCPU) | Dilaporkan bersama jumlah thread dan konkurensi. |
| **Throughput** | Jumlah utterance per detik (`utterances/s`) dan/atau detik audio diproses per detik waktu dinding (`audio-sec/s`) | Satuan wajib ditulis eksplisit pada setiap tabel dan grafik. |
| **Segment Reduction Rate** | $1 - \frac{\text{selected chunks}}{\text{candidate chunks}}$ (`%` atau proporsi `0..1`) | Dilaporkan bersama jumlah chunk terpilih, jumlah panggilan backbone, durasi input backbone, dan token/frame bila tersedia. |
| **Failure / OOM / Timeout Rate** | Proporsi utterance gagal karena OOM atau melampaui batas waktu (`%` dan hitungan absolut) | Dicatat terpisah, bukan dikonversi menjadi nilai *latency* buatan. |

## 3. Unit Analisis dan Aturan Anti-Pseudoreplikasi

- **Dilarang menjadikan chunk sebagai sampel independen**: Beberapa chunk dari satu utterance maupun beberapa utterance dari satu penutur/sesi bersifat berkorelasi (*clustered*).
- **Hierarki pengamatan**:
  1. **Fold / Sesi / Penutur (*speaker/session cluster*)**: unit pengelompokan independen utama pada evaluasi lintas fold.
  2. **Utterance (*bag*)**: unit prediksi emosi dan pengukuran *latency* / RTF.
  3. **Candidate chunk (*instance*)**: unit pemrosesan internal, bukan unit sampel independen untuk uji inferensi.
- Seluruh ringkasan wajib menampilkan hasil per fold/penutur, ukuran variabilitas (mis. rata-rata +/- simpangan baku atau median/IQR lintas fold), serta jumlah sampel aktual (`n_utterances`, `n_speakers`, `n_folds`).

## 4. Rencana Perbandingan Statistik Berpasangan (`PROPOSED`, Final `PENDING` Audit Data)

- **Perbandingan berpasangan (*paired comparison*)**: Seluruh metode (`B0` hingga `B7`) dievaluasi pada himpunan utterance dan partisi fold/penutur yang identik, memakai prediksi *out-of-fold*.
- **Estimasi ketidakpastian & inferensi per korpus (`PROPOSED`)**:
  - **CREMA-D (`G = 91` penutur)**: *speaker-cluster paired bootstrap* ($B \ge 10.000$); metrik non-aditif (`Macro F1`, `UAR`) dihitung ulang dari kontingensi agregat hasil resampling. CI bersifat kondisional pada model/fold yang dilatih dan tidak menangkap seluruh variasi training.
  - **Emo-DB (`G = 10`)**: deskriptif LOSO + *exact paired sign-flip* tingkat penutur (`2^10 = 1.024`); asumsi *exchangeability* dijelaskan; daya rendah diakui.
  - **IEMOCAP (`G = 5`, bila tersedia)**: *per-session paired bootstrap* digabung `K_Bonferroni` secara konservatif; bukan pengganti generalisasi ke populasi penutur; tidak ada klaim p-value kuat dari 5 fold; tanpa *paired t-test* atas fold atau atas `Macro F1`/`UAR`.
  - Keluarga kontras konfirmatori primer dan koreksi **Holm-Bonferroni** ditetapkan sebelum test ([experiment-matrix.md](batches/design-alignment/experiment-matrix.md) Sec. 4). Baseline acak (`B2`) dan seed selector dilaporkan sebagai variabilitas antar-seed dan tidak diperlakukan sebagai replikasi independen.
  - Pilot bukan hasil konfirmatori.
- **Pelaporan *effect size* dan *trade-off***:
  - Laporkan selisih absolut dan relatif ($\Delta \text{Macro F1}$, $\Delta \text{UAR}$, $\Delta \text{Latency}$, $\Delta \text{RTF}$, $\Delta \text{Segment Reduction}$) beserta interval kepercayaan 95%.
  - Latency: median per utterance dari $R$ repetisi sebagai agregasi (dilabeli); distribusi `p95` tingkat request dilaporkan terpisah dan dilabeli.
  - Visualisasikan kurva Pareto lintas budget seleksi (`RQ3`), bersama stratum `N = 1`, `K = N`, `K = 1 < N`, dan eligible `1 < K < N`.

## 5. Disiplin Non-Inferiority dan Pelaporan Hasil Negatif

- **Default H1 (`PROPOSED`)**: estimasi efek + 95% CI berklaster + kurva Pareto. Uji *non-inferiority* formal (TOST) bukan default. Bila diaktifkan, margin wajib ditetapkan dan dijustifikasi sebelum melihat *test set* (variabilitas baseline di *validation* + pertimbangan praktis), dan memerlukan PDF OA primer TOST (`[NEED_EXTRA_REF]`).
- **Pra-spesifikasi margin *non-inferiority***: tidak ada angka margin yang ditetapkan pada dokumen ini. Tanpa margin praktis pra-test, istilah "setara" atau "non-inferior" tidak dipakai bila hanya `p >= 0,05` atau CI memuat nol; laporkan estimasi perubahan dan CI.
- **Kewajiban melaporkan hasil negatif dan keterbatasan**:
  - Jika selector MIL (`B5`) gagal mengungguli baseline acak (`B2`) atau aturan energi (`B3`), atau jika *overhead* fitur/selector melampaui penghematan backbone pada utterance pendek, hasil tersebut dilaporkan secara transparan sebagai temuan empiris.
  - Hasil yang tidak berbeda secara statistik tidak ditafsirkan sebagai bukti kesetaraan performa kecuali berada dalam batas margin *non-inferiority* yang telah ditetapkan sebelumnya.
