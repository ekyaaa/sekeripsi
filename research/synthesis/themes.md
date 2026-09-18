# Sintesis Literatur Berdasarkan Tema

## Gambaran Umum Tema Penelitian

20 artikel ilmiah yang ditinjau mengelompok ke dalam empat tema utama di sepanjang alur kerja akuisisi pelanggan B2B:

1. **Tema 1**: Penemuan Prospek Bisnis dari Web Terbuka & Ekstraksi Data (*Open-Web Business Lead Discovery & Data Extraction*)
2. **Tema 2**: Pemprofilan Pelanggan & Segmentasi Berbasis Data (*Customer Profiling & Data-Driven Segmentation*)
3. **Tema 3**: Penambangan Kebutuhan & Deteksi Niat dari Teks Tidak Terstruktur (*Need Mining & Intent Identification from Unstructured Text*)
4. **Tema 4**: Generasi Pesan Outreach Terpersonalisasi Berbasis LLM & Generative AI (*LLM & Generative AI for Personalized Outreach Generation*)

---

## Tema 1: Penemuan Prospek Bisnis dari Web Terbuka & Ekstraksi Data

### Deskripsi
Berfokus pada penggunaan penjelajah web otomatis (*web crawlers*), pengenalan entitas AI, dan *data mining* untuk menemukan perusahaan prospek serta mengkstrak data bisnis dari laman web terbuka tanpa bergantung pada basis data komersial statis.

### Artikel Pendukung
- Artikel 01: Kaplan et al. (2025)
- Artikel 02: Stadlmann & Zehetner (2021)
- Artikel 20: Priebe et al. (2026)

### Temuan Bersama
- Penjelajahan prospek dari web terbuka mengurangi beban kerja pencarian manual dan meminimalkan bias pra-seleksi manusia.
- Sistem yang menggabungkan *RL crawling*, *BERT NER*, dan pemadanan entitas mampu mencapai presisi/recall ~90% dan meningkatkan hasil prospek relevan hingga 3x lipat.
- Kualifikasi prospek dalam lingkungan tanpa riwayat awal (*zero-baseline*) secara teknis layak dilakukan melalui pemfilteran ML bertahap.

### Perbedaan
- Kaplan et al. (2025) membangun mesin ekstraksi web terbuka *end-to-end* (Scrapus), sedangkan Stadlmann & Zehetner (2021) menyarankan pendekatan pencarian hibrida karena *crawler* AI mandiri dapat berkinerja di bawah harapan tergantung struktur situs.

### Masalah Terbuka
- Data prospek terekstraksi membutuhkan verifikasi tahap lanjut; mesin penemu prospek berhenti pada pelaporan daftar prospek tanpa menghasilkan pesan *outreach* terpersonalisasi.

---

## Tema 2: Pemprofilan Pelanggan & Segmentasi Berbasis Data

### Deskripsi
Mengkaji algoritma *clustering*, analitis data mining, dan kerangka kerja *Business Intelligence* (BI) untuk mengintegrasikan atribut mentah prospek menjadi profil pelanggan terstruktur dan segmen sasaran.

### Artikel Pendukung
- Artikel 08: Kasem et al. (2023)
- Artikel 11: Hamed & Olayinka (2021)
- Artikel 12: Wang (2025)
- Artikel 13: Suh (2025)
- Artikel 14: Ernawati et al. (2021)

### Temuan Bersama
- Algoritma pengelompokan tingkat lanjut (K-means dengan Q-learning/evolusi diferensial, NMF, RFM) memberikan akurasi klasifikasi tinggi (>95%) untuk segmentasi prospek.
- Menggabungkan variabel perilaku interaksi dan data multi-sumber memperkaya kualitas profil dibanding sekadar atribut demografis statis.

### Perbedaan
- Metode RFM tradisional (Ernawati et al. 2021; Kasem et al. 2023) membutuhkan riwayat transaksi masa lalu sehingga tidak cocok untuk penemuan prospek dingin di web terbuka. Pendekatan modern (Wang 2025; Suh 2025) mengandalkan sinyal perilaku dan *reinforcement learning*.

### Masalah Terbuka
- Pemprofilan dan segmentasi dalam literatur terutama berfungsi untuk penilaian CRM internal atau penargetan iklan, bukan dihubungkan secara langsung ke generasi pesan LLM secara individual.

---

## Tema 3: Penambangan Kebutuhan & Deteksi Niat dari Teks Tidak Terstruktur

### Deskripsi
Menerapkan *Natural Language Processing* (NLP), model Transformer (RoBERTa), dan ekstraksi frasa kunci untuk mendeteksi *pain points* pelanggan, kebutuhan tersembunyi, dan sinyal niat membeli dari teks tidak terstruktur.

### Artikel Pendukung
- Artikel 05: Salminen et al. (2022)
- Artikel 06: Kilroy et al. (2022)
- Artikel 07: Kilroy et al. (2024)
- Artikel 16: Anozie et al. (2024)

### Temuan Bersama
- Model NLP berbasis Transformer dapat mendeteksi dan mengklasifikasikan *pain points* spesifik pelanggan dari teks tidak terstruktur dengan akurasi tinggi.
- Penambangan frasa kunci temporal dapat mengidentifikasi kebutuhan pelanggan yang baru berkembang hingga 25 bulan sebelum adopsi luas di pasar.
- Beralih dari sentimen generik menuju analisis *unmet needs* memberikan inteligensi berharga untuk penataan posisi pesan penjualan.

### Perbedaan
- Salminen et al. (2022) berfokus pada unggahan media sosial (tweet B2C), sedangkan Kilroy et al. (2022, 2024) berfokus pada penambangan frasa kunci temporal dari Reddit dan spesifikasi produk.

### Masalah Terbuka
- Penelitian penambangan kebutuhan saat ini belum dihubungkan dengan *scraping* web perusahaan B2B atau dimanfaatkan sebagai *context prompt* untuk generasi pesan *outreach* LLM.

---

## Tema 4: Generasi Pesan Outreach Terpersonalisasi Berbasis LLM & Generative AI

### Deskripsi
Mengeksplorasi penggunaan *Large Language Models* (LLM) dan teknik *prompt engineering* generatif untuk menyusun pesan pemasaran dan penjualan yang terpersonalisasi dan persuasif.

### Artikel Pendukung
- Artikel 03: Abass et al. (2021)
- Artikel 04: Lee et al. (2024)
- Artikel 09: Chandra et al. (2022)
- Artikel 10: Potwora et al. (2024)
- Artikel 15: Kedi et al. (2024)
- Artikel 17: Ugbaja et al. (2023)
- Artikel 18: Babatunde et al. (2024)

### Temuan Bersama
- Menjangkarkan *prompt* LLM pada teori persuasi dan masukan kontekstual terstruktur secara signifikan meningkatkan relevansi, kejelasan, dan keselarasan alami pesan draf.
- Validasi *human-in-the-loop* sangat krusial untuk mencegah halusinasi, menjaga nada pesan, dan memastikan kepatuhan etika dalam komunikasi otomatis.

### Perbedaan
- Lee et al. (2024) berfokus pada *prompt engineering* LLM untuk naskah pesan, sedangkan Abass et al. (2021) dan Ugbaja et al. (2023) menekankan kerangka kerja kolaborasi Manusia-AI di sepanjang *funnel*.

### Masalah Terbuka
- Studi *Generative AI outreach* mengevaluasi generasi teks secara terisolasi dengan mengasumsikan konteks prospek sudah tersedia bersih, tanpa menguji alur kerja terintegrasi dari penemuan web hingga penyusunan pesan.
