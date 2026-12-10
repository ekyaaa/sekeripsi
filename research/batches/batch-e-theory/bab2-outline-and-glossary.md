# Rekomendasi Outline BAB II, Glosarium Istilah, dan Gap Literatur Primer (Batch E)

Dokumen ini hanya berisi **kerangka outline BAB II**, glosarium konsep yang tertaut ke `Evidence ID`, serta usulan lead primer untuk koordinator. Tidak menulis prosa LaTeX/BAB II.

## 1. Glosarium Istilah Inti BAB II (Terikat Evidence ID)

| Istilah | Definisi Operasional yang Aman untuk BAB II | Rujukan Evidence ID (Batch E) | Catatan Integrasi dengan Batch Lain |
| :--- | :--- | :--- | :--- |
| **Speech Emotion Recognition (SER)** | Sistem pemrosesan sinyal bicara otomatis untuk mengidentifikasi dan mengklasifikasikan keadaan emosi pembicara dari fitur paralinguistik suara (bukan diagnosis klinis). | `ev-wani-24-01`, `ev-dar-25-01`, `ev-latif-26-01`, `ev-latif-26-07` | Batas non-klinis sesuai `research-requirements.md`. |
| **Categorical vs Attribute/Dimensional Emotion** | Pemodelan emosi ke dalam kelas diskrit terpisah (*anger, happy, sad, neutral*, dll.) vs ruang kontinu berdimensi (*valence, arousal, dominance/potency*). | `ev-wani-24-02`, `ev-khalil-27-01` | Fokus skripsi: kategorikal multikelas. |
| **Paralinguistic & Segmental/Local vs Global Features** | Sifat akustik non-verbal ucapan (*prosody: energy, F0, duration*; spektral lokal) yang diekstrak pada unit pendek vs agregasi statistik satu ujaran. | `ev-wani-24-05`, `ev-dar-25-04`, `ev-latif-26-01` | Spesifikasi rinci GeMAPS/eGeMAPS merujuk ke ID `12` (`Eyben 2015`, Batch D/lainnya). |
| **Voice Activity Detection (VAD) & Non-Stationarity** | Pemisahan segmen *voiced speech*, *unvoiced speech*, dan *silence* serta sifat sinyal bicara yang berubah terhadap waktu dengan distribusi cue emosi tidak merata. | `ev-wani-24-03`, `ev-wani-24-04` | Terkait perbandingan baseline `VAD` vs learned selector (Batch A/D). |
| **Speech Entanglement & Outer Emotion** | Percampuran faktor penutur, pesan linguistik, jenis kelamin, usia, kesehatan, dan emosi dalam satu sinyal, serta pelabelan berbasis persepsi penilai eksternal (*outer emotion*, kesepakatan <90%). | `ev-wani-24-07`, `ev-latif-26-06`, `ev-latif-26-07` | Menuntut split *speaker-independent* (Batch C: ID `07`). |
| **Self-Supervised Learning (SSL) pada Audio** | Paradigma belajar representasi dari audio tak berlabel via *pretext task* tanpa syarat kesamaan kelas hilir, sebelum dipakai pada tugas SER (*frozen* atau *fine-tuned*). | `ev-latif-26-05`, `ev-latif-26-08` | Arsitektur modern `emotion2vec` dirujuk ke ID `02`, `08`, `09`, `10`, `42` (Batch C). |
| **Unweighted Average Recall (UAR / UA)** | Rata-rata aritmetika *recall* antar-kelas tanpa bobot jumlah sampel per kelas sebagai metrik standar ketimpangan kelas di SER. | `ev-latif-26-03` | Rujukan primer `Schuller IS09` ada di ID `40`. |
| **Multiple Instance Learning (MIL) & Weak Supervision** | Paradigma pembelajaran terawasi lemah di mana label hanya diketahui di level himpunan (*bag* = ujaran), sedangkan label sub-unit (*instance* = *candidate chunk*) merupakan variabel laten tak berlabel. | `ev-fatima-28-01`, `ev-fatima-28-03`, `ev-jalil-29-01` | Rujukan primer attention MIL ada di ID `03` (`Ilse et al. 2018`, Batch B). |
| **Standard vs Extended/Collective MIL Assumption** | *Standard*: bag positif jika >= 1 instance positif; *Extended/Collective*: bag ditentukan oleh kontribusi kolektif, ambang batas, atau agregasi probabilistik beberapa instance. | `ev-fatima-28-02`, `ev-fatima-28-04`, `ev-jalil-29-02`, `ev-jalil-29-07` | Menjadi jembatan teoritis dari biner ke agregasi multikelas pada beberapa chunk terpilih. |
| **Attention MIL Pooling & Soft/Top-K Selection** | Mekanisme pemberian bobot terpelajar pada tiap instance (*Embedded/Hybrid space*) untuk menekankan instance relevan; *top-k pooling* memilih subset berperingkat tertinggi. | `ev-fatima-28-05`, `ev-jalil-29-04`, `ev-jalil-29-05`, `ev-jalil-29-08` | Wajib bedakan *post-encoder aggregator* (Batch A/B) vs *pre-backbone hard selector* (skripsi ini). |

