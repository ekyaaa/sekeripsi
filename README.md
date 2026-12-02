# Academic Literature Review Research Workspace

This repository is a structured academic literature review workspace for a thesis. It is designed to research, collect, verify, analyze, compare, and synthesize academic papers.

[![Article Repository](https://img.shields.io/badge/Repository%20Artikel%20PDF-Buka%20Folder%20PDF-2563EB?style=for-the-badge&logo=adobeacrobatreader&logoColor=white)](articles/pdf/)
[![Catalog & DOI Matrix](https://img.shields.io/badge/Katalog%20%26%20DOI%20Matrix-Lihat%20Daftar%20Pustaka-059669?style=for-the-badge&logo=readme&logoColor=white)](articles/pdf/README.md)

> [!TIP]
> ### 📚 Repositori Berkas PDF Artikel Skripsi
> Dosen pembimbing / penguji dapat langsung mengakses kumpulan naskah lengkap artikel ilmiah yang digunakan dalam penelitian:
> 
> * 📂 **Akses Folder Berkas PDF**: [**Buka Folder `articles/pdf/`**](articles/pdf/) (Tersedia berkas dengan penomoran urut `[01]` s.d. `[31]`).
> * 📋 **Katalog & Tautan DOI**: [**Buka Katalog & Matriks Status (`articles/pdf/README.md`)**](articles/pdf/README.md).

---

## 1. Core Architectural Rule: Source of Truth

The fundamental architectural principle governing this project is:

```text
research/*.md = SOURCE OF TRUTH
latex/**/*.tex = PRESENTATION / FINAL DOCUMENT
```

- **Research First**: All research findings, metadata, extractions, analyses, synthesis themes, and gap evaluations MUST be recorded in Markdown under `research/` before being incorporated into LaTeX.
- **LaTeX is Presentation Only**: Never treat the LaTeX document as the primary research database. When research information changes, update the relevant Markdown files first, then update affected LaTeX sections.

---

## 2. Mandatory Markdown Update Rule

Whenever you:
- Discover a new paper
- Screen or reject a paper
- Select or replace a paper
- Verify metadata or discover corrections
- Analyze a paper or update relevance scores
- Identify a limitation or research gap
- Discover a new synthesis theme
- Change thesis positioning

You **MUST** update the appropriate `.md` file immediately. Do not keep important research information only in conversation context.

---

## 3. Workspace Structure

```text
literature-review/
│
├── articles/                    # Repository & catalog of full-text research papers
│   └── pdf/                     # Sequential PDFs ([01]-[31]) & README.md catalog
│
├── research/
│   ├── papers/                  # Directory for paper analysis (e.g. 01-paper-name/)
│   │   ├── _template/           # Standard templates for new papers (metadata, source, analysis)
│   │   └── .gitkeep
│   │
│   ├── synthesis/               # Cross-paper synthesis and analysis
│   │   ├── comparison.md        # Article comparison matrix
│   │   ├── themes.md            # Thematic synthesis across literature
│   │   ├── research-gap.md      # Evidence-based research gaps
│   │   └── thesis-positioning.md# Positioning the thesis relative to existing work
│   │
│   ├── search-log.md            # Log of search queries, sources, and screening reasoning
│   └── research-status.md       # High-level tracking of literature review progress
│
├── latex/                       # LaTeX documents collection (multi-document root)
│   ├── article-review/          # Article / Literature Review manuscript
│   │   ├── main.tex             # Primary LaTeX entry point
│   │   ├── references.bib       # Verified BibTeX citations
│   │   ├── config/              # Document packages, formatting, and macros
│   │   │   ├── packages.tex
│   │   │   ├── formatting.tex
│   │   │   └── commands.tex
│   │   ├── sections/            # Literature review chapters/sections
│   │   │   ├── 01-introduction.tex
│   │   │   ├── 02-background.tex
│   │   │   ├── 03-literature-review.tex
│   │   │   ├── 04-comparison.tex
│   │   │   ├── 05-research-gap.tex
│   │   │   ├── 06-positioning.tex
│   │   │   └── 07-conclusion.tex
│   │   ├── tables/              # LaTeX table definitions
│   │   │   └── article-comparison.tex
│   │   ├── figures/             # Diagrams, figures, and plots
│   │   └── assets/              # Institutional branding & document assets
│   ├── proposal/                # Future: Thesis proposal manuscript
│   └── skripsi/                 # Future: Final thesis report manuscript
│
├── output/                      # Compiled PDF artifacts (e.g. main.pdf)
│
├── README.md
└── .gitignore
```

---

## 4. Evidence & Anti-Hallucination Discipline

To maintain academic rigor:
1. **Never Invent Information**: If metadata or paper details are unverified or unavailable, mark them as `Not verified` or `Not reported`. Do not fabricate DOIs, authors, numerical results, datasets, or citations.
2. **Distinguish Sources of Claims**:
   - **Author statement**: Information explicitly stated by the paper.
   - **Inference**: A reasonable conclusion derived from the paper.
   - **Analytical observation**: Researcher's interpretation regarding the thesis context.
3. **Paper Directory Naming**: Each paper directory under `research/papers/` gets a stable numeric ID (e.g., `01-paper-title/`). Numeric IDs remain fixed even if papers are replaced or status changes.

---

## 5. Compiling the LaTeX Document

To compile `main.tex` into `output/main.pdf`:

```bash
cd latex
pdflatex -interaction=nonstopmode -output-directory=../output main.tex
bibtex ../output/main
pdflatex -interaction=nonstopmode -output-directory=../output main.tex
pdflatex -interaction=nonstopmode -output-directory=../output main.tex
```

Or using `latexmk`:

```bash
cd latex
latexmk -pdf -outdir=../output main.tex
```

The output PDF will be generated at `output/main.pdf`.

---

## 6. Next Steps

1. Define the specific thesis topic, research problem, and research objectives.
2. Generate search queries and execute initial paper searches across OpenAlex, Crossref, Semantic Scholar, IEEE, ACM, etc.
3. Record search sessions in `research/search-log.md`.
4. Create paper directories under `research/papers/` and populate `metadata.md`, `source.md`, and `analysis.md` for candidates.
5. Update `research/research-status.md` and synthesis files as candidate papers progress to selection.
