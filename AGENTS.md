# Project Rules: NexLeads Thesis Workspace (Context Ablation Study)

Repositori ini mengelola konteks riset skripsi, korpus PDF literatur lokal terverifikasi (`articles/proposal/`), naskah LaTeX (`latex/`), dan pratinjau web interaktif (`web/`).

## 1. Arah Penelitian Aktif dan Urutan Baca Konteks

Sebelum mengerjakan riset, sintesis literatur, penulisan naskah, atau perubahan tooling, baca dokumen kanonis mulai dari [research/README.md](research/README.md):

- **Judul kerja & scope kanonis**: [research/research-requirements.md](research/research-requirements.md) (Context Ablation Study dengan teknik Leave-One-Context-Out untuk menganalisis kontribusi informasi kontekstual terhadap kualitas dan dukungan faktual pesan penawaran B2B berbasis LLM).
- **Sistem pendukung NexLeads**: [research/business-logic.md](research/business-logic.md) (penyedia data prospek terverifikasi dan generasi pesan; bukan objek evaluasi end-to-end).
- **Metodologi eksperimen**: [research/methodology.md](research/methodology.md).
- **Rencana analisis statistik**: [research/statistical-analysis.md](research/statistical-analysis.md).
- **Gap & bukti literatur**: [research/synthesis/research-gap.md](research/synthesis/research-gap.md) dan [research/synthesis/evidence-matrix.md](research/synthesis/evidence-matrix.md).
- **Status & keputusan terbuka**: [research/research-status.md](research/research-status.md).
- **Katalog korpus PDF yang dilindungi**: [articles/proposal/article-list.md](articles/proposal/article-list.md).

## 2. Peta Repositori

```text
sekeripsi/
├── articles/proposal/             # Korpus PDF literatur lokal (protected source corpus + article-list.md)
├── docs/                          # Templat kampus Polinema dan catatan pengguna
├── research/                      # Single Source of Truth (Markdown) untuk keputusan & rancangan penelitian
│   ├── README.md                  # Peta navigasi & urutan baca
│   ├── research-requirements.md   # Judul kerja, scope, RQ, tujuan, hipotesis, batasan
│   ├── business-logic.md          # Pipeline operasional NexLeads & sistem pendukung
│   ├── methodology.md             # Taksonomi, kondisi E0-E6, dataset N=5, evaluasi 15-30 mnt, audit klaim
│   ├── statistical-analysis.md    # Deskriptif ordinal berpasangan N=5, agreement, audit klaim, opsi kondisional
│   ├── synthesis/                 # research-gap.md dan evidence-matrix.md
│   ├── papers/                    # Catatan telaah full-text per artikel (_template/)
│   ├── templates/                 # Templat kosong datasheet, CSV rating, dan audit klaim
│   ├── research-status.md         # Status progres & daftar keputusan PROPOSED/PENDING
│   ├── search-log.md              # Log provenance & pencarian aktual
│   └── change-log.md              # Catatan migrasi & perubahan substansial
├── latex/
│   └── proposal/                  # Scaffold Proposal Skripsi Polinema (status: inactive sampai penulisan resmi)
├── web/                           # Pratinjau web interaktif (derived layer dari naskah aktif di latex/)
└── .agents/
    ├── rules/                     # Aturan modular domain (model_decision)
    ├── skills/                    # Workflow, templat, validator sitasi, dan sinkronisasi web
    └── hooks.json                 # Non-blocking citation guard hook
```

## 3. Hard Invariants (Selalu Ditegakkan)

### 3.1 Single Source of Truth Chain
Ikuti alur satu arah yang ketat:

```text
articles/proposal/*.pdf (bukti ilmiah) + research/*.md (keputusan & rancangan) -> latex/<doc-slug>/*.tex -> web/
```

- Seluruh perubahan rancangan riset, metadata, analisis paper, dan gap wajib dicatat di `research/` sebelum diterapkan ke `latex/`.
- Konten dokumen di `web/` dihasilkan secara deterministik dari naskah aktif di `latex/<doc-slug>/`. Dilarang menyalin atau mengedit prosa naskah secara manual di dalam komponen `web/`.
- Jangan memodifikasi, menimpa, menghapus, atau mengganti nama berkas PDF di `articles/proposal/` tanpa instruksi eksplisit pengguna.