## 2. Rekomendasi Outline BAB II (Tinjauan Pustaka Terarah ke RQ1-RQ3)

Urutan narasi disusun mengikuti logika argumen penelitian (menghindari daftar teknologi ensiklopedis yang tidak tersambung dengan hipotesis):

### 2.1 Konsep Dasar Speech Emotion Recognition dan Karakteristik Sinyal Bicara (`RQ1`, `RQ3`)
- **2.1.1 Definisi Paralinguistik, Taksonomi Emosi, dan Batas Persepsi**: Definisi SER (`ev-wani-24-01`, `ev-dar-25-01`, `ev-latif-26-01`), model kategorikal vs dimensional (`ev-wani-24-02`, `ev-khalil-27-01`), serta klarifikasi *outer emotion* & *entanglement* agar klaim tetap pada klasifikasi label akustik dan non-klinis (`ev-wani-24-07`, `ev-latif-26-06`, `ev-latif-26-07`).
- **2.1.2 Ketidakmerataan Distribusi Emosi dan Variabilitas Sumber Data**: Sifat non-stasioner ujaran (*voiced/unvoiced/silence*, `ev-wani-24-04`), ketimpangan lokasi fitur emosi sepanjang waktu (`ev-wani-24-03`), bias korpus akting vs spontan (`ev-dar-25-05`, `ev-khalil-27-02`, `ev-khalil-27-03`), variabilitas antar-penutur/noise (`ev-dar-25-02`), serta implikasi metrik `UAR` (`ev-latif-26-03`) dan validasi bebas penutur (*cross-ref Batch C*).

### 2.2 Representasi Fitur Akustik hingga Model Fondasi Audio SSL (`RQ1`, `RQ2`)
- **2.2.1 Fitur Akustik Ringan Berbasis Sinyal**: Fitur lokal/prosodik/spektral jangka pendek (`F0`, *energy*, *MFCC*, *GeMAPS*) dan biaya rendahnya dibanding jaringan dalam (`ev-wani-24-05`, `ev-dar-25-04`, `ev-latif-26-02`, *cross-ref ID `12`*).
- **2.2.2 Transisi ke Deep Representation, Transformer, dan Audio SSL**: Alasan pergeseran dari fitur manual ke DL/Transformer dan SSL (`ev-latif-26-05`, `ev-latif-26-08`), ditempatkan bersama bukti spesifik `wav2vec 2.0/HuBERT/Vesper/emotion2vec` (*cross-ref Batch C ID `02, 08, 09, 10, 42`*).
- **2.2.3 Bottleneck Komputasi Model Besar pada Lingkungan Terbatas**: Biaya komputasi dan kendala input temporal panjang pada arsitektur DL besar (`ev-khalil-27-04`, `ev-khalil-27-05`, `ev-dar-25-03`), sebagai pengantar kebutuhan seleksi segmen sebelum memanggil backbone berat.

### 2.3 Formulasi Multiple Instance Learning (MIL) dan Relevansinya terhadap Seleksi Segmen (`RQ1`, `RQ2`, `RQ3`)
- **2.3.1 Weak Supervision, Bag-Instance, dan Pergeseran Asumsi**: Definisi bag/instance dan variabel laten (`ev-fatima-28-01`, `ev-fatima-28-03`, `ev-jalil-29-01`), dikotomi *Standard vs Extended/Collective assumption* beserta dominasi >60% hipotesis extended di literatur mutakhir (`ev-fatima-28-02`, `ev-fatima-28-04`, `ev-jalil-29-02`, `ev-jalil-29-07`).
- **2.3.2 Taksonomi Metode MIL dan Attention/Top-K Pooling**: *Instance Space* vs *Bag Space* vs *Embedded Space* (`ADeep`, `ev-fatima-28-05`), pembobotan attention & *soft/top-k pooling* (*cross-ref Ilse ID `03` dan Batch B*), serta peringatan domain bahwa aplikasi MIL didominasi citra spasial biner sementara audio memerlukan pemodelan multi-skala waktu dan masih jarang diteliti di SER (`ev-fatima-28-06`, `ev-jalil-29-06`, `29 Table 7`).
- **2.3.3 Risiko Komputasi dan Interpretabilitas Modul MIL**: Overhead attention dan fitur dimensi tinggi pada MIL (`ev-wani-24-06`, `ev-fatima-28-07`, `ev-jalil-29-09`) yang memotivasi pemisahan input selector ringan dari encoder SSL berat, serta batas interpretabilitas skor attention (`ev-fatima-28-08`).

