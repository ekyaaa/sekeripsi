# Audit dan Refactoring Template Proposal Skripsi Penelitian Polinema

Dokumen ini mencatat hasil audit teknis dan refactoring template LaTeX proposal skripsi (`latex/proposal/`) serta pratinjau web interaktif (`web/`) agar sesuai dengan dua dokumen acuan resmi Politeknik Negeri Malang, tanpa mengubah metodologi penelitian, rumusan masalah, judul kerja, status akademik draf, maupun arsitektur bukti sitasi PDF lokal.

## 1. Sumber Acuan dan Berkas yang Diinspeksi

### 1.1 Dokumen Acuan Utama
1. **Baseline Teknis (OOXML)**: `docs/templates/REV 3.1 TEMPLATE LAPORAN SKRIPSI/Template Skripsi Penelitian 2020-2021 Rev3.1.docx`
   - Berkas OOXML yang dibaca langsung: `word/document.xml`, `word/styles.xml`, `word/numbering.xml`, `word/header1.xml` sampai `word/header26.xml`, serta `word/footer1.xml` sampai `word/footer23.xml`.
   - Metode ekstraksi: parsing langsung XML (`zipfile` + `xml.etree.ElementTree`) untuk `sectPr`, dimensi halaman, margin, header/footer offset, definisi style (`Normal`, `Heading1`..`Heading3`, `TOC1`..`TOC3`, `DaftarPustaka`, `IsiHeading1`, `Lampiran`), skema penomoran (`abstractNum`/`num`), dan properti tabel.
2. **Acuan Tata Letak Khusus Proposal (PDF)**: `docs/templates/contoh proposal 2.pdf` (61 halaman: 60 halaman potret `595.32 x 841.92 pt` = `21.00 x 29.70 cm`, 1 halaman lanskap pada halaman 56 berukuran `841.92 x 595.32 pt` = `29.70 x 21.00 cm`).
   - Metode inspeksi: ekstraksi koordinat teks, ukuran dan nama font, bounding box gambar/tabel dengan `pdfplumber`, serta rendering visual halaman per halaman dengan `pdftoppm` dan pemeriksaan overlay visual (`PIL`).

### 1.2 Acuan Lama yang Diganti
- `docs/templates/contoh proposal 1.pdf` (preset lama `polinema-proposal-1`) **tidak lagi digunakan sebagai acuan utama**. Seluruh konfigurasi margin, tipografi sampul, indentasi paragraf, hierarki sub-subbab, penomoran halaman, dan daftar pustaka kini merujuk pada **Rev 3.1 Penelitian** sebagai baseline teknis dan **contoh proposal 2.pdf** sebagai acuan struktur dan tata letak khusus proposal.

### 1.3 Berkas Repositori yang Diaudit
- Konfigurasi LaTeX: `latex/proposal/document.json`, `latex/proposal/main.tex`, `latex/proposal/config/packages.tex`, `latex/proposal/config/formatting.tex`, `latex/proposal/config/commands.tex`, `latex/proposal/sections/*.tex`, `latex/proposal/tables/*.tex`.
- Pipeline sinkronisasi dan validasi: `.agents/skills/latex-to-web-sync/scripts/sync_docs.py`, `.agents/skills/latex-to-web-sync/scripts/test_sync_docs.py`, `.agents/skills/citation-evidence-verifier/scripts/verify_citations.py`.
- Pratinjau web: `web/src/types.ts`, `web/src/components/DocumentPaper.tsx`, `web/src/styles/theme.css`.
- Aturan dan skill proyek: `.agents/rules/proposal-writing-rules.md`, `.agents/skills/proposal-builder/SKILL.md`, `.agents/skills/proposal-builder/resources/document-template.json`, `.agents/skills/latex-to-web-sync/references/document-manifest-schema.md`.

---

## 2. Spesifikasi Format Hasil Ekstraksi

Tabel berikut merangkum parameter format yang diekstraksi langsung dari OOXML `Template Skripsi Penelitian 2020-2021 Rev3.1.docx` dan pengukuran `pdfplumber` pada `docs/templates/contoh proposal 2.pdf`.

