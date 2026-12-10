# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF pp. 1-2, 5):** Pertumbuhan pesat teknik *deep learning* (DL) dalam *Multiple Instance Learning* (MIL) antara 2016-2024 menghasilkan variasi arsitektur dan strategi agregasi yang luas tanpa pemetaan terpadu yang memperhitungkan perkembangan pasca-2020 (seperti Transformer/ViT, attention hybrid, GNN, dan model mutakhir). Survei sistematis (*Systematic Literature Review*, SLR) ini meninjau **173 artikel** periode 2016-2024 untuk memetakan asumsi MIL, taksonomi arsitektur DL-MIL, strategi pooling, domain aplikasi, ketersediaan dataset, tren evolusi, serta tantangan skalabilitas dan komputasi.

## Methodology & Experimental Setup

- **Sifat studi:** *Systematic Literature Review* (SLR) atas 173 studi DL-MIL terpublikasi tahun 2016-2024 (bukan studi eksperimental/benchmark ulang baru).
- **Taksonomi konseptual MIL (PDF p. 3, Fig. 1; p. 20, Fig. 4):**
  - Membagi pendekatan MIL menjadi **Instance-Based** (*Standard Assumption* vs *Extended/Collective Assumption*) dan **Bag-Based** (*Original Space* vs *Mapped/Embedded Space*).
  - Memetakan model DL ke kategori Discriminative (MLP, CNN, RNN), Generative (AE), dan Hybrid (CNN+Attention sebagai kelompok terbanyak yaitu 54 studi, CNN+RNN, ViT+Attention, LSTM+Attention, GNN, LLM/VLM, State Space Models).
- **Pemetaan strategi pooling (PDF pp. 15, 18, 33):** Membedakan hard/single-instance pooling (`max pooling`, `mean pooling`, `ROI pooling`) yang identik dengan *Standard Assumption*, versus *soft pooling* (`attention-based pooling`, `top-k pooling`) yang selaras dengan *Extended Assumption* karena memberi bobot kontribusi beberapa instance secara halus.
- **Celah cakupan terkait skripsi (Observed gap):** Walaupun menyentuh domain audio (`Sec. V-D`, p. 25) dan mencantumkan *top-k pooling* sebagai variasi agregasi hybrid (`p. 18`), survei ini **tidak** membedakan atau menguji penggunaan selector MIL ringan **sebelum encoder SSL besar (`Emotion2Vec+ Large`)** untuk efisiensi inferensi CPU; seluruh pembahasan difokuskan pada arsitektur MIL sebagai aggregator atau classifier hilir.

## Dataset / Domain / Sample Size

- **Distribusi domain aplikasi (PDF pp. 20-29):** Didominasi oleh *Medical Imaging / Histopathology WSI* dan *Computer Vision*.
- **Cakupan domain Audio (`Sec. V-D` p. 25 & `Table 7` p. 29 - terverifikasi via inspeksi visual `Table 7`):**
  - Pada `Table 7` (Video and Audio Datasets, p. 29), seluruh korpus audio di 173 studi SLR hanya mencakup tiga dataset: **`IEMOCAP`** (hanya merujuk satu studi `[14]` yaitu Mao et al., 2019), **`AudioSet`** (`[24, 25, 84, 140]`), dan **`DCASE2017-Task4`** (`[84, 140]`).
  - Temuan ini membuktikan secara terukur bahwa di antara 173 studi DL-MIL (2016-2024), penerapan MIL pada SER (`IEMOCAP`) masih sangat terbatas dibanding dominasi WSI medis dan *audio tagging*.

## Evaluation Metrics & Statistical Methods

- Tidak menjalankan pengujian empiris atau uji statistik baru; melakukan sintesis tren kuantitatif jumlah publikasi per kategori (2016-2024) dan per tahun (mis. `Fig. 10`, p. 34).

## Key Findings (Author Statement Only)

