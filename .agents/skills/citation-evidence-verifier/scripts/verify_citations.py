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
CHECKLIST_LINE_RE = re.compile(r"^-\s*\[[^\]]*\]")
ARTICLE_LIST_RE = re.compile(
    r"^-\s*\[(?P<checked>[ xX])\]\s*\*\*(?P<id>\d+)\.\s*(?P<title_line>.+?)\*\*\s*(?P<rest>.*)$"
)
PDF_TICK_RE = re.compile(r"`([^`]+\.pdf)`", flags=re.IGNORECASE)
PRIORITY_UTAMA_RE = re.compile(r"(?:—|-|\|)\s*Utama\b", flags=re.IGNORECASE)
PRIORITY_PENDUKUNG_RE = re.compile(r"(?:—|-|\|)\s*Pendukung\b", flags=re.IGNORECASE)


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


def load_article_list_catalog(corpus_dir: Path) -> dict:
    """Parse articles/proposal/article-list.md checklist entries with strict error tracking."""
    catalog_path = corpus_dir / "article-list.md"
    entries: Dict[str, dict] = {}
    duplicate_ids: List[str] = []
    duplicate_pdf_mappings: List[str] = []
    checked_without_pdf: List[str] = []
    unchecked_with_pdf: List[str] = []
    parse_errors: List[str] = []
    pdf_owner: Dict[str, str] = {}

    if not catalog_path.is_file():
        return {
            "exists": False,
            "entries": entries,
            "duplicate_ids": duplicate_ids,
            "duplicate_pdf_mappings": duplicate_pdf_mappings,
            "checked_without_pdf": checked_without_pdf,
            "unchecked_with_pdf": unchecked_with_pdf,
            "parse_errors": parse_errors,
        }

    for line_no, raw_line in enumerate(
        catalog_path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
    ):
        stripped = raw_line.strip()
        if not CHECKLIST_LINE_RE.match(stripped):
            continue

        m = ARTICLE_LIST_RE.match(stripped)
        if not m:
            parse_errors.append(f"Line {line_no}: malformed checklist entry cannot be parsed.")
            continue

        art_id = m.group("id")
        checked = m.group("checked").lower() == "x"
        rest = m.group("rest")
        pdf_matches = [pm.group(1).strip() for pm in PDF_TICK_RE.finditer(rest)]

        if PRIORITY_UTAMA_RE.search(rest):
            priority = "Utama"
        elif PRIORITY_PENDUKUNG_RE.search(rest):
            priority = "Pendukung"
        else:
            priority = "Unknown"
            parse_errors.append(f"Line {line_no} (ID {art_id}): unrecognized priority (expected Utama or Pendukung).")

        pdf_name: Optional[str] = None
        if len(pdf_matches) > 1:
            duplicate_pdf_mappings.append(f"ID {art_id}: multiple PDF filenames listed ({', '.join(pdf_matches)})")
            pdf_name = pdf_matches[0]
        elif len(pdf_matches) == 1:
            candidate = pdf_matches[0]
            if not candidate or Path(candidate).name != candidate:
                parse_errors.append(f"Line {line_no} (ID {art_id}): invalid PDF filename '{candidate}'.")
            else:
                pdf_name = candidate

        if art_id in entries:
            duplicate_ids.append(art_id)

        if checked:
            if not pdf_name:
                checked_without_pdf.append(art_id)
            else:
                if pdf_name in pdf_owner:
                    duplicate_pdf_mappings.append(
                        f"PDF '{pdf_name}' mapped to both ID {pdf_owner[pdf_name]} and ID {art_id}"
                    )
                else:
                    pdf_owner[pdf_name] = art_id
        else:
            if pdf_name:
                unchecked_with_pdf.append(art_id)

        entries[art_id] = {
            "id": art_id,
            "line": line_no,
            "checked": checked,
            "priority": priority,
            "title_line": m.group("title_line").strip(),
            "pdf": pdf_name,
        }

    return {
        "exists": True,
        "entries": entries,
        "duplicate_ids": sorted(set(duplicate_ids)),
        "duplicate_pdf_mappings": sorted(set(duplicate_pdf_mappings)),
        "checked_without_pdf": sorted(set(checked_without_pdf)),
        "unchecked_with_pdf": sorted(set(unchecked_with_pdf)),
        "parse_errors": parse_errors,
    }


