# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1):** Meskipun IEMOCAP menjadi korpus rujukan paling luas dalam SER, publikasi ilmiah menerapkan asumsi pemetaan kelas, subset data, dan pemisahan penutur yang sangat beragam sehingga perbandingan langsung yang adil, generalisasi, dan reproduksibilitas menjadi terhambat. Paper bertujuan (1) mengidentifikasi keterbatasan metodologis dalam protokol evaluasi IEMOCAP dan menyusun pedoman evaluasi standar, serta (2) menguji secara empiris reproduksibilitas studi SER ber-kode terbuka.

## Methodology & Experimental Setup

- **Studi literatur terstruktur (PDF pp. 2-4):** Mengumpulkan dan mengklasifikasikan hasil publikasi SER mutakhir pada IEMOCAP ke dalam dua tabel terpisah: *Speaker Dependent* (Table 1, 12 baris) dan *Speaker Independent* (Table 2, 14 baris), mencatat ketersediaan kode, fitur akustik (MFCC, spektrogram, wav2vec 2.0, HuBERT, CAP, TRILLSSON), metrik UA/WA, skema cross-validation, serta deviasi subset/label.
- **Studi reproduksibilitas empiris (PDF p. 4):** Mengevaluasi 9 publikasi open-source dari Table 1 dan Table 2 dengan melatih ulang dari awal (atau menggunakan bobot yang dibagikan) mengikuti protokol terstandar Section 3.3 (`N = 5,531`, 4 kelas `neutral, sad, angry, happy+excited`, 10-fold SI CV dengan 8 penutur train, 1 penutur val, 1 penutur test).
- **Pengukuran efisiensi inferensi / perangkat keras:** `Not reported` (fokus paper sepenuhnya pada protokol evaluasi, kebocoran data, dan reproduksibilitas akurasi).

## Dataset / Domain / Sample Size

- **IEMOCAP (PDF p. 2, Section 3.1):** 5 sesi interaksi dyadic, masing-masing antara 1 penutur pria dan 1 wanita unik (total 10 penutur), gabungan percakapan *scripted* dan *improvised*, dianotasi oleh 3 anotator (label diskrit + dimensi valence/dominance/activation).
- **Subset 4 kelas standar (PDF p. 2):** Mempertahankan `{neutral, happy, sad, angry, excited}` dan menggabungkan `happy + excited` -> total **`N = 5,531`** sampel dengan distribusi `{neutral: 1708, happy+excited: 1636, sad: 1103, angry: 1084}`, durasi rata-rata **`~4.5` detik**, total **`7` jam** audio dari 10 penutur.

## Evaluation Metrics & Statistical Methods

- **Metrik (PDF pp. 2-4):** Weighted Accuracy (`WA`, persentase prediksi benar keseluruhan) dan Unweighted Accuracy (`UA`, rata-rata recall per kelas). Catatan: Table 3 studi reproduksibilitas hanya melaporkan `WA (%)`.
- **Perbedaan skema SI cross-validation (PDF pp. 2, 4):**
  - **5-fold leave-one-session-out (LOSO session):** 4 sesi (8 penutur) untuk train (biasanya 2 penutur / 1 sesi disisihkan untuk validasi) dan 1 sesi (2 penutur) untuk test.
  - **10-fold leave-one-speaker-out (LOSO speaker):** 1 penutur untuk test, 8 penutur untuk train, dan 1 penutur untuk validasi.
  - **Held-out single session (Table 2 baris 13-14):** hanya Session 05 (`05M` dan `05F`) sebagai test set (tidak dievaluasi pada 4 sesi lain).
- **Uji signifikansi statistik / variabilitas antar-fold:** `Not reported` (hanya rata-rata titik WA/UA tanpa SD atau uji hipotesis).

## Key Findings (Author Statement Only)

