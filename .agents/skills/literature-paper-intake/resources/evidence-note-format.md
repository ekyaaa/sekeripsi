# Page-Level Evidence Note Format

Record verified verbatim quotes inside `research/papers/<ID>-<slug>/analysis.md` under `## Verbatim Evidence Quotes` so they can be synchronized cleanly into `research/synthesis/evidence-matrix.md` and future `latex/<doc-slug>/citations-evidence.json`:

```markdown
## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-author-01` | `CLM-SER-01` | 1 | Introduction | "exact verbatim sentence copied from physical PDF page 1" | `author statement` |
```

## Guidelines
- Keep each `Verbatim Quote` exact (do not paraphrase inside quotes) and between 1 and 3 sentences so validator matching and PDF.js highlighting remain accurate.
- Always record the **1-based physical PDF page number** (viewer page index, distinguished from journal printed page number).
- Use stable, descriptive Evidence IDs: `ev-<firstauthor>-<NN>`.
- Distinguish `author statement` from `inference` and `proposed design`.
