# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF pp. 1-4):** Dalam banyak permasalahan dunia nyata (prediksi aktivitas obat, histopatologi citra medis, klasifikasi dokumen, hingga audio), pelabelan rinci di tingkat sub-unit (*instance-level labeling*) sangat mahal atau tidak tersedia, sementara label hanya tersedia untuk kelompok instance (*bag*). Survei ini menelaah dasar konseptual MIL, latar belakang historis, taksonomi metode (*Instance Space*, *Bag Space*, *Embedded Space*), domain aplikasi, dan tantangan implementasi MIL.

## Methodology & Experimental Setup

- **Sifat studi:** Survei literatur naratif (tidak melakukan eksperimen empiris atau benchmark ulang baru).
- **Taksonomi metode MIL (PDF pp. 10-15):**
  - `3.1 Instance Space (IS)` (pp. 12-13): Klasifikasi dilakukan pada level instance lalu diagregasi ke level bag melalui aturan asumsi MIL (*standard*, *collective sum/average*, `max`, atau `min`; `MI-SVM`, `mi-SVM`, `EM-DD`, `mi-Net`).
  - `3.2 Bag Space (BS)` (pp. 13-14): Klasifikasi langsung pada himpunan bag memakai jarak atau kernel (`Citation-kNN`, `miGraph`, `EMD-SVM`).
  - `3.3 Embedded Space (ES)` (pp. 14-15): Memetakan setiap bag ke satu vektor berdimensi tetap (`MI-Net`, `MILES`, dan `3.3.5 ADeep` `[50]` yang memakai *attention-based MIL pooling* dari Ilse et al., 2018; ID `03` pada korpus lokal).
- **Celah cakupan terkait skripsi (Observed gap):** Sub-bab `4.6 Computer Audition` (p. 18) hanya menyinggung pemecahan klip audio menjadi instance berdasarkan rentang frekuensi tanpa membahas SER, tanpa membahas *hard top-K selection*, dan tanpa membahas efisiensi backbone *self-supervised* (`Emotion2Vec+ Large`) di CPU.

## Dataset / Domain / Sample Size

- Didominasi domain **bioinformatika/prediksi obat (APR/Musk)**, **histopatologi/CAD medis (WSI)**, dan **visi komputer** (`Sec. 2 & 4`). Domain audio hanya muncul singkat satu paragraf di `Sec. 4.6` (p. 18).

## Evaluation Metrics & Statistical Methods

- Tidak menjalankan eksperimen atau uji statistik sendiri; mensintesis konsep metodologis dan studi terdahulu.

## Key Findings (Author Statement Only)

- (PDF pp. 2-3, Sec. 1): Data disusun sebagai *bags* yang berisi beberapa *instances*, dan hanya *bag* yang berlabel; label asli instance tidak diketahui saat pelatihan sehingga berperan sebagai *latent variables*.
- (PDF p. 3, Sec. 1): Formulasi MIL klasik bersifat biner (*bag* positif bila minimal satu instance positif; negatif bila seluruhnya negatif).
- (PDF p. 12, Sec. 3.1): Agregasi prediksi instance ke label bag dapat memakai *standard assumption* ataupun *collective assumption* (mis. *sum/average*, *max*, atau *min*).
- (PDF p. 15, Sec. 3.3.5): `ADeep` merupakan pendekatan *Embedded Space* yang memakai mekanisme *attention-based MIL pooling* untuk memperjelas bobot kontribusi instance secara independen.
- (PDF p. 18, Sec. 4.6): Pada *computer audition*, berkas/klip audio dipecah menjadi beberapa instance berdasar properti frekuensi.
- (PDF p. 20, Sec. 5): Dua tantangan utama deployment MIL adalah (1) **kompleksitas komputasi** yang meningkat saat jumlah instance per bag bertambah, dan (2) **interpretabilitas** yang dapat terbatasi oleh ambiguitas label pada representasi bag.

## Explicit Limitations

Author statement:
- (PDF p. 20, Sec. 5): Kompleksitas komputasi meningkat seiring naiknya jumlah instance per bag, ketidakjelasan interpretabilitas akibat ambiguitas pelabelan, ketidakseimbangan kelas, dan hambatan deployment skala besar tanpa algoritma optimasi yang efisien.