- (PDF p. 3, Sec. II-A.1): MIL termasuk *weakly supervised learning* karena label hanya diberikan pada level bag (*bag-level annotations*) sementara label sejati tiap instance tidak diketahui.
- (PDF p. 3, Sec. II-A.2): **Standard assumption** menyatakan bag positif jika dan hanya jika minimal satu instance positif; **Extended assumption** memperlonggar syarat tersebut ke mekanisme lebih fleksibel (misalnya ambang batas jumlah instance positif atau kontribusi probabilistik beberapa instance).
- (PDF p. 7, Sec. IV-A.1.a): Mengutip `[14]` (Mao et al., 2019) bahwa ujaran beremosi dapat dimodelkan sebagai bag dari sub-segmen, namun memakai *statistical pooling* alih-alih *strict max-pooling* untuk ketahanan klasifikasi. *(Catatan disiplin sumber: rincian metode Mao 2019 wajib dibuktikan langsung dari PDF Mao pada Batch B, bukan dari ringkasan sekunder Jalil & Zafra).*
- (PDF p. 15, Sec. IV-A.3.9 & p. 18, Sec. IV-B.1): *Attention-based MIL pooling* menghasilkan bobot kepentingan antar-instance (*not all instances are equally significant*), dan model hybrid sering memakai *extended hypothesis* lewat *soft pooling* (seperti `attention-based` atau `top-k pooling`).
- (PDF p. 25, Sec. V-D): Berbeda dengan citra yang didominasi relasi spasial, sinyal audio menuntut penangkapan informasi lintas skala waktu (*multiple time scales*), dan anotasi audio umumnya bersifat lemah di level klip alih-alih frame/event spesifik.
- (PDF pp. 33-34, Sec. VII-A & `Fig. 10` p. 34 terverifikasi visual): Mayoritas penelitian DL-MIL terbaru (>60%) menggunakan *extended/generalized hypotheses* (pada `Fig. 10` p. 34: meningkat dari 2 studi pada 2016 menjadi **27 studi pada 2024**), sedangkan *standard hypothesis* menyusut (menjadi **4 studi pada 2024**).
- (PDF pp. 33-34, Sec. VII-B.2 & VII-B.4): Strategi pooling harus adaptif terhadap variasi komposisi bag, dan **pelatihan deep MIL mahal secara komputasi terutama ketika bag berukuran besar atau ruang fitur berdimensi tinggi**.

## Explicit Limitations

Author statement:
- (PDF pp. 33-34): Kurangnya strategi pooling adaptif yang sesuai karakteristik bag, ketergantungan pada fitur berdimensi tinggi dan ukuran bag besar yang menaikkan beban komputasi, masalah ketimpangan kelas, kebutuhan interpretabilitas yang andal, serta keterbatasan dataset anotasi instance-level untuk validasi.

Analytical observation:
- **Kesalahan/kelalaian editorial pada naskah sumber:** Pada PDF pp. 25-26 (`Section V-D` dan `Section V-E`), teks cetakan asli memuat placeholder `"only X% of MIL-based DL models"` yang lupa diisi oleh penulis/penerbit. Angka `"X%"` tersebut tidak boleh dikutip atau ditebak.
- **Risiko transfer domain dari WSI/Vision ke SER:** Karena mayoritas besar dari 173 artikel berasal dari WSI medis (*binary tumor/non-tumor*, *standard MIL assumption* sering masuk akal untuk deteksi lesi lokal), hasil atau intuisi pooling tersebut tidak otomatis berlaku untuk **SER multikelas** dengan emosi yang tersebar non-stasioner di beberapa bagian ujaran.
- **Perbedaan peran `top-k pooling` vs `hard top-K pre-selection`:** Pada `ev-jalil-29-05` (p. 18), `attention-based` atau `top-k pooling` dikategorikan sebagai metode agregasi model hybrid setelah ekstraksi fitur seluruh instance, bukan selector berbiaya rendah untuk melewatkan eksekusi encoder SSL besar (`Emotion2Vec+ Large`) pada chunk yang tidak terpilih.

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Sangat kuat dan mutakhir (terbit Oktober 2025, SLR 173 studi 2016-2024) untuk: (1) definisi formal MIL dan *weakly supervised learning* (`ev-jalil-29-01`), (2) distingsi *Standard Assumption* vs *Extended Assumption* beserta bukti pergeseran literatur menuju *Extended Hypothesis* >60% (`ev-jalil-29-02`, `ev-jalil-29-07`), (3) pemosisian `attention-based` dan `top-k pooling` (`ev-jalil-29-04`, `ev-jalil-29-05`), (4) karakteristik sinyal audio multi-skala waktu dan kelangkaan studi SER di literatur MIL (`ev-jalil-29-06`, `Table 7` p. 29), serta (5) peringatan biaya komputasi deep MIL pada fitur berdimensi tinggi/bag besar (`ev-jalil-29-09`).
- **Kewajiban audit primer:** Semua klaim mengenai `Mao et al. (2019)` `[14]` atau dataset `AudioSet`/`DCASE` harus dirujuk ke PDF primernya (Mao 2019 ada di Batch B); Jalil & Zafra (2025) hanya sah sebagai bukti meta-sintesis SLR.

## Implications for Proposed Study

