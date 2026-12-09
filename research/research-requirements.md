# Research Requirements

Dokumen ini adalah otoritas kanonis tunggal untuk arah penelitian, identitas peneliti, judul kerja sementara, rumusan masalah, tujuan, hipotesis kerja, ruang lingkup, non-goals, dan batas klaim. Seluruh dokumen lain di `research/` merujuk dokumen ini tanpa membuat definisi tandingan.

## 1. Arah Penelitian dan Judul Kerja

- **Arah pivot penelitian (`DECIDED` oleh pengguna, 2026-12-09)**: Penelitian beralih ke bidang *Speech Emotion Recognition* (SER) dengan fokus utama seleksi segmen audio berbasis *machine learning* (bukan hanya pemilihan manual atau aturan heuristik, sesuai arahan dosen) untuk mengurangi beban inferensi backbone besar `Emotion2Vec+ Large` pada lingkungan CPU terbatas. Kesulitan memperoleh data penelitian pada topik sebelumnya menjadi alasan pivot.
- **Status judul dan seluruh spesifikasi teknis**: `PROPOSED` / `PENDING` persetujuan dosen pembimbing dan validasi empiris awal. Tidak ada klaim bahwa kebaruan (*novelty*) telah terbukti.

**Judul Kerja Bahasa Indonesia (`PROPOSED`):**

> Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas

**Judul Kerja Bahasa Inggris (`PROPOSED`):**

> Multiple Instance Learning-Based Audio Segment Selection for Efficient Emotion2Vec+ Large Inference in CPU-Constrained Environments

## 2. Identitas Peneliti dan Institusi

Identitas akademik berikut dipertahankan dari profil mahasiswa:

- Nama: Ekya Muhammad Hasfi Fadlilurrahman
- NIM: 2341720111
- Program Studi: Sarjana Terapan Teknik Informatika (`PROGRAM STUDI TEKNIK INFORMATIKA`)
- Jurusan: Teknologi Informasi (`JURUSAN TEKNOLOGI INFORMASI`)
- Institusi: Politeknik Negeri Malang
- Tahun Rencana: 2026
- Pembimbing Utama: Candra Bella Vista, S.Kom., MT. (NIP. 199412172019032020)
- Ketua Jurusan Teknologi Informasi: Mungki Astiningrum, S.T., M.Kom. (NIP. 197710302005012001)
- Ketua Program Studi Teknik Informatika: Dr. Ely Setyo Astuti, ST., MT. (NIP. 197605152009122001)

Nama Pembahas I, Pembahas II, tanggal seminar proposal, dan jadwal penelitian resmi berstatus `PENDING` dan dibiarkan sebagai placeholder hingga ditetapkan.

## 3. Latar Masalah dan Kontribusi Kandidat (`PROPOSED`)

### 3.1 Masalah yang Diteliti
Rekaman audio *utterance* yang lebih panjang dapat mengandung distribusi informasi emosi yang tidak merata sepanjang durasi. Memproses seluruh segmen audio menggunakan backbone *self-supervised learning* (SSL) berukuran besar seperti `Emotion2Vec+ Large` berpotensi membebani sumber daya komputasi, terutama pada lingkungan CPU terbatas.

Penelitian ini menguji secara empiris apakah mekanisme seleksi segmen yang dipelajari dari data (*learned segment selection*) menggunakan fitur akustik ringan sebelum pemanggilan backbone dapat mempertahankan kualitas klasifikasi emosi sekaligus mengurangi biaya komputasi inferensi aktual. Rancangan ini **tidak** mengasumsikan sejak awal bahwa seleksi pasti meningkatkan akurasi, bahwa sebagian besar segmen tidak penting, atau bahwa durasi chunk 3 detik merupakan konfigurasi optimal.