Analytical observation:
- **Sifat naratif & ketergantungan sekunder:** Tidak menyertakan protokol seleksi literatur sistematis; mayoritas bukti algoritmik berasal dari studi primer domain visi/medis (seperti `Amores [9]` dan studi audio `[8, 79]`) yang tidak berada di korpus lokal sehingga tidak boleh dikutip seolah sudah dibaca primer.
- **Keterbatasan transfer asumsi biner ke SER:** Pernyataan eksplisit penulis bahwa asumsi standar membatasi label menjadi biner (`ev-fatima-28-03`) menuntut kehati-hatian ekstra saat diterapkan pada **SER multi-kelas** (`4-6` emosi kategorikal).

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Rapi dan jelas sebagai survei konseptual untuk definisi dasar *bag*, *instance*, *latent instance labels*, dikotomi taksonomi *IS/BS/ES*, posisi `ADeep` (`attention-based MIL`), serta peringatan dini atas biaya komputasi dan batas interpretabilitas MIL.
- **Catatan editorial teks:** Ditemukan pengulangan kata `"positive as positive"` pada p. 3 (dipertahankan persis pada quote verbatim).

## Implications for Proposed Study

- **Dasar weak supervision SER (`RQ1`):** Memetakan langsung realitas korpus SER yang berlabel di level utterance (bag) tanpa anotasi emosi di level *chunk* (instance).
- **Pemilihan asumsi kolektif & Embedded-Space Attention:** Karena SER multi-kelas tidak cocok dipaksa ke asumsi biner satu-instance klasik (`ev-fatima-28-03`), penelitian **PROPOSED** mengandalkan kerangka *attention-based MIL* (`ev-fatima-28-05`) dan gagasan agregasi kolektif (`ev-fatima-28-04`).
- **Disiplin efisiensi & non-kausalitas (`RQ2`, `RQ3`):** Memaksa desain selector tetap ringan terhadap jumlah chunk per bag (`ev-fatima-28-07`) dan mencegah klaim bahwa skor attention otomatis merupakan penjelasan kausal segmen emosi (`ev-fatima-28-08`).
- **Usulan lead primer ke koordinator:** `Foulds & Frank (2010)`, `Amores (2013)`, `Andrews et al. (2002)`, `Wang et al. (2018)` (sementara Ilse et al. 2018 sudah ada sebagai ID `03`).

## Relevance to SER Segment Selection Study

Survei fondasi teori MIL klasik-ke-dalam (G3): mendukung BAB II pada definisi *bag/instance/weak supervision*, taksonomi *IS/BS/ES*, asumsi *standard vs collective*, posisi `ADeep`, serta risiko komputasi dan interpretabilitas MIL.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-fatima-28-01` | `CLM-SER-28-01` | 2 | Section 1 | "As stated earlier, in MIL, inputs are arranged in bags, and each bag has multiple instances/inputs. A single label is associated with a bag full of instances rather than every single instance." | `author statement` |
| `ev-fatima-28-02` | `CLM-SER-28-02` | 3 | Section 1 | "A bag in MIL is marked as positive as positive if there is at least a single positive instance and labeled as negative if all of the instances in the bag are negative [5], as illustrated in Figure 2." | `author statement` |
| `ev-fatima-28-03` | `CLM-SER-28-03` | 3 | Section 1 | "The MIL assumes that no less than one positive input is present in every positive bag, which limits the labels to binary. Since the true input labels are unknown during training, they can be seen as latent variables." | `author statement` |
| `ev-fatima-28-04` | `CLM-SER-28-04` | 12 | Section 3.1 | "Then, in order to create bag labels, instance predictions are aggregated based on an appropriate MI assumption, such as the standard assumption, the collective assumption (e.g., the sum or average of individual instance predictions in a bag), and the maximum or the minimum of the instance prediction [9]." | `author statement` |
| `ev-fatima-28-05` | `CLM-SER-28-05` | 15 | Section 3.3.5 | "Attention-based Deep MIL (ADeep) [50] is a MINN approach in addition to mi-Net and MI-Net. It alters the ES technique to improve the understanding by utilizing a cutting-edge multiple-instance learning-based pooling technique that depends on a unique attention mechanism [51], where each instance is taken as an independent unit." | `author statement` |
| `ev-fatima-28-06` | `CLM-SER-28-06` | 18 | Section 4.6 | "A bag is created by breaking an audio file or audio clip into multiple instances, each of which possesses properties peculiar to a particular frequency range [8,79]." | `author statement` |
| `ev-fatima-28-07` | `CLM-SER-28-07` | 20 | Section 5 | "Complexity of Computation: The necessity to evaluate bags with several instances makes MIL methods computationally demanding. As the quantity of instances per bag rises, complexity also rises. It is difficult to deploy large-scale MIL issues without first developing effective algorithms and optimization strategies [29]." | `author statement` |
| `ev-fatima-28-08` | `CLM-SER-28-08` | 20 | Section 5 | "However, due to the inherent ambiguity in labeling and reliance on bag-level representation, sometimes MIL may not provide good interpretability results." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
