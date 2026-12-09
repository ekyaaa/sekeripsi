---
trigger: model_decision
description: Digunakan saat menyusun, merevisi, atau memformat naskah Proposal Skripsi di latex/proposal/ sesuai standar akademik Politeknik Negeri Malang, kaidah PUEBI/EYD, dan disiplin sitasi berbasis bukti PDF.
---

# Proposal Skripsi Writing Rules (`latex/proposal/`)

## 1. Activation Gate & Polinema Template Standard (`polinema-penelitian-proposal`)
- Target manuscript location: `latex/proposal/`.
- Shared layout specification single source of truth: `docs/layout-presets/polinema-penelitian-proposal.json`.
- Audit and conflict resolution record: `docs/proposal-template-audit.md`.
- Do NOT write or auto-generate substantive proposal chapters unless explicitly requested by the user. While `latex/proposal/document.json` has `"academicStatus": "draft-template"` or `"active": false`, preserve empty chapter placeholders and unsigned approval placeholders.
- Follow the verified formatting baseline derived from `docs/templates/REV 3.1 TEMPLATE LAPORAN SKRIPSI/Template Skripsi Penelitian 2020-2021 Rev3.1.docx` (technical baseline) and `docs/templates/contoh proposal 2.pdf` (proposal-specific layout):
  - **Engine & Font**: Compile with **XeLaTeX** (`latexmk -xelatex`, configured in `latex/proposal/latexmkrc`) using `fontspec` so genuine `Times New Roman` is selected automatically when installed, with explicit `Liberation Serif` fallback on Linux hosts without Microsoft core fonts (and `mathptmx` fallback only if compiled with `pdfLaTeX`).
  - **Paper Size**: A4 (`210 mm x 297 mm`, `a4paper`).
  - **Margins (All Portrait Pages)**: Left `4.00 cm`, Right `3.00 cm`, Top `3.00 cm`, Bottom `3.00 cm` (`headsep=1.20cm`, `footskip=1.45cm`).
  - **Typography**: Pure black text (`#000000`), Cover title `14 pt` Bold Uppercase (`24 pt` leading), `PROPOSAL SKRIPSI` and Institution `14 pt` Bold Uppercase, Cover/Pengesahan identity `12 pt` Bold, Chapter & Frontmatter titles (`HALAMAN PENGESAHAN`, `DAFTAR ISI`, `DAFTAR GAMBAR`, `DAFTAR TABEL`, `BAB I.`..`BAB IV.`, `DAFTAR PUSTAKA`) `14 pt` Bold Uppercase centered with `18 pt` spacing after (`\vspace{18pt}`), Heading 2 `12 pt` Bold left-aligned (`12 pt` before, `0 pt` after, `%1.%2` without trailing dot), Heading 3 `12 pt` Regular (non-bold) flush left (`0 cm` indent, `6 pt` before, `0 pt` after, `%1.%2.%3` without trailing dot), body text `12 pt` Regular.
  - **Line Spacing & Indentation**: Word `1.5` line spacing (`\setstretch{1.43}`, verified `20.7 pt` line step), first-line paragraph indent `1.00 cm` (`indentfirst`), `parskip` `0 pt`, justified body text.
  - **Tables & Captions**: Border-only grid without background fill color; captions centered, single-spaced, `12 pt` Regular, chapter-numbered (`Tabel 2.1 ...` above tables, `Gambar 2.1 ...` below figures) without trailing period or colon; multi-page tables repeat headers via `longtable`.
  - **Page Numbering**: Cover unnumbered (counts as `i`); Halaman Pengesahan (`ii`), Daftar Isi (`iii`), Daftar Gambar (`iv`), Daftar Tabel (`v`) use lowercase Roman numerals bottom-center (`frontpage`); BAB I through Daftar Pustaka use Arabic numerals starting at `1` (`1..N`) at top-right (`bodypage`).
  - **TOC / LOF / LOT**: Single line spacing, regular font (`12 pt`), chapter skip `6 pt`, section skip `3 pt`, subsection skip `0 pt`; LOF and LOT flush left (`0 cm` left indent) with chapter-numbered labels.
  - **Citation & Bibliography Style**: **Author-Year APA/Harvard style** via `biblatex` (`style=apa, backend=biber`), alphabetical `DAFTAR PUSTAKA` with `1.00 cm` hanging indent, `1.5` line spacing (`\setstretch{1.43}`), `0 pt` inter-entry skip, and full `https://doi.org/...` links.
