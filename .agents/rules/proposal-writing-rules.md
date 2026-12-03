---
trigger: model_decision
description: Digunakan saat menyusun, merevisi, atau memformat naskah Proposal Skripsi di latex/proposal/ sesuai standar akademik Politeknik Negeri Malang, kaidah PUEBI/EYD, dan disiplin sitasi berbasis bukti PDF.
---

# Proposal Skripsi Writing Rules (`latex/proposal/`)

## 1. Activation Gate & Polinema Template Standard (`docs/templates/contoh proposal 1.pdf`)
- Target manuscript location: `latex/proposal/`.
- Do NOT write or auto-generate substantive proposal chapters unless explicitly requested by the user. While `latex/proposal/document.json` is marked `"active": false` / `"status": "inactive"`, preserve it as a clean Polinema formatting scaffold.
- When writing the proposal, preserve the exact physical layout measured from `docs/templates/contoh proposal 1.pdf` and border-only table style from `docs/templates/contoh proposal 2.pdf`:
  - **Paper Size**: A4 (`210 mm x 297 mm`, `a4paper`).
  - **Margins (Body, Daftar Isi/Gambar/Tabel, Daftar Pustaka)**: Left `3.17 cm`, Right `3.20 cm`, Top `2.80 cm`, Bottom `3.12 cm` (Cover & Halaman Pengesahan use `left=4.0cm, right=3.20cm, top=3.07cm, bottom=3.12cm`).
  - **Typography**: Times New Roman (`mathptmx`), pure black text (`#000000`), Cover title `18 pt` Bold Title Case, Cover `PROPOSAL SKRIPSI` & Institution `14 pt` Bold Uppercase, Chapter/Frontmatter titles (`HALAMAN PENGESAHAN`, `DAFTAR ISI`, `DAFTAR GAMBAR`, `DAFTAR TABEL`, `BAB I.`..`BAB IV.`, `DAFTAR PUSTAKA`) `14 pt` Bold Uppercase centered, subsection & body text `12 pt`.
  - **Line Spacing & Indentation**: `1.5` Word line spacing (`\setstretch{1.43}`, `20.7 pt` line step), first-line paragraph indent `0.74 cm` (`indentfirst`), `parskip` `0 pt`, justified body text.
  - **Tables**: Border-only grid without background fill color (matching `docs/templates/contoh proposal 2.pdf`).
  - **Page Numbering**: Cover unnumbered (counts as page 1); Halaman Pengesahan, Daftar Isi, Daftar Gambar, Daftar Tabel use Arabic numerals `2, 3, 4, 5` bottom-center (`frontpage`); BAB I through Daftar Pustaka continue seamlessly (`6..N`) at top-right (`bodypage`).
  - **Captions**: Chapter-numbered (`Gambar 2.1 ...`, `Tabel 2.1 ...`, `Tabel 4.1 ...`) with space separator (no colon), centered.
  - **Citation & Bibliography Style**: **Author-Year APA/Harvard style** via `biblatex` (`style=apa, backend=biber`), alphabetical Daftar Pustaka with `1.27 cm` hanging indent, double line spacing (`\doublespacing`), and full `https://doi.org/...` links.
- Use the `proposal-builder` skill for scaffolding and section assembly procedures.

## 2. Standard Proposal Structure (`contoh proposal 1.pdf`)
1. **Halaman Sampul (Cover)**: judul 18pt Bold Title Case, `PROPOSAL SKRIPSI`, Oleh: Nama & NIM, Logo Polinema, Program Studi / Jurusan / Politeknik Negeri Malang / 2026.
2. **HALAMAN PENGESAHAN** (hal. 2): judul uppercase, identitas penyusun, tanggal ujian, persetujuan Pembimbing Utama / Pembahas I / Pembahas II, dan pengesahan Ketua Jurusan & Ketua Program Studi. Jangan menebak nama dosen/tanggal ujian yang belum dikonfirmasi.
3. **DAFTAR ISI** (hal. 3), **DAFTAR GAMBAR** (hal. 4), **DAFTAR TABEL** (hal. 5).
4. **BAB I. PENDAHULUAN**: `1.1 Latar Belakang`, `1.2 Rumusan Masalah`, `1.3 Batasan Masalah`, `1.4 Tujuan`, `1.5 Manfaat`.
5. **BAB II. LANDASAN TEORI**: `2.1 Studi Literatur`, `2.2 Dasar Teori`.
6. **BAB III. METODOLOGI PENELITIAN**: waktu & tempat, tahapan penelitian, pengumpulan & penyusunan data (termasuk peran sistem pendukung NexLeads dan frozen snapshot), desain eksperimen Context Ablation (taksonomi, kondisi E0-E6, kontrol), protokol human evaluation & audit faktualitas/faithfulness, serta rencana analisis statistik.
7. **BAB IV. JADWAL PENELITIAN**: `Tabel 4.1 Tabel Jadwal Pengembangan Tugas Akhir`.
8. **DAFTAR PUSTAKA**: Author-Year hanging indent `1.27 cm`, double spacing, hanya entri yang aktif disitasi dan memiliki PDF lokal di `articles/proposal/`.

## 3. Coherence & Traceability Matrix
Before finalizing any proposal chapter:
- Every **Rumusan Masalah** in `research/research-requirements.md` maps to a paired **Tujuan Penelitian**.
- Every **Tujuan Penelitian** maps to a concrete experimental protocol in `research/methodology.md` and statistical test in `research/statistical-analysis.md`.
- Every **Research Gap** claim is backed by `VERIFIED` entries in `research/synthesis/evidence-matrix.md` and physical PDFs in `articles/proposal/`.
- Keep `PROPOSED` and `PENDING` items clearly distinguished from verified results; never fabricate pilot or experimental numbers.

## 4. Academic Indonesian Prose (PUEBI / EYD)
- Write in formal, objective, third-person Indonesian academic prose. Avoid informal contractions, hype words, and first-person pronouns ("saya", "aku", "kami").
- Italicize foreign technical terms consistently using `\textit{...}` (e.g., `\textit{context ablation}`, `\textit{large language model}`, `\textit{faithfulness}`).
- Avoid em dashes (`—`) in prose; use commas, colons, parentheses, or separate sentences cleanly.
- Maintain consistent terminology with `research/research-requirements.md`, `research/methodology.md`, and `research/statistical-analysis.md`.

## 5. Strict PDF-Only Citations & Web Compatibility
- Every factual claim, prior finding, metric, or theoretical definition cited in active `latex/proposal/` chapters MUST use `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}`.
- Every `citekey` must exist in `latex/proposal/references.bib` AND correspond to a physical PDF in `articles/proposal/`.
- Do NOT use `\nocite{*}`.
- Keep LaTeX markup clean and compatible with the `latex-to-web-sync` parser.
- After editing an active manuscript, run `citation-evidence-verifier` (`--strict`) and `latex-to-web-sync`.
