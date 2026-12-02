# Page-Level Evidence Note Format

Add this section inside `research/papers/<NN>-<slug>/analysis.md` under `## Evidence Notes` so quotes can be copied cleanly into `latex/<doc-slug>/citations-evidence.json`:

```markdown
## Verbatim Evidence Quotes (for LaTeX & Web Preview)

| Evidence ID | Page | Section | Verbatim Quote | Claim Supported |
| :--- | :---: | :--- | :--- | :--- |
| `ev-kaplan-01` | 8 | Results | "exact verbatim sentence copied from page 8 of the PDF" | Precision/recall performance of Scrapus |
| `ev-kaplan-02` | 11 | Limitations | "exact verbatim limitation sentence from page 11" | Lack of automated outreach evaluation |
```

## Guidelines
- Keep each `Verbatim Quote` exact (do not paraphrase inside quotes) and between 1 and 3 sentences so PDF.js highlight matching and human inspection remain accurate.
- Always record the **1-based PDF page number** (viewer page index, not just journal printed page number).
- Use stable, descriptive Evidence IDs: `ev-<firstauthor>-<NN>` (e.g., `ev-lee-01`, `ev-salminen-02`).
