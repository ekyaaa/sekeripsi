# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 2):** Desain fitur akustik buatan tangan (*handcrafted feature engineering*) memerlukan upaya manual besar dan menghambat generalisasi serta inovasi pada tugas SER kompleks. Survei ini merupakan tinjauan komprehensif pertama yang memetakan *deep representation learning* untuk SER across *supervised*, *unsupervised*, *semi-supervised*, *transfer/self-supervised*, dan *deep reinforcement learning* beserta tantangan datanya.

## Methodology & Experimental Setup

- **Sifat studi:** Survei literatur sistematis naratif (mencari IEEE Xplore, Springer, Elsevier, Google Scholar; tanpa eksperimen empiris atau benchmark ulang sendiri).
- **Cakupan teknik representasi & temporal modeling (PDF pp. 3-15):**
  - *Handcrafted vs Learned:* MFCCs (menyoroti bahwa langkah DCT terakhir membuang relasi spasial sehingga LogMel lebih sering dipakai DL) dan GeMAPS/eGeMAPS (`[19]`) vs *end-to-end representation learning*.
  - *Temporal modeling & attention:* membandingkan HMM (memori terbatas pada state diskrit), LSTM/GRU/BiLSTM (mahal akibat *back-propagation through time* / BPTT), Transformer (*self-attention* untuk konteks temporal jarak jauh dengan kompleksitas komputasi lebih efisien dibanding BPTT, PDF p. 14), serta mekanisme attention untuk fokus pada komponen *affect-salient* (PDF p. 7).
  - *Self-supervised representation learning (Sec. 3.4.3, PDF pp. 11-12):* mendefinisikan SSL sebagai paradigma berbasis *pretext task* pada data tidak berlabel dalam jumlah besar tanpa keharusan kesamaan label dengan tugas hilir.
- **Celah cakupan (Observed gap):** Tidak membahas formulasi **Multiple Instance Learning (MIL)** dan tidak membahas **hard segment selection / pre-selection sebelum backbone SSL berukuran besar** untuk efisiensi inferensi CPU. Hanya menyinggung secara umum efisiensi komputasi edge/on-device pada aspek privasi & transmisi fitur ringan (Sec. 4.4, PDF p. 13) serta keunggulan konseptual Transformer atas BPTT (Sec. 5.2, PDF p. 14).

## Dataset / Domain / Sample Size

- Mengelompokkan korpus menjadi `simulated` (acted), `elicited` (induced), dan `natural` (PDF p. 6), serta merinci 8 korpus utama pada Table 4 (PDF p. 7: `EMODB`, `MSP-IMPROV`, `MSP-Podcast`, `SEMAINE`, `IEMOCAP`, `EMOVO`, `RECOLA`, `CMU-MOSEI`).
- Menggarisbawahi bahwa mayoritas korpus lab berisikan ekspresi akting yang dianotasi penilai manusia sebagai *"outer emotion"*, yang dapat berbeda jauh dari *"inner emotion"* penutur (PDF p. 13).

## Evaluation Metrics & Statistical Methods

- Tidak menjalankan pengujian statistik sendiri; memetakan standar evaluasi lapangan (PDF p. 6, Sec. 2.5):
  - Untuk klasifikasi kategorikal pada data tidak seimbang: **`UA` / `UAR`** (*unweighted average recall*, diperkenalkan sejak Interspeech 2009 Emotion Challenge `[86]`, ID `40` di korpus lokal).
  - Untuk regresi dimensional (arousal, valence, dominance): **`MSE`** dan **`CCC`** (*concordance correlation coefficient*).

## Key Findings (Author Statement Only)

