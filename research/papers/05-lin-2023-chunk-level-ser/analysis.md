# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Pemodelan temporal *sequence-to-one* untuk utterance SER berdurasi variabel sering memakai *cropping* (membuang informasi akhir kalimat yang penting) atau *zero-padding* (menimbulkan artefak dan kinerja buruk pada kalimat panjang), sementara *chunking* dengan *step size* tetap menghasilkan jumlah chunk berbeda-beda per kalimat sehingga membatasi agregasi ke rata-rata/voting statis. Penulis merancang kerangka umum berbasis *dynamic chunking* yang memetakan setiap kalimat berdurasi bervariasi ke **jumlah chunk tetap $C$** berdurasi tetap $w_c$ tanpa cropping atau zero-padding, diikuti agregasi temporal tingkat kalimat yang dapat dilatih *end-to-end*.

## Methodology & Experimental Setup

- **Ekstraksi fitur & dynamic chunking (Author statement, PDF p. 3-4, 6)**:
  - Ekstraksi `130` LLD frame-level (INTERSPEECH 2013 ComParE via openSMILE, window `32 ms`, hop `16 ms`, z-normalized menggunakan statistik training set) menghasilkan $X \in \mathbb{R}^{M \times 130}$.
  - Menetapkan durasi chunk $w_c$ (default **`1 s`**, $m = 62$ frame) dan durasi maksimum korpus $T_{\max}$ (`11 s` untuk MSP-Podcast -> $C = \lceil 11/1 \rceil = 11$ chunk; `17 s` untuk IEMOCAP/MSP-IMPROV -> $C = 17$ chunk, membuang utterance $< 1\text{ s}$ atau $> 17\text{ s}$ yang mencakup $< 3\%$ data, Eq. 1-2, PDF p. 4, 6, 11).
  - Step size antar-chunk diadaptasi per kalimat: $\Delta c_i = (T_i - w_c)/(C - 1)$ (Eq. 2). Semakin pendek kalimat, semakin besar overlap antar-chunk.
- **Representasi per chunk & agregasi (Author statement, PDF p. 4-5)**:
  - **Encoder chunk**: (1) `Functional` (15 HLD -> linear ReLU), (2) `LSTM` (2 lapis, $b=130$, dropout 0.5), (3) `1D-CNN` (5 blok Conv1D+BN+ReLU + Flatten + Linear ReLU).
  - **Agregator kalimat (semua memproses 100% dari $C$ chunk; tidak ada hard selection/pruning!)**:
    - `NonAtten`: mean pooling sederhana (Eq. 3).
    - `GatedVec`: bobot sigmoid skalar $g_t = \sigma(W h_t + b) \in (0,1)$, $z = \sum_{t=1}^C g_t h_t$ (Eq. 4-5).
    - `RNN-AttenVec`: vanilla RNN atas $C$ chunk + Luong general attention softmax $\alpha_t$ (Eq. 6-7).
    - `Self-AttenVec`: multi-head scaled dot-product self-attention (3 head, $d_k = 50$, tanpa positional encoding) + mean pooling (Eq. 8-11).
  - **Supervisi**: Murni *utterance-level* (regresi kontinu **arousal, valence, dominance**, dilatih terpisah dengan **CCC loss**, bukan klasifikasi kategorikal).
- **Optimisasi & perangkat (Author statement, PDF p. 6, 10)**:
  - Keras, Adam, batch size `128` (LSTM) / `256` (CNN) / `512` (Functional), 100 epoch + early stopping pada dev loss.
  - Benchmark efisiensi Table 4 dijalankan pada **1 NVIDIA GeForce RTX 2080 Ti GPU** (PDF p. 10).

## Dataset / Domain / Sample Size

- **MSP-Podcast v1.6 (utama, PDF p. 5-6)**: `50.362` speaking turns (83 jam 29 menit, durasi `2.75-11 s`), speaker-independent split: Train `34.280`, Dev `5.958`, Test `10.124` (terbagi pada analisis durasi: `4.280` short $\le 5\text{ s}$, `3.684` medium $5\text{--}8\text{ s}$, `2.160` long $\ge 8\text{ s}$).
- **IEMOCAP & MSP-IMPROV (generalisasi Section 6, PDF p. 11)**: Utterance berdurasi $1\text{--}17\text{ s}$ (>97% data), evaluasi 5-fold (IEMOCAP) dan 6-fold (MSP-IMPROV) speaker-independent **leave-one-session-out (LOSO)** (1 sesi test, 1 sesi dev, sisanya train).

## Evaluation Metrics & Statistical Methods

