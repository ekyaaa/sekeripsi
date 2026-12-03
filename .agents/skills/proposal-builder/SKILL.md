---
name: proposal-builder
description: >-
  Use this skill ONLY when explicitly asked to write or revise the thesis proposal manuscript
  in latex/proposal/ from canonical research/ documents in accordance with Polinema standards
  and strict PDF-backed citations from articles/proposal/.
---

# Proposal Skripsi Builder (`latex/proposal/`)

Use this procedure when the user explicitly initiates proposal writing so `latex/proposal/` stays synchronized with `research/`, compiles cleanly in LaTeX, and renders accurately in the interactive website preview.

> Activation notice: Do NOT generate substantive proposal chapters while `latex/proposal/document.json` is marked `"active": false` / `"status": "inactive"` unless the user explicitly instructs starting proposal drafting.

## Prerequisites

1. Read `research/README.md` and confirm `research/research-requirements.md`, `research/business-logic.md`, `research/methodology.md`, `research/statistical-analysis.md`, and `research/synthesis/*` are up to date.
2. Confirm every paper to be cited has a physical PDF in `articles/proposal/` and `VERIFIED` 1-based page-level verbatim quotes in `research/synthesis/evidence-matrix.md` and `research/papers/<ID>-.../analysis.md`.

## Steps

1. **Preserve Polinema Format Scaffold (`docs/templates/contoh proposal 1.pdf` & `contoh proposal 2.pdf`)**:
   - A4 paper, body margins `left=3.17cm, right=3.20cm, top=2.80cm, bottom=3.12cm`, cover/pengesahan `left=4.0cm`, Times New Roman 12pt body, 18pt Bold Title Case cover, 14pt Bold Uppercase `BAB I.`..`BAB IV.`, 1.5 Word line spacing (`\setstretch{1.43}`), indent `0.74cm`, pure black text, border-only tables without background fill, `biblatex` `style=apa` + `biber` with `1.27cm` hanging indent and double spacing.
   - Use `config/packages.tex`, `config/formatting.tex`, `config/commands.tex`, and `assets/polinema-logo.png` already present in `latex/proposal/`.
   - When ready to publish the draft into preview, set `"active": true` and `"status": "active"` in `latex/proposal/document.json` (see [document-template.json](./resources/document-template.json)).

2. **Draft Chapters with Verifiable Citations**:
   - Pull verified findings from `research/synthesis/evidence-matrix.md` and canonical design specifications from `research/`.
   - Cite every academic claim using `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}`.
   - Record every used `evidence-id` in `latex/proposal/citations-evidence.json` with exact `pdf` in `articles/proposal/`, 1-based physical `page`, and verbatim `quote`.
   - Never use `\nocite{*}` and never fabricate experimental results or advisor/partner metadata.

3. **Verify, Compile, and Sync**:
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
- `proposal` renders cleanly in the synced web preview with working split-view PDF evidence from `articles/proposal/`.