| Parameter Format | Rev 3.1 Penelitian DOCX (OOXML) | `contoh proposal 2.pdf` (`pdfplumber`) | Keputusan Akhir (`polinema-penelitian-proposal`) |
| --- | --- | --- | --- |
| Ukuran kertas (potret) | A4 (`21.003 x 29.702 cm`, S01..S19) | A4 (`21.00 x 29.70 cm`, 60/61 hal.) | A4 (`a4paper`, `210 x 297 mm`) |
| Margin potret (Kiri / Kanan / Atas / Bawah) | `4.001 / 3.00 / 3.00 / 3.00 cm` (`header=1.27 cm, footer=1.27 cm`) | Teks isi: `x0=4.00 cm, R=3.00 cm, top=3.06-3.08 cm`; nomor halaman header `top=1.33 cm, R=2.99 cm` | `left=4.00cm, right=3.00cm, top=3.00cm, bottom=3.00cm, headsep=1.20cm, footskip=1.45cm` |
| Font utama | `Times New Roman` (`Normal`) | `TimesNewRomanPSMT` / `BoldMT` / `ItalicMT` | `Times New Roman` otomatis via `fontspec` (XeLaTeX); fallback eksplisit `Liberation Serif` bila font proprietary tidak terpasang |
| Ukuran & spasi teks isi | `12 pt`, rata kanan-kiri (`jc=both`), `line=360` (Word `1.5`), `after=0 pt`, indent baris pertama `1.00 cm` | `12 pt`, justified, jarak baris `dy=20.6-20.8 pt` (`1.5`), indent baris pertama `x0=5.00 cm` (`1.00 cm`) | `12 pt`, justified, `\setstretch{1.43}` (`dy=20.7 pt`), `\parskip=0pt`, `\parindent=1.00cm` (`indentfirst`) |
| Judul sampul | `14 pt`, Bold, Uppercase, tengah (`p[000]`) | `14 pt`, Bold, Uppercase, tengah (`top=3.08 cm, dy=24.0 pt`), subjudul `PROPOSAL SKRIPSI` tanpa kalimat syarat ujian | `14 pt`, Bold, Uppercase, tengah (`leading=24 pt`, `dy=23.9 pt`), `PROPOSAL SKRIPSI` |
| Logo sampul | Logo Polinema di tengah halaman sampul | `3.97 x 4.00 cm` pada `(9.02, 15.67, 12.98, 19.67) cm` | `4.00 x 4.00 cm` di tengah area cetak |
| Heading 1 (Judul Bab / Bagian Utama) | `14 pt`, Bold, Uppercase, tengah, `after=360` (`18 pt`), `keepNext`, `BAB %1.` (`numId=6`) | `14 pt`, Bold, Uppercase, tengah (`top=3.08 cm`), `BAB I.`..`BAB IV.` | `14 pt`, Bold, Uppercase, tengah, jarak bawah `18 pt`, `BAB I.`..`BAB IV.` |
| Heading 2 (Subbab) | `12 pt`, Bold, rata kiri, `before=240` (`12 pt`), `after=0 pt`, `%1.%2` tanpa titik akhir | `12 pt`, Bold, rata kiri (`x0=4.00 cm`), jarak sebelum subbab `dy=32.6 pt`, titik akhir tidak konsisten (`1.1.` vs `1.2`) | `12 pt`, Bold, rata kiri, `12 pt` before, `0 pt` after, format `%1.%2` tanpa titik akhir |
| Heading 3 (Sub-subbab) | `12 pt`, Regular (tidak bold), rata kiri (`0 cm`), `before=120` (`6 pt`), `after=0 pt`, `%1.%2.%3` | `12 pt`, tidak bold (italic untuk istilah asing `3.2.1 Business Understanding`), rata kiri (`x0=4.00 cm`), jarak sebelum `dy=26.8 pt` | `12 pt`, Regular (tidak bold), rata kiri (`0 cm`), `6 pt` before, `0 pt` after, format `%1.%2.%3` |
| Daftar Isi (TOC) | Spasi tunggal (`line=240`), huruf regular, `TOC1 before=6 pt`, `TOC2 before=3 pt`, `TOC3 before=0 pt` | Huruf regular `12 pt`, memuat `HALAMAN PENGESAHAN` sampai `DAFTAR PUSTAKA` (terdapat error bookmark Word pada contoh) | Spasi tunggal, huruf regular `12 pt`, `6 pt / 3 pt / 0 pt` skip, indent `0 / 0.65 / 1.30 cm`, menyertakan `HALAMAN PENGESAHAN` |
| Daftar Gambar & Daftar Tabel | Spasi tunggal, label per bab (`Gambar 2.1`, `Tabel 2.1`), hanging `2.25 cm` (Gambar) dan `2.00 cm` (Tabel) | Rata kiri `x0=4.00 cm`, penomoran urut (`Gambar 1.`, `Tabel 1.`..`Tabel 37.`) | Spasi tunggal, rata kiri (`x0=4.00 cm`), label per bab (`Gambar 2.1`, `Tabel 2.1`) dengan lebar label `2.25 cm` / `2.00 cm` |
| Caption & Tabel | Caption per bab (`Tabel 3.1 ...` di atas tabel, `Gambar 4.1 ...` di bawah gambar), tengah, spasi tunggal; tabel multi-halaman wajib mengulang header | Tabel border-only tanpa warna isi pada Studi Literatur; BAB IV berupa gambar Excel lanskap berwarna biru | Tabel border-only tanpa warna isi (`longtable` mengulang header bila multi-halaman); caption tengah, spasi tunggal, `12 pt` regular, bernomor per bab |
| Penomoran halaman | Bagian awal (S01..S10): Romawi kecil (`lowerRoman`) di tengah bawah; Isi (S11..S19): Arab mulai `1` di kanan atas | Sampul tercetak `i`, Pengesahan tanpa nomor, Daftar Isi mulai Arab `1` di kanan atas | Sampul dihitung `i` (disembunyikan); Pengesahan (`ii`), Daftar Isi (`iii`), Daftar Gambar (`iv`), Daftar Tabel (`v`) Romawi kecil di tengah bawah; BAB I sampai Daftar Pustaka Arab mulai `1` di kanan atas |
| Daftar Pustaka | Style `DaftarPustaka` berbasis `Normal` (`line=360` / spasi `1.5`), `left=1.00 cm, hanging=1.00 cm`; `footer15.xml` dan `footer20.xml` mewajibkan format APA; contoh entri individu `p[260..322]` menimpa `line=240` | Format APA alfabetis, spasi `1.5` (`dy=20.6-20.8 pt`), hanging indent `0.85 cm` (`x0=4.00 -> 4.85 cm`), menyertakan DOI/URL | `biblatex` `style=apa` + `biber`, hanging indent `1.00 cm` (`\bibhang=1.00cm`), spasi `1.5` (`\setstretch{1.43}`), `\bibitemsep=0pt`, tautan DOI penuh |