- (PDF p. 2): Konten linguistik eksplisit bersifat bergantung bahasa dan sulit digeneralisasi lintas bahasa, sedangkan sinyal paralinguistik akustik menjadi indikator kuat emosi dasar lintas bahasa.
- (PDF pp. 3-4, Sec. 2.1): Rekayasa fitur manual membutuhkan usaha besar dan kurang tergeneralisasi ke tugas baru, sedangkan MFCC kehilangan struktur spasial akibat tahap DCT sehingga LogMel serta representasi DL banyak diadopsi; set minimalis GeMAPS/eGeMAPS dirancang untuk mengindeks perubahan fisiologis produksi suara dan ekstraksi otomatis.
- (PDF p. 6, Sec. 2.5): Karena data emosi naturalistik sering tidak seimbang antar kelas, `UA`/`UAR` digunakan sebagai metrik standar sejak Interspeech 2009 Emotion Challenge.
- (PDF p. 7, Sec. 3.1): Mekanisme *attention* membantu jaringan fokus pada komponen ucapan yang menonjol secara afektif (*affect-salient components*), meningkatkan performa SER.
- (PDF pp. 11-12, Sec. 3.4.3): *Self-supervised representation learning* melepaskan ketergantungan kesamaan distribusi/label data tak berlabel dan muncul sebagai arah kunci pemanfaatan korpus audio besar tanpa anotasi mahal, namun eksplorasinya di SER masih pada tahap awal (saat survei disusun tahun 2021).
- (PDF pp. 12-13, Sec. 4.1-4.3): Tantangan fundamental representasi bicara adalah **entanglement** (pesan linguistik, gender, usia, kesehatan, kepribadian, mood, dan emosi tercampur dalam satu manifold ucapan), keterbatasan ukuran dan bias akting (*outer vs inner emotion*), serta penurunan tajam performa pada variasi korpus dan bahasa.
- (PDF p. 14, Sec. 5.2): Tidak ada satu arsitektur tunggal yang secara mutlak unggul di semua pengaturan karena hasil amat bergantung pada desain, pra-latih, dan penyetelan; Transformer mulai menggeser RNN karena mampu memodelkan konteks temporal tanpa BPTT sekuensial yang mahal.

## Explicit Limitations

Author statement:
- (PDF pp. 12-15): Representasi *unsupervised* dan adaptasi domain murni sering tertinggal dari model *supervised* jika tanpa *fine-tuning* atau pra-latih tepat; model generatif (GAN) sulit konvergen pada data emosi kecil; model *self-supervised* perlu eksplorasi lebih jauh di SER; dan aspek privasi serta kerentanan serangan adversarial masih terbuka.

Analytical observation:
- **Gap temporal pasca-2021 (Observed gap):** Karena manuskrip diterima pada 2021 (terbit cetak 2023), survei ini berhenti sebelum era `HuBERT` (2021), `WavLM` (2022), `Vesper` (2023/2024), dan `emotion2vec` (2024). Oleh karena itu, pembuktian empiris *SSL transformers* modern untuk SER wajib merujuk `Wagner (09)`, `Pepino (10)`, `Ma emotion2vec (02)`, `EmoBox (08)`, dan `Vesper (42)` (Batch C), bukan `Latif et al. (2023)` saja.
- **Tidak adanya jalur seleksi segmen hemat CPU maupun MIL:** Survei ini menempatkan fitur buatan tangan (MFCC/GeMAPS) vs *deep representation learning* secara dikotomis sebagai alternatif berurutan, belum membahas paradigma hibrid di mana fitur akustik ringan menggerakkan **selector MIL** sebelum memanggil model **deep SSL representation beku**.

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Sangat berkualitas untuk fondasi konseptual BAB II pada empat tema utama: (1) evolusi *handcrafted features* (MFCC, LogMel, GeMAPS) menuju *deep & self-supervised representation learning*, (2) justifikasi metrik `UAR` akibat ketidakseimbangan kelas (`ev-latif-26-03`), (3) sifat *entanglement* sinyal ucapan dan batas anotasi *outer vs inner emotion*, serta (4) posisi transisi RNN -> Transformer dan pentingnya *affect-salient modeling*.
- **Kedisiplinan rujukan:** Studi primer di Tabel 5 (`Lee 2015`, `Aldeneh 2017`, `Siriwardhana 2020`, `Pepino` yang belum terbit saat itu, dll.) tidak boleh dikutip sebagai temuan langsung kecuali tersedia di korpus lokal (hanya `Eyben GeMAPS` ID `12`, `Bertero` ID `18` / konferensi lebih awal, dan `Schuller IS09` ID `40` yang tersedia lokal).

