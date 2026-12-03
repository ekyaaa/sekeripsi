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
ARTICLE_LIST_RE = re.compile(
    r"^-\s*\[(?P<checked>[ xX])\]\s*\*\*(?P<id>\d{2})\.\s*(?P<title_line>.+?)\*\*\s*(?P<rest>.*)$"
)
PDF_TICK_RE = re.compile(r"`([^`]+\.pdf)`", flags=re.IGNORECASE)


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
    r"""Extract \citeev, \citetev, \citeclaim, plain \cite*, and \nocite occurrences."""
    raw = tex_path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_latex_comments(raw)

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

        elif cmd in {
            "cite",
            "citep",
            "citet",
            "parencite",
            "textcite",
            "autocite",
            "citeauthor",
            "citeyear",
            "citealp",
            "citealt",
        }:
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


def load_article_list_catalog(corpus_dir: Path) -> Dict[str, dict]:
    """Parse articles/proposal/article-list.md checklist entries keyed by 2-digit article ID."""
    catalog_path = corpus_dir / "article-list.md"
    entries: Dict[str, dict] = {}
    if not catalog_path.is_file():
        return entries

    for line in catalog_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = ARTICLE_LIST_RE.match(line.strip())
        if not m:
            continue
        art_id = m.group("id")
        checked = m.group("checked").lower() == "x"
        rest = m.group("rest")
        pdf_match = PDF_TICK_RE.search(rest)
        pdf_name = pdf_match.group(1).strip() if pdf_match else None
        priority = "Utama" if "Utama." in rest else ("Pendukung" if "Pendukung." in rest else "Unknown")
        entries[art_id] = {
            "id": art_id,
            "checked": checked,
            "priority": priority,
            "title_line": m.group("title_line").strip(),
            "pdf": pdf_name,
        }
    return entries


def check_corpus_integrity(corpus_dir: Path) -> dict:
    """Verify catalog alignment and physical PDF presence inside articles/proposal/."""
    catalog = load_article_list_catalog(corpus_dir)
    disk_pdfs = sorted(f.name for f in corpus_dir.glob("*.pdf") if f.is_file()) if corpus_dir.is_dir() else []
    disk_set = set(disk_pdfs)

    checked_entries = [e for e in catalog.values() if e["checked"]]
    unchecked_entries = [e for e in catalog.values() if not e["checked"]]
    catalog_pdfs = {e["pdf"] for e in checked_entries if e.get("pdf")}

    missing_on_disk = sorted(p for p in catalog_pdfs if p not in disk_set)
    unlisted_on_disk = sorted(p for p in disk_set if p not in catalog_pdfs) if catalog else []
    empty_files = sorted(f.name for f in corpus_dir.glob("*.pdf") if f.is_file() and f.stat().st_size == 0) if corpus_dir.is_dir() else []
    missing_utama = sorted(e["id"] for e in unchecked_entries if e["priority"] == "Utama")

    ok = corpus_dir.is_dir() and not missing_on_disk and not unlisted_on_disk and not empty_files
    return {
        "ok": ok,
        "corpus_dir": str(corpus_dir),
        "catalog_present": (corpus_dir / "article-list.md").is_file(),
        "catalog_total": len(catalog),
        "catalog_checked": len(checked_entries),
        "catalog_unchecked": len(unchecked_entries),
        "disk_pdf_count": len(disk_pdfs),
        "missing_on_disk": missing_on_disk,
        "unlisted_on_disk": unlisted_on_disk,
        "empty_files": empty_files,
        "missing_utama_ids": missing_utama,
    }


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
    """Verify page bounds and check whether quote appears on the claimed 1-based physical PDF page."""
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

    alnum_quote = re.sub(r"[^a-z0-9]+", " ", norm_quote).strip()
    alnum_page = re.sub(r"[^a-z0-9]+", " ", norm_page).strip()
    if alnum_quote and alnum_quote in alnum_page:
        return True, "normalized"

    compact_quote = re.sub(r"[^a-z0-9]+", "", norm_quote)
    compact_page = re.sub(r"[^a-z0-9]+", "", norm_page)
    if len(compact_quote) >= 24 and compact_quote in compact_page:
        return True, "compact"

    return False, f"Quote not found on page {page_num} of {pdf_path.name}"