---

## 3. Perbedaan Implementasi Awal (`polinema-proposal-1`) vs Kedua Acuan

| Aspek | Implementasi Lama (`polinema-proposal-1`) | Baseline Baru (`polinema-penelitian-proposal`) |
| --- | --- | --- |
| Acuan utama | `docs/templates/contoh proposal 1.pdf` | `Rev 3.1 Penelitian DOCX` (baseline teknis) + `contoh proposal 2.pdf` (tata letak proposal) |
| Engine & font LaTeX | `pdfLaTeX` + `mathptmx` (tidak mendukung TrueType sistem) | `XeLaTeX` (`latexmkrc` `$pdf_mode = 5`) + `fontspec` (`Times New Roman` otomatis, fallback eksplisit `Liberation Serif`; `pdfLaTeX` tetap aman via `\ifPDFTeX`) |
| Margin halaman isi | `left=3.17cm, right=3.20cm, top=2.80cm, bottom=3.12cm` (cover/pengesahan beda sendiri `left=4.0cm`) | Seragam seluruh halaman potret: `left=4.00cm, right=3.00cm, top=3.00cm, bottom=3.00cm` |
| Judul sampul | `18 pt` Bold Title Case | `14 pt` Bold Uppercase (`leading=24 pt`), logo `4.00 x 4.00 cm` |
| Indentasi paragraf | `0.74 cm` | `1.00 cm` |
| Heading 3 | `12 pt` Bold | `12 pt` Regular (tidak bold), rata kiri `0 cm`, `6 pt` before |
| Penomoran halaman awal | Arab `2, 3, 4, 5` tengah bawah, isi mulai `6` kanan atas | Romawi kecil `i` (sampul disembunyikan), `ii..v` tengah bawah; isi BAB I mulai Arab `1` kanan atas |
| Entri `HALAMAN PENGESAHAN` di Daftar Isi | Tidak tercantum di TOC | Tercantum di TOC (`HALAMAN PENGESAHAN ... ii`) dan ikut tersinkron ke pratinjau web |
| Daftar Gambar & Daftar Tabel | Menggunakan indent default `tocloft` (`~0.63 cm`) | Rata kiri bersih pada margin `4.00 cm` (`\cftfigindent=0pt`, `\cfttabindent=0pt`) |
| Daftar Pustaka | Hanging indent `1.27 cm`, spasi ganda (`\doublespacing`) | Hanging indent `1.00 cm`, spasi `1.5` (`\setstretch{1.43}`, `\bibitemsep=0pt`) |
| Sumber spesifikasi layout web | Hardcoded class `.is-proposal-1` terpisah dari konfigurasi LaTeX | Berbagi satu sumber kebenaran `docs/layout-presets/polinema-penelitian-proposal.json` yang di-embed `sync_docs.py` ke `web/src/generated/proposal.json` dan diuji kesesuaiannya terhadap `.tex` lewat unit test |

