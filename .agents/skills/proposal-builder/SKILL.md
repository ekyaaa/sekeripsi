---
name: proposal-builder
description: >-
  Use this skill ONLY when explicitly asked to write or revise the thesis proposal manuscript
  in latex/proposal/ from canonical research/ documents in accordance with Polinema standards
  and strict PDF-backed citations from articles/proposal/.
---

# Proposal Skripsi Builder (`latex/proposal/`)

Use this procedure when the user explicitly initiates proposal writing so `latex/proposal/` stays synchronized with `research/`, compiles cleanly in XeLaTeX, and renders accurately in the interactive website preview.

> Activation notice: Do NOT generate substantive proposal chapters while `latex/proposal/document.json` is marked `"academicStatus": "draft-template"` or `"active": false` unless the user explicitly instructs starting proposal drafting.

## Prerequisites

1. Read `research/README.md` and confirm `research/research-requirements.md`, `research/system-pipeline.md`, `research/methodology.md`, `research/statistical-analysis.md`, and `research/synthesis/*` are up to date.
2. Read `docs/layout-presets/polinema-penelitian-proposal.json` and `docs/proposal-template-audit.md` to preserve the audited Polinema research proposal formatting baseline.
3. Confirm every paper to be cited has a physical PDF in `articles/proposal/` and `VERIFIED` 1-based page-level verbatim quotes in `research/synthesis/evidence-matrix.md` and `research/papers/<ID>-.../analysis.md`.

## Steps

1. **Preserve Polinema Format Scaffold (`polinema-penelitian-proposal`)**:
   - Technical baseline: `docs/templates/REV 3.1 TEMPLATE LAPORAN SKRIPSI/Template Skripsi Penelitian 2020-2021 Rev3.1.docx`; proposal-specific layout reference: `docs/templates/contoh proposal 2.pdf`.
   - A4 paper, margins `left=4.00cm, right=3.00cm, top=3.00cm, bottom=3.00cm`, Times New Roman (automatic via `fontspec` under XeLaTeX, with explicit `Liberation Serif` fallback when unavailable), `12 pt` body, `14 pt` Bold Uppercase cover title & `BAB I.`..`BAB IV.` (`18 pt` after), `12 pt` Bold H2 (`12 pt` before), `12 pt` Regular flush-left H3 (`6 pt` before), Word `1.5` line spacing (`\setstretch{1.43}`), `1.00 cm` first-line indent, lowercase Roman preliminary pages (`ii..v` bottom-center, cover `i` hidden), Arabic main pages starting at `1` top-right, pure black text, border-only tables without background fill, chapter-numbered captions, and `biblatex` `style=apa` + `biber` with `1.00 cm` hanging indent and `1.5` line spacing.
   - Use `config/packages.tex`, `config/formatting.tex`, `config/commands.tex`, `latexmkrc`, and `assets/polinema-logo.png` already present in `latex/proposal/`.
   - Keep `"layoutPreset": "polinema-penelitian-proposal"` in `latex/proposal/document.json` (see [document-template.json](./resources/document-template.json)).

2. **Draft Chapters with Verifiable Citations**:
   - Pull verified findings from `research/synthesis/evidence-matrix.md` and canonical design specifications from `research/`.
   - Cite every academic claim using `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}`.
   - Record every used `evidence-id` in `latex/proposal/citations-evidence.json` with exact `pdf` in `articles/proposal/`, 1-based physical `page`, and verbatim `quote`.
   - Never use `\nocite{*}` and never fabricate experimental results or advisor/partner metadata.

3. **Verify, Compile, and Sync**:
   - Run strict citation verification:
     ```bash
     PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --strict
     ```
   - Compile PDF from `latex/proposal/` using XeLaTeX:
     ```bash
     latexmk -xelatex -outdir=../../output/proposal main.tex
     ```
   - Sync to web preview:
     ```bash
     PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/latex-to-web-sync/scripts/sync_docs.py
     ```

## Validation Criteria

- Zero errors from `verify_citations.py --doc proposal --strict`.
- Clean `latexmk -xelatex` build with zero undefined citations (`?`), zero missing references, and zero Overfull boxes.
- `proposal` renders cleanly in the synced web preview with working split-view PDF evidence from `articles/proposal/`.
