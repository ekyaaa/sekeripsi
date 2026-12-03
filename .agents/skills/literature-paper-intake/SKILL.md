---
name: literature-paper-intake
description: >-
  Use this skill when inspecting a downloaded PDF paper in articles/proposal/, creating
  or updating research/papers/<id>-<slug>/ (metadata.md, source.md, analysis.md),
  extracting physical 1-based page-level verbatim quotes for research/synthesis/evidence-matrix.md,
  or recording verified updates to articles/proposal/article-list.md.
---

# Literature Paper Intake & Evidence Extraction

Use this procedure whenever analyzing a paper from the protected corpus `articles/proposal/` so it satisfies the strict **PDF-Only Citation Gate** and produces verifiable page-level evidence for `research/synthesis/evidence-matrix.md` and future LaTeX manuscripts.

## Steps

1. **Verify Physical PDF in Protected Corpus**:
   - Check the paper's permanent numeric ID and availability in `articles/proposal/article-list.md`.
   - Confirm the physical PDF exists inside `articles/proposal/` and has extractable text (never modify, overwrite, or rename existing protected PDFs without explicit user instruction).
   - If the paper is marked unavailable in `article-list.md` (`[ ]`), do NOT extract secondary summaries or cite it as local full-text evidence.

2. **Create Paper Workspace Folder**:
   - Use the exact 2-digit article ID from `articles/proposal/article-list.md` under `research/papers/<ID>-<author>-<year>-<keyword>/`.
   - Copy the templates from `research/papers/_template/` (`metadata.md`, `source.md`, `analysis.md`).
   - Do not copy PDF binaries into `research/papers/`; record the exact filename in `articles/proposal/` inside `metadata.md`.

3. **Extract Full-Text Analysis & Page-Level Quotes**:
   - Read the actual physical PDF pages directly (never rely on Consensus summaries, abstracts, or metadata snippets).
   - Fill `metadata.md`, `source.md`, and `analysis.md`, marking unverified or absent fields honestly as `Not verified` or `Not reported`.
   - Check benchmark names, authors, titles, and publication/peer-review status carefully to prevent cross-paper attribution errors.
   - For every key claim, dataset detail, method detail, quantitative result, or limitation intended for citation, append a verified verbatim evidence row following [evidence-note-format.md](./resources/evidence-note-format.md).

4. **Update Canonical Synthesis**:
   - Update `research/synthesis/evidence-matrix.md` with `pdf_page` (1-based physical PDF page), `exact_quote`, and `verification_status: VERIFIED`.
   - Update `research/synthesis/research-gap.md` and `research/research-status.md` as verified evidence accumulates.

## Validation

- Confirm `articles/proposal/<exact-filename>.pdf` exists on disk.
- Confirm every quote logged in `analysis.md` and `evidence-matrix.md` matches the exact text on the claimed 1-based physical PDF page.