- Use the `proposal-builder` skill for scaffolding and section assembly procedures.

## 2. Standard Proposal Structure (`Rev 3.1 Penelitian` + `contoh proposal 2.pdf`)
1. **Halaman Sampul (Cover, page `i` hidden)**: judul `14 pt` Bold Uppercase, `PROPOSAL SKRIPSI`, `Oleh:` Nama & NIM, Logo Polinema (`4.00 x 4.00 cm`), Program Studi / Jurusan / Politeknik Negeri Malang / 2026.
2. **HALAMAN PENGESAHAN (`ii`)**: judul uppercase, identitas penyusun, tanggal ujian, persetujuan Pembimbing Utama / Pembahas I / Pembahas II, dan pengesahan Ketua Jurusan & Ketua Program Studi. Jangan menebak atau menyalin nama dosen, NIP, atau tanggal ujian dari dokumen contoh.
3. **DAFTAR ISI (`iii`)**, **DAFTAR GAMBAR (`iv`)**, **DAFTAR TABEL (`v`)**.
4. **BAB I. PENDAHULUAN** (dimulai dari halaman Arab `1`): `1.1 Latar Belakang`, `1.2 Rumusan Masalah`, `1.3 Batasan Masalah`, `1.4 Tujuan`, `1.5 Manfaat`.
5. **BAB II. LANDASAN TEORI**: `2.1 Studi Literatur`, `2.2 Dasar Teori`.
6. **BAB III. METODOLOGI PENELITIAN**: waktu & tempat, tahapan penelitian, dataset & prapemrosesan (termasuk protokol split anti-leakage dan pembentukan *candidate chunks*), rancangan eksperimen & pemodelan (selector MIL ringan, baseline `B0-B6`, variasi budget, kontrol backbone `Emotion2Vec+ Large` frozen), serta protokol evaluasi kualitas SER, benchmark CPU terbatas, dan analisis statistik.
7. **BAB IV. JADWAL PENELITIAN**: `Tabel 4.1 Jadwal Penelitian Tugas Akhir` (border-only).
8. **DAFTAR PUSTAKA**: Author-Year APA dengan hanging indent `1.00 cm`, spasi `1.5`, hanya entri yang aktif disitasi dan memiliki PDF lokal di `articles/proposal/`.

## 3. Coherence & Traceability Matrix
Before finalizing any proposal chapter:
- Every **Rumusan Masalah** in `research/research-requirements.md` maps to a paired **Tujuan Penelitian**.
- Every **Tujuan Penelitian** maps to a concrete experimental protocol in `research/methodology.md` and statistical analysis plan in `research/statistical-analysis.md`.
- Every **Research Gap** claim is backed by `VERIFIED` entries in `research/synthesis/evidence-matrix.md` and physical PDFs in `articles/proposal/`.
- Keep `PROPOSED` and `PENDING` items clearly distinguished from verified results; never fabricate pilot or experimental numbers.

## 4. Academic Indonesian Prose (PUEBI / EYD)
- Write in formal, objective, third-person Indonesian academic prose. Avoid informal contractions, hype words, and first-person pronouns ("saya", "aku", "kami").
- Italicize foreign technical terms consistently using `\textit{...}` (e.g., `\textit{speech emotion recognition}`, `\textit{multiple instance learning}`, `\textit{real-time factor}`).
- Avoid em dashes (`U+2014`) in prose; use commas, colons, parentheses, or separate sentences cleanly.
- Maintain consistent terminology with `research/research-requirements.md`, `research/system-pipeline.md`, `research/methodology.md`, and `research/statistical-analysis.md`.

## 5. Strict PDF-Only Citations & Web Compatibility
- Every factual claim, prior finding, metric, or theoretical definition cited in active `latex/proposal/` chapters MUST use `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}`.
- Every `citekey` must exist in `latex/proposal/references.bib` AND correspond to a physical PDF in `articles/proposal/`.
- Do NOT use `\nocite{*}`.
- Keep LaTeX markup clean and compatible with the `latex-to-web-sync` parser.
- After editing an active manuscript, run `citation-evidence-verifier` (`--strict`), recompile with `latexmk -xelatex`, and run `latex-to-web-sync`.