def is_document_active(doc_dir: Path) -> bool:
    doc_json = doc_dir / "document.json"
    if not doc_json.is_file():
        return True
    try:
        manifest = json.loads(doc_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return True
    if manifest.get("active") is False:
        return False
    if str(manifest.get("status", "")).strip().lower() == "inactive":
        return False
    return True


def discover_documents(
    latex_root: Path, requested_doc: Optional[str], include_inactive: bool
) -> Tuple[List[Path], List[str]]:
    if requested_doc:
        target = latex_root / requested_doc
        return ([target], []) if target.is_dir() else ([], [])

    active_docs: List[Path] = []
    skipped_inactive: List[str] = []
    if not latex_root.is_dir():
        return active_docs, skipped_inactive

    for child in sorted(latex_root.iterdir()):
        if not child.is_dir():
            continue
        if not ((child / "main.tex").exists() or (child / "document.json").exists()):
            continue
        if not include_inactive and not is_document_active(child):
            skipped_inactive.append(child.name)
            continue
        active_docs.append(child)
    return active_docs, skipped_inactive


def validate_document(
    doc_dir: Path,
    repo_root: Path,
    corpus_dir: Path,
    corpus_rel_label: str,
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
                f"[{rel_tex}:{pc['line']}] Plain \\{pc['macro']}{{{','.join(pc['keys'])}}} has no PDF evidence ID; migrate to \\citeev, \\citetev, or \\citeclaim."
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

    ev_key_to_pdf: Dict[str, str] = {
        v.get("citekey"): v.get("pdf")
        for v in evidence_map.values()
        if isinstance(v, dict) and v.get("citekey") and v.get("pdf")
    }

    for key in sorted(cited_keys):
        if key not in bib_keys:
            errors.append(f"[{rel_doc}] Cited key '{key}' is missing from references.bib.")
        pdf_name = ev_key_to_pdf.get(key)
        if not pdf_name:
            errors.append(f"[{rel_doc}] Cited key '{key}' has no downloaded PDF mapped in {corpus_rel_label}/.")
        else:
            pdf_file = corpus_dir / pdf_name
            if not pdf_file.is_file() or pdf_file.stat().st_size == 0:
                errors.append(f"[{rel_doc}] PDF file missing for '{key}': {corpus_rel_label}/{pdf_name}")

    for bkey in sorted(bib_keys):
        pdf_name = ev_key_to_pdf.get(bkey)
        if not pdf_name or not (corpus_dir / pdf_name).is_file():
            errors.append(
                f"[{rel_doc}] BibTeX entry '{bkey}' in references.bib has no physical PDF mapped in {corpus_rel_label}/."
            )
        elif bkey not in cited_keys:
            warnings.append(f"[{rel_doc}] BibTeX entry '{bkey}' is unused in .tex files.")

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
        pdf_file = corpus_dir / pdf_name
        if not pdf_file.is_file():
            errors.append(f"[{rel_doc}] Evidence '{ev_id}' points to missing PDF: {corpus_rel_label}/{pdf_name}")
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
        "active": is_document_active(doc_dir),
        "cited_keys_count": len(cited_keys),
        "evidence_cites_count": evidence_cite_count,
        "plain_cites_count": plain_cite_count,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate LaTeX citations against local PDFs and verbatim evidence.")
    parser.add_argument("--doc", help="Specific folder slug inside latex/ (e.g., proposal).")
    parser.add_argument("--include-inactive", action="store_true", help="Also scan manifests marked inactive.")
    parser.add_argument("--check-corpus", action="store_true", help="Verify articles/proposal/ catalog & PDF alignment.")
    parser.add_argument("--corpus-dir", default="articles/proposal", help="Relative path to protected PDF corpus.")
    parser.add_argument("--fast", action="store_true", help="Skip PDF quote text extraction (fast static check).")
    parser.add_argument("--strict", action="store_true", help="Run full verification including PDF page & quote checks.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    latex_root = repo_root / "latex"
    corpus_dir = (repo_root / args.corpus_dir).resolve()
    corpus_rel_label = args.corpus_dir.strip("/")

    if args.check_corpus:
        report = check_corpus_integrity(corpus_dir)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if report["ok"] else "FAIL"
            print(f"PDF Corpus Check ({corpus_rel_label}/) -> {status}")
            print(
                f"  Catalog entries: {report['catalog_total']} "
                f"(checked: {report['catalog_checked']}, unchecked: {report['catalog_unchecked']})"
            )
            print(f"  Physical PDFs on disk: {report['disk_pdf_count']}")
            print(f"  Missing on disk: {report['missing_on_disk']}")
            print(f"  Unlisted on disk: {report['unlisted_on_disk']}")
            print(f"  Empty PDFs: {report['empty_files']}")
            print(f"  Missing Utama IDs: {report['missing_utama_ids']}")
        return 0 if report["ok"] else 1

    fast_mode = args.fast and not args.strict
    docs, skipped_inactive = discover_documents(latex_root, args.doc, args.include_inactive)

    if not docs:
        corpus_report = check_corpus_integrity(corpus_dir)
        skipped_note = f" (scaffold nonaktif dilewati: {', '.join(skipped_inactive)})" if skipped_inactive else ""
        msg = f"Tidak ada naskah/sitasi aktif untuk divalidasi{skipped_note}."
        if args.json:
            print(
                json.dumps(
                    {
                        "ok": True,
                        "status": "no_active_documents",
                        "message": msg,
                        "skipped_inactive": skipped_inactive,
                        "corpus_pdf_count": corpus_report["disk_pdf_count"],
                        "total_errors": 0,
                        "total_warnings": 0,
                        "results": [],
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            print(msg)
            print(f"Korpus PDF terdeteksi di {corpus_rel_label}/: {corpus_report['disk_pdf_count']} berkas.")
        return 0

    pdf_cache: Dict[Path, List[str]] = {}
    results = [
        validate_document(doc, repo_root, corpus_dir, corpus_rel_label, fast_mode, pdf_cache)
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
                    "skipped_inactive": skipped_inactive,
                    "total_errors": total_errors,
                    "total_warnings": total_warnings,
                    "results": results,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        mode_label = "FAST" if fast_mode else "STRICT"
        print(f"Citation Evidence Verification ({mode_label} mode, corpus: {corpus_rel_label}/)")
        if skipped_inactive:
            print(f"Skipped inactive scaffold(s): {', '.join(skipped_inactive)}")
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
