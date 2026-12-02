---
name: citation-evidence-verifier
description: >-
  Use this skill whenever adding, editing, or auditing citations in latex/ documents,
  preparing citations-evidence.json, or verifying that every cited reference has a
  downloaded local PDF in articles/pdf/ with matching page numbers and verbatim quotes.
---

# Citation Evidence Verifier

Use this workflow to enforce the strict **PDF-Only Citation Gate** and verify that every citation in every document under `latex/<doc-slug>/` maps to an actual downloaded PDF page and verbatim excerpt in `articles/pdf/`.

## Prerequisites & Conventions

1. Every document under `latex/<doc-slug>/` must define the Harvard evidence macros in `config/commands.tex`:
   ```latex
   \newcommand{\citeev}[2]{\citep{#1}}
   \newcommand{\citetev}[2]{\citet{#1}}
   \newcommand{\citeclaim}[3]{#1~\citep{#2}}
   ```
2. Every citation point in `.tex` files must use `\citeev{citekey}{evidence-id}` (parenthetical), `\citetev{citekey}{evidence-id}` (narrative), or `\citeclaim{claim text}{citekey}{evidence-id}` (highlighted claim + parenthetical).
   - Multiple citations can be grouped with comma-separated keys and matching IDs: `\citeev{KeyA,KeyB}{ev-a-01,ev-b-01}`.
   - Plain `\cite{...}`, `\citep{...}`, `\citet{...}`, and `\nocite{*}` are forbidden in active manuscripts.
3. Every `evidence-id` must be recorded in `latex/<doc-slug>/citations-evidence.json`.

## Steps to Add a Verified Citation

1. Confirm the target paper's physical PDF exists inside `articles/pdf/`. If it is missing, stop and obtain the PDF first; do not cite from abstracts.
2. Read the target PDF (using the `pdf` skill or `pdftotext` / `pypdf`) to locate the exact 1-based page number and copy a verbatim excerpt (`quote`) supporting the claim.
3. Add or update the entry in `latex/<doc-slug>/citations-evidence.json`:
   ```json
   {
     "ev-kaplan-01": {
       "citekey": "Kaplan2025A",
       "pdf": "13 - Kaplan et al. (2025) - AI-Based Business Lead Generation - Scrapus.pdf",
       "page": 8,
       "quote": "Exact verbatim excerpt copied directly from page 8 of the PDF",
       "section": "Results"
     }
   }
   ```
4. Insert `\citeev{Kaplan2025A}{ev-kaplan-01}` or `\citeclaim{...}{Kaplan2025A}{ev-kaplan-01}` into the `.tex` file.
5. Verify the entry is present in `latex/<doc-slug>/references.bib` (and that `references.bib` contains no uncited or non-PDF entries).

## Validation Command

Run the bundled validator script from the repository root:

- **Full strict check (all documents + PDF page & quote verification):**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
  ```
- **Single document check:**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --strict
  ```
- **Fast static check (skips PDF text extraction, used by hooks):**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --fast
  ```

## Success Criteria

The script exits with code `0` and reports zero errors:
- Zero `\nocite{*}` directives.
- Zero plain unverified `\cite` commands.
- 100% of cited keys exist in `references.bib` and resolve to a physical PDF in `articles/pdf/`.
- 100% of `evidence-id` references exist in `citations-evidence.json`, point to a valid page range, and match the PDF text on that page.
