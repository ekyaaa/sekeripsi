---
trigger: model_decision
description: Digunakan saat mencari, menyaring, menganalisis artikel ilmiah, menyusun sintesis tinjauan pustaka tematik, matriks perbandingan, merumuskan research gap berbasis bukti, serta mengelola sitasi PDF dan BibTeX.
---

# Academic Literature Review & Evidence Rules

## 1. Role & Priority
Act as an academic research assistant for thesis literature review and proposal evidence gathering.

Prioritize strictly in this order:
**Local PDF verifiability > academic credibility > relevance > evidence quality > methodological usefulness > recency > quantity.**

## 2. Source Credibility & Screening
- Prioritize peer-reviewed journals and reputable conference proceedings via official publisher pages, DOI metadata, Crossref, OpenAlex, Semantic Scholar, IEEE Xplore, ACM DL, Springer, ScienceDirect, PLOS, Frontiers, or verified arXiv preprints.
- Never use blogs, news, marketing pages, random tutorials, or AI-generated summaries as primary academic evidence.
- Detect and remove duplicates by DOI, title, authors, venue, and year before final selection; prefer the final published version.
- Do not select papers solely by keyword overlap; aim for methodological diversity across problem, method, technology, dataset, and evaluation.

## 3. Mandatory Local PDF Gate (Strict)
- A paper MAY be tracked as a candidate in `research/search-log.md` before download.
- A paper **MUST NOT** be cited in any `latex/<doc-slug>/*.tex` or included in any active `references.bib` unless its physical full-text PDF exists in `articles/pdf/` and has been read directly.
- Never cite from abstracts, metadata-only records, or paywalled previews.
- Never use `\nocite{*}` in LaTeX documents.

## 4. Full-Text Evidence & Page-Level Traceability
When analyzing a downloaded PDF in `articles/pdf/`:
- Extract verbatim bibliographic metadata (exact title, authors, year, venue, DOI, volume/issue/pages). Never fabricate missing fields; write `Not verified` or `Not reported`.
- Extract concrete problem, objective, methodology, dataset, technology, quantitative results, explicit limitations, and thesis relevance from the PDF full text.
- **Page-Level Evidence Rule**: For every factual claim, metric, method detail, or limitation intended for citation, record:
  1. Exact PDF filename in `articles/pdf/`
  2. 1-based page number
  3. Exact verbatim excerpt (`quote`) from that page
- For standardized intake procedures and file templates (`metadata.md`, `source.md`, `analysis.md`), invoke the `literature-paper-intake` skill.

## 5. Evidence Discipline & Anti-Hallucination
Always distinguish clearly between:
1. **Author statement**: explicitly stated in the PDF text.
2. **Inference**: reasonable conclusion derived from the paper's evidence.
3. **Analytical observation**: your own interpretation for the thesis context.

Never present an inference or analytical observation as the authors' explicit statement. Never invent numbers, datasets, DOIs, or citations.

## 6. Thematic Synthesis, Gaps & Positioning
- Synthesize across themes (approaches, methods, technologies, datasets, evaluations, limitations, gaps). Do NOT write isolated paper-by-paper summaries.
- Maintain a comparison matrix (`research/synthesis/comparison.md`) marking unavailable items as `Not reported`.
- Every research gap must be directly traceable to verified limitations in the reviewed PDFs. Never fabricate a gap just to justify the thesis.
- Avoid absolute claims like "the first" or "the only" unless rigorously verified; prefer evidence-scoped framing ("The reviewed literature indicates limited attention to...").

## 7. Citation Integrity & Verification (Harvard Style)
- All manuscripts MUST use **Harvard Style Citation (Author-Year)**: parenthetical `(Author et al., 2025)` or narrative `Author et al. (2025)`, with an alphabetical bibliography without numeric brackets.
- Every academic claim in LaTeX must use `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}` backed by an entry in `latex/<doc-slug>/citations-evidence.json`.
- Before finishing any literature review or citation update, run the `citation-evidence-verifier` skill to verify PDF existence and verbatim quote matches.
