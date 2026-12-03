# Multi-Document & Citation Evidence Schema

Every manuscript folder inside `latex/<doc-slug>/` that participates in the website preview must follow this contract.

## 1. `latex/<doc-slug>/document.json`

```json
{
  "slug": "proposal",
  "active": true,
  "status": "active",
  "academicStatus": "draft-template",
  "academicStatusLabel": "Draf Template Kosong (Belum Disahkan)",
  "title": "Analisis Kontribusi Informasi Kontekstual terhadap Kualitas Pesan Penawaran B2B Menggunakan Context Ablation pada Large Language Model",
  "shortTitle": "Proposal Skripsi",
  "type": "proposal",
  "layoutPreset": "polinema-penelitian-proposal",
  "author": "Ekya Muhammad Hasfi Fadlilurrahman",
  "nim": "2341720111",
  "programStudi": "PROGRAM STUDI TEKNIK INFORMATIKA",
  "jurusan": "JURUSAN TEKNOLOGI INFORMASI",
  "institution": "Politeknik Negeri Malang",
  "year": 2026,
  "order": 1,
  "entry": "main.tex",
  "bibliography": "references.bib",
  "evidenceFile": "citations-evidence.json"
}
```

### Field Notes
- `slug`: URL-safe identifier matching the folder name under `latex/`.
- `active` / `status`: Set `"active": false` and `"status": "inactive"` on hidden scaffolds so `sync_docs.py` and `verify_citations.py` skip them by default (producing a clean empty state when zero documents are active). Set `"active": true` and `"status": "active"` when the document or template preview is explicitly activated.
- `academicStatus` / `academicStatusLabel` (optional): Distinguishes technical preview activation (`active: true`) from academic approval (e.g., `"draft-template"` -> `"Draf Template Kosong (Belum Disahkan)"` or `"draft-konsultasi"`).
- `type`: Document category (`proposal`, `skripsi`, `paper`, etc.).
- `layoutPreset`: Shared layout preset slug resolving to `docs/layout-presets/<layoutPreset>.json` (default for research proposals: `"polinema-penelitian-proposal"`). `sync_docs.py` loads this preset and embeds it as `layoutSpec` in `web/src/generated/<slug>.json`.
- `order`: Integer controlling display order in the website document switcher.

## 2. `latex/<doc-slug>/citations-evidence.json`

```json
{
  "ev-min-01": {
    "citekey": "Min2023FActScore",
    "pdf": "43 - Min (2023) - FActScore Fine-grained Atomic Evaluation of Factual Precision in.pdf",
    "page": 1,
    "quote": "Exact verbatim excerpt from physical PDF page 1 supporting the claim.",
    "section": "Introduction"
  }
}
```

### Field Notes
- Top-level keys are stable `evidence-id` strings referenced in LaTeX via `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}`.
- `pdf`: Exact filename inside `articles/proposal/`.
- `page`: Physical 1-based PDF page number.
- `quote`: Exact verbatim text from that PDF page (minimum 12 characters) used for both validator verification and PDF.js text-layer highlighting.
- `section` (optional): Paper section label displayed in the right-hand evidence header.
- For inactive empty scaffolds, store `{}`.

## 3. Required Author-Year Macros in `latex/<doc-slug>/config/commands.tex`

```latex
% Evidence-backed citation macros (render cleanly via biblatex-apa in XeLaTeX / pdfLaTeX)
\newcommand{\citeev}[2]{\parencite{#1}}
\newcommand{\citetev}[2]{\textcite{#1}}
\newcommand{\citeclaim}[3]{#1~\parencite{#2}}
```