### 3.2 Kandidat Kontribusi (`PROPOSED`, belum terverifikasi sebagai gap final)
Integrasi selector ringan berbasis *weak supervision* (*attention-based Multiple Instance Learning*) sebelum backbone `Emotion2Vec+ Large` yang dibekukan, disertai evaluasi terkontrol atas *trade-off* kualitas SER, biaya komputasi selector, dan pengurangan panggilan serta volume input backbone pada kondisi CPU terkontrol. Status kandidat kontribusi ini masih hipotesis awal yang wajib diuji melalui telaah full-text terhadap pembanding terdekat (lihat [synthesis/research-gap.md](synthesis/research-gap.md) dan [literature-leads.md](literature-leads.md)).

## 4. Draft Rumusan Masalah (`PROPOSED`)

1. **RQ1**: Bagaimana kinerja kualitas SER dari selector *Multiple Instance Learning* (MIL) ringan dibanding pemrosesan seluruh audio atau seluruh chunk serta seleksi non-learned pada budget yang sebanding?
2. **RQ2**: Sejauh mana selector memengaruhi *latency*, *Real-Time Factor* (RTF), *peak RAM*, dan jumlah chunk yang diproses `Emotion2Vec+ Large` pada CPU terbatas setelah *overhead* selector diperhitungkan?
3. **RQ3**: Bagaimana variasi budget dan karakteristik *candidate chunk* memengaruhi *trade-off* kualitas SER dan efisiensi komputasi?

## 5. Draft Tujuan Penelitian (`PROPOSED`, berpasangan 1-ke-1 dengan RQ)

1. **T1 (menjawab RQ1)**: Mengevaluasi kinerja kualitas klasifikasi emosi (`Macro F1`, `UAR`, dan metrik pelengkap per kelas) dari selector MIL ringan dibandingkan pemrosesan utuh atau seluruh chunk (`B0`/`B1`) serta baseline seleksi non-learned dan pembanding learned lain pada budget setara.
2. **T2 (menjawab RQ2)**: Mengukur dampak seleksi segmen terhadap *end-to-end latency* (`p50`/`p95`), RTF, *peak RSS/RAM*, utilisasi CPU, *throughput*, dan pengurangan beban pemrosesan `Emotion2Vec+ Large` pada lingkungan CPU terkontrol dengan menghitung *overhead* setiap tahap secara terpisah.
3. **T3 (menjawab RQ3)**: Menganalisis sensitivitas *trade-off* kualitas SER dan efisiensi komputasi terhadap variasi budget seleksi dan parameter pembentukan *candidate chunk* (seperti durasi, *stride*, dan *overlap*).

## 6. Hipotesis Kerja Awal (`PROPOSED`, belum diuji)

Ketiga hipotesis berikut bersifat tentatif dan belum diuji pada data eksperimen:

- **H1**: Selector segmen berbasis *machine learning* (MIL ringan) dapat mengurangi volume pemrosesan backbone `Emotion2Vec+ Large` dengan degradasi kualitas klasifikasi emosi yang masih berada dalam batas yang dapat diterima.
- **H2**: Pada budget seleksi yang identik, seleksi segmen yang dipelajari dari data dapat mengungguli seleksi acak (`B2`) dan seleksi berbasis aturan energi (`B3`).
- **H3**: Variasi budget seleksi dan karakteristik *candidate chunk* menghasilkan kurva *trade-off* antara kualitas SER dan efisiensi komputasi yang bergantung pada budget dan karakteristik durasi utterance.

> Catatan disiplin metodologis: Apabila pendekatan *non-inferiority* digunakan untuk mendefinisikan batas degradasi yang dapat diterima pada H1, margin degradasi wajib ditetapkan dan dijustifikasi secara ilmiah sebelum melihat *test set*. Tidak boleh menetapkan angka margin secara arbitrer tanpa dasar.

## 7. Ruang Lingkup dan Non-Goals

