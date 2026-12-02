#!/usr/bin/env python3
"""Strict citation and PDF evidence validator for multi-document LaTeX workspaces."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None


BIB_ENTRY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
NOCITE_RE = re.compile(r"\\nocite\s*\{[^}]*\}")
README_TABLE_RE = re.compile(
    r"^\|\s*\d+\s*\|\s*\[\d+\]\s*\|\s*`([^`]+)`\s*\|[^|]+\|\s*([^|]+)\|\s*([^|]+)\|"
)


def strip_latex_comments(text: str) -> str:
    """Remove unescaped LaTeX % comments line by line while preserving line count."""
    cleaned_lines: List[str] = []
    for line in text.splitlines():
        out: List[str] = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\" and i + 1 < len(line):
                out.append(ch)
                out.append(line[i + 1])
                i += 2
                continue
            if ch == "%":
                break
            out.append(ch)
            i += 1
        cleaned_lines.append("".join(out))
    return "\n".join(cleaned_lines)


def read_brace_group(text: str, pos: int) -> Optional[Tuple[str, int]]:
    """Read a balanced {...} group starting at pos, skipping leading whitespace."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "{":
        return None
    depth = 0
    start = pos + 1
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None


def skip_optional_brackets(text: str, pos: int) -> int:
    """Skip zero or more [...] optional LaTeX arguments."""
    n = len(text)
    while True:
        while pos < n and text[pos].isspace():
            pos += 1
        if pos >= n or text[pos] != "[":
            return pos
        depth = 0
        i = pos
        while i < n:
            ch = text[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    pos = i + 1
                    break
            i += 1
        else:
            return pos


def extract_citations_from_tex(tex_path: Path) -> Dict[str, List[dict]]:
    r"""Extract \citeev, \citeclaim, plain \cite*, and \nocite occurrences."""
    raw = tex_path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_latex_comments(raw)

    # Ignore macro definitions in config files like \newcommand{\citeev}...
    if tex_path.parent.name == "config":
        return {"evidence_cites": [], "plain_cites": [], "nocites": []}

    evidence_cites: List[dict] = []
    plain_cites: List[dict] = []
    nocites: List[dict] = []

    for match in NOCITE_RE.finditer(cleaned):
        line_no = cleaned[: match.start()].count("\n") + 1
        nocites.append({"file": str(tex_path), "line": line_no, "raw": match.group(0)})

    cmd_re = re.compile(r"\\(citeev|citetev|citeclaim|cite[a-zA-Z]*)\b")
    pos = 0
    while True:
        match = cmd_re.search(cleaned, pos)
        if not match:
            break
        cmd = match.group(1)
        line_no = cleaned[: match.start()].count("\n") + 1
        cursor = match.end()

        if cmd in {"citeev", "citetev"}:
            g1 = read_brace_group(cleaned, cursor)
            g2 = read_brace_group(cleaned, g1[1]) if g1 else None
            if g1 and g2:
                keys = [k.strip() for k in g1[0].split(",") if k.strip()]
                ev_ids = [e.strip() for e in g2[0].split(",") if e.strip()]
                evidence_cites.append(
                    {
                        "file": str(tex_path),
                        "line": line_no,
                        "macro": cmd,
                        "keys": keys,
                        "evidence_ids": ev_ids,
                    }
                )
                pos = g2[1]
                continue

        elif cmd == "citeclaim":
            g1 = read_brace_group(cleaned, cursor)
            g2 = read_brace_group(cleaned, g1[1]) if g1 else None
            g3 = read_brace_group(cleaned, g2[1]) if g2 else None
            if g1 and g2 and g3:
                keys = [k.strip() for k in g2[0].split(",") if k.strip()]
                ev_ids = [e.strip() for e in g3[0].split(",") if e.strip()]
                evidence_cites.append(
                    {
                        "file": str(tex_path),
                        "line": line_no,
                        "macro": cmd,
                        "claim": g1[0].strip(),
                        "keys": keys,
                        "evidence_ids": ev_ids,
                    }
                )
                pos = g3[1]
                continue

        elif cmd in {"cite", "citep", "citet", "parencite", "textcite", "autocite", "citeauthor", "citeyear", "citealp", "citealt"}:
            cursor = skip_optional_brackets(cleaned, cursor)
            g1 = read_brace_group(cleaned, cursor)
            if g1:
                keys = [k.strip() for k in g1[0].split(",") if k.strip()]
                plain_cites.append(
                    {
                        "file": str(tex_path),
                        "line": line_no,
                        "macro": cmd,
                        "keys": keys,
                    }
                )
                pos = g1[1]
                continue

        pos = match.end()

    return {
        "evidence_cites": evidence_cites,
        "plain_cites": plain_cites,
        "nocites": nocites,
    }


def load_readme_pdf_catalog(articles_pdf_dir: Path) -> Dict[str, str]:
    """Parse articles/pdf/README.md table as fallback mapping citekey -> pdf filename."""
    readme = articles_pdf_dir / "README.md"
    mapping: Dict[str, str] = {}
    if not readme.exists():
        return mapping
    for line in readme.read_text(encoding="utf-8", errors="replace").splitlines():
        m = README_TABLE_RE.match(line.strip())
        if not m:
            continue
        citekey = m.group(1).strip()
        filename_cell = m.group(3).strip()
        tick = re.search(r"`([^`]+\.pdf)`", filename_cell, flags=re.IGNORECASE)
        if tick:
            mapping[citekey] = tick.group(1).strip()
    return mapping


def load_bib_keys(bib_path: Path) -> Set[str]:
    if not bib_path.exists():
        return set()
    content = bib_path.read_text(encoding="utf-8", errors="replace")
    return {m.group(1).strip() for m in BIB_ENTRY_RE.finditer(content)}


def normalize_text(text: str) -> str:
    """Normalize ligatures, whitespace, hyphenation breaks, and typographic quotes for PDF matching."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u00ad", "")
    text = re.sub(r"-\s*\n\s*", "", text)
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def verify_quote_in_pdf(
    pdf_path: Path, page_num: int, quote: str, cache: Dict[Path, List[str]]
) -> Tuple[bool, str]:
    """Verify page bounds and check whether quote appears on the claimed 1-based page."""
    if PdfReader is None:
        return False, "pypdf is not installed; cannot verify PDF quote text"

    if pdf_path not in cache:
        try:
            reader = PdfReader(str(pdf_path))
            cache[pdf_path] = [page.extract_text() or "" for page in reader.pages]
        except Exception as exc:
            return False, f"Failed to read PDF {pdf_path.name}: {exc}"

    pages = cache[pdf_path]
    if page_num < 1 or page_num > len(pages):
        return False, f"Page {page_num} out of bounds for {pdf_path.name} (total pages: {len(pages)})"

    norm_quote = normalize_text(quote)
    if len(norm_quote) < 12:
        return False, "Quote is too short (< 12 chars) to serve as verifiable evidence"

    norm_page = normalize_text(pages[page_num - 1])
    if norm_quote in norm_page:
        return True, "exact"

    # Secondary check: alphanumeric token sequence (tolerates PDF punctuation/ligature quirks)
    alnum_quote = re.sub(r"[^a-z0-9]+", " ", norm_quote).strip()
    alnum_page = re.sub(r"[^a-z0-9]+", " ", norm_page).strip()
    if alnum_quote and alnum_quote in alnum_page:
        return True, "normalized"

    # Tertiary check: compact alphanumeric match (tolerates PDF kerning/hyphenation splits on long quotes)
    compact_quote = re.sub(r"[^a-z0-9]+", "", norm_quote)
    compact_page = re.sub(r"[^a-z0-9]+", "", norm_page)
    if len(compact_quote) >= 24 and compact_quote in compact_page:
        return True, "compact"

    return False, f"Quote not found on page {page_num} of {pdf_path.name}"


def discover_documents(latex_root: Path, requested_doc: Optional[str]) -> List[Path]:
    if requested_doc:
        target = latex_root / requested_doc
        return [target] if target.is_dir() else []

    docs: List[Path] = []
    if not latex_root.is_dir():
        return docs
    for child in sorted(latex_root.iterdir()):
        if not child.is_dir():
            continue
        if (child / "main.tex").exists() or (child / "document.json").exists():
            docs.append(child)
    return docs


def validate_document(
    doc_dir: Path,
    repo_root: Path,
    articles_pdf_dir: Path,
    readme_catalog: Dict[str, str],
    fast: bool,
    pdf_cache: Dict[Path, List[str]],
) -> dict:
    errors: List[str] = []
    warnings: List[str] = []

    rel_doc = doc_dir.relative_to(repo_root)
    doc_json = doc_dir / "document.json"
    bib_path = doc_dir / "references.bib"
    ev_path = doc_dir / "citations-evidence.json"

    if not doc_json.exists():
        errors.append(f"[{rel_doc}] Missing document.json (required by multi-document web preview contract).")

    bib_keys = load_bib_keys(bib_path)
    if not bib_path.exists():
        errors.append(f"[{rel_doc}] Missing references.bib.")

    evidence_map: Dict[str, dict] = {}
    if ev_path.exists():
        try:
            raw_ev = json.loads(ev_path.read_text(encoding="utf-8"))
            if isinstance(raw_ev, dict):
                evidence_map = raw_ev.get("evidences", raw_ev) if "evidences" in raw_ev else raw_ev
            else:
                errors.append(f"[{rel_doc}] citations-evidence.json must be a JSON object.")
        except json.JSONDecodeError as exc:
            errors.append(f"[{rel_doc}] Invalid JSON in citations-evidence.json: {exc}")
    else:
        errors.append(f"[{rel_doc}] Missing citations-evidence.json.")

    tex_files = sorted(doc_dir.rglob("*.tex"))
    cited_keys: Set[str] = set()
    used_evidence_ids: Set[str] = set()
    plain_cite_count = 0
    evidence_cite_count = 0

    for tex_file in tex_files:
        extracted = extract_citations_from_tex(tex_file)
        rel_tex = tex_file.relative_to(repo_root)

        for nc in extracted["nocites"]:
            errors.append(
                f"[{rel_tex}:{nc['line']}] Forbidden directive {nc['raw']}; remove \\nocite{{*}} so only cited PDF-backed references appear."
            )

        for pc in extracted["plain_cites"]:
            plain_cite_count += 1
            for key in pc["keys"]:
                cited_keys.add(key)
            errors.append(
                f"[{rel_tex}:{pc['line']}] Plain \\{pc['macro']}{{{','.join(pc['keys'])}}} has no PDF evidence ID; migrate to \\citeev or \\citeclaim."
            )

        for ec in extracted["evidence_cites"]:
            evidence_cite_count += 1
            keys = ec["keys"]
            ev_ids = ec["evidence_ids"]
            for key in keys:
                cited_keys.add(key)
            if len(keys) != len(ev_ids):
                errors.append(
                    f"[{rel_tex}:{ec['line']}] \\{ec['macro']} key count ({len(keys)}) does not match evidence-id count ({len(ev_ids)})."
                )
            for idx, ev_id in enumerate(ev_ids):
                used_evidence_ids.add(ev_id)
                expected_key = keys[idx] if idx < len(keys) else None
                if ev_id not in evidence_map:
                    errors.append(
                        f"[{rel_tex}:{ec['line']}] Evidence ID '{ev_id}' not found in citations-evidence.json."
                    )
                    continue
                entry = evidence_map[ev_id]
                entry_key = entry.get("citekey")
                if expected_key and entry_key != expected_key:
                    errors.append(
                        f"[{rel_tex}:{ec['line']}] Evidence ID '{ev_id}' cites '{entry_key}', expected '{expected_key}'."
                    )

    # Check every cited key exists in references.bib and maps to a physical PDF
    ev_key_to_pdf: Dict[str, str] = {
        v.get("citekey"): v.get("pdf")
        for v in evidence_map.values()
        if isinstance(v, dict) and v.get("citekey") and v.get("pdf")
    }

    for key in sorted(cited_keys):
        if key not in bib_keys:
            errors.append(f"[{rel_doc}] Cited key '{key}' is missing from references.bib.")
        pdf_name = ev_key_to_pdf.get(key) or readme_catalog.get(key)
        if not pdf_name:
            errors.append(f"[{rel_doc}] Cited key '{key}' has no downloaded PDF mapped in articles/pdf/.")
        else:
            pdf_file = articles_pdf_dir / pdf_name
            if not pdf_file.is_file() or pdf_file.stat().st_size == 0:
                errors.append(f"[{rel_doc}] PDF file missing for '{key}': articles/pdf/{pdf_name}")

    # Check references.bib does not carry non-PDF entries
    for bkey in sorted(bib_keys):
        pdf_name = ev_key_to_pdf.get(bkey) or readme_catalog.get(bkey)
        if not pdf_name or not (articles_pdf_dir / pdf_name).is_file():
            errors.append(
                f"[{rel_doc}] BibTeX entry '{bkey}' in references.bib has no physical PDF in articles/pdf/."
            )
        elif bkey not in cited_keys:
            warnings.append(f"[{rel_doc}] BibTeX entry '{bkey}' is unused in .tex files.")

    # Verify each evidence entry in citations-evidence.json
    for ev_id, entry in sorted(evidence_map.items()):
        if not isinstance(entry, dict):
            errors.append(f"[{rel_doc}] Evidence entry '{ev_id}' must be a JSON object.")
            continue
        pdf_name = entry.get("pdf", "")
        page_num = entry.get("page")
        quote = entry.get("quote", "")
        citekey = entry.get("citekey", "")

        if not citekey:
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' missing 'citekey'.")
        if not pdf_name:
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' missing 'pdf'.")
            continue
        pdf_file = articles_pdf_dir / pdf_name
        if not pdf_file.is_file():
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' points to missing PDF: articles/pdf/{pdf_name}")
            continue
        if not isinstance(page_num, int) or page_num < 1:
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' has invalid 'page': {page_num!r}")
            continue
        if not isinstance(quote, str) or not quote.strip():
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' missing verbatim 'quote'.")
            continue

        if not fast:
            ok, detail = verify_quote_in_pdf(pdf_file, page_num, quote, pdf_cache)
            if not ok:
                errors.append(f"[{rel_doc}] Evidence '{ev_id}' ({citekey}): {detail}")

        if ev_id not in used_evidence_ids:
            warnings.append(f"[{rel_doc}] Evidence '{ev_id}' in citations-evidence.json is not referenced in .tex.")

    return {
        "document": str(rel_doc),
        "cited_keys_count": len(cited_keys),
        "evidence_cites_count": evidence_cite_count,
        "plain_cites_count": plain_cite_count,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate LaTeX citations against local PDFs and verbatim evidence.")
    parser.add_argument("--doc", help="Specific folder slug inside latex/ (e.g., proposal, article-review).")
    parser.add_argument("--fast", action="store_true", help="Skip PDF quote text extraction (fast static check).")
    parser.add_argument("--strict", action="store_true", help="Run full verification including PDF page & quote checks.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    latex_root = repo_root / "latex"
    articles_pdf_dir = repo_root / "articles" / "pdf"

    fast_mode = args.fast and not args.strict
    docs = discover_documents(latex_root, args.doc)

    if not docs:
        msg = f"No LaTeX documents found under {latex_root}" + (f"/{args.doc}" if args.doc else "")
        if args.json:
            print(json.dumps({"ok": True, "message": msg, "results": []}, indent=2))
        else:
            print(msg)
        return 0

    readme_catalog = load_readme_pdf_catalog(articles_pdf_dir)
    pdf_cache: Dict[Path, List[str]] = {}
    results = [
        validate_document(doc, repo_root, articles_pdf_dir, readme_catalog, fast_mode, pdf_cache)
        for doc in docs
    ]

    total_errors = sum(len(r["errors"]) for r in results)
    total_warnings = sum(len(r["warnings"]) for r in results)

    if args.json:
        print(
            json.dumps(
                {
                    "ok": total_errors == 0,
                    "mode": "fast" if fast_mode else "strict",
                    "total_errors": total_errors,
                    "total_warnings": total_warnings,
                    "results": results,
                },
                indent=2,
            )
        )
    else:
        mode_label = "FAST" if fast_mode else "STRICT"
        print(f"Citation Evidence Verification ({mode_label} mode)")
        for r in results:
            status = "PASS" if not r["errors"] else f"FAIL ({len(r['errors'])} errors)"
            print(
                f"\nDocument: {r['document']} -> {status} "
                f"[cited keys: {r['cited_keys_count']}, evidence cites: {r['evidence_cites_count']}, plain cites: {r['plain_cites_count']}]"
            )
            for err in r["errors"]:
                print(f"  ERROR: {err}")
            for warn in r["warnings"]:
                print(f"  WARN:  {warn}")
        print(f"\nSummary: {total_errors} error(s), {total_warnings} warning(s).")

    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
