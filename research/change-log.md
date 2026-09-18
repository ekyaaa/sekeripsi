# Catatan Perubahan (*Change Log*)

## 2026-08-17

### Perubahan
Inisialisasi logika bisnis skripsi "Analisis Efektivitas Tools AI NexLeads dalam Mencari dan Menggenerate Klien" dan penerjemahan/sinkronisasi 20 artikel ilmiah dari pencarian Consensus (`source_1.tex` & `source_2.tex`) ke dalam Bahasa Indonesia akademis baku.

### Alasan
Pengguna memberikan spesifikasi logika bisnis 10 tahap NexLeads, menentukan niche target (B2B Jasa TI/Agensi), memilih metodologi evaluasi pembanding (NexLeads vs proses manual), dan meminta penulisan berformat studi literatur Bahasa Indonesia untuk disajikan kepada dosen pembimbing.

### Dampak
- **Rumusan Masalah**: Menyusun kerangka evaluasi efektivitas otomasi AI pada 6 dimensi kinerja.
- **Pertanyaan Penelitian**: Merumuskan RQ1–RQ4 mencakup akurasi kualifikasi, kualitas pesan, efisiensi operasional, dan hambatan *human-in-the-loop*.
- **Artikel Penelitian**: Memperbarui 20 direktori artikel di `research/papers/01-...` hingga `20-...` ke dalam narasi Bahasa Indonesia.
- **Gap Penelitian**: Merumuskan *research gap* berbasis bukti yang berfokus pada integrasi *end-to-end* penemuan web terbuka, profil bisnis, inferensi kebutuhan, dan pesan LLM.
- **Posisi Penelitian**: Memposisikan NexLeads terhadap studi terdahulu (Kaplan 2025, Abass 2021, Priebe 2026, Stadlmann 2021, Lee 2024).
- **LaTeX**: Mengintegrasikan paket Bahasa Indonesia, memperbarui naskah bab 01–07, tabel perbandingan, dan sitasi BibTeX.

### Tindakan
Memperbarui `business-logic.md`, `research-requirements.md`, `change-log.md`, 20 direktori analisis artikel, dokumen sintesis, `.bib`, serta memverifikasi kompilasi PDF LaTeX Bahasa Indonesia.

### Status
Selesai (*Completed*)

---

## 2026-09-18

### Perubahan
Pengunduhan koleksi berkas PDF artikel ilmiah yang tertera pada naskah Daftar Pustaka skripsi dan penataan repositori pada direktori `articles/pdf/` dengan penomoran urut `[01]` s.d. `[31]`, serta pembuatan penautan berkas (*symbolic links*) ke masing-masing sub-folder `research/papers/`.

### Alasan
Permintaan pengguna untuk mengumpulkan berkas PDF naskah lengkap dari seluruh artikel pada Daftar Pustaka guna kelengkapan arsip dan kemudahan penelaahan studi literatur.

### Dampak
- **Koleksi Dokumen**: Direktori baru [articles/pdf/](file:///home/mashupsoat/College/Skripsi/literature-review/articles/pdf) dibuat dan diisi 17 berkas PDF artikel terbuka terverifikasi.
- **Penomoran & Indeks**: Penamaan berkas diselaraskan dengan nomor urut Daftar Pustaka dokumen skripsi `[01]` s.d. `[31]`, dilengkapi [README.md](file:///home/mashupsoat/College/Skripsi/literature-review/articles/pdf/README.md) berisi matriks inventarisasi dan tautan DOI.
- **Keterlacakan Analisis**: Seluruh artikel inti yang terunduh ditautkan langsung sebagai `paper.pdf` pada sub-folder `research/papers/XX-...`.

### Tindakan
Mengunduh 17 PDF artikel *open-access*, membersihkan respons proteksi/HTML, membuat tautan simbolik ke folder analisis, serta menyusun dokumentasi inventarisasi lengkap.

### Status
Selesai (*Completed*)

