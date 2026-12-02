---
trigger: model_decision
description: Digunakan saat menyusun, merevisi, atau memformat naskah Proposal Skripsi di latex/proposal/ sesuai standar akademik Politeknik Negeri Malang, kaidah PUEBI/EYD, dan disiplin sitasi berbasis bukti PDF.
---

# Proposal Skripsi Writing Rules (`latex/proposal/`)

## 1. Document Scope & Polinema Template Standard (`docs/templates/contoh proposal 1.pdf`)
- Target manuscript location: `latex/proposal/`.
- Match the exact physical layout measured from `docs/templates/contoh proposal 1.pdf`:
  - **Paper Size**: A4 (`210 mm x 297 mm`, `a4paper`).
  - **Margins (Body, Daftar Isi/Gambar/Tabel, Daftar Pustaka)**: Left `3.17 cm`, Right `3.20 cm`, Top `2.80 cm`, Bottom `3.12 cm` (Cover & Halaman Pengesahan use `left=4.0cm, right=3.20cm, top=3.07cm, bottom=3.12cm`).
  - **Typography**: Times New Roman (`mathptmx`), Cover title `18 pt` Bold Title Case, Cover `PROPOSAL SKRIPSI` & Institution `14 pt` Bold Uppercase, Chapter/Frontmatter titles (`HALAMAN PENGESAHAN`, `DAFTAR ISI`, `DAFTAR GAMBAR`, `DAFTAR TABEL`, `BAB I.`..`BAB IV.`, `DAFTAR PUSTAKA`) `14 pt` Bold Uppercase centered, subsection & body text `12 pt`.
  - **Line Spacing & Indentation**: `1.5` Word line spacing (`\setstretch{1.43}`, `20.7 pt` line step), first-line paragraph indent `0.74 cm` (`indentfirst`), `parskip` `0 pt`, justified body text.
  - **Page Numbering**: Cover unnumbered (counts as page 1); Halaman Pengesahan, Daftar Isi, Daftar Gambar, Daftar Tabel use Arabic numerals `2, 3, 4, 5` bottom-center (`plain`); BAB I through Daftar Pustaka continue seamlessly (`6..N`) at top-right (`fancyhdr`).
  - **Captions**: Chapter-numbered (`Gambar 2.1 ...`, `Tabel 2.1 ...`, `Tabel 4.1 ...`) with space separator (no colon), centered.
  - **Citation & Bibliography Style**: **Author-Year Harvard/APA style** via `biblatex` (`style=apa, backend=biber`, `&` separator, `(Author, Year)` and `Author (Year)`), alphabetical Daftar Pustaka with `1.27 cm` hanging indent, double line spacing (`\doublespacing`), and full `https://doi.org/...` links.
- Use the `proposal-builder` skill for scaffolding, templates, and section assembly procedures.

## 2. Standard Proposal Structure (`contoh proposal 1.pdf`)
Ensure exact chapter/section skeleton:
1. **Halaman Sampul (Cover)** (`PROPOSAL SKRIPSI`, 18pt Bold Title Case judul, Oleh: Nama & NIM, Logo Polinema, Program Studi Teknik Informatika / Jurusan Teknologi Informasi / Politeknik Negeri Malang / 2026).
2. **HALAMAN PENGESAHAN** (hal. 2: judul uppercase, identitas penyusun, tanggal ujian, persetujuan Pembimbing Utama / Pembahas I / Pembahas II, dan pengesahan Ketua Jurusan & Ketua Program Studi).
3. **DAFTAR ISI** (hal. 3), **DAFTAR GAMBAR** (hal. 4), **DAFTAR TABEL** (hal. 5).
4. **BAB I. PENDAHULUAN**:
   - `1.1 Latar Belakang`
   - `1.2 Rumusan Masalah`
   - `1.3 Batasan Masalah`
   - `1.4 Tujuan`
   - `1.5 Manfaat`
5. **BAB II. LANDASAN TEORI**:
   - `2.1 Studi Literatur`
   - `2.2 Dasar Teori` (sub-subbab bernomor `2.2.1.`, `2.2.2.`, dst.)
6. **BAB III. METODOLOGI PENGEMBANGAN**:
   - `3.1 Waktu dan Tempat Penelitian`
   - `3.2 Tahapan Penelitian`
   - `3.3 Tahapan Pengumpulan Data` (sub-subbab `3.3.1`, dst.)
   - `3.4 Pengolahan Data` (sub-subbab `3.4.1`, dst.)
   - `3.5 Training Model` / komponen inti
   - `3.6 Evaluasi Model`
   - `3.7 Perancangan Sistem`
   - `3.8 Implementasi`
7. **BAB IV. JADWAL PENGEMBANGAN**:
   - `Tabel 4.1 Tabel Jadwal Pengembangan Tugas Akhir`
8. **DAFTAR PUSTAKA** (Author-Year hanging indent `1.27 cm`, double spacing, `https://doi.org/...`, hanya entri yang aktif disitasi dan memiliki PDF lokal).

## 3. Coherence & Traceability Matrix
Before finalizing any chapter, verify strict vertical alignment:
- Every **Rumusan Masalah** maps to at least one **Tujuan Penelitian**.
- Every **Tujuan Penelitian** maps to a concrete **Metode/Arsitektur** and **Metrik Evaluasi** in Bab III.
- Every **Research Gap** claimed in Bab I and Bab II is backed by verified PDF evidence and directly addressed by the proposed system in Bab III.

## 4. Academic Indonesian Prose (PUEBI / EYD)
- Write in formal, objective, third-person Indonesian academic prose. Avoid informal contractions, hype words, and first-person pronouns ("saya", "aku", "kami").
- Italicize foreign technical terms on first and consistent academic usage using `\textit{...}` (e.g., `\textit{lead generation}`, `\textit{large language model}`).
- Avoid em dashes (`—`) in prose; use commas, colons, parentheses, or split sentences cleanly.
- Maintain consistent terminology across `research/`, `latex/article-review/`, and `latex/proposal/`.

## 5. Strict PDF-Only Harvard Citations & Web Compatibility
- Every factual claim, prior finding, metric, or theoretical definition cited in `latex/proposal/` MUST use `\citeev{citekey}{evidence-id}` (parenthetical), `\citetev{citekey}{evidence-id}` (narrative), or `\citeclaim{claim text}{citekey}{evidence-id}` (highlighted claim + parenthetical).
- Every `citekey` must exist in `latex/proposal/references.bib` AND correspond to a physical PDF in `articles/pdf/`.
- Do NOT use `\nocite{*}`.
- Keep LaTeX markup clean and compatible with the `latex-to-web-sync` structured parser (avoid exotic ad-hoc TeX macros outside `config/commands.tex`).
- After editing any section, run `citation-evidence-verifier` and `latex-to-web-sync`.
