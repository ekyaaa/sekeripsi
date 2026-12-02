# Project Rules: Academic Thesis Workspace (LaTeX + Interactive Preview)

This repository manages academic thesis research, multi-document LaTeX manuscripts (`latex/*`), verified local PDF literature (`articles/pdf/`), and a synchronized interactive web preview (`web/`).

## 1. Repository Map

```text
sekeripsi/
├── articles/pdf/                  # Verified local PDF papers (source of truth for citations)
├── research/                      # Markdown research database (business logic, papers, synthesis)
├── latex/                         # Multi-document LaTeX manuscripts
│   ├── article-review/            # Literature review manuscript
│   ├── proposal/                  # Thesis proposal manuscript
│   └── <other-doc-slug>/          # Future manuscripts (e.g., skripsi)
├── web/                           # Interactive multi-document preview website (derived from latex/)
└── .agents/
    ├── rules/                     # Domain-specific modular rules (model_decision)
    ├── skills/                    # Executable workflows, templates, and validators
    └── hooks.json                 # Non-blocking citation guard hook
```

## 2. Hard Invariants (Always Enforced)

### 2.1 Single Source of Truth Chain
Follow this strict one-way data flow:

```text
research/*.md -> latex/<doc-slug>/*.tex -> web/ (generated preview data)
```

- All research findings, metadata, gap analysis, and business-logic changes must be written in `research/` before updating `latex/`.
- Website document content must be parsed/generated directly from `latex/<doc-slug>/`. Never copy or edit manuscript prose manually inside `web/` source files.

### 2.2 Strict PDF-Only Citation Gate (All Documents)
- Every citation in every document under `latex/` MUST reference a paper whose physical PDF exists in `articles/pdf/`.
- Do NOT cite papers that are paywalled, abstract-only, or not yet downloaded into `articles/pdf/`.
- Do NOT use `\nocite{*}` in any `main.tex`. Every entry rendered in the bibliography must be actively cited and backed by a local PDF.

### 2.3 Verifiable Harvard Citation Evidence (Author-Year)
- All manuscripts in `latex/` MUST use **Harvard Style Citation (Author-Year)** via `natbib` (`[authoryear,round]`, semicolon separator, `\bibliographystyle{apalike}`) with alphabetical hanging-indent bibliography (no numeric `[1]` labels).
- Every citation point in LaTeX must use the project evidence macros:
  - `\citeev{citekey}{evidence-id}` -> parenthetical Harvard citation `(Author et al., 2025)` (supports comma-separated keys and matching IDs)
  - `\citetev{citekey}{evidence-id}` -> narrative Harvard citation `Author et al. (2025)`
  - `\citeclaim{claim text}{citekey}{evidence-id}` -> inline highlighted claim followed by parenthetical Harvard citation `claim text (Author et al., 2025)`
- In `pdflatex`, all three macros render cleanly as standard Harvard citations (`\citep` / `\citet`) with zero visual artifacts.
- Every `evidence-id` must exist in `latex/<doc-slug>/citations-evidence.json` with:
  - `citekey`: BibTeX key in `references.bib`
  - `pdf`: exact filename inside `articles/pdf/`
  - `page`: 1-based page number in that PDF
  - `quote`: verbatim excerpt from that page supporting the claim

### 2.4 Multi-Document Contract (`latex/<doc-slug>/`)
Every document folder inside `latex/` that should appear on the preview website must contain:
- `document.json`: document metadata (`slug`, `title`, `type`, `entry`, `bibliography`, `evidenceFile`, `order`)
- `main.tex`: LaTeX entry point importing `config/commands.tex` (with `\citeev` and `\citeclaim`)
- `references.bib`: BibTeX entries strictly matching downloaded PDFs
- `citations-evidence.json`: verified mapping from `evidence-id` to PDF file, page, and verbatim quote

## 3. Verification Before Completion
Before finishing any edit to `latex/` or `web/`:
1. Run `citation-evidence-verifier` (`.agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict`) and resolve all errors.
2. Run `latex-to-web-sync` so the preview website stays 100% identical to the LaTeX source.
