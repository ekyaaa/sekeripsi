#!/usr/bin/env python3
"""Deterministic LaTeX-to-JSON multi-document parser for the interactive web preview."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


INPUT_RE = re.compile(r"\\input\s*\{([^}]+)\}")
BIB_BLOCK_RE = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)
HEADING_RE = re.compile(r"^\\(section|subsection|subsubsection)(\*)?\s*\{(.+)\}\s*$")


def strip_comments(text: str) -> str:
    lines: List[str] = []
    for line in text.splitlines():
        out: List[str] = []
        i = 0
        while i < len(line):
            if line[i] == "\\" and i + 1 < len(line):
                out.append(line[i : i + 2])
                i += 2
                continue
            if line[i] == "%":
                break
            out.append(line[i])
            i += 1
        lines.append("".join(out))
    return "\n".join(lines)


def read_balanced(text: str, pos: int, open_ch: str = "{", close_ch: str = "}") -> Optional[Tuple[str, int]]:
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != open_ch:
        return None
    depth = 0
    start = pos + 1
    i = pos
    while i < n:
        if text[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if text[i] == open_ch:
            depth += 1
        elif text[i] == close_ch:
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return None


def expand_inputs(tex_path: Path, base_dir: Path, seen: Optional[set] = None) -> str:
    if seen is None:
        seen = set()
    resolved = tex_path.resolve()
    if resolved in seen or not resolved.exists():
        return ""
    seen.add(resolved)
    raw_text = resolved.read_text(encoding="utf-8", errors="replace")
    raw_text = re.sub(r"% WEB_SKIP_START.*?% WEB_SKIP_END", "", raw_text, flags=re.DOTALL)
    content = strip_comments(raw_text)

    def repl(match: re.Match) -> str:
        rel = match.group(1).strip()
        if not rel.endswith(".tex"):
            rel += ".tex"
        target = base_dir / rel
        if target.parent.name == "config":
            return ""
        return expand_inputs(target, base_dir, seen)

    return INPUT_RE.sub(repl, content)


def clean_bibtex_value(val: str) -> str:
    """Clean common LaTeX accents and braces from BibTeX strings for display."""
    replacements = [
        (r"{\c{S}}", "Ş"),
        (r"{\c{s}}", "ş"),
        (r"{\'a}", "á"),
        (r"{\'e}", "é"),
        (r"{\~a}", "ã"),
        (r"{\"a}", "ä"),
        (r"{\"A}", "Ä"),
        (r"{\"o}", "ö"),
        (r"{\"O}", "Ö"),
        (r"{\"u}", "ü"),
        (r"{\"U}", "Ü"),
        (r'\"a', "ä"),
        (r'\"o', "ö"),
        (r'\"u', "ü"),
        (r"\&", "&"),
        ("--", "-"),
    ]
    for src, dst in replacements:
        val = val.replace(src, dst)
    val = val.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", val).strip()


def parse_bibtex(bib_path: Path) -> Dict[str, dict]:
    """Parse BibTeX entries into structured metadata objects."""
    if not bib_path.exists():
        return {}
    text = bib_path.read_text(encoding="utf-8", errors="replace")
    entries: Dict[str, dict] = {}
    pos = 0
    while True:
        m = BIB_BLOCK_RE.search(text, pos)
        if not m:
            break
        entry_type = m.group(1).lower()
        key = m.group(2).strip()
        brace_start = text.find("{", m.start())
        balanced = read_balanced(text, brace_start)
        if not balanced:
            break
        body, next_pos = balanced
        comma_idx = body.find(",")
        fields_str = body[comma_idx + 1 :] if comma_idx != -1 else ""
        fields: Dict[str, str] = {"key": key, "type": entry_type}

        field_re = re.compile(r"([a-zA-Z0-9_-]+)\s*=\s*")
        fpos = 0
        while True:
            fm = field_re.search(fields_str, fpos)
            if not fm:
                break
            fname = fm.group(1).lower()
            vpos = fm.end()
            while vpos < len(fields_str) and fields_str[vpos].isspace():
                vpos += 1
            if vpos >= len(fields_str):
                break
            if fields_str[vpos] == "{":
                val_pair = read_balanced(fields_str, vpos)
                if not val_pair:
                    break
                raw_val, fpos = val_pair
            elif fields_str[vpos] == '"':
                end_q = fields_str.find('"', vpos + 1)
                raw_val = fields_str[vpos + 1 : end_q] if end_q != -1 else ""
                fpos = end_q + 1 if end_q != -1 else len(fields_str)
            else:
                end_c = fields_str.find(",", vpos)
                raw_val = fields_str[vpos:end_c] if end_c != -1 else fields_str[vpos:]
                fpos = end_c + 1 if end_c != -1 else len(fields_str)
            fields[fname] = clean_bibtex_value(raw_val)

        entries[key] = fields
        pos = next_pos
    return entries


def extract_document_body(full_tex: str) -> str:
    start = full_tex.find(r"\begin{document}")
    end = full_tex.rfind(r"\end{document}")
    body = full_tex[start + len(r"\begin{document}") : end] if start != -1 and end != -1 else full_tex
    body = re.sub(r"\\begin\{titlepage\}.*?\\end\{titlepage\}", "", body, flags=re.DOTALL)
    body = re.sub(r"% WEB_SKIP_START.*?% WEB_SKIP_END", "", body, flags=re.DOTALL)
    body = re.sub(r"\\ifhasactivecitations.*?\\fi", "", body, flags=re.DOTALL)
    for directive in [
        r"\\cleardoublepage",
        r"\\newpage",
        r"\\clearpage",
        r"\{\\singlespacing\\tableofcontents\}",
        r"\{\\singlespacing\\listoffigures\}",
        r"\{\\singlespacing\\listoftables\}",
        r"\\tableofcontents",
        r"\\listoffigures",
        r"\\listoftables",
        r"\\phantomsection",
        r"\\newgeometry\{[^}]*\}",
        r"\\restoregeometry",
        r"\\begingroup",
        r"\\endgroup",
        r"\\singlespacing",
        r"\\doublespacing",
        r"\\small\b",
        r"\\footnotesize\b",
        r"\\renewcommand\{\\arraystretch\}\{[^}]*\}",
        r"\\printbibliography(?:\[[^\]]*\])?",
        r"\\thispagestyle\{[^}]*\}",
        r"\\pagestyle\{[^}]*\}",
        r"\\pagenumbering\{[^}]*\}",
        r"\\setcounter\{[^}]*\}\{[^}]*\}",
        r"\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}",
        r"\\bibliographystyle\{[^}]*\}",
        r"\\bibliography\{[^}]*\}",
        r"\\vspace\*?\{[^}]*\}",
    ]:
        body = re.sub(directive, "", body)
    return body.strip()


def format_harvard_authors(raw_author: str) -> Tuple[str, str, str]:
    """Return (short_in_text, narrative_author, harvard_bib_authors) from BibTeX author field."""
    if not raw_author:
        return ("Anon.", "Anon.", "Anon.")
    parts = [p.strip() for p in re.split(r"\s+and\s+", raw_author) if p.strip()]
    surnames: List[str] = []
    bib_formatted: List[str] = []

    for person in parts:
        if "," in person:
            last, first = [x.strip() for x in person.split(",", 1)]
        else:
            tokens = person.split()
            last = tokens[-1] if tokens else person
            first = " ".join(tokens[:-1])
        surnames.append(last)
        initials = " ".join(f"{t[0]}." for t in re.split(r"[\s.-]+", first) if t)
        bib_formatted.append(f"{last}, {initials}".strip().rstrip(","))

    if len(surnames) == 1:
        short_author = surnames[0]
    elif len(surnames) == 2:
        short_author = f"{surnames[0]} & {surnames[1]}"
    else:
        short_author = f"{surnames[0]} et al."

    if len(bib_formatted) == 1:
        bib_str = bib_formatted[0]
    elif len(bib_formatted) == 2:
        bib_str = f"{bib_formatted[0]} & {bib_formatted[1]}"
    else:
        bib_str = ", ".join(bib_formatted[:-1]) + f", & {bib_formatted[-1]}"

    return (short_author, short_author, bib_str)


def tokenize_inline(text: str, cite_order: List[str], label_map: Dict[str, str]) -> List[dict]:
    r"""Convert inline LaTeX text into structured nodes preserving \citeev, \citetev, \citeclaim, math, refs, and formatting."""
    nodes: List[dict] = []
    token_re = re.compile(r"(\\(?:citeev|citetev|citeclaim|textit|textbf|texttt|emph|ref)\b|\$[^$]+\$)")
    pos = 0

    def push_text(chunk: str) -> None:
        chunk = (
            chunk.replace("~", " ")
            .replace(r"\%", "%")
            .replace(r"\&", "&")
            .replace(r"\_", "_")
            .replace(r"\#", "#")
        )
        chunk = re.sub(r"\s+", " ", chunk)
        if chunk:
            nodes.append({"type": "text", "value": chunk})

    while pos < len(text):
        m = token_re.search(text, pos)
        if not m:
            push_text(text[pos:])
            break
        if m.start() > pos:
            push_text(text[pos : m.start()])

        tok = m.group(1)
        if tok.startswith("$") and tok.endswith("$"):
            nodes.append({"type": "math_inline", "value": tok[1:-1]})
            pos = m.end()
            continue

        cmd = tok[1:]
        if cmd in {"citeev", "citetev"}:
            g1 = read_balanced(text, m.end())
            g2 = read_balanced(text, g1[1]) if g1 else None
            if g1 and g2:
                keys = [k.strip() for k in g1[0].split(",") if k.strip()]
                ev_ids = [e.strip() for e in g2[0].split(",") if e.strip()]
                for k in keys:
                    if k not in cite_order:
                        cite_order.append(k)
                node_type = "narrative_citation" if cmd == "citetev" else "citation"
                nodes.append({"type": node_type, "keys": keys, "evidenceIds": ev_ids})
                pos = g2[1]
                continue

        elif cmd == "citeclaim":
            g1 = read_balanced(text, m.end())
            g2 = read_balanced(text, g1[1]) if g1 else None
            g3 = read_balanced(text, g2[1]) if g2 else None
            if g1 and g2 and g3:
                keys = [k.strip() for k in g2[0].split(",") if k.strip()]
                ev_ids = [e.strip() for e in g3[0].split(",") if e.strip()]
                for k in keys:
                    if k not in cite_order:
                        cite_order.append(k)
                nodes.append(
                    {
                        "type": "claim_citation",
                        "children": tokenize_inline(g1[0], cite_order, label_map),
                        "keys": keys,
                        "evidenceIds": ev_ids,
                    }
                )
                pos = g3[1]
                continue

        elif cmd == "ref":
            g1 = read_balanced(text, m.end())
            if g1:
                lbl = g1[0].strip()
                resolved = label_map.get(lbl, lbl)
                nodes.append({"type": "ref", "label": lbl, "value": resolved})
                pos = g1[1]
                continue

        elif cmd in {"textit", "emph", "textbf", "texttt"}:
            g1 = read_balanced(text, m.end())
            if g1:
                style = "italic" if cmd in {"textit", "emph"} else ("bold" if cmd == "textbf" else "code")
                nodes.append({"type": style, "children": tokenize_inline(g1[0], cite_order, label_map)})
                pos = g1[1]
                continue

        push_text(tok)
        pos = m.end()

    return nodes


def split_latex_row_cells(row: str) -> List[str]:
    """Split a LaTeX table row on unescaped & outside braces."""
    cells: List[str] = []
    buf: List[str] = []
    depth = 0
    i = 0
    while i < len(row):
        ch = row[i]
        if ch == "\\" and i + 1 < len(row):
            buf.append(row[i : i + 2])
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        elif ch == "&" and depth == 0:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    if buf or cells:
        cells.append("".join(buf).strip())
    return cells


def parse_latex_table(
    raw_table: str,
    table_num: int,
    cite_order: List[str],
    label_map: Dict[str, str],
) -> dict:
    caption_match = re.search(r"\\caption\s*\{", raw_table)
    caption_nodes: List[dict] = []
    if caption_match:
        cap = read_balanced(raw_table, caption_match.end() - 1)
        if cap:
            caption_nodes = tokenize_inline(cap[0].strip(), cite_order, label_map)

    label_match = re.search(r"\\label\s*\{([^}]+)\}", raw_table)
    label = label_match.group(1).strip() if label_match else f"table-{table_num}"

    # Extract content inside tabular / tabularx / longtable
    inner = raw_table
    tab_env = ""
    tab_match = re.search(r"\\begin\{(tabularx|tabular|longtable)\}", raw_table)
    if tab_match:
        tab_env = tab_match.group(1)
        pos = tab_match.end()
        # tabularx has {width}{colspec}; tabular and longtable have {colspec}
        skip_groups = 2 if tab_env == "tabularx" else 1
        for _ in range(skip_groups):
            grp = read_balanced(raw_table, pos)
            if grp:
                pos = grp[1]
        end_m = re.search(rf"\\end\{{{tab_env}\}}", raw_table[pos:])
        inner = raw_table[pos : pos + end_m.start()] if end_m else raw_table[pos:]

    headers: List[List[dict]] = []
    rows: List[List[List[dict]]] = []

    header_part = ""
    body_part = inner
    if tab_env == "longtable" and r"\endfirsthead" in inner:
        first_head_idx = inner.find(r"\endfirsthead")
        raw_head = inner[:first_head_idx]
        # Remove \caption{...} and \label{...} line inside longtable header
        raw_head = re.sub(r"\\caption\s*\{[^}]*\}", "", raw_head)
        raw_head = re.sub(r"\\label\s*\{[^}]*\}", "", raw_head)
        raw_head = raw_head.replace(r"\hline", "").strip()
        head_rows = [r.strip() for r in re.split(r"\\\\", raw_head) if r.strip()]
        header_part = head_rows[-1] if head_rows else ""

        for marker in (r"\endlastfoot", r"\endfoot", r"\endhead"):
            m_idx = inner.find(marker)
            if m_idx != -1:
                body_part = inner[m_idx + len(marker) :]
                break
    else:
        mid_idx = inner.find(r"\midrule")
        top_idx = inner.find(r"\toprule")
        bot_idx = inner.find(r"\bottomrule")
        if mid_idx != -1:
            header_start = top_idx + len(r"\toprule") if top_idx != -1 else 0
            header_part = inner[header_start:mid_idx]
            body_end = bot_idx if bot_idx != -1 else len(inner)
            body_part = inner[mid_idx + len(r"\midrule") : body_end]

    if header_part.strip():
        h_clean = header_part.replace(r"\addlinespace", "").replace(r"\hline", "").strip()
        h_row = re.split(r"\\\\", h_clean)[0].strip()
        if h_row:
            headers = [
                tokenize_inline(cell, cite_order, label_map)
                for cell in split_latex_row_cells(h_row)
            ]

    b_clean = body_part.replace(r"\addlinespace", "").replace(r"\hline", "")
    parsed_rows: List[List[List[dict]]] = []
    for raw_row in re.split(r"\\\\", b_clean):
        cleaned = " ".join(raw_row.split()).strip()
        if not cleaned:
            continue
        if cleaned.startswith("\\") and not cleaned.startswith(
            (r"\textbf", r"\textit", r"\emph", r"\citeev", r"\citetev", r"\citeclaim")
        ):
            continue
        cells = split_latex_row_cells(cleaned)
        if cells and any(c.strip() for c in cells):
            parsed_rows.append([tokenize_inline(cell, cite_order, label_map) for cell in cells])

    if not headers and parsed_rows:
        headers = parsed_rows[0]
        rows = parsed_rows[1:]
    else:
        rows = parsed_rows

    return {
        "type": "table",
        "id": label,
        "number": table_num,
        "caption": caption_nodes,
        "headers": headers,
        "rows": rows,
    }


def slugify(text: str) -> str:
    plain = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", text)
    plain = re.sub(r"[^a-zA-Z0-9]+", "-", plain.lower()).strip("-")
    return plain or "section"


def collect_labels(body: str, chapter_numbered: bool = False) -> Dict[str, str]:
    """First pass to map \\label{...} to table/figure numbers for \\ref resolution."""
    label_map: Dict[str, str] = {}
    sec_num = 0
    table_count = 0
    fig_count = 0
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        hm = HEADING_RE.match(s)
        if hm and hm.group(1) == "section" and not hm.group(2):
            sec_num += 1
            if chapter_numbered:
                table_count = 0
                fig_count = 0
        elif s.startswith(r"\begin{table}") or s.startswith(r"\begin{longtable}"):
            table_count += 1
            env_name = "longtable" if "longtable" in s else "table"
            end_tag = f"\\end{{{env_name}}}"
            chunk = [lines[i]]
            i += 1
            while i < len(lines):
                chunk.append(lines[i])
                if end_tag in lines[i]:
                    break
                i += 1
            lm = re.search(r"\\label\s*\{([^}]+)\}", "\n".join(chunk))
            if lm:
                num_str = f"{sec_num}.{table_count}" if chapter_numbered and sec_num > 0 else str(table_count)
                label_map[lm.group(1).strip()] = num_str
        elif s.startswith(r"\begin{figure}"):
            fig_count += 1
            chunk = [lines[i]]
            i += 1
            while i < len(lines):
                chunk.append(lines[i])
                if r"\end{figure}" in lines[i]:
                    break
                i += 1
            lm = re.search(r"\\label\s*\{([^}]+)\}", "\n".join(chunk))
            if lm:
                num_str = f"{sec_num}.{fig_count}" if chapter_numbered and sec_num > 0 else str(fig_count)
                label_map[lm.group(1).strip()] = num_str
        i += 1
    return label_map


def parse_latex_figure(
    raw_fig: str,
    fig_number: str,
    cite_order: List[str],
    label_map: Dict[str, str],
) -> dict:
    caption_nodes: List[dict] = []
    cap_m = re.search(r"\\caption\s*\{", raw_fig)
    if cap_m:
        cap = read_balanced(raw_fig, cap_m.end() - 1)
        if cap:
            caption_nodes = tokenize_inline(cap[0].strip(), cite_order, label_map)
    label_m = re.search(r"\\label\s*\{([^}]+)\}", raw_fig)
    label = label_m.group(1).strip() if label_m else f"fig-{fig_number}"
    placeholder_text = ""
    ph_m = re.search(r"\\placeholderfigure\s*\{", raw_fig)
    if ph_m:
        ph = read_balanced(raw_fig, ph_m.end() - 1)
        if ph:
            placeholder_text = ph[0].strip()
    return {
        "type": "figure",
        "id": label,
        "number": fig_number,
        "placeholderText": placeholder_text,
        "caption": caption_nodes,
    }


def parse_blocks(body: str, cite_order: List[str], chapter_numbered: bool = False) -> Tuple[List[dict], List[dict]]:
    """Parse LaTeX body into structured block nodes and TOC entries."""
    label_map = collect_labels(body, chapter_numbered=chapter_numbered)
    blocks: List[dict] = []
    toc: List[dict] = []
    lines = body.splitlines()
    i = 0
    para_buf: List[str] = []

    sec_num = 0
    sub_num = 0
    subsub_num = 0
    table_num = 0
    fig_num = 0

    def flush_para() -> None:
        if para_buf:
            text = " ".join(part.strip() for part in para_buf if part.strip()).strip()
            para_buf.clear()
            if text:
                blocks.append({"type": "paragraph", "children": tokenize_inline(text, cite_order, label_map)})

    while i < len(lines):
        raw_line = lines[i].strip()
        if not raw_line:
            flush_para()
            i += 1
            continue

        if raw_line.startswith(r"\label{"):
            i += 1
            continue

        hm = HEADING_RE.match(raw_line)
        if hm:
            flush_para()
            cmd = hm.group(1)
            unnumbered = bool(hm.group(2))
            title_raw = hm.group(3).strip()
            level_map = {"section": 1, "subsection": 2, "subsubsection": 3}
            level = level_map[cmd]

            number_str = ""
            if not unnumbered:
                if level == 1:
                    sec_num += 1
                    sub_num = 0
                    subsub_num = 0
                    if chapter_numbered:
                        table_num = 0
                        fig_num = 0
                    number_str = "" if title_raw.upper().startswith("BAB ") else str(sec_num)
                elif level == 2:
                    sub_num += 1
                    subsub_num = 0
                    number_str = f"{sec_num}.{sub_num}"
                else:
                    subsub_num += 1
                    number_str = f"{sec_num}.{sub_num}.{subsub_num}"

            # Check if next line has \label{...}
            heading_id = slugify(title_raw)
            if i + 1 < len(lines):
                lm = re.match(r"^\\label\{([^}]+)\}\s*$", lines[i + 1].strip())
                if lm:
                    heading_id = slugify(lm.group(1))
                    i += 1

            children = tokenize_inline(title_raw, cite_order, label_map)
            plain_title = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", title_raw)
            blocks.append(
                {
                    "type": "heading",
                    "id": heading_id,
                    "level": level,
                    "number": number_str,
                    "unnumbered": unnumbered,
                    "children": children,
                }
            )
            if level <= 3:
                toc.append(
                    {
                        "id": heading_id,
                        "level": level,
                        "number": number_str,
                        "title": plain_title,
                    }
                )
            i += 1
            continue

        if raw_line.startswith(r"\begin{quote}"):
            flush_para()
            q_lines: List[str] = []
            i += 1
            while i < len(lines) and r"\end{quote}" not in lines[i]:
                if lines[i].strip():
                    q_lines.append(lines[i].strip())
                i += 1
            q_text = " ".join(q_lines).strip()
            if q_text:
                blocks.append({"type": "blockquote", "children": tokenize_inline(q_text, cite_order, label_map)})
            i += 1
            continue

        if raw_line.startswith(r"\begin{itemize}") or raw_line.startswith(r"\begin{enumerate}"):
            flush_para()
            ordered = raw_line.startswith(r"\begin{enumerate}")
            end_tag = r"\end{enumerate}" if ordered else r"\end{itemize}"
            items: List[str] = []
            cur_item: List[str] = []
            i += 1
            while i < len(lines) and end_tag not in lines[i]:
                s = lines[i].strip()
                if s.startswith(r"\item"):
                    if cur_item:
                        items.append(" ".join(cur_item).strip())
                        cur_item = []
                    cur_item.append(s[len(r"\item") :].strip())
                elif s:
                    cur_item.append(s)
                i += 1
            if cur_item:
                items.append(" ".join(cur_item).strip())
            blocks.append(
                {
                    "type": "list",
                    "ordered": ordered,
                    "items": [tokenize_inline(it, cite_order, label_map) for it in items],
                }
            )
            i += 1
            continue

        if raw_line.startswith(r"\begin{figure}"):
            flush_para()
            fig_num += 1
            fig_lines = [lines[i]]
            i += 1
            while i < len(lines):
                fig_lines.append(lines[i])
                if r"\end{figure}" in lines[i]:
                    break
                i += 1
            fig_label_num = f"{sec_num}.{fig_num}" if chapter_numbered and sec_num > 0 else str(fig_num)
            blocks.append(parse_latex_figure("\n".join(fig_lines), fig_label_num, cite_order, label_map))
            i += 1
            continue

        if raw_line.startswith(r"\begin{table}") or raw_line.startswith(r"\begin{longtable}"):
            flush_para()
            table_num += 1
            env_name = "longtable" if "longtable" in raw_line else "table"
            end_tag = f"\\end{{{env_name}}}"
            tbl_lines = [lines[i]]
            i += 1
            while i < len(lines):
                tbl_lines.append(lines[i])
                if end_tag in lines[i]:
                    break
                i += 1
            tbl_parsed = parse_latex_table("\n".join(tbl_lines), table_num, cite_order, label_map)
            if chapter_numbered and sec_num > 0:
                tbl_parsed["number"] = f"{sec_num}.{table_num}"
            blocks.append(tbl_parsed)
            i += 1
            continue

        para_buf.append(raw_line)
        i += 1

    flush_para()
    return blocks, toc


def strip_latex_inline_wrappers(text: str) -> str:
    """Strip simple formatting commands like \\underline{...} or \\textit{...} to plain text."""
    prev = None
    cur = text
    while prev != cur:
        prev = cur
        cur = re.sub(r"\\(?:underline|textit|textbf|emph|texttt)\{([^{}]*)\}", r"\1", cur)
    return re.sub(r"\s+", " ", cur).strip()


def validate_manifest_consistency(manifest: dict, raw_entry_tex: str, slug: str) -> List[str]:
    """Verify key manifest fields do not silently drift from main.tex titlepage."""
    errors: List[str] = []
    for req in ("slug", "title", "entry"):
        if not manifest.get(req):
            errors.append(f"[{slug}] document.json missing required field '{req}'.")

    tp_m = re.search(r"\\begin\{titlepage\}(.*?)\\end\{titlepage\}", raw_entry_tex, flags=re.DOTALL)
    if not tp_m:
        return errors

    tp_plain = strip_latex_inline_wrappers(strip_comments(tp_m.group(1)))
    tp_norm = re.sub(r"\s+", " ", tp_plain).lower()

    title = str(manifest.get("title", "")).strip()
    if title and re.sub(r"\s+", " ", title).lower() not in tp_norm:
        errors.append(
            f"[{slug}] Metadata drift: document.json 'title' does not match main.tex titlepage."
        )

    author = str(manifest.get("author", "")).strip()
    if author and author.lower() not in tp_norm:
        errors.append(
            f"[{slug}] Metadata drift: document.json 'author' ('{author}') not found in main.tex titlepage."
        )

    nim = str(manifest.get("nim", "")).strip()
    if nim and nim not in tp_plain:
        errors.append(
            f"[{slug}] Metadata drift: document.json 'nim' ('{nim}') not found in main.tex titlepage."
        )

    year = manifest.get("year")
    if year is not None and str(year) not in tp_plain:
        errors.append(
            f"[{slug}] Metadata drift: document.json 'year' ('{year}') not found in main.tex titlepage."
        )

    return errors


def collect_citation_queues_from_blocks(blocks: List[dict]) -> Dict[str, List[str]]:
    """Collect ordered evidence ID queues per citekey from parsed manuscript blocks."""
    queues: Dict[str, List[str]] = {}

    def walk_nodes(nodes: List[dict]) -> None:
        for node in nodes:
            ntype = node.get("type")
            if ntype in {"citation", "narrative_citation", "claim_citation"}:
                keys = node.get("keys") or []
                ev_ids = node.get("evidenceIds") or []
                for idx, key in enumerate(keys):
                    ev_id = ev_ids[idx] if idx < len(ev_ids) else ""
                    if key and ev_id:
                        queues.setdefault(key, []).append(ev_id)
                if ntype == "claim_citation":
                    walk_nodes(node.get("children") or [])
            elif "children" in node:
                walk_nodes(node.get("children") or [])

    for blk in blocks:
        btype = blk.get("type")
        if btype in {"heading", "paragraph", "blockquote"}:
            walk_nodes(blk.get("children") or [])
        elif btype == "list":
            for item in blk.get("items") or []:
                walk_nodes(item)
        elif btype == "figure":
            walk_nodes(blk.get("caption") or [])
        elif btype == "table":
            walk_nodes(blk.get("caption") or [])
            for cell in blk.get("headers") or []:
                walk_nodes(cell)
            for row in blk.get("rows") or []:
                for cell in row:
                    walk_nodes(cell)
    return queues


def extract_pdf_overlay(
    compiled_dir: Path,
    compiled_pdf: Path,
    blocks: List[dict],
    toc: List[dict],
    evidences: Dict[str, dict],
) -> Optional[dict]:
    """Extract exact citation hotspots, internal links, bib anchors, and TOC physical pages from compiled LaTeX PDF."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None

    try:
        reader = PdfReader(str(compiled_pdf))
    except Exception:
        return None

    total_pages = len(reader.pages)
    if total_pages == 0:
        return None

    named_dests = reader.named_destinations or {}

    def resolve_dest(dest_name: str) -> Optional[Tuple[int, Optional[float]]]:
        dest = named_dests.get(dest_name)
        if dest is None:
            return None
        try:
            page_idx = reader.get_destination_page_number(dest)
            if page_idx is None or page_idx < 0 or page_idx >= total_pages:
                return None
            page_h = float(reader.pages[page_idx].mediabox.height) or 841.89
            top_val = getattr(dest, "top", None)
            top_ratio: Optional[float] = None
            if top_val is not None:
                top_ratio = max(0.0, min(1.0, (page_h - float(top_val)) / page_h))
            return (page_idx + 1, round(top_ratio, 4) if top_ratio is not None else None)
        except Exception:
            return None

    # Per-citekey evidence queues preserve exact citation-to-evidence mapping even when biblatex-apa sorts multi-citations alphabetically
    ev_queues = collect_citation_queues_from_blocks(blocks)
    fallback_ev_by_key: Dict[str, List[str]] = {}
    for ev_id, ev in evidences.items():
        if isinstance(ev, dict) and ev.get("citekey"):
            fallback_ev_by_key.setdefault(ev["citekey"], []).append(ev_id)

    citations: List[dict] = []
    internal_links: List[dict] = []

    for page_idx, page in enumerate(reader.pages):
        page_num = page_idx + 1
        page_w = float(page.mediabox.width) or 595.28
        page_h = float(page.mediabox.height) or 841.89
        raw_annots = page.get("/Annots")
        if not raw_annots:
            continue
        try:
            annots = raw_annots.get_object()
        except Exception:
            continue

        for raw_a in annots:
            try:
                obj = raw_a.get_object()
                if obj.get("/Subtype") != "/Link":
                    continue
                act = obj.get("/A")
                if not act:
                    continue
                act_obj = act.get_object()
                if act_obj.get("/S") != "/GoTo":
                    continue
                dest_name = act_obj.get("/D")
                if not isinstance(dest_name, str):
                    continue
                rect = obj.get("/Rect")
                if not rect or len(rect) != 4:
                    continue
                x0, y0, x1, y1 = [float(v) for v in rect]
                left = max(0.0, min(1.0, x0 / page_w))
                top = max(0.0, min(1.0, (page_h - y1) / page_h))
                width = max(0.0, min(1.0 - left, (x1 - x0) / page_w))
                height = max(0.0, min(1.0 - top, (y1 - y0) / page_h))
            except Exception:
                continue

            if dest_name.startswith("cite.0@"):
                citekey = dest_name.split("cite.0@", 1)[1]
                q = ev_queues.get(citekey)
                if q:
                    ev_ids = [q.pop(0)]
                else:
                    ev_ids = fallback_ev_by_key.get(citekey, [])[:1]
                if ev_ids:
                    citations.append(
                        {
                            "instanceId": f"pdf-cite-{len(citations)}",
                            "page": page_num,
                            "citekey": citekey,
                            "evidenceIds": ev_ids,
                            "left": round(left, 5),
                            "top": round(top, 5),
                            "width": round(width, 5),
                            "height": round(height, 5),
                        }
                    )
            else:
                resolved = resolve_dest(dest_name)
                if resolved:
                    target_page, target_top = resolved
                    internal_links.append(
                        {
                            "page": page_num,
                            "targetPage": target_page,
                            "targetTopRatio": target_top,
                            "dest": dest_name,
                            "left": round(left, 5),
                            "top": round(top, 5),
                            "width": round(width, 5),
                            "height": round(height, 5),
                        }
                    )

    # Bibliography entry anchors in DAFTAR PUSTAKA (cite.0@<citekey> destinations)
    bib_anchors: List[dict] = []
    for dest_name in sorted(named_dests.keys()):
        if not dest_name.startswith("cite.0@"):
            continue
        citekey = dest_name.split("cite.0@", 1)[1]
        ev_ids = fallback_ev_by_key.get(citekey, [])
        if not ev_ids:
            continue
        resolved = resolve_dest(dest_name)
        if not resolved:
            continue
        pg, top_ratio = resolved
        bib_anchors.append(
            {
                "citekey": citekey,
                "page": pg,
                "topRatio": top_ratio if top_ratio is not None else 0.1,
                "evidenceIds": ev_ids,
            }
        )
    bib_anchors.sort(key=lambda item: (item["page"], item["topRatio"]))

    # Map TOC / frontmatter / label IDs to physical 1-based PDF pages
    id_to_physical_page: Dict[str, int] = {}
    aux_path = compiled_dir / "main.aux"
    toc_path = compiled_dir / "main.toc"

    if aux_path.is_file():
        aux_text = aux_path.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(
            r"\\newlabel\{([^}]+)\}\{\{[^}]*\}\{[^}]*\}\{[^}]*\}\{([^}]+)\}", aux_text
        ):
            lbl = m.group(1).strip()
            dest_name = m.group(2).strip()
            resolved = resolve_dest(dest_name)
            if resolved:
                id_to_physical_page[lbl] = resolved[0]
                id_to_physical_page[slugify(lbl)] = resolved[0]

    num_to_page: Dict[str, int] = {}
    if toc_path.is_file():
        toc_text = toc_path.read_text(encoding="utf-8", errors="replace")
        for line in toc_text.splitlines():
            m = re.search(
                r"\\contentsline\s*\{(?:section|subsection|subsubsection)\}\{(.+?)\}\{[^}]+\}\{([^}]+)\}",
                line,
            )
            if not m:
                continue
            raw_title = m.group(1)
            dest_name = m.group(2).strip()
            resolved = resolve_dest(dest_name)
            if not resolved:
                continue
            phys_page = resolved[0]
            num_m = re.search(r"\\numberline\s*\{([^}]+)\}", raw_title)
            if num_m:
                num_to_page[num_m.group(1).strip()] = phys_page
            plain = strip_latex_inline_wrappers(
                re.sub(r"\\numberline\s*\{[^}]*\}", "", raw_title)
            ).upper()
            if plain == "HALAMAN PENGESAHAN":
                id_to_physical_page["halaman-pengesahan"] = phys_page
            elif plain == "DAFTAR ISI":
                id_to_physical_page["daftar-isi"] = phys_page
            elif plain == "DAFTAR GAMBAR":
                id_to_physical_page["daftar-gambar"] = phys_page
            elif plain == "DAFTAR TABEL":
                id_to_physical_page["daftar-tabel"] = phys_page
            elif plain == "DAFTAR PUSTAKA":
                id_to_physical_page["daftar-pustaka-heading"] = phys_page

    for entry in toc:
        eid = entry.get("id", "")
        enum = entry.get("number", "")
        if eid and eid not in id_to_physical_page and enum and enum in num_to_page:
            id_to_physical_page[eid] = num_to_page[enum]

    return {
        "totalPages": total_pages,
        "citations": citations,
        "internalLinks": internal_links,
        "bibAnchors": bib_anchors,
        "idToPhysicalPage": id_to_physical_page,
    }


