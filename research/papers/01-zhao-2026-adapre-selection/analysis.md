# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-3)**: Informasi emosi terdistribusi secara jarang (*sparsely distributed*) di dalam utterance ucapan, sehingga pemrosesan seluruh utterance menimbulkan redundansi komputasi dan gangguan akustik yang tidak relevan, sedangkan pemotongan/padding tetap (*truncation/padding*) berisiko membuang wilayah emosional. Penulis bertujuan merancang modul praseleksi *front-end* yang ringan dan dapat dilatih (*AdaPre-Selection*) di atas fitur MFCC untuk melokalisasi dan mengekstrak satu segmen kontigu kaya emosi sebelum backbone SER, hanya dengan supervisi label tingkat utterance.

## Methodology & Experimental Setup

- **Input fitur & posisi seleksi (Author statement, PDF p. 3-8)**:
  - Ekstraksi **60-dimensional MFCC** dari seluruh raw utterance menggunakan STDFT (jendela Hamming `48 ms`, shift `24 ms`) menghasilkan $X \in \mathbb{R}^{N_F \times N_T}$ (PDF p. 3, 8).
  - Posisi seleksi berada **sebelum backbone SER** (*pre-backbone learned front-end*).
- **Komponen AEP (*Active Emotion Positioning*, PDF p. 3-6)**:
  1. **IEIM**: Menghitung matriks selisih berdekatan waktu dan frekuensi $D = D^T + D^F$ (Eq. 1-2, PDF p. 4) sebagai ukuran perubahan spektral lokal.
  2. **TLS (*Temporal Length Selection*)**: Indikator emosi global $d_g = \mathcal{P}(\mathrm{Conv}_1(D))$ dengan kernel $1 \times 1$ dan *global average pooling* (Eq. 3), lalu panjang segmen kontigu terpilih dihitung sebagai $N'_T = \min(N_{T_{\max}}, [\frac{d_g}{d_g + \gamma \cdot N_T} \cdot N_T])$ (Eq. 4, PDF p. 5).
  3. **STPS (*Start Time Point Selection*)**: Menghitung vektor skor kandidat titik awal $A_{sp} \in \mathbb{R}^{1 \times (N_T - N'_T)}$ melalui $A_{sp} = \mathcal{F}(D_{seg} - (D_{0:N_T-N'_T} + X_{0:N_T-N'_T}))$ (Eq. 5, PDF p. 5-6) dengan $\mathrm{Conv}_{seg}$ berkernel $(1 \times S)$, lalu memilih titik awal $n^{sp}$ melalui pemilihan acak dari k-top skor dengan parameter relaksasi $\xi$ (Eq. 6, PDF p. 6).
  4. **Cropping kontigu tunggal**: Segmen terpilih adalah **satu rentang kontigu tunggal** $X' = X(n^{sp} : n^{sp} + N'_T)$ (PDF p. 6). **Algorithm 1** (PDF p. 6) menyatakan pemilihan indeks diskrit $t^* = \arg\max(p)$ saat *forward* dan *Straight-Through Estimator* (STE) saat *backward*.
- **Komponen PEC (*Passive Emotion Constraint*, PDF p. 6-7)**:
  - Memetakan fitur MFCC asli $X$ dan fitur terpilih $X'$ melalui jaringan $G(\cdot) = (\mathrm{Conv2D}_1(64, 3\times3), \mathrm{ReLU}, \mathrm{Conv2D}_2(128, 3\times3), \mathrm{ReLU}, \mathrm{2DGAvgPooling})$ menjadi $x$ dan $x'$ (default dua set parameter independen; varian `Gshared` memakai bobot bersama).
  - Fungsi objektif gabungan: $Loss = Loss_{cla} + Loss_{pcc} = Loss_{cla} + (1 - \mathrm{pcc}(x, x'))$ (Eq. 7-8, PDF p. 7), dilatih **end-to-end bersama backbone SER** hanya dengan label utterance (tanpa label frame/segmen).
- **Backbone uji & pembanding (Author statement, PDF p. 8-9)**:
  - 4 backbone CNN ringan-menengah (seluruhnya dilatih *end-to-end* pada MFCC, **bukan** SSL backbone beku): `GLAM` (13.287 M, 4.765 GFLOPs), `LIGHT-SERNET` (1.624 M, 0.670 GFLOPs), `Improved-CNN` (0.892 M, 0.197 GFLOPs), `PTDA-DYCNN` (3.061 M, 0.224 GFLOPs).
  - 3 baseline prapemrosesan: (1) *Segmentation* (2 s, overlap 1 s train / 1.6 s test, menyalin label utterance), (2) *Truncation* (fixed 7 s, potong/zero-pad), (3) *Variable-length Input* (seluruh utterance).
- **Protokol split & training (Author statement, PDF p. 8)**:
  - **5-fold random cross-validation** (80% train / 20% test secara acak pada seluruh dataset, **bukan** speaker-independent / leave-one-session-out).
  - Optimizer Adam, weight decay $10^{-6}$, lr $10^{-4}$, batch size 32, 30 epoch.
  - Perangkat yang disebut di Section 3.2 (PDF p. 8): Intel i9-7900X 3.30 GHz, 64 GB RAM, Linux 4.15.0; namun benchmark efisiensi Table 4 (PDF p. 10) diukur pada **NVIDIA RTX 5080 GPU**.

## Dataset / Domain / Sample Size

- **IEMOCAP (improvised, 4 kelas, PDF p. 7-8, Table 1)**: Total `2.943` utterance (Anger `289`, Happy `947`, Sad `608`, Neutral `1.099`). Catatan: jumlah Happy 947 pada subset improvised mengindikasikan kemungkinan penggabungan Excited+Happy atau pemilihan subset tertentu, namun tidak dirinci lebih lanjut.
- **MSP-IMPROV (4 kelas, PDF p. 7-8, Table 1)**: Total `4.379` utterance (Anger `1.303`, Happy `1.226`, Sad `1.021`, Neutral `829`).

## Evaluation Metrics & Statistical Methods

- **Metrik kualitas (PDF p. 8)**: Weighted Accuracy (`WA`), Unweighted Accuracy (`UA`), dan `ACC = (WA+UA)/2` untuk pemilihan hyperparameter; confusion matrix (Figures 2-5).
- **Uji statistik (PDF p. 10, Table 3)**: *Paired t-test* pada 5 fold CV (WA/UA) untuk `AdaPre-Selection` vs 3 baseline; hampir semua pasangan menghasilkan $p < 0.05$, kecuali vs *Truncation* pada `PTDA-DYCNN` MSP-IMPROV ($p = 0.081$).
- **Metrik efisiensi (PDF p. 10, Table 4)**: `GFLOPs`, `Params (M)`, `Time (ms)`, dan `FPS` pada MFCC berukuran `6 x 256` pada **NVIDIA RTX 5080 GPU**. Tidak ada pengukuran latency CPU, RTF, peak RAM/RSS, maupun *segment reduction rate* aktual per dataset.

## Key Findings (Author Statement Only)

- (PDF p. 9, Table 2): `AdaPre-Selection` mencapai WA/UA terbaik di hampir seluruh 4 backbone pada IEMOCAP dan MSP-IMPROV:
  - `GLAM`: IEMOCAP WA `0.753 (+/-0.008)` / UA `0.737 (+/-0.009)` vs Variable-length `0.731/0.719` & Truncation `0.701/0.662`; MSP-IMPROV WA `0.527/0.522` vs `0.488/0.483`.
  - `LIGHT-SERNET`: IEMOCAP WA `0.798/0.771` vs Truncation `0.795/0.763`; MSP-IMPROV `0.558/0.556` vs `0.550/0.546`.
  - `Improved-CNN`: IEMOCAP WA `0.797/0.791` vs Truncation `0.783/0.767`; MSP-IMPROV `0.578/0.574` vs `0.550/0.545`.
  - `PTDA-DYCNN`: IEMOCAP WA `0.771/0.745` vs Segmentation `0.766/0.758` (UA lebih rendah dari Segmentation!); MSP-IMPROV `0.548/0.542` vs Truncation `0.546/0.542`.
- (PDF p. 10, Table 4): Tambahan biaya `AdaPre-Selection` adalah `+0.568 M` parameter (`+0.284 M` untuk `Gshared`) dan `+0.218 GFLOPs`. Pada NVIDIA RTX 5080 GPU (MFCC `6 x 256`), waktu inferensi dan throughput gabungan adalah: `GLAM` `2.769 ms` (`361.1 FPS`), `LIGHT-SERNET` `1.159 ms` (`862.81 FPS`), `Improved-CNN` `0.896 ms` (`1116.07 FPS`), `PTDA-DYCNN` `3.197 ms` (`312.77 FPS`).
- (PDF p. 11): Pada subset pendek $\le 2.5$ s ber-arousal tinggi (Anger/Happiness) dengan `GLAM`, WA naik tipis dari `0.713 -> 0.719` (IEMOCAP) dan `0.404 -> 0.412` (MSP-IMPROV), menunjukkan perilaku *safe pass-through* tanpa degradasi.
- (PDF p. 13-14, Table 5): Ablasi menunjukkan penghapusan `STPS` menimbulkan penurunan terbesar pada `GLAM` IEMOCAP (`-5.4%` WA, `0.753 -> 0.699`), penghapusan `TLS` (panjang dipatok 7 s) menurunkan `GLAM` ke `0.729` (IEMOCAP) dan `0.501` (MSP-IMPROV), sedangkan penghapusan `PEC` menurunkan secara lebih kecil (`0.753 -> 0.747` pada GLAM IEMOCAP, dan `0.558 -> 0.558` pada LIGHT-SERNET MSP-IMPROV).
- (PDF p. 16-18, Figures 6-10): Kinerja terbaik tercapai saat $T_{\max} \le 7\text{ s}$ (IEMOCAP membaik hingga 6 s, MSP-IMPROV hingga 3 s); penulis menyimpulkan `S = 5`, `xi = 0`, `Tmax = 7 s` stabil, dan hanya $\gamma$ yang perlu disetel.

## Explicit Limitations

Author statement:
- (PDF p. 4, 19): Evaluasi terbatas pada ucapan emosional berlakon berbahasa Inggris (*acted English benchmarks*); generalisasi lintas korpus, lintas bahasa (termasuk bahasa tonal seperti Mandarin di mana selisih MFCC dapat menangkap variasi fonologis), dan ucapan spontan belum diverifikasi.
- (PDF p. 19): Hanya beroperasi pada modalitas akustik dan belum melakukan analisis kuantitatif proporsi pasti frame pembawa emosi pada IEMOCAP dan MSP-IMPROV; interpretabilitas juga diakui masih menjadi tantangan terbuka.

Analytical observation:
- **Split tidak speaker-independent (risiko kebocoran penutur serius)**: Section 3.2 (PDF p. 8) menyatakan 5-fold CV membagi dataset secara acak 80/20, bukan *leave-one-session-out* (LOSO) atau *speaker-independent*. Uji *paired t-test* atas 5 fold acak tersebut juga mengabaikan struktur klaster penutur/sesi.
- **Tidak ada pengukuran speedup aktual maupun benchmark CPU**: Table 4 (PDF p. 10) hanya melaporkan angka model *dengan* `AdaPre-Selection` di **NVIDIA RTX 5080 GPU** pada satu tensor MFCC berukuran `6 x 256` (tanpa melaporkan angka baseline *tanpa* `AdaPre-Selection`, tanpa waktu ekstraksi 60-dim MFCC, tanpa variasi panjang utterance nyata, dan tanpa latency/RTF/RAM pada CPU). Bahkan nilai `GFLOPs` di Table 4 secara aritmetika hanyalah penjumlahan langsung GFLOPs backbone penuh di Table 2 + `0.218 GFLOPs` (mis. `4.765 + 0.218 = 4.983`, `0.670 + 0.218 = 0.888`), sehingga **penghematan FLOPs aktual pada backbone akibat pemotongan temporal tidak dibuktikan**!
- **Ketidakkonsistenan teknis internal**:
  1. Eq. (5)-(6) memakai pengurangan $D_{seg} - (D_{0:N_T-N'_T} + X_{0:N_T-N'_T})$ dan relaksasi k-top acak $\xi$, sedangkan Algorithm 1 (PDF p. 6) hanya menulis `s <- Conv_SEG(D)`, `p <- Softmax(s)`, `t* <- argmax(p)` dengan STE tanpa suku pengurang dan tanpa $\xi$.
  2. Spesifikasi hardware Section 3.2 (PDF p. 8) hanya menyebut CPU Intel i9-7900X + 64 GB RAM, sedangkan Section 3.3.1 (PDF p. 10) menyebut NVIDIA RTX 5080 GPU.
  3. Rekomendasi $\gamma$ bertentangan antara p. 17 (`0.001` atau `0.0005`, disertai teks *"when gamma <= 0.005, the performance drops"* yang terbalik dari tren Figure 8) dan p. 18 (`[0.005, 0.01]` sesuai heatmap Figure 10).
  4. Penulis menyebut Emo-DB sebagai *"German spontaneous databases"* (PDF p. 19), padahal Emo-DB adalah korpus berlakon (*acted*).
- **Tidak ada kode resmi** dan **tidak memakai backbone SSL besar beku** (`Emotion2Vec+ Large` ~300 M param); seluruh 4 backbone berukuran 0.89-13.29 M dan dilatih *end-to-end* bersama selector (bukan *frozen downstream backbone*).
- **Kontra-bukti penting terhadap hipotesis durasi 3 s**: Figure 6 (PDF p. 16-17) menunjukkan pada IEMOCAP performa terus meningkat hingga $T_{\max} \approx 6\text{--}7\text{ s}$ (sedangkan di MSP-IMPROV memuncak sekitar 3 s), sehingga pemotongan keras ke 1 segmen pendek 3 s berisiko menurunkan akurasi pada utterance panjang IEMOCAP.

## Critical Appraisal

`Zhao et al. (2026)` adalah **pembanding terdekat sekaligus ancaman kebaruan paling serius** bagi riset kita, karena secara eksplisit telah mendemonstrasikan *learned lightweight pre-selection* berbasis MFCC sebelum backbone SER hanya dengan supervisi label utterance. Oleh karena itu, klaim kebaruan **tidak boleh** berbunyi "penggunaan fitur akustik ringan + selector terlatih sebelum backbone SER". Namun, telaah full-text membongkar celah metodologis dan konseptual yang nyata dan terukur pada Zhao et al.:
1. **Satu rentang kontigu vs subset multi-chunk non-kontigu ber-budget eksplisit**: `AdaPre-Selection` hanya memotong **satu jendela kontigu** ($X' = X(n^{sp}:n^{sp}+N'_T)$) dengan anggaran implisit via rasio $d_g / (d_g + \gamma N_T)$ dan batas atas $T_{\max}$ (bukan kontrol budget $K$ eksplisit). Jika petunjuk emosi terpisah di awal dan akhir utterance panjang, satu jendela kontigu tidak dapat menangkap keduanya sekaligus tanpa menyertakan wilayah tengah yang netral.
2. **End-to-end CNN kecil vs frozen large SSL backbone**: Seluruh backbone Zhao (0.89-13.29 M) menerima MFCC yang sama dan dilatih *jointly* melalui STE. Pada `Emotion2Vec+ Large` (~300 M parameter, input raw waveform 16 kHz, dibekukan untuk efisiensi pelatihan/memori), gradien tidak mengalir balik melalui backbone beku untuk membentuk representasi internalnya, dan transferabilitas selector ringan berbasis MFCC/prosodi ke backbone SSL besar beku belum pernah diuji oleh Zhao.
3. **Ketiadaan bukti efisiensi CPU end-to-end**: Zhao tidak membuktikan pengurangan latensi/RTF/RAM pada CPU terbatas (2 vCPU / 4 GB RAM) maupun speedup aktual dibandingkan full-utterance pada mesin yang sama.
4. **Ketiadaan evaluasi speaker-independent**: Split 5-fold acak membuat angka WA/UA Zhao tidak mencerminkan generalisasi ke penutur baru.

## Relevance to SER Segment Selection Study

Menjadi **pembanding P0 paling kritis** (*G4: learned pre-selection sebelum backbone*) untuk audit kebaruan, desain baseline pembanding *learned contiguous pre-selection* (`B7` kandidat, `PROPOSED`), dan peringatan empiris terkait $T_{\max}$ vs durasi chunk 3 s serta perlunya evaluasi *speaker-independent* dan pengukuran *end-to-end CPU latency/RTF* yang jujur.

## Implications for Proposed Study

- **Persempit dan perkuat klaim kontribusi (`PROPOSED`)**: Posisikan studi bukan sebagai "pre-selection ringan pertama sebelum backbone SER", melainkan evaluasi ketat **seleksi subset multi-chunk non-kontigu berbasis attention-MIL dengan budget eksplisit ($K$ / rasio)** pada fitur akustik ringan di depan **backbone SSL besar beku (`Emotion2Vec+ Large`)**, diuji secara **speaker/session-independent** dengan pengukuran **efisiensi CPU end-to-end aktual (p50/p95 latency, RTF, peak RAM, breakdown overhead)**.
- **Tambahkan kandidat pembanding `B7` (`PROPOSED`, bukan klaim replikasi eksak)**: Karena kode resmi Zhao tidak tersedia dan terdapat ketidakkonsistenan antara Eq. (5)-(6) dan Algorithm 1, jangan menjanjikan replikasi bit-for-bit `AdaPre-Selection`. Sebagai gantinya, rancang baseline *learned contiguous window pre-selection* ber-budget setara (*budget-matched contiguous crop* / adaptasi IEIM-STPS-STE atau *attention-weighted best contiguous span* dengan panjang setara $K$ chunk) pada split dan backbone `Emotion2Vec+ Large` yang identik untuk menguji secara adil apakah subset non-kontigu benar-benar mengungguli satu rentang kontigu.
- **Uji sensitivitas durasi & budget pada RQ3**: Temuan Zhao bahwa IEMOCAP meningkat hingga $T_{\max} \approx 6\text{--}7\text{ s}$ menegaskan bahwa budget terlalu agresif (mis. 1 chunk 3 s) bisa merugikan; kurva Pareto lintas budget (25%/50%/75%/100% serta variasi ukuran chunk) wajib diuji.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-zhao-01-01` | `CLM-SER-01-01` | 4 | Section 2.1.1 | "It is important to note that AdaPre-Selection does not exploit any frame-level or segment-level emotion annotations. The IEIM module computes purely acoustic frame-wise spectral changes, and the subsequent TLS and STPS blocks are trained end-to-end with only the utterance-level emotion label." | `author statement` |
| `ev-zhao-01-02` | `CLM-SER-01-02` | 5 | Section 2.1.2 | "which means that AdapPre-Selection tends to generate a larger selection proportion for the utterance with a larger dg value and less NT value. Furthermore, we control NT′ less than NTmax to avoid selecting too long segments because the sufficient long utterances contain more emotion-unrelated segments" | `author statement` |
| `ev-zhao-01-03` | `CLM-SER-01-03` | 6 | Section 2.1.3 | "Finally, the seletive MFCC segment can be represented by X′ = X(nsp : nsp + N′ T), which is the input feature of the subsequent model extracting high-level emotional representations." | `author statement` |
| `ev-zhao-01-04` | `CLM-SER-01-04` | 7 | Section 2.2 | "AdaPre-Selection is aimed to increase the positive correlation between x and x′ to ensure the selected speech segment carries sufficiently rich emotion information. Therefore, the correlation loss between x and x′ is calculated as a part of loss function." | `author statement` |
| `ev-zhao-01-05` | `CLM-SER-01-05` | 7 | Section 3.1 | "In our experiments, only the utterances of the four basic emotion categories (Angry, Happy, Sad, Neutral) are adopted to be consistent with previous works [9,22]." | `author statement` |
| `ev-zhao-01-06` | `CLM-SER-01-06` | 8 | Section 3.2 | "We calculate the 60-dimensional MFCC as the input feature based on the raw utterances. The employed Short-Time Discrete Fourier Transform (STDFT) is with a Hamming window length of 48 ms and shift of 24 ms." | `author statement` |
| `ev-zhao-01-07` | `CLM-SER-01-07` | 8 | Section 3.2 | "In the training stage, we adopt the 5-fold cross-validation strategy, randomly dividing each dataset into 80% for training and the rest for testing." | `author statement` |
| `ev-zhao-01-08` | `CLM-SER-01-08` | 10 | Section 3.3.1 | "For nearly all combinations of backbones and datasets, AdaPre-Selection achieves statistically significant improvements over the baselines at the p < 0.05 level. On IEMOCAP, all comparisons yield p < 0.01, and on MSP-IMPROV, only the comparison between AdaPre-Selection and Truncation on the PTDA-DYCNN backbone does not reach significance (p = 0.081), which is consistent with the very small WA gap (0.548 vs. 0.546) shown in Table 2." | `author statement` |
| `ev-zhao-01-09` | `CLM-SER-01-09` | 10 | Section 3.3.1 | "As shown in Table 4, all four backbones equipped with AdaPre-Selection deliver low inference latency and high throughput on an NVIDIA RTX 5080 GPU. Despite the front-end adding only 0.218 GFLOPs and 0.568 M parameters, the adaptive temporal reduction allows even the smallest model, Improved-CNN, to achieve an inference time of just 0.896 ms and a throughput of 1116.07 FPS, confirming real-time capability." | `author statement` |
| `ev-zhao-01-10` | `CLM-SER-01-10` | 16 | Section 3.3.3 | "All the models can achieve the best performance when Tmax ≤ 7 s, showing that speech signals shorter than 7 s are insufficient for reliable emotion recognition. Therefore, it is recommended to maintain a minimum sample length of 7 s during preprocessing for SER models." | `author statement` |
| `ev-zhao-01-11` | `CLM-SER-01-11` | 19 | Section 4 | "We recognise that interpretability and cross-lingual generalisation, particularly to tonal languages and spontaneous speech, remain major open challenges in SER. The current study does not fully address these dimensions, and their investigation will be a central focus of our ongoing research." | `author statement` |
| `ev-zhao-01-12` | `CLM-SER-01-12` | 3 | Section 1 | "While these models can produce high-quality attention maps, using them as preprocessing front-ends introduces orders of magnitude more parameters (approximately 95 M for the base models) and substantial computational overhead, rendering them unsuitable for front-end emotion localization." | `author statement` |
| `ev-zhao-01-13` | `CLM-SER-01-13` | 13 | Section 3.3.2 | "Specifically, the removement of the STPS module causes great performance reduction (greatest reduction: −5.4% with GLAM model on IEMOCAP), exhibiting that the STPS module is effective and essential to accurately locate the start point of emotion-relevant segment in speech signals." | `author statement` |

## Verification Status

`VERIFIED` (disinkronkan 1-ke-1 dengan `batch-a-closest-work/evidence-candidates.md` pada recovery `2026-12-10`; 13/13 lolos verifikasi dual-engine `pypdf` + `pdftotext`)

## Last Updated

2026-12-10
