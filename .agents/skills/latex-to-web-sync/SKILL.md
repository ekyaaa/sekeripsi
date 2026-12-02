---
name: latex-to-web-sync
description: >-
  Use this skill whenever synchronizing multi-document LaTeX manuscripts in latex/<doc-slug>/
  into structured JSON preview data and local PDF assets for the interactive web preview,
  or when verifying 100% parity between LaTeX sources and the rendered website.
---

# LaTeX-to-Web Structured Sync Pipeline

Use this workflow to ensure every manuscript inside `latex/<doc-slug>/` (`article-review`, `proposal`, `skripsi`, etc.) is deterministically parsed into structured JSON for `web/` so the website preview is always 100% identical to the LaTeX source.

## Document Contract

Before syncing, verify that each active document folder under `latex/<doc-slug>/` complies with [document-manifest-schema.md](./references/document-manifest-schema.md):
- `document.json` (metadata and ordering)
- `main.tex` (entry point using `\citeev` and `\citeclaim`)
- `references.bib` (PDF-backed BibTeX entries only)
- `citations-evidence.json` (evidence-id -> PDF filename, page, quote)

## Steps

1. **Run Strict Citation Verification First**:
   ```bash
   python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
   ```
   Do not sync a document to `web/` with broken PDF links or unverified quotes unless explicitly testing a draft with `--allow-unverified`.

2. **Compile LaTeX PDF (Optional Parity Check)**:
   For each modified document `latex/<doc-slug>/`, verify `main.tex` compiles cleanly with `pdflatex` + `bibtex` (or `latexmk -pdf`).

3. **Run the Multi-Document Sync Script**:
   ```bash
   python3 .agents/skills/latex-to-web-sync/scripts/sync_docs.py --out-dir web/src/generated --public-dir web/public
   ```
   This script:
   - Discovers every folder in `latex/*/` with a `document.json`.
   - Expands `\input{...}` recursively from `main.tex`.
   - Parses sections, subsections, paragraphs, lists, math, tables, bibliography entries, and interactive citation spans (`\citeev`, `\citeclaim`).
   - Writes `index.json` (list of all documents) and `<doc-slug>.json` (full structured document + bibliography + evidence map) into `--out-dir`.
   - Copies only the referenced local PDFs from `articles/pdf/` into `--pdf-dir` so PDF.js can load them reliably.

4. **Verify Output**:
   - Confirm `index.json` lists every configured document under `latex/`.
   - Confirm zero parse warnings and verify the generated document renders in both **centered** mode and **split-view PDF highlight** mode in `web/`.
