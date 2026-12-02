---
trigger: model_decision
description: Digunakan saat membangun, mengubah, atau mengaudit website preview multi-dokumen skripsi di web/ yang wajib 100% sinkron dengan sumber LaTeX serta mendukung split-view bukti sitasi PDF.
---

# Interactive LaTeX Document Preview Website Rules (`web/`)

## 1. Purpose & Strict Scope
The website (`web/`) exists strictly as an **interactive academic document preview and citation-verification reader** for all LaTeX manuscripts under `latex/`.
- Do not add unrelated SaaS marketing sections, fake analytics dashboards, or placeholder filler content.

## 2. Multi-Document Parity Contract (Zero Drift)
- Every document folder in `latex/<doc-slug>/` containing a valid `document.json` must automatically appear in the website's document navigation/switcher (e.g., `article-review`, `proposal`, `skripsi`).
- All rendered headings, paragraphs, lists, math equations, tables, figures, citation labels, and bibliography entries MUST be generated deterministically from `latex/<doc-slug>/` via the `latex-to-web-sync` pipeline.
- **Hard Prohibition**: Never hardcode or manually edit manuscript prose inside `web/` components. If a typo or content change is needed, edit `latex/<doc-slug>/*.tex` and re-run `latex-to-web-sync`.

## 3. Core Reading & Split-View UX Contract
1. **Default Centered Reading State (No Citation Active)**:
   - When no citation is selected, the manuscript renders **centered** on the viewport inside a comfortable academic reading column (paper-like presentation with clean typography, numbered headings, tables, KaTeX math, and table of contents).
2. **Inline Highlighted Harvard Citations (Identical Line Flow to LaTeX)**:
   - Citations generated from `\citeev`, `\citetev`, and `\citeclaim` render in **Harvard Style (Author-Year)**: `(Author et al., 2025)` for parenthetical and `Author et al. (2025)` for narrative, with an alphabetical Harvard bibliography (no `[1]` numbering).
   - Claim highlights (`\citeclaim`) MUST flow **strictly inline** inside paragraphs (`display: inline; box-decoration-break: clone;`) without forcing line breaks or block boxes before punctuation, so paragraph wrapping stays visually faithful to LaTeX.
   - Each citation target must be keyboard-focusable (`button` or accessible `role="button"` + `tabIndex={0}` + `Enter`/`Space` support), have clear hover/active/focus-visible states, and meet WCAG AA contrast.
3. **Split-View Evidence Inspector (Citation Clicked)**:
   - Clicking a highlighted citation transitions the layout smoothly to a **split view**:
     - **Left Pane**: The active thesis manuscript (keeping the clicked citation highlighted and scrolled comfortably in view).
     - **Right Pane**: The local source PDF from `articles/pdf/` rendered via **PDF.js**, automatically navigated to the exact `page` from `citations-evidence.json`, with the matched `quote` visually highlighted on the PDF text layer (plus a concise evidence header showing title, authors, page number, verified quote snippet, and close button).
   - If a citation spans multiple evidence entries, allow switching between each source PDF/quote inside the right pane without losing scroll position on the left.
   - Clicking Close (or pressing `Escape`) smoothly closes the right pane and returns the manuscript to the **centered** default state.
4. **Responsive & Accessible Behavior**:
   - Desktop (`>= 1024px`): centered single column when idle; side-by-side split view (resizable or balanced 50/50 or 48/52) when inspecting a citation.
   - Tablet/Mobile (`< 1024px`): slide-over drawer or split bottom sheet for the PDF evidence viewer with zero horizontal overflow and `>= 44x44px` touch targets.
   - Respect `prefers-reduced-motion` on layout transitions.

## 4. PDF Serving & Integrity
- Serve only verified local PDFs originating from `articles/pdf/` (synced or referenced deterministically during build).
- If a PDF evidence quote cannot be matched cleanly on the PDF text layer due to PDF kerning/line-breaks, still scroll to the exact `page` and show the verified verbatim quote banner at the top of the right pane so the reader always has unambiguous context.

## 5. Verification Before Completion
Before finishing any `web/` work:
- Confirm `latex-to-web-sync` ran cleanly for every document under `latex/`.
- Verify both centered state and split-view PDF highlight state on at least one real citation from `articles/pdf/`.
- Follow the active `antislop` UI, layoutmobile, and human accessibility checks.
