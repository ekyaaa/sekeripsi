---
name: citation-evidence-verifier
description: >-
  Use this skill whenever adding, editing, or auditing citations in active latex/ documents,
  preparing citations-evidence.json, or verifying that every cited reference has a
  downloaded local PDF in articles/proposal/ with matching physical 1-based page numbers and verbatim quotes.
---

# Citation Evidence Verifier

Use this workflow to enforce the strict **PDF-Only Citation Gate** and verify that every citation in active documents under `latex/<doc-slug>/` maps to an actual downloaded PDF page and verbatim excerpt in `articles/proposal/`.

## Prerequisites & Conventions

1. Every document under `latex/<doc-slug>/` must define the Author-Year evidence macros in `config/commands.tex`:
   ```latex
   \newcommand{\citeev}[2]{\parencite{#1}}
   \newcommand{\citetev}[2]{\textcite{#1}}
   \newcommand{\citeclaim}[3]{#1~\parencite{#2}}
   ```
2. Every citation point in active `.tex` files must use `\citeev{citekey}{evidence-id}` (parenthetical), `\citetev{citekey}{evidence-id}` (narrative), or `\citeclaim{claim text}{citekey}{evidence-id}` (highlighted claim + parenthetical).
   - Multiple citations can be grouped with comma-separated keys and matching IDs: `\citeev{KeyA,KeyB}{ev-a-01,ev-b-01}`.
   - Plain `\cite{...}`, `\citep{...}`, `\citet{...}`, `\parencite{...}`, `\textcite{...}`, and `\nocite{*}` are forbidden in active manuscripts.
3. Every `evidence-id` must be recorded in `latex/<doc-slug>/citations-evidence.json`.
4. Inactive draft scaffolds marked `"active": false` or `"status": "inactive"` in `document.json` are skipped by default; when zero active documents exist, the validator reports `"status": "no_active_documents"` alongside fail-closed corpus integrity results (corpus failure still exits nonzero).

## Steps to Add a Verified Citation

1. Confirm the target paper's physical PDF exists inside `articles/proposal/` and is marked available in `articles/proposal/article-list.md`. Do not cite papers that are missing, paywalled, or abstract-only.
2. Read the target PDF directly (using `pypdf` or `pdftotext`) to locate the exact **physical 1-based PDF page number** (distinguished from journal printed page numbers) and copy a verbatim excerpt (`quote`) supporting the claim.
3. Add or update the entry in `latex/<doc-slug>/citations-evidence.json`:
   ```json
   {
     "ev-min-01": {
       "citekey": "Min2023FActScore",
       "pdf": "43 - Min (2023) - FActScore Fine-grained Atomic Evaluation of Factual Precision in.pdf",
       "page": 1,
       "quote": "Exact verbatim excerpt copied directly from physical PDF page 1",
       "section": "Introduction"
     }
   }
   ```
4. Insert `\citeev{Min2023FActScore}{ev-min-01}`, `\citetev{...}{...}`, or `\citeclaim{...}{...}{...}` into the `.tex` file.
5. Verify the entry is present in `latex/<doc-slug>/references.bib` (and that `references.bib` contains no uncited or non-PDF entries).

## Validation Commands

Run the bundled validator script from the repository root:

- **Full strict check (fail-closed corpus check + active documents + PDF page/quote check + error on unused BibTeX):**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
  ```
- **Verify protected PDF corpus alignment and PDF readability against `articles/proposal/article-list.md`:**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus
  ```
- **Single document check (even if inactive):**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --strict
  ```
- **Fast static check (skips PDF text extraction and PDF readability parse; treats unused BibTeX as warning; used by hooks):**
  ```bash
  python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --doc proposal --fast
  ```
- **Run regression test suite (synthetic fixtures only, does not touch `articles/proposal/`):**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/skills/citation-evidence-verifier/scripts -p "test_*.py" -v
  ```

## Success Criteria

The script exits with code `0` and reports zero errors:
- Fail-closed corpus integrity passes: `articles/proposal/` and `article-list.md` exist with parseable entries, no duplicate IDs or duplicate PDF mappings, every `[x]` entry maps to a readable non-empty PDF on disk, no unlisted PDFs exist on disk, and zero `Utama` articles are unavailable (unavailable `[ ]` `Pendukung` entries remain allowed when consistently listed).
- Zero `\nocite{*}` directives and zero plain unverified `\cite*` commands.
- In `--strict` mode, zero uncited BibTeX entries in `references.bib` (warning only in `--fast`/non-strict mode).
- 100% of cited keys exist in `references.bib` and resolve to a physical PDF in `articles/proposal/`.
- 100% of `evidence-id` references exist in `citations-evidence.json`, point to a valid 1-based PDF page range, and match the PDF text on that page.