---

## 4. Konflik Antar Acuan: Diselesaikan dan Terbuka

### 4.1 Konflik yang Diselesaikan (Dengan Alasan Prioritas)

1. **Penomoran halaman dan error TOC (`contoh proposal 2.pdf` vs `Rev 3.1`) -> Memprioritaskan Rev 3.1**
   - *Temuan konflik*: `contoh proposal 2.pdf` mencetak `i` pada sampul, mengosongkan nomor pada Pengesahan, lalu mereset angka Arab `1` sejak Daftar Isi (disertai pesan galat Word `Kesalahan! Bookmark tidak ditentukan.`). Sebaliknya, Rev 3.1 mengatur bagian awal memakai Romawi kecil di tengah bawah dan isi utama mulai Arab `1` di kanan atas.
   - *Resolusi*: Menggunakan skema bersih Rev 3.1 (sampul dihitung `i` tanpa mencetak nomor; Pengesahan `ii`, Daftar Isi `iii`, Daftar Gambar `iv`, Daftar Tabel `v` di tengah bawah; BAB I sampai Daftar Pustaka mulai Arab `1` di kanan atas).
2. **Struktur bagian awal dan jumlah bab (`Rev 3.1` vs `contoh proposal 2.pdf`) -> Memprioritaskan Proposal 2**
   - *Temuan konflik*: Rev 3.1 adalah templat laporan skripsi akhir (memuat Halaman Pernyataan, Abstrak, Abstract, Kata Pengantar, Daftar Lampiran, dan 7 bab). `contoh proposal 2.pdf` adalah dokumen proposal 4 bab.
   - *Resolusi*: Mempertahankan struktur khusus proposal sesuai `contoh proposal 2.pdf`: Sampul (`PROPOSAL SKRIPSI` tanpa kalimat syarat ujian), Halaman Pengesahan (`Proposal Skripsi ini telah diuji...`, Pembimbing Utama / Pembahas I / Pembahas II), Daftar Isi, Daftar Gambar, Daftar Tabel, BAB I (`PENDAHULUAN`), BAB II (`LANDASAN TEORI`), BAB III (`METODOLOGI PENELITIAN`), BAB IV (`JADWAL PENELITIAN`), dan `DAFTAR PUSTAKA`.
3. **Penomoran caption tabel dan gambar (`contoh proposal 2.pdf` vs `Rev 3.1`) -> Memprioritaskan Rev 3.1**
   - *Temuan konflik*: `contoh proposal 2.pdf` memakai nomor urut datar (`Tabel 1.`..`Tabel 37.`, `Gambar 1.`..`Gambar 7.`), sedangkan Rev 3.1 secara eksplisit menetapkan penomoran per bab (`Tabel 3.1`, `Gambar 4.1`) tanpa tanda titik atau titik dua.
   - *Resolusi*: Mengikuti Rev 3.1 (`Tabel 2.1`, `Tabel 4.1`, `Gambar 2.1`).
4. **Tanda titik akhir pada nomor Subbab (`contoh proposal 2.pdf` vs `Rev 3.1`) -> Memprioritaskan Rev 3.1**
   - *Temuan konflik*: `contoh proposal 2.pdf` tidak konsisten (`1.1. Latar Belakang` dan `1.5. Manfaat` memakai titik akhir, sedangkan `1.2 Rumusan Masalah` dan `2.1 Studi Literatur` tidak). Rev 3.1 (`numbering.xml` `numId=6`) bersih memakai `%1.%2` dan `%1.%2.%3`.
   - *Resolusi*: Mengikuti Rev 3.1 tanpa titik akhir (`1.1`, `2.2.1`).
5. **Orientasi dan gaya tabel BAB IV (`contoh proposal 2.pdf` vs `Rev 3.1`) -> Memprioritaskan Rev 3.1 + tabel bersih**
   - *Temuan konflik*: `contoh proposal 2.pdf` menempelkan gambar tangkapan layar Excel berwarna biru pada satu halaman lanskap (halaman 56).
   - *Resolusi*: Mempertahankan tabel LaTeX potret border-only tanpa warna isi agar konsisten dengan gaya tipografi hitam-putih, tetap terbaca, dan dapat disinkronkan ke web preview.