- **Metrik kualitas (PDF p. 6)**: **Concordance Correlation Coefficient (`CCC`)** untuk regresi Arousal, Valence, dan Dominance (bukan Macro F1 / UAR / klasifikasi kategorikal).
- **Uji statistik (PDF p. 6, 9, 11)**: Test set (atau gabungan prediksi CV) dibagi acak menjadi **15 subset berukuran serupa**, lalu dilakukan *two-tailed t-test* pada $\alpha = 0.05$ lintas 15 subset.
- **Metrik efisiensi (PDF p. 10, Table 4)**: Jumlah parameter (`10^6`), waktu training (`sec/epoch`), dan waktu *online processing* (`ms/uttr`) pada NVIDIA RTX 2080 Ti GPU.

## Key Findings (Author Statement Only)

- (PDF p. 7, Section 5.1): Memaksa setiap chunk mewarisi label kalimat (*independent chunk training* tanpa agregator: `nonOverlap`, `30%`, `50%`, `dynamicOverlap`) gagal membantu model statis (`CNN`/`Functional`) dan bertentangan dengan fakta bahwa emosi tidak seragam sepanjang kalimat; variasi tingkat overlap antar-chunk berdampak minimal pada akurasi.
- (PDF p. 8, Table 2, MSP-Podcast): Penambahan agregator kalimat meningkatkan CCC secara konsisten dibanding `entire` dan `dynamicOverlap`:
  - `Functional GatedVec`: Aro `0.7038`, Val `0.2942`, Dom `0.6236` vs `entire` (`0.6777`, `0.2285`, `0.6079`).
  - `LSTM Self-AttenVec`: Val terbaik **`0.3337`** vs `entire` `0.2145`; `LSTM RNN-AttenVec`: Aro `0.6955`, Dom `0.6175`.
  - `CNN NonAtten`: Aro `0.7035`, Dom `0.6268`; `CNN GatedVec`: Aro `0.7027`, Val `0.2856`, Dom `0.6201` vs `entire` (`0.6762`, `0.1629`, `0.5935`).
- (PDF p. 8-9, Figure 4 [visual]): Bobot attention `RNN-AttenVec` dan `GatedVec` untuk **valence** menunjukkan simpangan baku tinggi lintas kalimat (sangat bervariasi per utterance), sedangkan untuk **arousal & dominance** pada `GatedVec` cenderung datar (mendekati bobot seragam `NonAtten`).
- (PDF p. 9-10, Table 3 [visual], MSP-Podcast berdasarkan durasi): Performa `entire` (zero-padding) **merosot tajam pada utterance panjang ($\ge 8\text{ s}$)** (mis. `CNN entire` Valence turun dari `0.1930` short ke `0.1239` medium dan `0.1149` long; `LSTM entire` Valence dari `0.2644` ke `0.2030` dan `0.1301`), sedangkan metode chunk-level tetap stabil jauh lebih tinggi (`LSTM Self-AttenVec` Valence: `0.3360` short, `0.3526` medium, `0.2981` long; `CNN GatedVec`: `0.2877`, `0.2946`, `0.2654`).
- (PDF p. 10, Table 4, RTX 2080 Ti GPU):
  - `LSTM`: `entire` `519.2 ms/uttr` -> `RNN-AttenVec` `40.9 ms/uttr` (`~12.7x` lebih cepat) dan `Self-AttenVec` `41.3 ms/uttr` (`~12.6x` lebih cepat) karena paralelisasi $C = 11$ chunk di GPU dan reduksi panjang langkah BPTT $M \to m$.
  - **Temuan kontra-bukti penting pada CNN**: `CNN entire` `1.9 ms/uttr` (1.587 M param) -> `CNN NonAtten` `1.8 ms/uttr` (0.269 M param), sedangkan **`CNN GatedVec` justru LEBIH LAMBAT menjadi `3.0 ms/uttr`** (+58% waktu inferensi dibanding `CNN entire` meski parameternya jauh lebih kecil!).
- (PDF p. 10-11, Figure 5 [visual]): Variasi ukuran jendela chunk $w_c \in \{0.5, 1.0, 1.5, 2.0\}\text{ s}$ menunjukkan **Valence CCC menurun saat $w_c$ diperbesar ke `1.5 s` atau `2.0 s`** (mis. `LSTM RNN-AttenVec` turun dari ~`0.30` pada 0.5-1 s ke ~`0.28` pada 1.5 s dan ~`0.26` pada 2 s; `CNN GatedVec` dari ~`0.29` pada 0.5-1 s ke ~`0.26` pada 1.5-2 s); penulis menyarankan $w_c = 1\text{ s}$ karena jendela terlalu panjang bisa mencampur perubahan emosi dan mengurangi derajat kebebasan agregator.
- (PDF p. 11, Figure 6 [visual]): Pada IEMOCAP & MSP-IMPROV (LOSO CV), `CNN GatedVec` mengungguli `CNN entire` secara signifikan pada ketiga atribut (IEMOCAP Val ~`0.45` vs ~`0.30`; Aro ~`0.65` vs ~`0.56`; MSP-IMPROV Val ~`0.32` vs ~`0.19`).

