# Project Rules: SER Segment Selection Thesis Workspace

Repositori ini mengelola konteks riset skripsi *Speech Emotion Recognition* (SER), korpus PDF literatur lokal terverifikasi (`articles/proposal/`), naskah LaTeX standar Politeknik Negeri Malang (`latex/`), pelacakan revisi (`revisions/`), dan pratinjau web interaktif (`web/`).

## 1. Arah Penelitian Aktif dan Urutan Baca Konteks

Sebelum mengerjakan riset, sintesis literatur, penulisan naskah, atau perubahan tooling, baca dokumen kanonis mulai dari [research/README.md](research/README.md):

- **Judul kerja & scope kanonis**: [research/research-requirements.md](research/research-requirements.md) (seleksi segmen audio berbasis *Multiple Instance Learning* untuk efisiensi inferensi `Emotion2Vec+ Large` pada lingkungan CPU terbatas; seluruh keputusan teknis berstatus `PROPOSED`/`PENDING` hingga tervalidasi dan disetujui pembimbing).
- **Arsitektur pipeline teknis SER**: [research/system-pipeline.md](research/system-pipeline.md) (alur preprocessing, candidate chunks, fitur akustik ringan, selector MIL hard top-K, backbone `Emotion2Vec+ Large` frozen, pemisahan training vs inference, dan posisi Luna/EVA sebagai motivasi deployment semata).
- **Metodologi eksperimen**: [research/methodology.md](research/methodology.md) (kandidat dataset, baseline `B0-B6`, variasi budget, split speaker/session-independent anti-leakage, kontrol benchmark CPU, dan mitigasi risiko).
- **Rencana evaluasi & analisis statistik**: [research/statistical-analysis.md](research/statistical-analysis.md) (`Macro F1`, `UAR`, `p50/p95 latency`, `RTF`, `peak RAM`, `segment reduction rate`, unit analisis berklaster, perbandingan berpasangan).
- **Gap, bukti literatur, & kandidat awal**: [research/synthesis/research-gap.md](research/synthesis/research-gap.md), [research/synthesis/evidence-matrix.md](research/synthesis/evidence-matrix.md), dan [research/literature-leads.md](research/literature-leads.md).
- **Status & backlog validasi**: [research/research-status.md](research/research-status.md).
- **Katalog korpus PDF yang dilindungi**: [articles/proposal/article-list.md](articles/proposal/article-list.md).

## 2. Peta Repositori

```text
sekeripsi/
├── articles/proposal/             # Korpus PDF literatur lokal (protected source corpus + article-list.md)
├── docs/                          # Templat kampus Polinema, preset layout, dan audit template
├── research/                      # Single Source of Truth (Markdown) untuk keputusan & rancangan penelitian
│   ├── README.md                  # Peta navigasi & urutan baca
│   ├── research-requirements.md   # Arah pivot, judul kerja, scope, RQ, tujuan, hipotesis, non-goals
│   ├── system-pipeline.md         # Alur pipeline SER, training vs inference, audit checkpoint, overhead
│   ├── methodology.md             # Formulasi MIL, dataset kandidat, baseline B0-B6, budget, split, CPU control
│   ├── statistical-analysis.md    # Metrik kualitas & efisiensi, unit analisis, perbandingan berpasangan
│   ├── literature-leads.md        # Daftar candidate leads PENDING_FULLTEXT (bukan bukti terverifikasi)
│   ├── synthesis/                 # research-gap.md dan evidence-matrix.md
│   ├── papers/                    # Catatan telaah full-text per artikel (_template/)
│   ├── templates/                 # Templat kosong datasheet, claim audit generik, dan manifest benchmark SER
│   ├── research-status.md         # Status progres & daftar keputusan DECIDED/PROPOSED/PENDING
│   ├── search-log.md              # Log provenance & pencarian aktual
│   └── change-log.md              # Catatan migrasi & perubahan substansial
├── deploy/                        # Skrip deploy VPS auto-versioning & pull revisi read-only
├── latex/
│   └── proposal/                  # Scaffold Proposal Skripsi Polinema (status: inactive sampai penulisan resmi)
├── revisions/                     # Skeleton SQLite revisi kosong (bukan data produksi VPS)
├── .revisions-cache/              # Cache gitignored hasil npm run revisions:pull dari VPS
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
- Dilarang menyitasi artikel ber-paywall, abstrak saja, catatan Consensus atau entri `research/literature-leads.md` sebagai sumber primer, atau artikel pada `article-list.md` yang status PDF-nya belum tersedia di disk.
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
1. **Kompilasi PDF LaTeX** (jika ada perubahan di naskah aktif `latex/<doc-slug>/`): jalankan `cd latex/<doc-slug> && latexmk -xelatex -outdir=../../output/<doc-slug> main.tex` hingga selesai dengan nol error dan nol `Overfull \hbox`.
2. **Verifikasi Sitasi Ketat**: jalankan `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` dan pastikan nol error pada seluruh naskah aktif dan korpus.
3. **Sinkronisasi & Build Website**: jalankan `cd web && npm run build` (otomatis menjalankan `sync_docs.py`, export revisi statis, menyalin PDF terbaru dari `output/<doc-slug>/main.pdf` ke `web/public/compiled/<doc-slug>.pdf`, memeriksa TypeScript `tsc --noEmit`, dan membangun bundle Vite), serta `npm run build:ci` untuk memastikan kesiapan build GitHub Pages.
4. **Cek Kesamaan PDF**: untuk setiap dokumen aktif, pastikan `output/<doc-slug>/main.pdf` dan `web/public/compiled/<doc-slug>.pdf` identik (jumlah halaman dan SHA-256 sama). Pada kondisi nol dokumen aktif, pemeriksaan paritas PDF aktif bernilai `N/A`.

## 5. Kontrol Versi Revisi Dosen & Sinkronisasi VPS (Anti-Halusinasi)

Saat membaca atau menindaklanjuti catatan revisi pembimbing dari web produksi (`sekeripsi.ekyamuhammad.com` / VPS `172.93.219.133`), ikuti kontrak di [.agents/rules/revision-version-control-rules.md](.agents/rules/revision-version-control-rules.md):
- Tarik data revisi terbaru secara read-only menggunakan `cd web && npm run revisions:pull` ke `.revisions-cache/vps-revisions.json` dan `.revisions-cache/open-revisions.md` sebelum merencanakan atau mengerjakan perbaikan. Jangan menebak isi revisi atau membaca `revisions/revisions.db` lokal yang hanya berupa skeleton kosong.
- Komentar dosen tetap merupakan instruksi revisi, bukan bukti kutipan ilmiah; seluruh perubahan isi tetap tunduk pada rantai `articles/proposal/*.pdf` + `research/*.md` -> `latex/` -> `web/`.
- Publikasi ke VPS memakai `cd web && npm run deploy:vps -- --changelog "Ringkasan perubahan"` untuk mengompilasi artefak VPS, menjalankan migrasi aman (`schema_migrations`), dan mem-pin snapshot versi baru (`v1`, `v2`, ...) di VPS.