6. **Hanging indent dan spasi Daftar Pustaka (`Rev 3.1 style` vs `Rev 3.1 contoh entri` vs `contoh proposal 2.pdf`) -> Memprioritaskan Rev 3.1 style + Proposal 2**
   - *Temuan konflik*: Style `DaftarPustaka` pada `styles.xml` Rev 3.1 mewarisi `Normal` (`line=360` / spasi `1.5`) dengan `left=1.00 cm, hanging=1.00 cm`, tetapi paragraf contoh entri `p[260..322]` menimpa secara manual menjadi spasi tunggal (`line=240`). Sementara itu, `contoh proposal 2.pdf` memakai APA spasi `1.5` (`dy=20.6-20.8 pt`) dengan hanging indent `0.85 cm`.
   - *Resolusi*: Mengadopsi hanging indent `1.00 cm` dari definisi style resmi `DaftarPustaka` Rev 3.1 dan spasi `1.5` yang konsisten dengan basis `Normal` Rev 3.1 sekaligus `contoh proposal 2.pdf`.

### 4.2 Item Terbuka yang Memerlukan Konfirmasi Dosen Pembimbing (`PENDING`)
1. **Nama Program Studi pada sampul & pengesahan**: `latex/proposal/document.json` saat ini menggunakan `PROGRAM STUDI TEKNIK INFORMATIKA` (mengikuti profil mahasiswa D-IV TI). Perlu konfirmasi apakah penulisan resmi terbaru mewajibkan awalan `D-IV` (`PROGRAM STUDI D-IV TEKNIK INFORMATIKA`). (Pada `contoh proposal 2.pdf`, halaman sampul menulis `Teknik Informatika` sedangkan pengesahan menulis `Sistem Informasi Bisnis`.)
2. **Spasi Daftar Pustaka (`1.5` vs `1.0`)**: Default saat ini `1.5` (konsisten dengan style `DaftarPustaka` Rev 3.1 dan `contoh proposal 2.pdf`); konfirmasi bila dosen menginginkan spasi tunggal dengan jarak antar-entri seperti contoh mentah di bagian bawah Rev 3.1.
3. **Orientasi BAB IV Jadwal Penelitian**: Default potret border-only; dapat diubah ke lanskap jika jumlah kolom minggu pada draf final terlalu padat.
4. **Penempatan subbab Hipotesis**: Apakah rumusan hipotesis eksploratori diletakkan di BAB I, BAB II, atau BAB III sesuai preferensi dosen pembimbing.
5. **Metadata Pengesahan**: Nama Pembimbing Utama, Pembahas I, Pembahas II, Ketua Jurusan, Ketua Program Studi, NIP, dan tanggal ujian sengaja tetap dibiarkan sebagai placeholder bertanda kurung siku (`Draf Template Kosong (Belum Disahkan)`).

---

## 5. Perubahan yang Dilakukan dan Berkas Terdampak

### 5.1 Berkas Baru
- `docs/layout-presets/polinema-penelitian-proposal.json`: Single source of truth spesifikasi layout bersama (paper, margin, engine/font, spasi, tipografi sampul/heading, TOC/LOF/LOT, penomoran halaman, caption, bibliografi). Ditempatkan di `docs/layout-presets/` agar tidak terbaca sebagai folder naskah `latex/<doc-slug>/` oleh `verify_citations.py`.
- `latex/proposal/latexmkrc`: Mengatur kompilasi default `latexmk` menggunakan XeLaTeX (`$pdf_mode = 5`, `-interaction=nonstopmode -synctex=1`).
- `docs/proposal-template-audit.md`: Laporan audit ini.

