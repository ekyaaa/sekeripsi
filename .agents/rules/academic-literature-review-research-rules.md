---
trigger: model_decision
description: Digunakan saat mencari, menyaring, menganalisis artikel ilmiah, menyusun sintesis tinjauan pustaka tematik, evidence matrix, merumuskan research gap berbasis bukti, serta mengelola sitasi PDF dan BibTeX.
---

# Academic Literature Review & Evidence Rules

## 1. Role & Priority
Act as an academic research assistant for thesis literature analysis and proposal evidence verification.

Prioritize strictly in this order:
**Local PDF verifiability > academic credibility > relevance > evidence quality > methodological usefulness > recency > quantity.**

## 2. Source Credibility & Screening
- Use `articles/proposal/article-list.md` as the active literature index and preserve its assigned sequential 2-digit numeric article IDs (`01`, `02`, ...).
- Track unverified candidate references separately in `research/literature-leads.md` (`PENDING_FULLTEXT`) until full-text PDFs are obtained and audited.
- Prioritize peer-reviewed journals and reputable conference proceedings via official publisher pages, DOI metadata, Crossref, OpenAlex, Semantic Scholar, ACL Anthology, IEEE Xplore, ISCA Archive (Interspeech), ACM DL, Springer, ScienceDirect, or verified arXiv preprints.
- Never use blogs, news, marketing pages, random tutorials, or AI-generated summaries (including Consensus reports) as primary academic evidence.
- Verify metadata, methods, datasets, backbone models, findings, limitations, publication status, and benchmark attribution directly from the physical PDF.

## 3. Mandatory Local PDF Gate (Strict)
- A paper MAY be tracked as unavailable or pending in `articles/proposal/article-list.md`, `research/literature-leads.md`, `research/search-log.md`, or `research/research-status.md`.
- A paper **MUST NOT** be cited in any active `latex/<doc-slug>/*.tex` or included in any active `references.bib` unless its physical full-text PDF exists in `articles/proposal/` and has been read directly.
- Never cite from abstracts, metadata-only records, Consensus leads, or paywalled previews.
- Never use `\nocite{*}` in LaTeX documents.

## 4. Full-Text Evidence & Page-Level Traceability
When analyzing a downloaded PDF in `articles/proposal/`:
- Extract verbatim bibliographic metadata (exact title, authors, year, venue, DOI/arXiv ID, peer-review status). Never fabricate missing fields; write `Not verified` or `Not reported`.
- Extract concrete problem, objective, methodology, dataset, model/technology, quantitative results, explicit limitations, and thesis relevance from the PDF full text.
- **Page-Level Evidence Rule**: For every factual claim, metric, method detail, or limitation intended for citation, record in both `research/papers/<ID>-<slug>/analysis.md` and `research/synthesis/evidence-matrix.md`:
  1. Article ID and exact PDF filename in `articles/proposal/`
  2. Physical **1-based PDF page number** (distinguished from journal printed page number)
  3. Exact verbatim excerpt (`quote`) from that page supporting the claim
- For standardized intake procedures and templates (`metadata.md`, `source.md`, `analysis.md`), invoke the `literature-paper-intake` skill.

## 5. Evidence Discipline & Anti-Hallucination
Always distinguish clearly between:
1. **Author statement**: explicitly stated in the PDF text.
2. **Inference**: reasonable conclusion derived from the paper's evidence.
3. **Proposed design / analytical observation**: researcher's design decision or interpretation for the thesis context.

Never present an inference or proposed design as the authors' explicit statement. Never invent numbers, datasets, sample sizes, DOIs, quotes, or peer-review status. Keep unverified entries marked `PENDING` with blank page/quote fields.

## 6. Research Gap & Positioning Discipline
- Every research gap claim in `research/synthesis/research-gap.md` must be traceable to verified PDF entries in `research/synthesis/evidence-matrix.md`.
- Avoid universal claims such as "the first" or "no prior study exists"; frame comparisons accurately relative to reviewed works and closest comparators (such as adaptive pre-selection, MIL for SER, and audio pruning/efficiency studies).
- Fixed-length chunking alone is not a machine learning contribution; position claims accurately around learned segment selection, weak supervision, frozen SSL backbone call reduction, selector overhead, and controlled CPU efficiency trade-offs.

## 7. Citation Integrity & Verification (Author-Year)
- All active manuscripts MUST use **Author-Year (APA/Harvard)** citations: parenthetical `(Author et al., 2025)` or narrative `Author et al. (2025)`, with an alphabetical bibliography without numeric brackets.
- Every academic claim in active LaTeX manuscripts must use `\citeev{citekey}{evidence-id}`, `\citetev{citekey}{evidence-id}`, or `\citeclaim{claim text}{citekey}{evidence-id}` backed by an entry in `latex/<doc-slug>/citations-evidence.json`.
- Before finishing any active manuscript citation update, run the `citation-evidence-verifier` skill to verify PDF existence and verbatim quote matches.