def parse_compiled_pagination(compiled_dir: Path, compiled_pdf: Path) -> Optional[dict]:
    """Read exact compiled page numbers from LaTeX .aux and .toc files alongside main.pdf."""
    aux_path = compiled_dir / "main.aux"
    toc_path = compiled_dir / "main.toc"
    if not aux_path.is_file() and not toc_path.is_file():
        return None

    id_to_page: Dict[str, str] = {}
    frontmatter_pages: Dict[str, str] = {}

    if aux_path.is_file():
        aux_text = aux_path.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{[^}]*\}\{([^}]+)\}", aux_text):
            lbl = m.group(1).strip()
            pg = m.group(2).strip()
            id_to_page[lbl] = pg
            id_to_page[slugify(lbl)] = pg

    if toc_path.is_file():
        toc_text = toc_path.read_text(encoding="utf-8", errors="replace")
        for line in toc_text.splitlines():
            m = re.search(r"\\contentsline\s*\{section\}\{(.+?)\}\{([^}]+)\}", line)
            if not m:
                continue
            raw_title = m.group(1)
            pg = m.group(2).strip()
            plain = strip_latex_inline_wrappers(
                re.sub(r"\\numberline\s*\{[^}]*\}", "", raw_title)
            ).upper()
            if plain == "HALAMAN PENGESAHAN":
                frontmatter_pages["approval"] = pg
            elif plain == "DAFTAR ISI":
                frontmatter_pages["toc"] = pg
            elif plain == "DAFTAR GAMBAR":
                frontmatter_pages["lof"] = pg
            elif plain == "DAFTAR TABEL":
                frontmatter_pages["lot"] = pg
            elif plain == "DAFTAR PUSTAKA":
                frontmatter_pages["daftarPustaka"] = pg
                id_to_page["daftar-pustaka-heading"] = pg

    total_pages: Optional[int] = None
    try:
        from pypdf import PdfReader

        total_pages = len(PdfReader(str(compiled_pdf)).pages)
    except Exception:
        total_pages = None

    return {
        "source": "latex",
        "totalPages": total_pages,
        "frontmatterPages": frontmatter_pages,
        "idToPage": id_to_page,
    }


