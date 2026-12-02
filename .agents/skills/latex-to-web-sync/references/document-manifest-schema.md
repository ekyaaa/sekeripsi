# Multi-Document & Citation Evidence Schema

Every manuscript folder inside `latex/<doc-slug>/` that participates in the website preview must follow this exact contract.

## 1. `latex/<doc-slug>/document.json`

```json
{
  "slug": "proposal",
  "title": "Analisis Otomasi Proses Lead Generation dan Outreach Berbasis AI",
  "shortTitle": "Proposal Skripsi",
  "type": "proposal",
  "author": "Ekya Muhammad Hasfi Fadlilurrahman",
  "nim": "2341720111",
  "institution": "Politeknik Negeri Malang",
  "year": 2026,
  "order": 2,
  "entry": "main.tex",
  "bibliography": "references.bib",
  "evidenceFile": "citations-evidence.json"
}
```

### Field Notes
- `slug`: URL-safe identifier matching the folder name under `latex/`.
- `type`: Document category (`article-review`, `proposal`, `skripsi`, `paper`, etc.).
- `order`: Integer controlling display order in the website document switcher.

## 2. `latex/<doc-slug>/citations-evidence.json`

```json
{
  "ev-kaplan-01": {
    "citekey": "Kaplan2025A",
    "pdf": "13 - Kaplan et al. (2025) - AI-Based Business Lead Generation - Scrapus.pdf",
    "page": 8,
    "quote": "Exact verbatim excerpt from page 8 of the PDF supporting the claim.",
    "section": "Results"
  }
}
```

### Field Notes
- Top-level keys are stable `evidence-id` strings referenced in LaTeX via `\citeev{citekey}{evidence-id}` or `\citeclaim{claim text}{citekey}{evidence-id}`.
- `pdf`: Exact filename inside `articles/pdf/`.
- `page`: 1-based PDF page number.
- `quote`: Exact verbatim text from that PDF page (minimum 12 characters) used both for validator verification and PDF.js text-layer highlighting.
- `section` (optional): Paper section label displayed in the right-hand evidence header.

## 3. Required Harvard Macros in `latex/<doc-slug>/config/commands.tex`

```latex
% Harvard author-year evidence macros (render cleanly via natbib in pdflatex)
\newcommand{\citeev}[2]{\citep{#1}}
\newcommand{\citetev}[2]{\citet{#1}}
\newcommand{\citeclaim}[3]{#1~\citep{#2}}
```

- Parenthetical single citation: `\citeev{Kaplan2025A}{ev-kaplan-01}` -> `(Kaplan et al., 2025)`
- Parenthetical multi-citation: `\citeev{Kaplan2025A,Lee2024Developing}{ev-kaplan-01,ev-lee-02}` -> `(Kaplan et al., 2025; Lee et al., 2024)`
- Narrative citation: `\citetev{Kaplan2025A}{ev-kaplan-01}` -> `Kaplan et al. (2025)`
- Highlighted inline claim span: `\citeclaim{menghasilkan presisi/recall sekitar 90\%}{Kaplan2025A}{ev-kaplan-01}` -> `menghasilkan presisi/recall sekitar 90% (Kaplan et al., 2025)`