### 7.1 Ruang Lingkup Awal (`PROPOSED`)
- Evaluasi SER *offline* pada tingkat *utterance* (*utterance-level*) menggunakan label emosi akustik sesuai korpus benchmark yang dipilih dan diverifikasi.
- Pemodelan selector ringan menggunakan fitur akustik ringan sebelum pemanggilan backbone `Emotion2Vec+ Large` yang dibekukan (*frozen*).
- Pengujian efisiensi inferensi pada lingkungan CPU terbatas terkontrol (target benchmark awal yang diusulkan: `2 vCPU / 4 GB RAM`, `PROPOSED`), dengan pemisahan ketat antara biaya training (dapat menggunakan GPU/Colab bila tersedia) dan biaya deployment CPU.

### 7.2 Non-Goals dan Batas Klaim
Hal-hal berikut berada di luar ruang lingkup utama dan dilarang diklaim sebagai hasil penelitian:

1. **Bukan diagnosis psikologis atau medis**: Sistem hanya melakukan klasifikasi label emosi akustik sesuai definisi korpus dataset yang digunakan.
2. **Bukan studi *real-time causal streaming* pada tahap awal**: Pipeline seleksi top-K atas seluruh utterance bersifat *offline/utterance-level*. Perluasan *causal streaming* bersifat opsional dan memerlukan protokol keputusan tanpa melihat masa depan (*lookahead* dan *latency* end-to-end tersendiri).
3. **Aplikasi Luna/EVA hanya motivasi deployment**: Luna/EVA bukan objek evaluasi utama penelitian dan penelitian tidak memerlukan data percakapan pengguna. Riwayat benchmark Luna/EVA sebelumnya tidak boleh dimasukkan sebagai hasil skripsi sebelum log dan prosedurnya diverifikasi secara independen.
4. **Fixed-length chunking bukan kontribusi utama ML**: Pembentukan *candidate chunks* berdurasi tetap hanya mekanisme pembangkit kandidat; model belajar memilih subset kandidat, bukan belajar batas segmentasi temporal kontinu secara otomatis.
5. **Tidak mewajibkan korpus bahasa Indonesia sejak awal**: Korpus Indonesia (seperti IndoWaveSentiment atau E-SERAVD) hanya kandidat tambahan jika akses, lisensi, jenis label (emosi vs sentimen), variasi durasi, ID penutur, dan kecukupan data telah diverifikasi.
6. **Tidak mengasumsikan bobot attention sebagai bukti kausal**: Skor attention pada MIL adalah mekanisme perankingan untuk seleksi, bukan *ground truth* relevansi emosional maupun bukti kausal.

## 8. Ringkasan Status Keputusan Utama

| Item | Nilai / Arah | Status |
| :--- | :--- | :---: |
| Arah pivot ke SER & seleksi segmen berbasis ML | Ya (arahan dosen: seleksi berbasis ML, bukan manual/heuristik semata) | `DECIDED` (pengguna) |
| Judul kerja ID & EN | Seleksi Segmen Audio Berbasis MIL untuk Optimasi Inferensi Emotion2Vec+ Large pada CPU Terbatas | `PROPOSED` |
| Backbone target | `Emotion2Vec+ Large` (frozen; detail checkpoint, lisensi, dimensi, CPU support perlu audit resmi) | `PROPOSED` / `PENDING` audit |
| Model selector utama | Lightweight attention-based MIL selector dari fitur akustik ringan | `PROPOSED` |
| Pembanding learned selector | Ablation-guided regressor (RF/XGBoost/MLP, target LOO dari teacher frozen pada train split) | `PROPOSED` (opsional jika feasible) |
| Durasi chunk awal | 3 detik sebagai *starting point* untuk diuji bersama parameter *stride/overlap/padding* | `PROPOSED` |
| Dataset utama & alternatif | IEMOCAP (kandidat utama); Emo-DB, CREMA-D (alternatif/eksternal); korpus Indonesia (opsional) | `PENDING` verifikasi akses & distribusi |
| Target benchmark CPU | 2 vCPU / 4 GB RAM terkontrol | `PROPOSED` |
| RQ1-RQ3, tujuan T1-T3, hipotesis H1-H3 | Draf awal pada dokumen ini | `PROPOSED` |
| Persetujuan pembimbing, penguji, & jadwal resmi | Belum disahkan | `PENDING` |
