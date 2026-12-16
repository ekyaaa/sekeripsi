---
trigger: model_decision
description: Digunakan saat membangun, mengubah, atau mengaudit website preview multi-dokumen skripsi di web/ yang wajib 100% sinkron dengan sumber LaTeX aktif serta mendukung split-view bukti sitasi PDF.
---

# Interactive LaTeX Document Preview Website Rules (`web/`)

## 1. Purpose & Strict Scope
The website (`web/`) exists strictly as a **derived interactive academic document preview and citation-verification reader** for active LaTeX manuscripts under `latex/`.
- Do not add unrelated marketing sections, fake analytics dashboards, or placeholder filler content.
- Do not assume any specific document slug always exists; the UI MUST cleanly support the **zero-active-document empty state** (e.g., showing "Naskah belum tersedia" when `web/src/generated/index.json` contains zero active documents).

## 2. Multi-Document Parity Contract (Zero Drift)
- Every active document folder in `latex/<doc-slug>/` containing a valid `document.json` (with `"active": true` / not `"inactive"`) automatically appears in the website's document navigation/switcher (e.g., `proposal`, `skripsi`).
- Inactive draft scaffolds (`"active": false` or `"status": "inactive"`) are skipped by `latex-to-web-sync` so unfinished scaffolds are never presented as completed manuscripts.
- All rendered headings, paragraphs, lists, math equations, tables, figures, citation labels, and bibliography entries MUST be generated deterministically from `latex/<doc-slug>/` via `latex-to-web-sync`.
- **Hard Prohibition**: Never hardcode or manually edit manuscript prose inside `web/` components.

## 3. Core Reading & Split-View UX Contract
1. **Zero-Active-Document Empty State**:
   - When `index.json` has `documents: []`, render a clean empty state indicating no active manuscript is available yet, without crashes, dead controls, or stale data.
2. **Default Centered Reading State (Active Document, No Citation Selected)**:
   - Render the active manuscript centered in A4 sheets matching the LaTeX layout preset, pure black document text in Light Mode, border-only tables, numbered headings, KaTeX math, and table of contents.
3. **Inline Highlighted Author-Year Citations (Identical Line Flow to LaTeX)**:
   - Citations from `\citeev`, `\citetev`, and `\citeclaim` render in Author-Year style with an alphabetical bibliography (no `[1]` numbering).
   - Claim highlights (`\citeclaim`) MUST flow strictly inline (`display: inline; box-decoration-break: clone;`) without forcing line breaks.
   - Each citation target must be keyboard-operable (`Enter`/`Space`), have visible focus-visible indicators, and meet WCAG AA contrast.
4. **Split-View Evidence Inspector (Citation Clicked)**:
   - Left pane: active manuscript with clicked citation highlighted.
   - Right pane: local source PDF from `articles/proposal/` rendered via PDF.js on separated A4 page sheets, navigated to the exact 1-based `page` from `citations-evidence.json`, with matched `quote` highlighted on the text layer plus a verified verbatim quote banner and close button (`Escape` closes).
5. **Responsive & Accessible Behavior**:
   - Desktop (`>= 1024px`): centered when idle; side-by-side split view when inspecting a citation.
   - Tablet/Mobile (`< 1024px`): drawer/bottom-sheet PDF evidence viewer, zero horizontal overflow, `>= 44x44px` touch targets, `prefers-reduced-motion` support.

## 4. PDF Serving & Integrity
- Serve only verified local PDFs originating from `articles/proposal/` copied deterministically into `web/public/pdfs/` during sync.
- Clean stale generated JSON files, compiled PDFs, and copied PDFs whenever a document is removed or marked inactive.
- Keep PDF worker `.mjs` bundles served with `text/javascript` MIME type on Nginx (`?mime=js` / worker cache-busting) and keep runtime VPS data isolated in `/var/lib/sekeripsi/revisions/` (never include `revisions-static` in VPS `dist/`).

## 5. Verification & Mandatory Build Before Completion
Every edit to an active `latex/<doc-slug>/` manuscript or any file under `web/` MUST finish with the full build chain in order so the website always reflects the latest compiled PDF and citation overlays:
1. If any `latex/<doc-slug>/` file changed, recompile PDF first: `cd latex/<doc-slug> && latexmk -xelatex -outdir=../../output/<doc-slug> main.tex`.
2. Run strict citation verification: `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict`.
3. Run `cd web && npm run build` (which runs `npm run sync`, `tsc --noEmit`, and `vite build`) and `npm run build:ci`, and confirm `web/public/compiled/<doc-slug>.pdf` matches `output/<doc-slug>/main.pdf` (same page count and SHA-256).
4. Keep PDF URLs versioned (`?v=<sourceHash>-...`) so browsers never serve stale cached compiled PDFs after rebuilds.
5. For VPS production deployment, run `cd web && npm run deploy:vps -- --changelog "Ringkasan perubahan"` (which runs `npm run build:vps`, restarts the API, and pins the new `v1`/`v2` snapshot). To read live feedback locally before editing LaTeX, run `cd web && npm run revisions:pull` (writes to gitignored `.revisions-cache/`).
6. Verify the active state (or zero-active-document empty state when no active manuscript exists) and follow applicable `antislop` checks (contrast, keyboard, states, zero em dashes).