- **Dasar teoritis pilihan Extended Hypothesis & Attention MIL untuk SER (`RQ1`):** Pergeseran >60% literatur menuju *Extended Assumption* (`ev-jalil-29-02`, `ev-jalil-29-07`) dan pemakaian bobot *attention* (`ev-jalil-29-04`) mendukung pendekatan di mana beberapa segmen ujaran (*top-K chunks*) berkontribusi kolektif menentukan emosi utterance, bukan mengandalkan satu segmen ekstrem tunggal (*strict max-pooling*).
- **Argumen desain fitur ringan pada modul MIL (`RQ2`):** Temuan `ev-jalil-29-09` (pelatihan/eksekusi MIL mahal bila ruang fitur berdimensi tinggi dan bag besar) memberi justifikasi konseptual mengapa modul *attention MIL selector* pada skripsi **PROPOSED** mengonsumsi **fitur akustik ringan** terlebih dahulu sebelum memanggil `Emotion2Vec+ Large` (1024-dim / encoder transformer berat) hanya pada subset `K` chunk terpilih.
- **Lead primer penting yang perlu diajukan ke koordinator:** `Foulds & Frank (2010)` (taksonomi asumsi MIL `[7]`), `Carbonneau et al. (2018)` (karakteristik masalah MIL `[8]`), `Amores (2013)` (`[9]`). *(Ilse et al. 2018 sudah tersedia sebagai ID `03`; Wang et al. 2019 untuk audio event detection ada di leads sebagai `L39`)*.

## Relevance to SER Segment Selection Study

Survei SLR MIL mutakhir (G3): landasan utama BAB II untuk definisi *weakly supervised MIL*, distingsi *Standard vs Extended assumptions*, posisi `attention` & `top-k pooling`, perbedaan domain spasial citra vs temporal audio, bukti minimnya studi SER pada korpus DL-MIL (`IEMOCAP` hanya `[14]` di `Table 7`), serta peringatan kompleksitas komputasi fitur berdimensi tinggi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-jalil-29-01` | `CLM-SER-29-01` | 3 | Section II-A.1 | "Unlike traditional supervised learning, where each sample is explicitly labeled, MIL only provides aggregate information about groups of instances (bags), making it a form of weakly supervised learning. This weak supervision arises because the true labels of individual instances remain unknown, requiring the model to infer their relevance based on bag-level annotations." | `author statement` |
| `ev-jalil-29-02` | `CLM-SER-29-02` | 3 | Section II-A.2 | "Standard assumption: This assumption states that a bag is positive if and only if at least one of its instances is positive. Otherwise, the bag is negative. This is the most traditional assumption in MIL and aligns with scenarios where a single key instance determines the overall label of the bag. Extended assumption: This assumption generalizes the standard assumption by allowing more flexible relationships between instance labels and bag labels. Instead of requiring at least one positive instance for a positive bag, the extended assumption considers other factors, such as a threshold number of positive instances or a probabilistic contribution of all instances to the final bag label." | `author statement` |
| `ev-jalil-29-03` | `CLM-SER-29-03` | 7 | Section IV-A.1.a | "Reference [14] follows the standard MIL hypothesis, where a speech segment is labeled with an emotion if at least one of its sub-segments belongs to that emotion. However, instead of using strict max-pooling, it employs statistical pooling to aggregate information from multiple sub-segments to enhance classification robustness." | `author statement` |
| `ev-jalil-29-04` | `CLM-SER-29-04` | 15 | Section IV-A.3.9 | "The use of an attention-based MIL pooling creates instance-level importance weighting, confirming that not all instances are equally significant in determining the bag label, where this behavior aligns with Extended MIL hypothesis." | `author statement` |
| `ev-jalil-29-05` | `CLM-SER-29-05` | 18 | Section IV-B.1 | "Most DL-based MIL classification models adopt instance-based strategies, particularly under the standard assumption for discriminative models where the bag label is determined by the most discriminative instance. This is typically implemented via max pooling, mean pooling or ROI pooling and is widely used in models based on CNNs, RNNs, and other discriminative architectures. Hybrid models frequently adopt extended hypothesis which allows multiple instances to contribute collectively to the bag label." | `author statement` |
| `ev-jalil-29-06` | `CLM-SER-29-06` | 25 | Section V-D | "Unlike images, where spatial relationships dominate, audio signals require capturing information across multiple time scales. In many applications, audio recordings are weakly labeled, meaning that annotations are assigned at the clip level rather than specific time frames or events." | `author statement` |
| `ev-jalil-29-07` | `CLM-SER-29-07` | 33 | Section VII-A | "Notably, most recent works address the problem using instance-based models with generalized hypotheses, accounting for over 60% of the proposals. Although instance-based models with standard hypotheses are still used, especially in earlier works, their usage has declined in recent years." | `author statement` |
| `ev-jalil-29-08` | `CLM-SER-29-08` | 33 | Section VII-B.2 | "Aggregation strategies such as max-pooling, average pooling, or attention-based mechanisms must be adaptive and flexible to varying bag compositions. Future research should explore hybrid pooling mechanisms that dynamically adjust based on bag characteristics rather than applying fixed pooling assumptions." | `author statement` |
| `ev-jalil-29-09` | `CLM-SER-29-09` | 34 | Section VII-B.4 | "Training deep MIL models is computationally expensive, particularly when dealing with large bags or high-dimensional feature spaces." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