### 5.2 Berkas Dimodifikasi
- **LaTeX Proposal (`latex/proposal/`)**:
  - `document.json`: Mengubah `layoutPreset` menjadi `"polinema-penelitian-proposal"`, mempertahankan status `"academicStatus": "draft-template"` dan `"academicStatusLabel": "Draf Template Kosong (Belum Disahkan)"`.
  - `config/packages.tex`: Menambahkan deteksi engine `\usepackage{iftex}` -> `fontspec` untuk XeLaTeX/LuaLaTeX dengan `\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{Liberation Serif}}` (fallback `mathptmx` hanya bila pdfLaTeX); mengubah `geometry` ke `left=4.00cm, right=3.00cm, top=3.00cm, bottom=3.00cm, headheight=15pt, headsep=1.20cm, footskip=1.45cm`.
  - `config/formatting.tex`: Memperbarui Heading 1 (`14 pt`, bold uppercase centered, `18 pt` after), Heading 2 (`12 pt` bold, `12 pt` before, `0 pt` after), Heading 3 (`12 pt` regular non-bold flush left `0 cm`, `6 pt` before, `0 pt` after), TOC single-spaced (`6 pt / 3 pt / 0 pt`, indent `0 / 0.65 / 1.30 cm`), LOF/LOT flush left (`cftfigindent=0pt`, `cfttabindent=0pt`, lebar label `2.25 cm` / `2.00 cm`), bibliografi `\bibhang=1.00cm`, `\bibitemsep=0pt`, `\parindent=1.00cm`, `\parskip=0pt`.
  - `main.tex`: Menggunakan `\singlespacing` dan `\fontsize{14}{24}` pada Halaman Sampul (logo `4.0cm`, tanpa nomor tercetak) dan Halaman Pengesahan (`\pagenumbering{roman}` mulai halaman `ii`, masuk ke TOC); Daftar Isi (`iii`), Daftar Gambar (`iv`), Daftar Tabel (`v`) di tengah bawah; `\pagenumbering{arabic}` mulai `1` di kanan atas pada BAB I sampai Daftar Pustaka; placeholder `DAFTAR PUSTAKA` menggunakan `{\centering ... \par}\vspace{18pt}` dan menyatakan hanging indent `1,00 cm` serta spasi `1,5`.
  - `tables/penelitian-terdahulu.tex`: Menyesuaikan lebar kolom (`2.3 / 2.7 / 3.7 / 3.4 cm`) agar muat pada lebar teks `14.00 cm` tanpa Overfull box.
- **Pipeline Sinkronisasi & Unit Test (`.agents/skills/latex-to-web-sync/`)**:
  - `scripts/sync_docs.py`: Memuat `docs/layout-presets/<layoutPreset>.json` (fail-closed jika hilang), menyematkan `layoutSpec` pada `web/src/generated/<slug>.json`, mem-parsing `HALAMAN PENGESAHAN` dari `main.toc` (`frontmatterPages.approval`), mendukung ekstraksi judul sampul `\fontsize{14}`, dan menurunkan `chapter_numbered` dari `layoutSpec`.
  - `scripts/test_sync_docs.py`: Memperbarui fixture ke `polinema-penelitian-proposal` dengan penomoran Romawi/Arab dan menambahkan test `test_shared_layout_spec_matches_actual_latex_config` untuk memverifikasi kesesuaian nilai `polinema-penelitian-proposal.json` terhadap `packages.tex` dan `formatting.tex`.
  - `references/document-manifest-schema.md`: Mendokumentasikan `layoutPreset` dan `layoutSpec`.
- **Pratinjau Web (`web/`)**:
  - `src/types.ts`: Menambahkan interface `LayoutSpec` dan properti `layoutSpec`, `frontmatterPages.approval`.
  - `src/components/DocumentPaper.tsx`: Mengganti cabang hardcoded `isProposal1` dengan `doc.layoutSpec` (`isPenelitianPreset`), menampilkan penomoran halaman Romawi (`ii..v`) dan Arab (`1..N`), ukuran logo `151x151 px` (`4.00 cm`), judul sampul `14 pt` uppercase, entri `HALAMAN PENGESAHAN` pada TOC, serta catatan bibliografi `1,00 cm` / spasi `1,5`.
  - `src/styles/theme.css`: Mengganti `.is-proposal-1` menjadi `.is-polinema-penelitian` dengan margin `4-3-3-3 cm`, indent `1.00 cm`, sampul dan H1 `14 pt`, H3 `12 pt` regular rata kiri, bibliografi `1.00 cm` hanging indent dan `1.5` line-height, serta `@media print` `@page { margin: 30mm 30mm 30mm 40mm; }`.
  - `src/generated/index.json`, `src/generated/proposal.json`, `public/compiled/proposal.pdf`: Hasil regenerasi deterministik dari `sync_docs.py`.
- **Aturan & Skill Penulisan**:
  - `.agents/rules/proposal-writing-rules.md`, `.agents/skills/proposal-builder/SKILL.md`, `.agents/skills/proposal-builder/resources/document-template.json`.

### 5.3 Berkas yang Sengaja Tidak Diubah
- Seluruh dokumen riset kanonis di `research/` (`research-requirements.md`, `business-logic.md`, `methodology.md`, `statistical-analysis.md`, `synthesis/*`, `papers/*`, `research-status.md`).
- Seluruh korpus PDF lokal dan katalog di `articles/proposal/`.
- `latex/proposal/references.bib` (tetap kosong) dan `latex/proposal/citations-evidence.json` (tetap `{}`).
- Isi placeholder bab pada `latex/proposal/sections/*.tex` (tetap kosong tanpa substansi BAB I sampai IV).

