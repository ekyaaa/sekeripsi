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

---

## 2026-11-05

### Perubahan
Restrukturisasi tata kelola dokumen LaTeX menjadi arsitektur multi-dokumen dengan memindahkan naskah tinjauan pustaka ke subdirektori [latex/article-review/](file:///home/mashupsoat/College/Skripsi/sekeripsi/latex/article-review) di bawah folder induk [latex/](file:///home/mashupsoat/College/Skripsi/sekeripsi/latex).

### Alasan
Pengguna menginginkan repositori LaTeX yang dapat memuat berbagai ragam dokumen akademik sepanjang tahapan skripsi (seperti *article-review*, *proposal*, *skripsi*, dan naskah publikasi) secara modular tanpa saling tumpang tindih artefak kompilasi maupun konfigurasi kelas dokumen.

### Dampak
- **Struktur Direktori**: Folder induk `latex/` kini berfungsi sebagai wadah kumpulan dokumen (*multi-document root*), dengan `latex/article-review/` sebagai naskah studi literatur awal yang siap dikembangkan bersama naskah `latex/proposal/` dan `latex/skripsi/` di masa mendatang.
- **Integritas Berkas**: Seluruh dependensi naskah (`main.tex`, `config/`, `sections/`, `tables/`, `figures/`, `references.bib`, `assets/`) berpindah secara utuh dengan relasi path relatif yang tetap valid.
- **Sinkronisasi Dokumentasi & Aturan**: Memperbarui skema arsitektur pada [README.md](file:///home/mashupsoat/College/Skripsi/sekeripsi/README.md), aturan sinkronisasi pada [.agents/rules/research-sync-rules.md](file:///home/mashupsoat/College/Skripsi/sekeripsi/.agents/rules/research-sync-rules.md), dan skrip utilitas pada [scratch/parse_references.py](file:///home/mashupsoat/College/Skripsi/sekeripsi/scratch/parse_references.py).

### Tindakan
Membuat subdirektori `latex/article-review/`, memindahkan seluruh aset naskah studi literatur ke dalamnya, memperbarui path acuan pada dokumentasi proyek dan *rules*, serta mencatat log perubahan.

### Status
Selesai (*Completed*)



---

## 2026-12-01

### Perubahan
Penerapan penuh *Strict PDF-Only Citation Gate* dan migrasi naskah [latex/article-review/](file:///home/mashupsoat/College/Skripsi/sekeripsi/latex/article-review) agar seluruh sitasi berasal 100% dari 17 berkas PDF lokal yang tersedia di [articles/pdf/](file:///home/mashupsoat/College/Skripsi/sekeripsi/articles/pdf), disertai pemetaan bukti halaman & kutipan verbatim (`citations-evidence.json`) serta manifest dokumen (`document.json`).

### Alasan
Kebutuhan verifikasi akademik ketat dan sinkronisasi penuh dengan website preview interaktif (split-view PDF bukti sitasi), sehingga tidak boleh ada sitasi atau entri Daftar Pustaka yang berasal dari artikel berbayar (*paywalled*) atau belum memiliki berkas PDF lokal.

### Dampak
- **Korpus Artikel Aktif**: Ditetapkan pada 17 artikel ber-PDF penuh yang terverifikasi (`Abass2021A`, `Alexander2024`/`2024Proactive`, `Anozie2024Advancements`, `Houde2020Business`, `Joshi2025Data-Driven`, `Kaplan2025A`, `Kedi2024AI`, `Kilroy2022Using`, `Kilroy2024Prediction`, `Lee2024Developing`, `Paschen2020Collaborative`, `Rahman2011Business`, `2024Case`, `Salminen2022Detecting`, `Suh2025Discovering`, `Ugbaja2023Revolutionizing`, `Wang2025Customer`). Sebanyak 14 referensi tanpa berkas PDF lokal dikeluarkan dari `latex/article-review/references.bib` dan naskah aktif.
- **Koreksi Fakta & Metadata**: Memperbaiki penulis `2024Proactive` (Thomson Alexander, 2024) yang sebelumnya kosong dan memisahkan entri `Ravimohan & Sahasrabudhe (2024)` (`2024Case`) dari `Alexander (2024)` (`2024Proactive`) pada `research/synthesis/comparison.md`.
- **LaTeX & Bukti Sitasi**: Menghapus `\nocite{*}`, menambahkan makro `\citeev` dan `\citeclaim` pada `config/commands.tex`, membuat `document.json` dan `citations-evidence.json`, serta memigrasi seluruh bagian naskah (`sections/*.tex` dan `tables/article-comparison.tex`).

### Tindakan
Mengekstrak kutipan verbatim dan nomor halaman langsung dari 17 PDF lokal, menyinkronkan `research/research-status.md`, `research/synthesis/comparison.md`, dan `latex/article-review/`, memvalidasi dengan `verify_citations.py --doc article-review --strict`, serta mengompilasi ulang PDF LaTeX.

### Status
Selesai (*Completed*)