### 3.2 Strict PDF-Only Citation Gate
- Setiap sitasi pada naskah aktif di `latex/` **wajib** merujuk artikel yang berkas PDF fisiknya tersedia di `articles/proposal/` dan sudah dibaca langsung.
- Dilarang menyitasi artikel ber-paywall, abstrak saja, catatan Consensus sebagai sumber primer, atau artikel pada `article-list.md` yang status PDF-nya belum tersedia di disk.
- Dilarang menggunakan `\nocite{*}` pada `main.tex`. Setiap entri di `references.bib` harus aktif disitasi dan memiliki PDF lokal.

### 3.3 Verifiable Author-Year Citation Evidence (APA / Harvard)
- Seluruh naskah aktif di `latex/` wajib menggunakan gaya sitasi **Author-Year (APA/Harvard)** dengan daftar pustaka alfabetis berindentasi gantung (tanpa label numerik `[1]`).
- Setiap titik sitasi dalam berkas `.tex` wajib memakai makro bukti proyek:
  - `\citeev{citekey}{evidence-id}` untuk sitasi dalam kurung `(Author et al., 2025)`
  - `\citetev{citekey}{evidence-id}` untuk sitasi naratif `Author et al. (2025)`
  - `\citeclaim{claim text}{citekey}{evidence-id}` untuk klaim tersorot sebaris diikuti sitasi dalam kurung
- Setiap `evidence-id` harus tercatat di `latex/<doc-slug>/citations-evidence.json` dengan:
  - `citekey`: kunci BibTeX pada `references.bib`
  - `pdf`: nama file eksak di `articles/proposal/`
  - `page`: nomor halaman fisik PDF 1-based (dibedakan dari halaman cetak jurnal)
  - `quote`: kutipan verbatim dari halaman tersebut yang mendukung klaim

### 3.4 Multi-Document Contract (`latex/<doc-slug>/`)
Setiap folder naskah di `latex/` wajib memiliki:
- `document.json`: metadata dokumen (`slug`, `active`, `status`, `title`, `type`, `entry`, `bibliography`, `evidenceFile`, `order`). Set `"active": false` / `"status": "inactive"` untuk scaffold draft yang belum ditulis agar tidak disajikan sebagai naskah aktif.
- `main.tex`: entry point yang mengimpor `config/commands.tex`.
- `references.bib`: entri BibTeX khusus PDF lokal yang aktif disitasi (kosong saat scaffold inactive).
- `citations-evidence.json`: pemetaan `evidence-id` ke PDF, halaman 1-based, dan kutipan verbatim (`{}` saat scaffold inactive).

## 4. Verifikasi & Wajib Build Sebelum Selesai

Setiap kali ada perubahan pada naskah aktif `latex/<doc-slug>/` atau kode `web/`, **wajib** menjalankan seluruh rantai build berikut secara berurutan sebelum mengakhiri tugas agar PDF dan pratinjau website selalu terbarui:
1. **Kompilasi PDF LaTeX** (jika ada perubahan di `latex/<doc-slug>/`): jalankan `cd latex/<doc-slug> && latexmk -xelatex -outdir=../../output/<doc-slug> main.tex` hingga selesai dengan nol error dan nol `Overfull \hbox`.
2. **Verifikasi Sitasi Ketat**: jalankan `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` dan pastikan nol error pada seluruh naskah aktif.
3. **Sinkronisasi & Build Website**: jalankan `cd web && npm run build` (otomatis menjalankan `sync_docs.py`, menyalin PDF terbaru dari `output/<doc-slug>/main.pdf` ke `web/public/compiled/<doc-slug>.pdf`, memperbarui peta sitasi `pdfOverlay`, memeriksa TypeScript `tsc --noEmit`, dan membangun bundle Vite).
4. **Cek Kesamaan PDF**: pastikan `output/<doc-slug>/main.pdf` dan `web/public/compiled/<doc-slug>.pdf` identik (jumlah halaman dan SHA-256 sama).