---

## 6. Hasil Kompilasi, Pengukuran PDF, dan Pengujian

### 6.1 Ringkasan Eksekusi Pemeriksaan

| Pemeriksaan | Perintah | Status | Catatan Observasi |
| --- | --- | --- | --- |
| Kompilasi XeLaTeX template kosong | `cd latex/proposal && latexmk -xelatex -outdir=../../output/proposal main.tex` | **PASS** | 10 halaman (`i`..`v`, `1`..`5`), `0` Overfull box, `0` undefined refs/citations; `pdffonts` mengonfirmasi `LiberationSerif` TrueType CID tertanam; 1 `Underfull \hbox` minor (badness 1286) pada teks placeholder `03-metodologi.tex`. |
| Uji asap sitasi APA XeLaTeX + Biber (terisolasi di `/tmp`) | Salinan sementara `latex/proposal` + 1 sitasi nyata `Min2023FActScore` (`latexmk -xelatex`) | **PASS** | Sitasi dalam teks tercetak `(Min et al., 2023)`; entri `DAFTAR PUSTAKA` pada halaman `5` tercetak pada `x0=4.00 cm`, baris lanjutan `x0=5.00 cm` (hanging indent tepat `1.00 cm`), `dy=20.7 pt` (spasi tepat `1.5`), tautan DOI penuh. Direktori `/tmp` dihapus bersih setelah uji. |
| Validasi korpus PDF lokal | `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus --json` | **PASS** | 91 target katalog, 83 PDF fisik terbaca, `0` error. |
| Validasi sitasi ketat proposal | `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --strict` | **PASS** | `0` error, `0` warning (template kosong dengan `0` sitasi aktif dan `references.bib` kosong). |
| Unit test validator sitasi | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/skills/citation-evidence-verifier/scripts -p "test_*.py" -v` | **PASS** | `13/13` test lulus. |
| Unit test sync & keselarasan preset | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/skills/latex-to-web-sync/scripts -p "test_*.py" -v` | **PASS** | `5/5` test lulus (termasuk uji paritas `polinema-penelitian-proposal.json` vs `packages.tex` dan `formatting.tex`). |
| Sync & build web preview | `cd web && npm run sync && npm run build` | **PASS** | `tsc --noEmit` + `vite build` sukses (`1.68 s`), `0` file PDF artikel disalin ke `web/public/pdfs/`, hash SHA-256 `output/proposal/main.pdf` identik dengan `web/public/compiled/proposal.pdf`. |
| Screenshot browser headless web UI | N/A (tidak ada `chromium`/`playwright` pada container) | **NOT RUN** | Tidak ada binary browser headless terpasang di lingkungan eksekusi ini. |

### 6.2 Verifikasi Koordinat PDF Hasil Kompilasi (`output/proposal/main.pdf`)

Pengukuran langsung menggunakan `pdfplumber` terhadap `output/proposal/main.pdf` dibandingkan dengan target Rev 3.1 dan pengukuran `contoh proposal 2.pdf`:

| Elemen | Target Rev 3.1 / Proposal 2 | Hasil Terukur `output/proposal/main.pdf` | Deviasi / Status |
| --- | --- | --- | --- |
| Ukuran halaman | `21.00 x 29.70 cm` (A4) | `21.00 x 29.70 cm` (semua 10 hal.) | Sesuai (`0.00 cm`) |
| Judul Sampul (hal. 1) | `top=3.08 cm`, `14 pt` Bold Uppercase, `dy=24.0 pt` | `top=3.04 cm`, `13.9 pt` Bold Uppercase, `dy=23.9 pt`, tanpa nomor halaman | Sesuai (`0.04 cm` / `0.1 pt`) |
| Logo Polinema (hal. 1) | `3.97 x 4.00 cm` pada `(9.02, 15.67, 12.98, 19.67) cm` | `4.00 x 4.00 cm` pada `(9.00, 15.58, 13.00, 19.58) cm` | Sesuai (`<= 0.09 cm`) |
| Nomor halaman awal (`ii`..`v`) | Romawi kecil tengah bawah | `ii` (hal. 2), `iii` (hal. 3), `iv` (hal. 4), `v` (hal. 5) pada `bot=1.46 cm`, tengah area cetak | Sesuai |
| Margin Daftar Isi / Gambar / Tabel | Kiri `4.00 cm`, kanan `3.00 cm` | `x0=4.00 cm`, `R=3.00 cm` (termasuk `Tabel 2.1` dan `Tabel 4.1` flush kiri) | Sesuai (`0.00 cm`) |
| Nomor halaman isi (`1`..`5`) | Arab mulai `1` di kanan atas (`top=1.33 cm, R=2.99 cm`) | `1`..`5` pada `top=1.32 cm, R=3.00 cm` | Sesuai (`0.01 cm`) |
| Margin paragraf isi & indentasi | `x0=4.00 cm`, `R=3.00 cm`, indent baris pertama `x0=5.00 cm` (`1.00 cm`) | `x0=4.00 cm`, `R=3.00 cm`, indent baris pertama `x0=5.00 cm` | Sesuai (`0.00 cm`) |
| Jarak baris isi (`1.5`) | `dy=20.6-20.8 pt` | `dy=20.7 pt` | Sesuai |
| Heading 2 (`1.1`, `1.2`, ...) | `12 pt` Bold, `x0=4.00 cm`, `12 pt` before | `12.0 pt` Bold, `x0=4.00 cm`, `dy=33.3 pt` before / `20.7 pt` after | Sesuai |
| Heading 3 (`2.2.1`, ...) | `12 pt` Regular non-bold, `x0=4.00 cm`, `6 pt` before | `12.0 pt` Regular non-bold, `x0=4.00 cm`, `dy=27.3 pt` before / `20.7 pt` after | Sesuai |
| Daftar Pustaka (smoke test APA) | Hanging `1.00 cm`, spasi `1.5` (`dy=20.7 pt`) | `x0=4.00 cm`, hanging `x0=5.00 cm` (`1.00 cm`), `dy=20.7 pt` | Sesuai (`0.00 cm`) |

Inspeksi visual overlay (`compare_cover.png`, `compare_pengesahan.png`, `compare_bab1.png`, `compare_bab2.png`) mengonfirmasi keselarasan margin kiri `4.00 cm`, margin kanan `3.00 cm`, posisi nomor halaman header, judul sampul, logo, serta hierarki heading terhadap `contoh proposal 2.pdf`.

---

## 7. Keterbatasan dan Properti yang Belum Diverifikasi

1. **Ketersediaan Font Proprietary `Times New Roman`**: Sistem Linux tempat kompilasi dilakukan tidak memiliki paket font proprietary Microsoft `Times New Roman` (`fc-list` tidak menemukan `Times New Roman`). Oleh karena itu, `output/proposal/main.pdf` saat ini menggunakan fallback TrueType yang kompatibel secara metrik yaitu **`Liberation Serif`** (dinyatakan eksplisit dan tidak diklaim sebagai `Times New Roman` asli). Berkas `latex/proposal/config/packages.tex` menggunakan `\IfFontExistsTF{Times New Roman}` sehingga kompilasi pada mesin Windows/macOS atau Linux yang telah memasang font `Times New Roman` asli akan otomatis beralih ke `Times New Roman` tanpa perubahan kode.
2. **Paritas Browser HTML vs PDF LaTeX**: Pratinjau web interaktif (`DocumentPaper.tsx` dan `theme.css`) membaca spesifikasi layout bersama dari `docs/layout-presets/polinema-penelitian-proposal.json` untuk memberikan aproksimasi visual A4 yang akurat dalam mode baca dan inspeksi bukti sitasi split-view. Namun, rendering HTML/CSS di browser **tidak bersifat pixel-identical** terhadap pemenggalan baris, hyphenation, atau pemotongan halaman XeLaTeX. Artefak cetak otoritatif tetap merupakan berkas PDF hasil kompilasi XeLaTeX (`output/proposal/main.pdf`, tersedia pula melalui tombol tampilan PDF pada pratinjau web).
3. **Pengujian Rendering Visual Web UI (`NOT RUN`)**: Verifikasi tangkapan layar interaktif web pada browser headless (`chromium` / `playwright`) belum dijalankan karena binary browser tidak tersedia di lingkungan ini. Hanya kompilasi TypeScript (`tsc --noEmit`), bundling Vite (`vite build`), dan unit test `sync_docs.py` yang diverifikasi secara otomatis.
4. **Status Akademik Naskah**: Naskah proposal tetap berupa **Draf Template Kosong (Belum Disahkan)** dengan seluruh identitas penguji, ketua jurusan/prodi, NIP, tanggal ujian, serta substansi BAB I sampai IV berupa placeholder kosong hingga tahap penulisan resmi dimulai.