def parse_frontmatter_from_tex(main_tex_raw: str) -> dict:
    """Detect frontmatter pages (Approval, TOC, LOF, LOT) directly from main.tex."""
    has_approval = "HALAMAN PENGESAHAN" in main_tex_raw
    has_toc = r"\tableofcontents" in main_tex_raw
    has_lof = r"\listoffigures" in main_tex_raw
    has_lot = r"\listoftables" in main_tex_raw

    cover_title_nodes: Optional[List[dict]] = None
    tp_m = re.search(r"\\begin\{titlepage\}(.*?)\\end\{titlepage\}", main_tex_raw, flags=re.DOTALL)
    if tp_m:
        title_m = re.search(
            r"\\fontsize\{(?:14|18)\}\{[^}]+\}\\selectfont\\bfseries\s+(.+?)\\par",
            tp_m.group(1),
            flags=re.DOTALL,
        )
        if title_m:
            cover_title_nodes = tokenize_inline(title_m.group(1).strip(), [], {})

    approval_data = None
    if has_approval:
        date_m = re.search(r"Proposal Skripsi ini telah diuji pada tanggal\s+([^}\n\\]+)", main_tex_raw)
        exam_date = date_m.group(1).strip() if date_m else "[Tanggal Ujian]"

        def extract_approver(idx_num: str, default_role: str) -> dict:
            name_m = re.search(
                rf"{idx_num}\.\s*&[^&]+&\s*:\s*([^&\n]+)",
                main_tex_raw,
            )
            nip_m = re.search(
                rf"{idx_num}\.\s*&.*?\n[^&]*&[^&]*&\s*(?:\\phantom\{{[^}}]*\}})?NIP\.\s*([^&\n\\]+)",
                main_tex_raw,
            )
            raw_name = name_m.group(1).strip() if name_m else f"[Nama {default_role}]"
            clean_name = strip_latex_inline_wrappers(raw_name.split(r"\\")[0].strip())
            return {
                "number": idx_num,
                "role": default_role,
                "name": clean_name or f"[Nama {default_role}]",
                "nip": nip_m.group(1).strip() if nip_m else f"[NIP {default_role}]",
            }

        kajur_name = "[Nama Ketua Jurusan]"
        kajur_nip = "[NIP Ketua Jurusan]"
        kaprodi_name = "[Nama Ketua Program Studi]"
        kaprodi_nip = "[NIP Ketua Program Studi]"

        sign_m = re.search(
            r"Teknologi Informasi\s*&\s*Teknik Informatika\s*\\\\\[[^\]]*\]\s*\n\s*([^&\n]+?)\s*&\s*([^\n]+?)\s*\\\\\s*\n\s*NIP\.\s*([^&\n]+?)\s*&\s*NIP\.\s*([^\n\\]+)",
            main_tex_raw,
        )
        if sign_m:
            kajur_name = strip_latex_inline_wrappers(sign_m.group(1).strip())
            kaprodi_name = strip_latex_inline_wrappers(sign_m.group(2).strip())
            kajur_nip = sign_m.group(3).strip()
            kaprodi_nip = sign_m.group(4).strip()

        draft_m = re.search(r"\[(Status naskah:[^\]]+)\]", main_tex_raw)
        draft_notice = draft_m.group(1).strip() if draft_m else None

        approval_data = {
            "examDate": exam_date,
            "draftNotice": draft_notice,
            "approvers": [
                extract_approver("1", "Pembimbing Utama"),
                extract_approver("2", "Pembahas I"),
                extract_approver("3", "Pembahas II"),
            ],
            "kajur": {
                "titleLine1": "Ketua Jurusan",
                "titleLine2": "Teknologi Informasi",
                "name": kajur_name,
                "nip": kajur_nip,
            },
            "kaprodi": {
                "titleLine1": "Ketua Program Studi",
                "titleLine2": "Teknik Informatika",
                "name": kaprodi_name,
                "nip": kaprodi_nip,
            },
        }

    return {
        "hasApprovalPage": has_approval,
        "hasTocPage": has_toc,
        "hasListOfFiguresPage": has_lof,
        "hasListOfTablesPage": has_lot,
        "coverTitleNodes": cover_title_nodes,
        "approval": approval_data,
    }