### 2.4 Posisi Seleksi Segmen Pra-Backbone dalam Peta Penelitian Terdahulu (`RQ1-RQ3`)
- *Catatan*: Sub-bab ini mensintesis survei Batch E bersama temuan primer **Batch A (`01, 04, 15, 22, 23, 30, 31, 41`), Batch B (`03, 05, 06, 17, 19, 20, 21`), dan Batch D**, untuk membedakan secara tegas: (a) *post-encoder attention/MIL pooling*, (b) *pruning token/segmen di dalam atau setelah encoder*, dan (c) *lightweight pre-selection sebelum backbone SSL beku* yang menjadi fokus eksperimen `PROPOSED`.

### 2.5 Kerangka Pemikiran (Conceptual Framework)
- Ringkasan alur keterhubungan konsep (`RQ1` validitas ranking fitur ringan berbasis MIL -> `RQ2` efisiensi CPU end-to-end vs baseline & budget $K$ -> `RQ3` batas generalisasi lintas kondisi/penutur dan sensitivitas hiperparameter).

## 3. Gap Literatur Primer yang Diusulkan ke Koordinator (Belum Diunduh / Belum Disitasi Aktif)

Paper primer berikut disebut berulang dalam survei `24-29`, **belum** berstatus PDF terverifikasi di `articles/proposal/`, dan direkomendasikan kepada koordinator sebagai **lead opsional/prioritas tinjauan lanjutan** (JANGAN mengutipnya secara primer sebelum PDF legal diperoleh):

| Kategori | Kandidat Paper Primer | Locator / Status di Leads Saat Ini | Alasan Kebutuhan untuk BAB II / Latar Teori |
| :--- | :--- | :--- | :--- |
| **Fondasi Teori MIL** | Foulds & Frank (2010), *A review of multi-instance learning assumptions*, Knowledge Engineering Review | Belum di katalog lokal (dirujuk di `29 [7]`) | Sumber primer untuk definisi formal taksonomi asumsi MIL (*standard, presence, threshold, collective*) agar tidak hanya mengutip survei `28`/`29`. |
| **Fondasi Teori MIL** | Carbonneau et al. (2018), *Multiple instance learning: A survey of problem characteristics and applications*, Pattern Recognition (`10.1016/j.patcog.2017.10.009`) | Belum di katalog lokal (dirujuk di `29 [8]`) | Sumber primer klasik karakteristik kompleksitas MIL (witness rate, bag composition, ambiguinitas instance). |
| **Fondasi Teori MIL** | Amores (2013), *Multiple instance classification: Review, taxonomy and comparative study*, AI | Belum di katalog lokal (dirujuk di `28 [9]`, `29 [9]`) | Sumber primer pembuat taksonomi *Instance Space / Bag Space / Embedded Space* yang disitir ulang Fatima (`28`). |
| **Fondasi Teori MIL** | Wang et al. (2018), *Revisiting multiple instance neural networks*, Pattern Recognition (`mi-Net / MI-Net`) | Belum di katalog lokal (dirujuk di `28`) | Sumber primer pembanding *instance-space NN* (`mi-Net`) vs *embedded-space NN* (`MI-Net`) sebelum `ADeep` (Ilse `03`). |
| **Fondasi SER & Saliency** | El Ayadi, Kamel & Karray (2011), *Survey on speech emotion recognition: Features, classification schemes, and databases*, Pattern Recognition | Belum di katalog lokal | Survei primer klasik fondasi taksonomi fitur *local/global* sebelum era DL. |
| **Fondasi SER & Saliency** | Mirsamadi, Barsoum & Zhang (2017), *Automatic speech emotion recognition using recurrent neural networks with local attention*, ICASSP | Belum di katalog lokal (dirujuk di `24 [69]`) | Paper primer awal *attention pooling* di SER untuk menekankan bingkai bernuansa emosi. |
| **Fondasi SER & Saliency** | Aldeneh & Provost (2017), *Using regional saliency for speech emotion recognition*, ICASSP | Belum di katalog lokal (dirujuk di `26`) | Bukti primer *regional saliency* bahwa hanya sub-bagian ujaran yang paling membawa emosi. |
| **Dataset Primer SER** | Busso et al. (2008), *IEMOCAP* (`L13`) & Burkhardt et al. (2005), *Emo-DB* (`L71`) | Sudah tercatat di `literature-leads.md` (`PENDING_FULLTEXT` / `PENDING_RIGHTS`) | Wajib dilengkapi koordinator bila dataset tersebut dipakai pada BAB III agar sitasi dataset merujuk paper primer, **bukan** survei `24`/`25`. |
| **Teori Emosi Klasik** | Russell (1980) / Scherer (2003), *Vocal communication of emotion* | Belum di katalog lokal | Opsional bila BAB II mengulas asal teori *circumplex model* atau produksi suara afektif di luar cakupan `24`/`26`/`27`. |
