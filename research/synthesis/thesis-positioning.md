# Posisi Penelitian (*Thesis Positioning*) — Studi Efektivitas NexLeads AI

## 1. Apa yang telah Dicapai oleh Penelitian Terdahulu

Penelitian-penelitian sebelumnya telah berhasil mendemonstrasikan:
- ***Open-Web Prospecting***: Otomasi penjelajahan bisnis, pengenalan entitas, dan ekstraksi prospek dari web terbuka mampu mencapai presisi/recall ~90% dan meningkatkan hasil prospek secara signifikan (Kaplan et al. 2025; Stadlmann et al. 2021).
- ***Need & Pain-Point Mining***: Model Transformer NLP (RoBERTa) mampu mendeteksi *pain points* dan kebutuhan pelanggan yang baru berkembang dari teks tidak terstruktur (Salminen et al. 2022; Kilroy et al. 2022, 2024).
- ***Data-Driven Profiling***: Algoritma *clustering* (K-means, RFM, NMF) mengelompokkan profil pelanggan dengan akurasi klasifikasi yang tinggi (Kasem et al. 2023; Wang 2025).
- ***LLM Message Personalization***: *Prompt engineering* yang berlandaskan pada teori persuasi memungkinkan generasi naskah pesan pemasaran terpersonalisasi secara otomatis (Lee et al. 2024).
- ***Human-AI Collaboration***: Validasi *human-in-the-loop* meningkatkan konversi *funnel* dan mencegah moda kegagalan otomasi (Abass et al. 2021; Paschen et al. 2020).

## 2. Apa yang Masih Belum Terjawab

Literatur eksisting menyisakan aspek-aspek krusial yang belum terjawab:
- **Integrasi *End-to-End***: Belum ada studi terdahulu yang mengevaluasi sistem terintegrasi yang menghubungkan penemuan B2B dari web terbuka, pemprofilan, inferensi kebutuhan, rekomendasi pendekatan, dan penyusunan pesan LLM dalam satu alur kerja teruji.
- **Evaluasi *Outreach Zero-Baseline***: Studi penjelajahan prospek dalam lingkungan tanpa riwayat awal (Priebe et al. 2026) berhenti pada skor kualifikasi, meninggalkan dampak kualitas pesan *outreach* dan konversi tanpa pengukuran empiris.
- ***Trade-Off* Efisiensi Multi-Dimensi**: Bukti empiris masih sangat terbatas mengenai seberapa besar waktu dan usaha peninjauan manusia yang dibutuhkan ketika pengawasan *human-in-the-loop* diberlakukan atas pesan penjualan buatan LLM.

## 3. Mengapa Hal Ini Penting

- **Signifikansi Akademis**: Mengisi gap integrasi dan evaluasi antara literatur ekstraksi data web dengan literatur komunikasi *Generative AI*.
- **Signifikansi Praktis**: Menyediakan metrik empiris bagi tim penjualan B2B mengenai apakah otomasi AI benar-benar mampu menekan biaya akuisisi pelanggan dan waktu per prospek tanpa mengorbankan keselarasan alami pesan dan relevansi prospek.

## 4. Apa yang Ditawarkan oleh Skripsi Ini

Skripsi ini mengevaluasi **NexLeads**, sebuah sistem hibrida *lead generation* dan otomasi *outreach* berbasis AI, di sepanjang alur kerja 10 tahap yang terstruktur:
1. Definisi Pasar Sasaran (*Target Market Definition*)
2. Penemuan Prospek (*Lead Discovery*)
3. Pengumpulan Data / Scraping (*Data Collection*)
4. Kualifikasi Prospek [Bantuan AI] (*Lead Qualification*)
5. Analisis Prospek [Bantuan AI] (*Lead Analysis*)
6. Generasi Pesan Terpersonalisasi [Bantuan LLM] (*Personalized Message Generation*)
7. Validasi Manusia [Human-in-the-Loop] (*Human Validation*)
8. Eksekusi Outreach (*Outreach Execution*)
9. Pemrosesan Respons [Bantuan AI] (*Response Processing*)
10. Evaluasi Kinerja (*Performance Evaluation*)

## 5. Bagaimana Penelitian Ini Berbeda dari Studi Terdahulu

- **Alur Kerja Terintegrasi vs. Komponen Terisolasi**: Berbeda dari Kaplan et al. (2025) yang berfokus pada pelaporan prospek atau Lee et al. (2024) yang berfokus pada draf teks, NexLeads menghubungkan penemuan dari web terbuka hingga pembuatan pesan *outreach* terpersonalisasi.
- **Rekam Jejak Web B2B vs. Data Sosial Konsumen**: Berbeda dari Salminen et al. (2022) yang menambang tweet B2C, NexLeads menginferensikan kebutuhan bisnis secara langsung dari profil web korporat B2B.
- **Evaluasi Baseline Komparatif**: Mengevaluasi NexLeads terhadap alur kerja pencarian manual tradisional pada 6 dimensi kinerja (*Automation Capability, Data Quality, Lead Quality, Message Quality, Operational Efficiency, Outreach Effectiveness*).
