---
name: latex-to-web-sync
description: >-
  Use this skill whenever synchronizing active multi-document LaTeX manuscripts in latex/<doc-slug>/
  into structured JSON preview data and local PDF assets from articles/proposal/ for the interactive web preview,
  or when verifying 100% parity between LaTeX sources and the rendered website.
---

# LaTeX-to-Web Structured Sync Pipeline

Use this workflow to ensure every active manuscript inside `latex/<doc-slug>/` (`proposal`, `skripsi`, etc.) is deterministically parsed into structured JSON for `web/` so the website preview stays 100% synchronized with the LaTeX source.

## Document Contract

Before syncing, verify that each active document folder under `latex/<doc-slug>/` complies with [document-manifest-schema.md](./references/document-manifest-schema.md):
- `document.json` (metadata, ordering, and `"active": true` / `"status": "active"`; manifests marked `"active": false` or `"status": "inactive"` are intentionally skipped)
- `main.tex` (entry point using `\citeev`, `\citetev`, and `\citeclaim`)
- `references.bib` (PDF-backed BibTeX entries from `articles/proposal/` only)
- `citations-evidence.json` (evidence-id -> PDF filename in `articles/proposal/`, 1-based PDF page, verbatim quote)

## Steps

1. **Run Strict Citation Verification First**:
   ```bash
   python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
   ```
   Do not sync an active document to `web/` with broken PDF links or unverified quotes.

2. **Run the Multi-Document Sync Script**:
   ```bash
   python3 .agents/skills/latex-to-web-sync/scripts/sync_docs.py --out-dir web/src/generated --public-dir web/public
   ```
   This script:
   - Discovers every active folder in `latex/*/` with a `document.json` (skipping inactive scaffolds).
   - Expands `\input{...}` recursively from `main.tex`.
   - Parses sections, subsections, paragraphs, lists, math, tables, bibliography entries, and interactive citation spans (`\citeev`, `\citetev`, `\citeclaim`).
   - Writes `index.json` (empty `{"documents": []}` when no documents are active) and `<doc-slug>.json` into `--out-dir`.
   - Copies only referenced local PDFs from `articles/proposal/` into `--public-dir/pdfs` and cleans any stale JSON, PDFs, compiled PDFs, or asset directories from removed or inactive documents.

3. **Verify Output**:
   - Confirm `index.json` matches the active document list under `latex/` (or `{"documents": []}` in zero-active-document state).
   - Run `npm run build` inside `web/` to verify TypeScript and Vite production bundling.
