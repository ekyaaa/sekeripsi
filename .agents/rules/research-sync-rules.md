---
trigger: model_decision
description: Digunakan saat ada perubahan arsitektur sistem, desain eksperimen, atau konten riset untuk menyinkronkan dokumen riset kanonis di research/, naskah aktif di latex/, bukti sitasi PDF di articles/proposal/, preview website, dan change log.
---

# Research & Multi-Document Synchronization Rules

## 1. Core Dependency Chain
All research documentation, active LaTeX manuscripts, citation evidence maps, and web previews must stay consistent with the canonical Markdown context and physical PDF corpus:

```text
articles/proposal/*.pdf (protected scientific evidence corpus)
        +
research/README.md (navigation)
  ├── research/research-requirements.md (pivot direction, working title, scope, RQ, objectives, hypotheses)
  ├── research/system-pipeline.md (SER inference pipeline, training vs inference, checkpoint audit, overhead)
  ├── research/methodology.md (MIL formulation, datasets, baselines B0-B6, budgets, split, CPU controls, risks)
  ├── research/statistical-analysis.md (quality & CPU metrics, clustered unit of analysis, paired tests, CI)
  ├── research/literature-leads.md (unverified candidate leads, PENDING_FULLTEXT)
  ├── research/papers/* (verified per-paper full-text notes)
  └── research/synthesis/* (research-gap.md, evidence-matrix.md)
        ↓
latex/<doc-slug>/*.tex + references.bib + citations-evidence.json (only when active)
        ↓
web/ (auto-synced interactive preview via latex-to-web-sync)
```

PDFs in `articles/proposal/` are the source of scientific evidence; Markdown files in `research/` are the source of research design decisions. Neither replaces the other.

## 2. Change Impact Classification
Whenever system pipeline, experimental design, statistical plan, or research scope changes, classify the impact before editing:

- **Minor**: Wording, formatting, typo fix, or non-methodological clarification.
  - Action: Update the canonical Markdown file (and active LaTeX/web sync only if active manuscripts exist).
- **Moderate**: Adjusted feature set, chunking/budget parameter, baseline definition, dataset audit detail, or CPU benchmark control.
  - Action: Update the corresponding canonical file in `research/` (`system-pipeline.md`, `methodology.md`, `statistical-analysis.md`, `research-status.md`), check affected entries in `research/synthesis/evidence-matrix.md`, update active `latex/<doc-slug>/` only if already active, and record in `research/change-log.md`.
- **Major**: Changed research title, core problem, experimental design, primary outcome, or literature corpus.
  - Action: Re-align the entire canonical `research/` chain, update `research/change-log.md`, and audit all active `latex/<doc-slug>/` documents and `web/` generated output. Do NOT auto-generate substantive LaTeX chapters during a context reset or when a manuscript is marked `inactive`.

## 3. Single Canonical Authority Rule
- Do NOT duplicate full narratives across multiple `research/*.md` files. Edit the single canonical owner file and cross-link from other files.
- Do NOT keep obsolete competing research contexts or `legacy/`/`archive/` copies inside the active working tree; rely on Git history for archival recovery.

## 4. LaTeX & Web Sync Rules
- `research/*.md` is the source of truth for research design; `latex/<doc-slug>/*.tex` is the source of truth for manuscript prose; `web/` is a derived layer.
- Never manually edit manuscript prose inside `web/` components.
- Only synchronize documents in `latex/` whose `document.json` is active (`"active": true` and `"status"` not `"inactive"`). When zero documents are active, `web/` must cleanly display its empty state without stale generated JSON or copied PDFs.

## 5. Pre-Completion Sync Checklist
Before marking a research or manuscript change complete:
- [ ] Canonical files in `research/` are internally consistent with zero competing definitions.
- [ ] Unverified literature claims remain labeled `PENDING` / `PENDING_FULLTEXT` (no fabricated quotes, pages, or results).
- [ ] `research/research-status.md` reflects current corpus counts and open decisions.
- [ ] If any `latex/<doc-slug>/` document is active and modified, recompile PDF via `latexmk -xelatex -outdir=../../output/<doc-slug> main.tex`, run `citation-evidence-verifier --strict`, and run `cd web && npm run build` and `npm run build:ci` so both `output/` and `web/` are fully updated.
- [ ] Moderate/Major changes are recorded concisely in `research/change-log.md`.