## Explicit Limitations

Author statement:
- (PDF p. 4): Mengasumsikan durasi maksimum $T_{\max}$ train dan test diketahui sebelumnya; kalimat di luar rentang $[1, 17]\text{ s}$ pada IEMOCAP/MSP-IMPROV dibuang.
- (PDF p. 8): Tidak ada satu kombinasi encoder + agregator yang optimal untuk semua tugas/atribut; pemilihan modul bergantung pada model dan tugas.
- (PDF p. 12): Pembagian chunk hanya berdasar durasi akustik, belum memanfaatkan batas linguistik/ASR.

Analytical observation:
- **Sama sekali tidak mengurangi volume audio yang diproses (zero segment pruning)**: `Dynamic chunking` memetakan *seluruh* kalimat ke $C$ chunk (bahkan pada kalimat pendek $T_i < T_{\max}$, total audio yang diproses justru **membesar** hingga $C \times w_c = 11\text{ s}$ atau $17\text{ s}$ karena overlap tinggi!). Pada CPU terbatas (tanpa paralelisme GPU masif) dengan backbone besar (`Emotion2Vec+ Large`), pemrosesan $C = 17$ chunk tumpang tindih akan **jauh lebih lambat** daripada full utterance!
- **Percepatan 10x khusus RNN di GPU, TIDAK berlaku pada CNN/CPU**: Table 4 sendiri membuktikan bahwa untuk CNN (`CNN GatedVec`), *online processing time* di GPU malah naik dari `1.9 ms` ke `3.0 ms/uttr`! Percepatan 10x pada LSTM murni berasal dari pemecahan sekuens panjang agar paralel di GPU, bukan dari pengurangan jumlah segmen.
- **Tugas regresi dimensional (CCC), bukan SER kategorikal**: Temuan tentang $w_c = 1\text{ s}$ dan bobot datar pada arousal/dominance diuji pada regresi CCC, bukan klasifikasi kategorikal 4 kelas (Macro F1 / UAR).
- **Metode uji t-test 15-subset acak melanggar independensi klaster penutur**: Membagi satu test set menjadi 15 subset acak lalu melakukan t-test tidak ekuivalen dengan inferensi berklaster pada tingkat penutur/sesi.

## Critical Appraisal

`Lin & Busso (2023)` adalah **paper referensi metodologis chunking dan kontra-bukti krusial** untuk dua keputusan kunci dalam riset kita:
1. **Bukan seleksi segmen & anti-pola untuk CPU tanpa pruning**: Memetakan semua kalimat ke $C$ chunk tetap (`dynamic chunking`) sangat bagus untuk *GPU batching* pada model ringan (0.27-0.37 M param), tetapi tanpa mekanisme *hard top-K pruning*, ia memaksa backbone memproses $C \times w_c$ detik audio (bahkan untuk utterance pendek!) yang berakibat fatal pada latensi CPU untuk backbone ~300 M parameter (`Emotion2Vec+ Large`).
2. **Kontra-bukti langsung terhadap asumsi default chunk 3 detik (`PROPOSED`)**: Section 5.6 & Figure 5 (PDF p. 10-11) menunjukkan degradasi performa saat $w_c$ meningkat dari `1.0 s` ke `1.5-2.0 s` karena chunk yang terlalu panjang mencampur dinamika emosi dan mengecilkan jumlah kandidat $C$ untuk perhatian/seleksi. Ini sangat mendukung disiplin `research-requirements.md` bahwa `3 detik` hanyalah *starting point* dan RQ3 **wajib** menguji durasi chunk lebih pendek (mis. `1.0 s`, `1.5 s`, `2.0 s`, `3.0 s`).
3. **Pelajaran evaluasi terstratifikasi berdasarkan durasi**: Section 5.4 (Table 3) membuktikan bahwa manfaat pemodelan chunk paling terlihat pada utterance **sedang ($5\text{--}8\text{ s}$) dan panjang ($\ge 8\text{ s}$)**, memperkuat rencana `statistical-analysis.md` untuk selalu melaporkan hasil terstratifikasi berdasarkan rentang durasi utterance.

## Relevance to SER Segment Selection Study

Sangat relevan untuk *G4/G6/G8*: menjadi landasan teori *chunk-level SER*, bukti empiris mengapa *independent chunk label propagation* gagal, bukti bahwa manfaat chunking paling besar pada utterance panjang, peringatan bahwa *chunking tanpa hard pruning* bisa memperlambat CNN/CPU (`1.9 -> 3.0 ms`), serta alasan empiris kuat untuk menguji variasi ukuran chunk ($w_c < 3\text{ s}$) pada RQ3.