## Implications for Proposed Study

- **Menjembatani dikotomi Latif et al. di BAB II (`PROPOSED`):** Narasi BAB II dapat menggunakan Latif et al. (2023) untuk menjelaskan mengapa field SER beralih dari fitur manual ke SSL (`Sec. 2.1, 3.4.3`), lalu memosisikan skripsi sebagai **sintesis komplementer**: memanfaatkan fitur akustik ringan (`Sec. 2.1`) bukan untuk menggantikan representasi SSL, melainkan sebagai sinyal pemeringkatan murah bagi selector MIL sebelum memanggil backbone SSL beku (`Emotion2Vec+ Large`).
- **Pembatasan klaim klinis & interpretasi label:** Pernyataan mengenai *outer emotion* (hasil persepsi penilai) vs *inner emotion* dan tercampurnya faktor kesehatan/kepribadian/emosi (`ev-latif-26-05`, `ev-latif-26-06`) memperkuat non-goal skripsi bahwa SER hanya memodelkan label emosi akustik korpus, bukan diagnosis psikologis/klinis.

## Relevance to SER Segment Selection Study

Survei landasan utama transisi fitur manual ke *deep & self-supervised representation learning* di SER (G1/G2): menjelaskan alasan ilmiah SSL, masalah *entanglement*, *outer vs inner emotion*, peran attention pada *affect-salient segments*, serta dasar metrik UAR dan CCC.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-latif-26-01` | `CLM-SER-26-01` | 2 | Section 1 | "The paralinguistic content of speech, on the other hand, provides an immense body of acoustic features that can be used to encode the emotional state of the speaker." | `author statement` |
| `ev-latif-26-02` | `CLM-SER-26-02` | 3 | Section 2.1 | "Although feature engineering techniques can help improve the SER performance, the downside is that these techniques are labour-intensive and time-consuming." | `author statement` |
| `ev-latif-26-03` | `CLM-SER-26-03` | 6 | Section 2.5 | "However, as data is often imbalanced across the classes, in naturalistic emotion corpora, the accuracy is usually used as so-called unweighted accuracy (UA) or unweighted average recall (UAR), representing the average recall across classes, unweighted by the number of instances per classes." | `author statement` |
| `ev-latif-26-04` | `CLM-SER-26-04` | 7 | Section 3.1 | "In these studies, the authors show that attention mechanisms enable networks to focus on affect-salient components and extract emotional representations from speech sentences, which help to improve the performance of the system." | `author statement` |
| `ev-latif-26-05` | `CLM-SER-26-05` | 11 | Section 3.4.3 | "Self-supervised representation learning utilises both labelled and unlabelled data. However, unlabelled data do not need to belong to the same class labels or generative distribution as the labelled data." | `author statement` |
| `ev-latif-26-06` | `CLM-SER-26-06` | 12 | Section 4.1 | "Speech signals have complex manifolds [195] that inherently embody information related to the message as well as the speaker's gender, age, health status, personality, friendliness, mood, and emotion. These types of information are entangled together [40], and training DL models for disentanglement of emotional representations from other attributes (in a latent space) is a difficult task and has been a long-standing goal in SER." | `author statement` |
| `ev-latif-26-07` | `CLM-SER-26-07` | 13 | Section 4.2 | "Most importantly, these corpora are annotated by human raters as an 'outer emotion', which can be highly different from the 'inner emotion' of an individual." | `author statement` |
| `ev-latif-26-08` | `CLM-SER-26-08` | 14 | Section 5.2 | "Recently, Transformers solve this issue by utilising the self-attention mechanism for learning temporal correlations from the sequential data [184]. This makes Transformers capable of capturing more temporal contexts with less computation complexity." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