- (PDF pp. 2-3, Section 3.2.1 & Table 1-2): Evaluasi *Speaker Dependent* (SD) dengan pembagian acak memungkinkan identitas penutur tumpang tindih antara train dan test sehingga sistem dapat mengeksploitasi korelasi semu dan tampak berkinerja tinggi secara menyesatkan. Contoh perbandingan pada paper yang sama di Table 1 vs Table 2: `Feng et al. [8]` turun dari `75.5%` WA (SD 5-fold) menjadi `68.63%` WA (SI 10-fold); `Wang et al. [14]` HuBERT turun dari `79.58%` WA (SD 5-fold) menjadi `73.01%` WA (SI 10-fold), dan wav2vec 2.0 dari `77.47%` menjadi `70.99%`; `Gat et al. [15]` HuBERT dari `81.0%` (SD 5-fold) menjadi `74.2%` (SI 5-fold).
- (PDF p. 3, Section 3.2.2): Evaluasi hanya pada subset *improvised* (mengabaikan *scripted*) membatasi komparabilitas; pada Table 1 baris 9-10, performa pada *improvised* jauh lebih tinggi daripada *scripted* (`Zhu & Li`: `81.18%` WA improvised vs `71.44%` scripted; `Xu et al.`: `76.18%` vs `65.90%`).
- (PDF pp. 3-4, Section 3.2.3 & Section 4): Membuang kelas `happy` dan hanya memakai `excited` menciptakan cabang protokol tidak sebanding. Ketika arsitektur GLAM (`Zhu & Li [5]`) dilatih ulang dengan memasukkan kelas `happy` di bawah protokol standar Section 3.3, WA anjlok signifikan ke **`63.82%`** (Table 3), jauh di bawah klaim SD `73.70%` (Table 1).
- (PDF p. 4, Section 3.3): Penulis merekomendasikan pedoman minimum IEMOCAP: (1) 4 kelas `neutral, sad, angry, happy+excited` (`N = 5,531`), dan (2) 10-fold SI CV (8 train, 1 val, 1 test). Penulis mencatat bahwa 5-fold dan 10-fold sama-sama pilihan wajar, namun 10-fold memakai lebih banyak data latih per fold sehingga menghasilkan WA dan UA sedikit lebih tinggi.
- (PDF p. 4, Section 4 & Table 3): Dari 9 studi open-source yang diuji, hanya 2 (`Cai et al. [18]` dan `Shor & Venugopalan [22]`, yang terakhir hanya bobot backbone) yang merilis checkpoint terlatih; 5 metode berhasil direproduksi (`Cai 78.15%`, `Shor & Ven. 68.05%`, `Aftab 71.43%`, `Zou 69.2%`, `Wang 69.61%` WA), sementara 3 codebase (`Feng [8]`, `Xu [27]`, `Xu [6]`) error atau tidak terawat dan 1 (`Zhu & Li [5]`) gagal mempertahankan kinerja pada protokol standar.

## Explicit Limitations

Author statement:
- (PDF p. 2): IEMOCAP memiliki ukuran data terbatas (`7` jam setelah filtering) dan distribusi kelas tidak seimbang (didominasi `neutral` dan `happy+excited`), membuat model berkapasitas besar rentan *overfitting* dan bias kelas.
- (PDF p. 4): Tidak memeriksa ulang reproduksibilitas `Yang et al. [17]` dan `Pepino et al. [16]` karena dianggap sangat mirip dengan `Wang et al. [14]`.

Analytical observation:
- **Risiko kebocoran sesi pada 10-fold leave-one-speaker-out (Analytical inference):** Meskipun Section 3.3 merekomendasikan 10-fold *leave-one-speaker-out*, dalam IEMOCAP setiap sesi adalah percakapan dyadic antara 2 penutur di ruangan/skrip yang sama. Memisahkan hanya 1 penutur untuk test berarti pasangan bicaranya (*dyadic partner*) dari sesi, topik skrip, dan kondisi akustik/crosstalk yang sama tetap berada di train/val set. Oleh karena itu, **5-fold leave-one-session-out** secara ketat lebih kuat mencegah kebocoran sesi/skrip/crosstalk dibandingkan 10-fold speaker CV, meski memiliki data latih per fold sedikit lebih kecil.
- **Absennya Macro F1 dan variabilitas antar-fold (Analytical inference):** Table 3 hanya melaporkan WA (%) tanpa UA/Macro F1 dan tanpa simpangan baku antar-fold, padahal Section 3.1 sendiri menyoroti ketidakseimbangan kelas IEMOCAP.
- **Belum mencakup risiko kontaminasi pra-latih SSL modern:** Paper (ICASSP 2023) tidak membahas kasus ketika backbone foundation model (seperti `emotion2vec` / `emotion2vec+`) telah terpapar audio atau label IEMOCAP pada tahap pra-latih/fine-tuning hulu.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Sangat kuat dan bernilai tinggi sebagai *reality check* empiris. Pengujian ulang terhadap 9 codebase nyata (termasuk pembuktian kejatuhan GLAM ke `63.82%` WA saat kelas `happy` dimasukkan dan protokol SI ditegakkan) menyediakan bukti tak terbantahkan bahwa angka IEMOCAP di literatur tidak boleh dibandingkan lintas protokol yang berbeda.
- **Nuansa penting untuk pemilihan 5-fold vs 10-fold:** Meskipun Antoniou et al. memilih 10-fold sebagai patokan minimal karena umum dipakai beberapa paper [4, 10, 14, 18], catatan mereka sendiri bahwa 5-fold dan 10-fold sama-sama wajar memberi ruang metodologis bagi skripsi ini untuk memprioritaskan **5-fold leave-one-session-out** demi mengisolasi seluruh sesi dyadic (mencegah kebocoran pasangan bicara dan *crosstalk*), sambil mencatat secara eksplisit perbedaan 5-fold session vs 10-fold speaker.