def check_pdf_format(pdf_path: Path, full_parse: bool) -> Tuple[bool, str]:
    """Validate PDF header and (when pypdf is available and full_parse is True) page readability."""
    try:
        with pdf_path.open("rb") as fh:
            header = fh.read(5)
    except OSError as exc:
        return False, f"unreadable file ({exc})"

    if header != b"%PDF-":
        return False, "missing %PDF- header"

    if full_parse and PdfReader is not None:
        try:
            reader = PdfReader(str(pdf_path))
            if len(reader.pages) < 1:
                return False, "PDF contains 0 pages"
        except Exception as exc:
            return False, f"pypdf parse error ({exc})"

    return True, "ok"


def check_corpus_integrity(corpus_dir: Path, verify_pdf_format: bool = True) -> dict:
    """Fail-closed verification of catalog alignment and physical PDF validity inside corpus_dir."""
    errors: List[str] = []
    dir_exists = corpus_dir.is_dir()
    if not dir_exists:
        errors.append(f"Corpus directory does not exist: {corpus_dir}")

    parsed = load_article_list_catalog(corpus_dir) if dir_exists else {
        "exists": False,
        "entries": {},
        "duplicate_ids": [],
        "duplicate_pdf_mappings": [],
        "checked_without_pdf": [],
        "unchecked_with_pdf": [],
        "parse_errors": [],
    }
    catalog: Dict[str, dict] = parsed["entries"]

    if dir_exists and not parsed["exists"]:
        errors.append(f"Catalog file missing: {corpus_dir / 'article-list.md'}")
    elif parsed["exists"] and len(catalog) == 0:
        errors.append("Catalog article-list.md contains 0 valid article entries.")

    for err in parsed["parse_errors"]:
        errors.append(f"Catalog parse error: {err}")
    if parsed["duplicate_ids"]:
        errors.append(f"Duplicate article ID(s) in catalog: {', '.join(parsed['duplicate_ids'])}")
    if parsed["duplicate_pdf_mappings"]:
        errors.append(f"Duplicate PDF mapping(s) in catalog: {'; '.join(parsed['duplicate_pdf_mappings'])}")
    if parsed["checked_without_pdf"]:
        errors.append(f"Checked [x] catalog entries missing PDF filename: {', '.join(parsed['checked_without_pdf'])}")
    if parsed["unchecked_with_pdf"]:
        errors.append(f"Unchecked [ ] catalog entries unexpectedly list local PDF filename: {', '.join(parsed['unchecked_with_pdf'])}")

    disk_pdf_paths = sorted(f for f in corpus_dir.glob("*.pdf") if f.is_file()) if dir_exists else []
    disk_pdfs = [f.name for f in disk_pdf_paths]
    disk_set = set(disk_pdfs)

    checked_entries = [e for e in catalog.values() if e["checked"]]
    unchecked_entries = [e for e in catalog.values() if not e["checked"]]
    utama_entries = [e for e in catalog.values() if e["priority"] == "Utama"]
    pendukung_entries = [e for e in catalog.values() if e["priority"] == "Pendukung"]

    catalog_pdfs = {e["pdf"] for e in checked_entries if e.get("pdf")}
    missing_on_disk = sorted(p for p in catalog_pdfs if p not in disk_set)
    unlisted_on_disk = sorted(p for p in disk_set if p not in catalog_pdfs)
    empty_files = sorted(f.name for f in disk_pdf_paths if f.stat().st_size == 0)

    corrupt_pdfs: List[dict] = []
    if not verify_pdf_format:
        pdf_format_check = "skipped_fast_mode"
    elif PdfReader is not None:
        pdf_format_check = "pypdf_readable"
    else:
        pdf_format_check = "header_only"

    if verify_pdf_format:
        for pdf_path in disk_pdf_paths:
            if pdf_path.stat().st_size == 0:
                continue
            ok_fmt, reason = check_pdf_format(pdf_path, full_parse=(PdfReader is not None))
            if not ok_fmt:
                corrupt_pdfs.append({"file": pdf_path.name, "reason": reason})

    missing_utama_ids = sorted(e["id"] for e in unchecked_entries if e["priority"] == "Utama")
    missing_pendukung_ids = sorted(e["id"] for e in unchecked_entries if e["priority"] == "Pendukung")

    if missing_on_disk:
        errors.append(f"Catalog [x] PDF(s) missing on disk ({len(missing_on_disk)}): {', '.join(missing_on_disk[:5])}")
    if unlisted_on_disk:
        errors.append(f"Unlisted PDF(s) on disk not marked [x] in catalog ({len(unlisted_on_disk)}): {', '.join(unlisted_on_disk[:5])}")
    if empty_files:
        errors.append(f"Zero-byte empty PDF(s) on disk: {', '.join(empty_files)}")
    if corrupt_pdfs:
        sample = ", ".join(f"{c['file']} ({c['reason']})" for c in corrupt_pdfs[:5])
        errors.append(f"Unreadable/corrupt PDF(s) on disk ({len(corrupt_pdfs)}): {sample}")
    if missing_utama_ids:
        errors.append(f"Utama priority article(s) unavailable in catalog: {', '.join(missing_utama_ids)}")

    return {
        "ok": len(errors) == 0,
        "corpus_dir": str(corpus_dir),
        "catalog_present": parsed["exists"],
        "catalog_total": len(catalog),
        "catalog_checked": len(checked_entries),
        "catalog_unchecked": len(unchecked_entries),
        "utama_total": len(utama_entries),
        "utama_available": sum(1 for e in utama_entries if e["checked"]),
        "pendukung_total": len(pendukung_entries),
        "pendukung_available": sum(1 for e in pendukung_entries if e["checked"]),
        "disk_pdf_count": len(disk_pdfs),
        "pdf_format_check": pdf_format_check,
        "missing_on_disk": missing_on_disk,
        "unlisted_on_disk": unlisted_on_disk,
        "empty_files": empty_files,
        "corrupt_pdfs": corrupt_pdfs,
        "missing_utama_ids": missing_utama_ids,
        "missing_pendukung_ids": missing_pendukung_ids,
        "duplicate_ids": parsed["duplicate_ids"],
        "duplicate_pdf_mappings": parsed["duplicate_pdf_mappings"],
        "checked_without_pdf": parsed["checked_without_pdf"],
        "unchecked_with_pdf": parsed["unchecked_with_pdf"],
        "parse_errors": parsed["parse_errors"],
        "errors": errors,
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
    strict: bool,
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
            msg = f"[{rel_doc}] BibTeX entry '{bkey}' in references.bib is unused in .tex files."
            if strict:
                errors.append(f"{msg} Strict mode forbids uncited BibTeX entries.")
            else:
                warnings.append(msg)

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
    parser.add_argument("--fast", action="store_true", help="Skip PDF text extraction and treat unused BibTeX as warning.")
    parser.add_argument("--strict", action="store_true", help="Run full verification including PDF page/quote checks and error on unused BibTeX.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    latex_root = repo_root / "latex"
    corpus_dir = (repo_root / args.corpus_dir).resolve()
    corpus_rel_label = args.corpus_dir.strip("/")

    strict_mode = bool(args.strict)
    fast_mode = bool(args.fast) and not strict_mode
    mode_name = "strict" if strict_mode else ("fast" if fast_mode else "standard")

    if args.check_corpus:
        report = check_corpus_integrity(corpus_dir, verify_pdf_format=not fast_mode)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if report["ok"] else "FAIL"
            print(f"PDF Corpus Check ({corpus_rel_label}/) -> {status}")
            print(
                f"  Catalog entries: {report['catalog_total']} "
                f"(checked: {report['catalog_checked']}, unchecked: {report['catalog_unchecked']})"
            )
            print(
                f"  Priority breakdown: Utama {report['utama_available']}/{report['utama_total']}, "
                f"Pendukung {report['pendukung_available']}/{report['pendukung_total']}"
            )
            print(f"  Physical PDFs on disk: {report['disk_pdf_count']} (format check: {report['pdf_format_check']})")
            print(f"  Missing on disk: {report['missing_on_disk']}")
            print(f"  Unlisted on disk: {report['unlisted_on_disk']}")
            print(f"  Empty PDFs: {report['empty_files']}")
            print(f"  Corrupt PDFs: {report['corrupt_pdfs']}")
            print(f"  Missing Utama IDs: {report['missing_utama_ids']}")
            print(f"  Missing Pendukung IDs (allowed): {report['missing_pendukung_ids']}")
            for err in report["errors"]:
                print(f"  ERROR: {err}")
        return 0 if report["ok"] else 1

    docs, skipped_inactive = discover_documents(latex_root, args.doc, args.include_inactive)
    corpus_report = check_corpus_integrity(corpus_dir, verify_pdf_format=not fast_mode)
    corpus_errors = corpus_report["errors"]

    if not docs:
        if args.doc:
            not_found_err = f"Requested LaTeX document not found: latex/{args.doc}"
            payload = {
                "ok": False,
                "mode": mode_name,
                "status": "document_not_found",
                "message": not_found_err,
                "skipped_inactive": skipped_inactive,
                "corpus_pdf_count": corpus_report["disk_pdf_count"],
                "corpus": corpus_report,
                "document_errors": 1,
                "corpus_errors": len(corpus_errors),
                "total_errors": 1 + len(corpus_errors),
                "total_warnings": 0,
                "results": [],
            }
            if args.json:
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print(f"ERROR: {not_found_err}")
                for err in corpus_errors:
                    print(f"  CORPUS ERROR: {err}")
            return 1

        skipped_note = f" (scaffold nonaktif dilewati: {', '.join(skipped_inactive)})" if skipped_inactive else ""
        msg = f"Tidak ada naskah/sitasi aktif untuk divalidasi{skipped_note}."
        overall_ok = corpus_report["ok"]
        if args.json:
            print(
                json.dumps(
                    {
                        "ok": overall_ok,
                        "mode": mode_name,
                        "status": "no_active_documents",
                        "message": msg,
                        "skipped_inactive": skipped_inactive,
                        "corpus_pdf_count": corpus_report["disk_pdf_count"],
                        "corpus": corpus_report,
                        "document_errors": 0,
                        "corpus_errors": len(corpus_errors),
                        "total_errors": len(corpus_errors),
                        "total_warnings": 0,
                        "results": [],
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
        else:
            print(msg)
            corpus_status = "PASS" if corpus_report["ok"] else f"FAIL ({len(corpus_errors)} error)"
            print(
                f"Pemeriksaan korpus {corpus_rel_label}/: {corpus_status} "
                f"({corpus_report['disk_pdf_count']} PDF fisik, format check: {corpus_report['pdf_format_check']})."
            )
            for err in corpus_errors:
                print(f"  CORPUS ERROR: {err}")
        return 0 if overall_ok else 1

    pdf_cache: Dict[Path, List[str]] = {}
    results = [
        validate_document(doc, repo_root, corpus_dir, corpus_rel_label, strict_mode, fast_mode, pdf_cache)
        for doc in docs
    ]

    doc_errors = sum(len(r["errors"]) for r in results)
    total_warnings = sum(len(r["warnings"]) for r in results)
    total_errors = doc_errors + len(corpus_errors)
    overall_ok = (doc_errors == 0) and corpus_report["ok"]

    if args.json:
        print(
            json.dumps(
                {
                    "ok": overall_ok,
                    "mode": mode_name,
                    "status": "validated",
                    "skipped_inactive": skipped_inactive,
                    "corpus_pdf_count": corpus_report["disk_pdf_count"],
                    "corpus": corpus_report,
                    "document_errors": doc_errors,
                    "corpus_errors": len(corpus_errors),
                    "total_errors": total_errors,
                    "total_warnings": total_warnings,
                    "results": results,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(f"Citation Evidence Verification ({mode_name.upper()} mode, corpus: {corpus_rel_label}/)")
        corpus_status = "PASS" if corpus_report["ok"] else f"FAIL ({len(corpus_errors)} errors)"
        print(
            f"Corpus check: {corpus_status} "
            f"[PDFs: {corpus_report['disk_pdf_count']}, format check: {corpus_report['pdf_format_check']}]"
        )
        for err in corpus_errors:
            print(f"  CORPUS ERROR: {err}")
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
        print(f"\nSummary: {total_errors} error(s) ({doc_errors} document, {len(corpus_errors)} corpus), {total_warnings} warning(s).")

    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
