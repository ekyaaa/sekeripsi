---
name: literature-paper-intake
description: >-
  Use this skill when adding a new downloaded PDF paper into articles/pdf/, creating
  or updating research/papers/<id>-<slug>/ (metadata.md, source.md, analysis.md),
  extracting page-level verbatim quotes for citation evidence, or updating the PDF catalog.
---

# Literature Paper Intake & Evidence Extraction

Use this procedure whenever introducing a new academic paper so it satisfies the strict **PDF-Only Citation Gate** and produces ready-to-use page-level evidence for LaTeX and the interactive web preview.

## Steps

1. **Place & Verify Physical PDF**:
   - Save the verified full-text PDF into `articles/pdf/` using sequential naming:
     `XX - Author et al. (YYYY) - Short Title.pdf`
   - Confirm the file opens cleanly and has extractable text (use the `pdf` skill or `pdftotext` to inspect pages).

2. **Update the Catalog**:
   - Record the paper's `CiteKey`, title, status (`✅ Tersedia`), exact filename, and DOI in `articles/pdf/README.md`.

3. **Create Paper Workspace Folder**:
   - Allocate the next stable numeric ID under `research/papers/<NN>-<author>-<year>-<keyword>/`.
   - Copy the templates from `research/papers/_template/` (`metadata.md`, `source.md`, `analysis.md`).
   - Symlink the local PDF inside the paper directory as `paper.pdf` pointing to `../../../articles/pdf/<exact-filename>.pdf`.

4. **Extract Full-Text Analysis & Page-Level Quotes**:
   - Read the actual PDF pages (never rely solely on abstract or search snippets).
   - Fill `metadata.md`, `source.md`, and `analysis.md`.
   - For every key claim, dataset detail, quantitative result, or limitation you plan to cite in LaTeX, append a verified verbatim evidence block following [evidence-note-format.md](./resources/evidence-note-format.md).

5. **Update Research Synthesis**:
   - Update `research/synthesis/comparison.md`, `research/synthesis/themes.md`, `research/synthesis/research-gap.md`, and `research/research-status.md` as applicable.

## Validation

- Confirm `articles/pdf/<filename>.pdf` exists and `research/papers/<NN>-.../paper.pdf` resolves to it.
- Confirm every quote logged in `analysis.md` includes a 1-based page number verified directly from the PDF.