## Implications for Proposed Study

- **Jangan gunakan `dynamic chunking` Lin & Busso tanpa pruning untuk `B1`/`B5` pada CPU**: Pada utterance pendek (mis. 2-3 s), memaksa $C = 17$ chunk tumpang tindih akan menggelembungkan komputasi CPU `Emotion2Vec+ Large`. Gunakan *fixed-stride candidate chunking* terkontrol (atau uji *overlap* sebagai faktor RQ3 dengan pelaporan eksplisit durasi total input vs durasi unik audio sesuai `methodology.md` Section 4).
- **Perluas grid durasi chunk RQ3 ke bawah 3 detik (`PROPOSED`)**: Sertakan kandidat durasi lebih pendek (mis. `1.0 s` atau `1.5 s` dan `2.0 s` di samping `3.0 s`) dalam uji sensitivitas RQ3, karena Lin & Busso (2023) melaporkan penurunan performa ketika $w_c \ge 1.5\text{ s}$ dan karena chunk 3 s membuat banyak utterance IEMOCAP/Emo-DB/CREMA-D hanya memiliki 1-2 kandidat chunk.
- **Pertahankan evaluasi terstratifikasi durasi**: Adopsi pembagian stratifikasi durasi (mis. pendek / sedang / panjang seperti Section 5.4 Lin & Busso) agar *trade-off* kualitas dan efisiensi CPU pada utterance panjang tidak tersamar oleh mayoritas utterance pendek.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-lin-05-01` | `CLM-SER-05-01` | 1 | Abstract | "Therefore, we propose a novel dynamic chunking approach, which maps the original sequences of different lengths into a fixed number of chunks that have the same duration by adjusting their overlap." | `author statement` |
| `ev-lin-05-02` | `CLM-SER-05-02` | 2 | Section 1 | "However, cropping a sentence into a specific duration truncates temporal information that can be valuable. For example, acoustic features at the end of a sentence provide discriminative information to predict happiness [27]." | `author statement` |
| `ev-lin-05-03` | `CLM-SER-05-03` | 3 | Section 2.2 | "In contrast to previous studies constructing attention models at the frame-level, our formulation constructs attention models at the chunk-level. Therefore, it reduces the computational cost since the number of chunks is fixed and significantly lower than the number of frames." | `author statement` |
| `ev-lin-05-04` | `CLM-SER-05-04` | 7 | Section 5.1 | "Moreover, forcing data chunks to share the same sentence-level label is implausible, since emotions are not uniformly distributed in a sentence [51]." | `author statement` |
| `ev-lin-05-05` | `CLM-SER-05-05` | 8 | Section 5.2 | "The results show that we cannot find a general combination of our frameworks which is able to reach the best performance for all different tasks and models (chunk-level feature representation and sentence-level temporal aggregation models)." | `author statement` |
| `ev-lin-05-06` | `CLM-SER-05-06` | 9 | Section 5.4 | "The first observation is that the performance of the entire model degrades as we increase the duration of the sentences for all three emotional attributes. The result shows unstable performances for sentences of different durations, since zero padding introduces artifacts in the feature vector affecting the temporal model." | `author statement` |
| `ev-lin-05-07` | `CLM-SER-05-07` | 9 | Section 5.3 | "This result suggests that keeping the weights constant for arousal and dominance (i.e., NonAtten model) may be sufficient to obtain similar performance to the GatedVec model." | `author statement` |
| `ev-lin-05-08` | `CLM-SER-05-08` | 10 | Section 5.5 | "All models are trained and tested under the same single NVIDIA GeForce RTX 2080 Ti GPU environment." | `author statement` |
| `ev-lin-05-09` | `CLM-SER-05-09` | 10 | Section 5.6 | "The figure shows that the recognition performance decreases as we increase the length of wc to 1.5 secs or 2 secs." | `author statement` |
| `ev-lin-05-10` | `CLM-SER-05-10` | 11 | Section 5.6 | "Based on the results, we believe that setting the chunk window length wc to 1 sec is a good balance to obtain reliable short-term chunk information and long-term sentence-level aggregation." | `author statement` |
| `ev-lin-05-11` | `CLM-SER-05-11` | 11 | Section 6 | "We implement the evaluation using a speaker-independent cross-validation (CV) setting, using 5 folds for the IEMOCAP corpus (5 dyadic sessions), and 6 folds for the MSP-IMPROV corpus (6 dyadic sessions)." | `author statement` |

## Verification Status

`VERIFIED` (baris `ev-lin-05-07` diperbaiki ke halaman tunggal PDF p. 9 pada recovery `2026-12-10`; 11/11 lolos dual-engine `pypdf` + `pdftotext`)

## Last Updated

2026-12-10
