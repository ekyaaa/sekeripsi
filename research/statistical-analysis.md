# Rencana Analisis Evaluasi dan Statistik (`PROPOSED` / `PENDING`)

Dokumen ini menetapkan kerangka awal metrik kualitas SER, metrik efisiensi komputasi CPU, unit analisis, serta pendekatan perbandingan statistik yang diusulkan. Prosedur uji statistik final berstatus `PENDING` hingga audit distribusi data, jumlah fold, dan jumlah penutur pada dataset terpilih selesai dilakukan.

## 1. Metrik Kualitas Klasifikasi Emosi (`PROPOSED`)

- **Metrik utama**:
  - **Macro F1**: keseimbangan presisi dan recall antar kelas emosi tanpa bias dominasi kelas mayoritas.
  - **UAR (*Unweighted Average Recall* / Macro Recall)**: rata-rata recall per kelas untuk memastikan kelas ber-arousal rendah (seperti *sadness* atau *neutral*) tidak tertutup kelas dominan.
- **Metrik pelengkap**:
  - *Weighted Accuracy* / *Overall Accuracy*.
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

- **Perbandingan berpasangan (*paired comparison*)**: Seluruh metode (`B0` hingga `B6`) dievaluasi pada himpunan utterance dan partisi fold/penutur yang identik.
- **Estimasi ketidakpastian & uji signifikansi kandidat**:
  - *Clustered paired bootstrap* atau *paired permutation test* yang menghormati struktur klaster penutur/sesi dan pengukuran berulang antar kondisi.
  - Pemilihan metode inferensi final (`PENDING`) ditetapkan setelah audit jumlah fold, jumlah penutur independen, dan bentuk distribusi skor pada dataset terpilih.
  - Untuk baseline acak (`B2`), agregasi hasil lintas *random seed* berulang dilaporkan dengan variabilitas antar-seed.
- **Pelaporan *effect size* dan *trade-off***:
  - Laporkan selisih absolut dan relatif ($\Delta \text{Macro F1}$, $\Delta \text{UAR}$, $\Delta \text{Latency}$, $\Delta \text{RTF}$, $\Delta \text{Segment Reduction}$) beserta interval kepercayaan (mis. 95% CI).
  - Visualisasikan kurva Pareto / *trade-off* kualitas vs komputasi lintas budget seleksi (`RQ3`).

## 5. Disiplin Non-Inferiority dan Pelaporan Hasil Negatif

- **Pra-spesifikasi margin *non-inferiority***: Jika H1 diuji dengan kerangka *non-inferiority* ("degradasi kualitas yang dapat diterima"), batas margin toleransi wajib ditetapkan dan diberi justifikasi literatur/praktis **sebelum melihat *test set***. Jangan menetapkan angka margin secara sepihak tanpa dasar.
- **Kewajiban melaporkan hasil negatif dan keterbatasan**:
  - Jika selector MIL (`B5`) gagal mengungguli baseline acak (`B2`) atau aturan energi (`B3`), atau jika *overhead* fitur/selector melampaui penghematan backbone pada utterance pendek, hasil tersebut dilaporkan secara transparan sebagai temuan empiris.
  - Hasil yang tidak berbeda secara statistik tidak ditafsirkan sebagai bukti kesetaraan performa kecuali berada dalam batas margin *non-inferiority* yang telah ditetapkan sebelumnya.