## Implications for Proposed Study

- **Kunci protokol IEMOCAP (`PROPOSED`):** Jika IEMOCAP digunakan, wajib memakai 4 kelas standar (`neutral, happy+excited, sad, angry`; `N = 5,531`), mencakup *scripted + improvised* (bila dianalisis terpisah, laporkan keduanya secara transparan), dan **dilarang keras** menggunakan random split *speaker-dependent*.
- **Pemisahan 5-fold LOSO session vs 10-fold LOSO speaker:** Tegakkan perbedaan eksplisit keduanya. Pada `methodology.md`, 5-fold *leave-one-session-out* (3 sesi train, 1 sesi val, 1 sesi test; atau 4 sesi train dengan val terpisah di dalam train) lebih aman terhadap *session/dyadic leakage*, dan tidak boleh dibandingkan langsung dengan angka literatur 10-fold speaker atau SD tanpa catatan protokol.
- **Standar reproduksibilitas & pembanding fair:** Seluruh pembanding (`B0-B6`) harus dievaluasi pada partisi fold dan himpunan label yang identik, dengan pelaporan WA, UAR (UA), dan Macro F1 per fold serta skrip evaluasi yang dapat direproduksi.
- **Batas jangkauan protokol SI:** Kepatuhan pada pedoman Antoniou et al. hanya mencegah *downstream speaker/session leakage*, **tidak** menghapus potensi kontaminasi hulu jika backbone (`Emotion2Vec+ Large`) pernah terpapar IEMOCAP melalui `Emo-262` / `EmoBox`.

## Relevance to SER Segment Selection Study

Landasan utama evaluasi *speaker/session-independent* dan anti-leakage pada IEMOCAP (G8): memverifikasi definisi subset `N = 5,531` (~4.5 s rata-rata), membuktikan inflasi 6-10% akibat protokol SD/subset-selektif, membedakan 5-fold session vs 10-fold speaker CV, dan menjadi acuan disiplin perbandingan fair antar baseline `B0-B6`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-antoniou-07-01` | `CLM-SER-07-01` | 2 | Section 3.1 | "This process leads to a dataset of N = 5531 samples, with a distribution of {1708, 1636, 1103, 1084} examples for the {neutral, happy, sad, angry} classes, respectively. After the filtering procedure, the dataset ends up with audio segments of average duration of ∼4.5 seconds, leading to 7 hours of speech data, coming from 10 different speakers." | `author statement` |
| `ev-antoniou-07-02` | `CLM-SER-07-02` | 2 | Section 3.2.1 | "In speech related applications with multiple speakers, it is crucial to guarantee that the speakers on test data are not present in the training set. Otherwise, the system may deceptively appear to be highly performing, whereas in reality it may be the case that it only learns to exploit spurious correlations in an optimal way." | `author statement` |
| `ev-antoniou-07-03` | `CLM-SER-07-03` | 2 | Section 3.2.1 | "There are two prevalent ways to perform SI evaluations on IEMOCAP: (1) 5-fold cross validation (or leave-one-session-out), where in each turn four sessions (with eight speakers) are used as training data and one session (with two speakers) as test data and (2) 10-fold cross validation (or leave-one-speaker-out), where one speaker is kept for test and the other nine for training set." | `author statement` |
| `ev-antoniou-07-04` | `CLM-SER-07-04` | 3 | Section 3.2.1 | "Besides the obvious violation of speaker independence, the random split limits the possibility of comparisons only to the very specific baselines used in the respective works, and limits generalization." | `author statement` |
| `ev-antoniou-07-05` | `CLM-SER-07-05` | 3 | Section 3.2.2 | "A desirable solution to this challenge would be to perform – and make available – evaluation on both improvised and scripted data, and report results about each data part separately." | `author statement` |
| `ev-antoniou-07-06` | `CLM-SER-07-06` | 4 | Section 3.3 | "For the number of folds during cross-validation, we remark that both 5-fold and 10-fold evaluations are equally reasonable choices, with the latter case using more training data per fold, hence leading to slightly higher WA and UA metrics." | `author statement` |
| `ev-antoniou-07-07` | `CLM-SER-07-07` | 4 | Section 4 | "First, we remark that, despite uploading their code, the majority of researchers omit to include checkpoints of the trained models. Notably, only two of the examined works [18, 22] share trained weights, which makes the reproduciblity process much easier." | `author statement` |
| `ev-antoniou-07-08` | `CLM-SER-07-08` | 4 | Section 4 | "However, when we attempt to retrain the model by including the data from the closely related happy class, we obtain a significant performance drop. This is evidence that a simple assumption (here, to dismiss happy examples) can lead to an incomplete view about a model’s effectiveness." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
