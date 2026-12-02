---
trigger: model_decision
description: Digunakan saat ada perubahan logika bisnis, alur sistem, atau konten riset untuk menyinkronkan dokumen riset (requirements, gap, positioning), semua dokumen LaTeX di latex/, bukti sitasi PDF, preview website, dan change log.
---

# Research & Multi-Document Synchronization Rules

## 1. Core Dependency Chain
All research documentation, LaTeX manuscripts, citation evidence maps, and web previews must stay consistent with the latest validated business logic:

```text
research/business-logic.md
        ↓
research/research-requirements.md
        ↓
research/papers/* & articles/pdf/*
        ↓
research/synthesis/* (comparison, themes, research-gap, thesis-positioning)
        ↓
latex/<doc-slug>/*.tex + references.bib + citations-evidence.json
        ↓
web/ (auto-synced interactive preview via latex-to-web-sync)
```

When an upstream component changes, evaluate every downstream component for impact. Never preserve stale research or stale website output after an upstream change.

## 2. Change Impact Classification
Whenever business logic, methodology, or system architecture changes, classify the change before editing:

- **Minor**: UI wording, variable naming, minor formatting, or non-research implementation details.
  - Action: Update only affected docs/LaTeX and re-sync web preview. No literature re-search needed.
- **Moderate**: New AI/system component, changed data source, modified user workflow, or new evaluation metric.
  - Action: Update `business-logic.md`, `research-requirements.md`, re-evaluate affected papers, check if new PDFs are needed in `articles/pdf/`, update affected `latex/<doc-slug>/` sections, verify citations, and re-sync `web/`.
- **Major**: Changed core research problem, objective, primary AI method, or fundamental architecture.
  - Action: Re-evaluate the full chain (research questions, search queries, paper selection, research gap, thesis positioning), update every impacted document under `latex/` (`article-review`, `proposal`, `skripsi`), run `citation-evidence-verifier`, and re-sync `web/`.

## 3. Required Synchronization Files
Keep these central files synchronized:
- `research/business-logic.md` (authoritative system/business logic)
- `research/research-requirements.md` (research problem, objectives, RQs, evaluation criteria, business-to-research mapping)
- `research/research-status.md` (current counts and document status)
- `research/change-log.md` (dated record of Moderate/Major changes, reasons, affected artifacts, and status)

## 4. Multi-Document LaTeX & Web Sync Rules
- `research/*.md` is the source of truth for research content; `latex/<doc-slug>/*.tex` is the source of truth for manuscript text; `web/` is a derived preview layer.
- Do not modify prose directly in `web/` files. Always edit `latex/<doc-slug>/*.tex` (after updating `research/` if research logic changed) and run the `latex-to-web-sync` skill.
- When a shared claim, definition, or architecture changes, check **all** active document folders inside `latex/` (`article-review`, `proposal`, etc.) so there are no contradictions across manuscripts.
- Never silently delete obsolete analyses; either update them or mark them explicitly with `> Status: Obsolete (based on prior business logic dated YYYY-MM-DD)`.

## 5. Pre-Completion Sync Checklist
Before marking any research or manuscript change complete:
- [ ] `research/business-logic.md` and `research/research-requirements.md` reflect the current system.
- [ ] `research/synthesis/*` matches the latest logic with no contradiction.
- [ ] All affected documents in `latex/<doc-slug>/` are updated consistently.
- [ ] Every citation passes `citation-evidence-verifier` (local PDF + verified page and quote).
- [ ] `latex-to-web-sync` has been executed so the website preview matches LaTeX 100%.
- [ ] Moderate/Major changes are recorded in `research/change-log.md`.