def inline_nodes_to_plain(nodes: List[dict]) -> str:
    out: List[str] = []
    for n in nodes:
        t = n.get("type")
        if t in {"text", "math_inline", "ref"}:
            out.append(n.get("value", ""))
        elif "children" in n:
            out.append(inline_nodes_to_plain(n["children"]))
    return "".join(out).strip()


def load_layout_spec(repo_root: Path, preset_id: Optional[str]) -> Tuple[Optional[dict], Optional[str]]:
    """Load shared layout specification JSON from docs/layout-presets/<preset_id>.json."""
    if not preset_id:
        return None, None
    preset_path = repo_root / "docs" / "layout-presets" / f"{preset_id}.json"
    if not preset_path.is_file():
        return None, f"Shared layout preset '{preset_id}' not found at {preset_path}."
    try:
        return json.loads(preset_path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON in layout preset '{preset_id}': {exc}"


def sync_document(doc_dir: Path, public_dir: Path, repo_root: Path) -> Tuple[dict, set, List[str]]:
    manifest = json.loads((doc_dir / "document.json").read_text(encoding="utf-8"))
    slug = manifest["slug"]
    entry_file = doc_dir / manifest.get("entry", "main.tex")
    bib_file = doc_dir / manifest.get("bibliography", "references.bib")
    ev_file = doc_dir / manifest.get("evidenceFile", "citations-evidence.json")

    raw_entry_tex = entry_file.read_text(encoding="utf-8", errors="replace") if entry_file.exists() else ""
    sync_errors = validate_manifest_consistency(manifest, raw_entry_tex, slug)
    layout_spec, layout_err = load_layout_spec(repo_root, manifest.get("layoutPreset"))
    if layout_err:
        sync_errors.append(f"[{slug}] {layout_err}")
    frontmatter = parse_frontmatter_from_tex(raw_entry_tex)

    expanded_tex = expand_inputs(entry_file, doc_dir)
    source_hash = hashlib.sha256(expanded_tex.encode("utf-8")).hexdigest()[:16]
    body = extract_document_body(expanded_tex)

    cite_order: List[str] = []
    if layout_spec:
        chapter_numbered = layout_spec.get("captions", {}).get("numbering") == "chapter"
    else:
        chapter_numbered = True
    blocks, toc = parse_blocks(body, cite_order, chapter_numbered=chapter_numbered)
    figures = [
        {
            "id": b["id"],
            "number": str(b["number"]),
            "title": inline_nodes_to_plain(b.get("caption", [])),
        }
        for b in blocks
        if b.get("type") == "figure"
    ]
    tables = [
        {
            "id": b["id"],
            "number": str(b["number"]),
            "title": inline_nodes_to_plain(b.get("caption", [])),
        }
        for b in blocks
        if b.get("type") == "table"
    ]
    bib_entries = parse_bibtex(bib_file)

    evidences: Dict[str, dict] = {}
    if ev_file.exists():
        raw_ev = json.loads(ev_file.read_text(encoding="utf-8"))
        evidences = raw_ev.get("evidences", raw_ev) if isinstance(raw_ev, dict) else {}

    referenced_pdfs: set = set()
    for ev_id, ev in evidences.items():
        if isinstance(ev, dict) and ev.get("pdf"):
            referenced_pdfs.add(ev["pdf"])
        else:
            sync_errors.append(f"[{slug}] Evidence '{ev_id}' missing required 'pdf' field.")

    # Copy Polinema logo if present
    logo_rel = None
    logo_src = doc_dir / "assets" / "polinema-logo.png"
    if logo_src.is_file():
        dst = public_dir / "assets" / slug / "polinema-logo.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(logo_src, dst)
        logo_rel = f"/assets/{slug}/polinema-logo.png"

    # Copy compiled LaTeX PDF if present (prefer output/<slug>/main.pdf, fallback to doc_dir/main.pdf)
    compiled_pdf_rel = None
    compiled_pagination = None
    pdf_overlay = None
    out_compiled = repo_root / "output" / slug / "main.pdf"
    local_compiled = doc_dir / "main.pdf"
    compiled_src = out_compiled if out_compiled.is_file() else (local_compiled if local_compiled.is_file() else None)
    if compiled_src is not None:
        dst = public_dir / "compiled" / f"{slug}.pdf"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(compiled_src, dst)
        compiled_pdf_rel = f"/compiled/{slug}.pdf"
        compiled_pagination = parse_compiled_pagination(compiled_src.parent, compiled_src)
        pdf_overlay = extract_pdf_overlay(compiled_src.parent, compiled_src, blocks, toc, evidences)
        if cite_order and pdf_overlay is None:
            sync_errors.append(
                f"[{slug}] Could not read citation positions from the compiled PDF. "
                "Install web/requirements.txt in the repository's .venv and rerun npm run sync. "
                "Recompile the PDF if it cannot be opened."
            )
        elif cite_order and not pdf_overlay["citations"]:
            sync_errors.append(
                f"[{slug}] The compiled PDF has no citation links. Recompile the LaTeX document "
                "with Biber and rerun npm run sync."
            )

    # Sort bibliography alphabetically by author surname (matching APA/Harvard)
    def bib_sort_key(k: str) -> str:
        entry = bib_entries.get(k, {})
        author = entry.get("author", k).lower()
        year = entry.get("year", "")
        return f"{author} {year} {k.lower()}"

    sorted_keys = sorted(cite_order, key=bib_sort_key)
    bibliography = []
    key_to_number: Dict[str, int] = {}
    citation_labels: Dict[str, Dict[str, str]] = {}
    for idx, key in enumerate(sorted_keys, start=1):
        key_to_number[key] = idx
        entry = dict(bib_entries.get(key, {"key": key}))
        entry["number"] = idx
        short_author, narrative_author, harvard_authors = format_harvard_authors(entry.get("author", ""))
        year = entry.get("year", "n.d.")
        entry["harvardAuthors"] = harvard_authors
        entry["harvardShort"] = f"{short_author}, {year}"
        entry["harvardNarrative"] = f"{narrative_author} ({year})"
        citation_labels[key] = {
            "parenthetical": f"{short_author}, {year}",
            "narrative": f"{narrative_author} ({year})",
        }
        for ev_id, ev in evidences.items():
            if isinstance(ev, dict) and ev.get("citekey") == key:
                entry["pdf"] = ev.get("pdf")
                entry["defaultEvidenceId"] = ev_id
                break
        bibliography.append(entry)

    payload = {
        "meta": {
            **manifest,
            "logoUrl": logo_rel,
            "compiledPdfUrl": compiled_pdf_rel,
        },
        "sourceHash": source_hash,
        "citationStyle": "harvard",
        "layoutSpec": layout_spec,
        "frontmatter": frontmatter,
        "compiledPagination": compiled_pagination,
        "pdfOverlay": pdf_overlay,
        "toc": toc,
        "figures": figures,
        "tables": tables,
        "citationNumbers": key_to_number,
        "citationLabels": citation_labels,
        "blocks": blocks,
        "bibliography": bibliography,
        "evidences": evidences,
    }
    return payload, referenced_pdfs, sync_errors


def is_manifest_active(doc_dir: Path) -> bool:
    doc_json = doc_dir / "document.json"
    if not doc_json.is_file():
        return False
    manifest = json.loads(doc_json.read_text(encoding="utf-8"))
    if manifest.get("active") is False:
        return False
    if str(manifest.get("status", "")).strip().lower() == "inactive":
        return False
    return True


def clean_stale_outputs(
    out_dir: Path, public_dir: Path, active_slugs: set, active_pdfs: set
) -> None:
    """Remove generated JSON, copied PDFs, compiled PDFs, and asset dirs not owned by active docs."""
    if out_dir.is_dir():
        for json_file in out_dir.glob("*.json"):
            if json_file.name == "index.json":
                continue
            if json_file.stem not in active_slugs:
                json_file.unlink()

    pdf_dir = public_dir / "pdfs"
    if pdf_dir.is_dir():
        for pdf_file in pdf_dir.glob("*.pdf"):
            if pdf_file.name not in active_pdfs:
                pdf_file.unlink()

    compiled_dir = public_dir / "compiled"
    if compiled_dir.is_dir():
        for pdf_file in compiled_dir.glob("*.pdf"):
            if pdf_file.stem not in active_slugs:
                pdf_file.unlink()

    assets_dir = public_dir / "assets"
    if assets_dir.is_dir():
        for child in assets_dir.iterdir():
            if child.is_dir() and child.name not in active_slugs:
                shutil.rmtree(child)


def load_access_manifest(manifest_path: Path) -> Tuple[Optional[Dict[str, dict]], Optional[str]]:
    """Load research/corpus-access.json keyed by exact pdf_filename (fail-closed)."""
    if not manifest_path.is_file():
        return None, f"Public packaging gate failed: access manifest missing at {manifest_path}."
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, f"Public packaging gate failed: invalid JSON in {manifest_path} ({exc})."
    articles = raw.get("articles") if isinstance(raw, dict) else None
    if not isinstance(articles, list):
        return None, f"Public packaging gate failed: 'articles' list missing in {manifest_path}."
    by_pdf: Dict[str, dict] = {}
    for item in articles:
        if isinstance(item, dict) and item.get("pdf_filename"):
            by_pdf[item["pdf_filename"]] = item
    return by_pdf, None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync active latex/<doc-slug>/ manuscripts to structured web preview JSON.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root.")
    parser.add_argument("--corpus-dir", default="articles/proposal", help="Relative path to protected PDF corpus.")
    parser.add_argument("--out-dir", default="web/src/generated", help="Output directory for generated JSON files.")
    parser.add_argument("--public-dir", default="web/public", help="Public directory for PDFs and document assets.")
    parser.add_argument("--no-pdf-copy", action="store_true", help="Skip copying PDFs into public-dir/pdfs.")
    parser.add_argument(
        "--public-mode",
        action="store_true",
        help="Enable fail-closed public packaging gate: only SHA-256-verified PUBLIC_ALLOWED PDFs from access manifest may enter public-dir/pdfs.",
    )
    parser.add_argument(
        "--access-manifest",
        default="research/corpus-access.json",
        help="Relative path to corpus access manifest JSON used in --public-mode.",
    )
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    latex_root = repo_root / "latex"
    articles_pdf_dir = (repo_root / args.corpus_dir).resolve()
    out_dir = (repo_root / args.out_dir).resolve()
    public_dir = (repo_root / args.public_dir).resolve()
    pdf_dir = public_dir / "pdfs"

    access_by_pdf: Optional[Dict[str, dict]] = None
    if args.public_mode:
        access_by_pdf, manifest_err = load_access_manifest((repo_root / args.access_manifest).resolve())
        if manifest_err:
            print(f"SYNC ERROR: {manifest_err}", file=sys.stderr)
            return 1

    all_configured = (
        sorted(d for d in latex_root.iterdir() if d.is_dir() and (d / "document.json").exists())
        if latex_root.is_dir()
        else []
    )
    doc_dirs = [d for d in all_configured if is_manifest_active(d)]
    skipped = [d.name for d in all_configured if d not in doc_dirs]

    out_dir.mkdir(parents=True, exist_ok=True)
    index_items: List[dict] = []
    all_pdfs: set = set()
    active_slugs: set = set()
    all_errors: List[str] = []
    pending_payloads: List[Tuple[str, dict]] = []

    for doc_dir in doc_dirs:
        payload, pdfs, doc_errors = sync_document(doc_dir, public_dir, repo_root)
        all_errors.extend(doc_errors)
        slug = payload["meta"]["slug"]
        active_slugs.add(slug)
        pending_payloads.append((slug, payload))
        index_items.append(
            {
                "slug": slug,
                "title": payload["meta"].get("title", slug),
                "shortTitle": payload["meta"].get("shortTitle", slug),
                "type": payload["meta"].get("type", "document"),
                "academicStatus": payload["meta"].get("academicStatus"),
                "academicStatusLabel": payload["meta"].get("academicStatusLabel"),
                "order": payload["meta"].get("order", 99),
                "sourceHash": payload["sourceHash"],
                "citationCount": len(payload["bibliography"]),
                "evidenceCount": len(payload["evidences"]),
                "compiledPdfUrl": payload["meta"].get("compiledPdfUrl"),
            }
        )
        all_pdfs.update(pdfs)

    # Fail closed if any referenced evidence PDF is missing from the protected corpus
    if all_pdfs:
        for pdf_name in sorted(all_pdfs):
            src = articles_pdf_dir / pdf_name
            if not src.is_file() or src.stat().st_size == 0:
                all_errors.append(
                    f"Referenced evidence PDF missing or empty in {args.corpus_dir}: {pdf_name}"
                )

    # Evaluate public packaging gate (fail-closed for unknown/hash mismatch; exclude LOCAL_ONLY with DOI fallback)
    copy_pdfs: set = set(all_pdfs)
    excluded_public_pdfs: Dict[str, dict] = {}
    if args.public_mode and access_by_pdf is not None:
        copy_pdfs = set()
        for pdf_name in sorted(all_pdfs):
            meta = access_by_pdf.get(pdf_name)
            if meta is None:
                all_errors.append(
                    f"Public packaging gate denied unlisted/unknown PDF (default deny): {pdf_name}"
                )
                continue
            scope = str(meta.get("access_scope", "UNKNOWN")).strip().upper()
            if scope == "PUBLIC_ALLOWED":
                src = articles_pdf_dir / pdf_name
                expected_sha = str(meta.get("sha256", "")).strip().lower()
                if not expected_sha:
                    all_errors.append(
                        f"Public packaging gate denied PUBLIC_ALLOWED PDF missing sha256 in manifest: {pdf_name}"
                    )
                    continue
                if src.is_file() and sha256_file(src).lower() != expected_sha:
                    all_errors.append(
                        f"Public packaging gate SHA-256 mismatch for {pdf_name}: manifest={expected_sha}"
                    )
                    continue
                copy_pdfs.add(pdf_name)
            elif scope == "LOCAL_ONLY":
                excluded_public_pdfs[pdf_name] = {
                    "accessScope": "LOCAL_ONLY",
                    "publicPdfAllowed": False,
                    "publicFallbackUrl": meta.get("fallback_url") or meta.get("doi_url") or meta.get("source_url"),
                }
            else:
                all_errors.append(
                    f"Public packaging gate denied PDF with non-allowed/UNKNOWN scope '{scope}': {pdf_name}"
                )

    if all_errors:
        for err in all_errors:
            print(f"SYNC ERROR: {err}", file=sys.stderr)
        return 1

    # Annotate evidence records with public availability / DOI fallback when in --public-mode
    if args.public_mode:
        for _slug, payload in pending_payloads:
            for _ev_id, ev in (payload.get("evidences") or {}).items():
                if not isinstance(ev, dict):
                    continue
                pname = ev.get("pdf")
                if pname in excluded_public_pdfs:
                    ev.update(excluded_public_pdfs[pname])
                elif pname in copy_pdfs:
                    ev["accessScope"] = "PUBLIC_ALLOWED"
                    ev["publicPdfAllowed"] = True

    for slug, payload in pending_payloads:
        (out_dir / f"{slug}.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    index_items.sort(key=lambda item: (item["order"], item["slug"]))
    (out_dir / "index.json").write_text(
        json.dumps({"documents": index_items}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    clean_stale_outputs(out_dir, public_dir, active_slugs, copy_pdfs)

    copied = 0
    if not args.no_pdf_copy and copy_pdfs:
        pdf_dir.mkdir(parents=True, exist_ok=True)
        for pdf_name in sorted(copy_pdfs):
            src = articles_pdf_dir / pdf_name
            dst = pdf_dir / pdf_name
            if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
                shutil.copy2(src, dst)
                copied += 1

    skipped_note = f" (skipped inactive: {', '.join(skipped)})" if skipped else ""
    mode_note = f" [public-mode: {len(copy_pdfs)} allowed, {len(excluded_public_pdfs)} LOCAL_ONLY fallback]" if args.public_mode else ""
    print(f"Synced {len(index_items)} active document(s) to {out_dir} ({copied} PDF(s) updated){skipped_note}{mode_note}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
