---
name: proposal-builder
description: >-
  Use this skill when scaffolding, writing, or revising the thesis proposal manuscript
  in latex/proposal/ from research/ documents in accordance with Polinema standards
  and strict PDF-backed citations.
---

# Proposal Skripsi Builder (`latex/proposal/`)

Use this procedure to scaffold and assemble `latex/proposal/` so it stays synchronized with `research/`, compiles cleanly in LaTeX, and renders accurately in the interactive website preview.

## Prerequisites

1. Verify `research/business-logic.md`, `research/research-requirements.md`, and `research/synthesis/*` are up to date.
2. Confirm every paper to be cited has a physical PDF in `articles/pdf/` and page-level verbatim quotes in `research/papers/<NN>-.../analysis.md`.

## Steps

1. **Scaffold `latex/proposal/` Structure** (matching `docs/templates/contoh proposal 1.pdf` exact measurements: A4, body margins `left=3.17cm, right=3.20cm, top=2.80cm, bottom=3.12cm`, cover/pengesahan `left=4.0cm`, Times New Roman 12pt body, 18pt Bold Title Case cover, 14pt Bold Uppercase `BAB I.`..`BAB IV.`, 1.5 Word line spacing `\setstretch{1.43}`, indent `0.74cm`, continuous Arabic numbering `2..5` bottom-center then `6..N` top-right, `biblatex` `style=apa` + `biber` with `1.27cm` hanging indent & double spacing):
   - Use `config/packages.tex`, `config/formatting.tex`, and `config/commands.tex` (`\parencite`/`\textcite`).
   - Copy `assets/polinema-logo.png` from `latex/article-review/`.
   - Create `document.json` from [document-template.json](./resources/document-template.json).
   - Maintain `citations-evidence.json` and `references.bib` strictly limited to active cited PDFs in `articles/pdf/`.
   - Maintain `sections/` files matching `contoh proposal 1.pdf`:
     - `01-pendahuluan.tex` (`BAB I. PENDAHULUAN`: 1.1 s.d. 1.5)
     - `02-landasan-teori.tex` (`BAB II. LANDASAN TEORI`: 2.1 Studi Literatur, 2.2 Dasar Teori + `2.2.x.`)
     - `03-metodologi.tex` (`BAB III. METODOLOGI PENGEMBANGAN`: 3.1 s.d. 3.8)
     - `04-jadwal.tex` (`BAB IV. JADWAL PENGEMBANGAN`: `Tabel 4.1 Tabel Jadwal Pengembangan Tugas Akhir`)

2. **Draft Chapters with Verifiable Citations**:
   - Pull verified findings from `research/synthesis/` and `research/business-logic.md`.
   - Cite every academic claim using `\citeev{citekey}{evidence-id}` or `\citeclaim{claim text}{citekey}{evidence-id}`.
   - Record every used `evidence-id` in `latex/proposal/citations-evidence.json` with exact `pdf`, 1-based `page`, and verbatim `quote`.
   - Never use `\nocite{*}`.

3. **Verify & Compile**:
   - Run strict citation verification:
     ```bash
     python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --strict
     ```
   - Compile PDF from `latex/proposal/`:
     ```bash
     latexmk -pdf -outdir=../../output/proposal main.tex
     ```
   - Sync to web preview:
     ```bash
     python3 .agents/skills/latex-to-web-sync/scripts/sync_docs.py
     ```

## Validation Criteria

- Zero errors from `verify_citations.py --doc proposal --strict`.
- Clean `latexmk` build with zero undefined citations (`?`) or missing references.
- `proposal` appears in the synced web preview index with working split-view PDF evidence.
