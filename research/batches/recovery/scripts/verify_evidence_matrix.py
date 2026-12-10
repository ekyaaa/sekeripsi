#!/usr/bin/env python3
"""Independent dual-engine verifier & parity auditor for research/synthesis/evidence-matrix.md.

Checks every VERIFIED row in `research/synthesis/evidence-matrix.md` against:
1. Native `verify_citations.verify_quote_in_pdf` (`pypdf`),
2. `pdftotext` (standard + `-raw` fallback) per 1-based physical PDF page,
3. Exact SHA-256 & existence against `research/corpus-access.json`,
4. Zero Evidence ID / Claim ID collisions,
5. 1-to-1 parity between `research/synthesis/evidence-matrix.md` and all
   `research/papers/<ID>-<slug>/analysis.md` verbatim evidence tables.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agents/skills/citation-evidence-verifier/scripts"))
import verify_citations as vc  # noqa: E402


def verify_pdftotext(pdf: pathlib.Path, page: int, quote: str) -> tuple[bool, str]:
    txt = subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    qn, tn = vc.normalize_text(quote), vc.normalize_text(txt)
    if quote in txt:
        return True, "exact"
    if qn in tn:
        return True, "normalized"
    if re.sub(r"[^a-z0-9]", "", qn) in re.sub(r"[^a-z0-9]", "", tn):
        return True, "compact"
    raw = subprocess.run(
        ["pdftotext", "-raw", "-f", str(page), "-l", str(page), str(pdf), "-"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    rn = vc.normalize_text(raw)
    if quote in raw:
        return True, "raw_exact"
    if qn in rn:
        return True, "raw_normalized"
    if re.sub(r"[^a-z0-9]", "", qn) in re.sub(r"[^a-z0-9]", "", rn):
        return True, "raw_compact"
    return False, "fail"


def main() -> int:
    matrix_path = ROOT / "research/synthesis/evidence-matrix.md"
    access_path = ROOT / "research/corpus-access.json"
    pdf_dir = ROOT / "articles/proposal"

    access = json.loads(access_path.read_text(encoding="utf-8"))
    manifest_by_fname = {a["pdf_filename"]: a for a in access["articles"]}

    rows = []
    seen_ev, seen_clm = set(), set()
    collisions = []
    for ln in matrix_path.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|") or "`ev-" not in ln:
            continue
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cols) < 10:
            continue
        clm = cols[0].strip("`")
        ev = cols[1].strip("`")
        aid = cols[3].strip("`")
        fname = cols[4].strip("`")
        pg = int(cols[5])
        quote = cols[7].strip().strip("\"")
        status = cols[9].strip("`")
        if ev in seen_ev:
            collisions.append(("ev", ev))
        if clm in seen_clm:
            collisions.append(("clm", clm))
        seen_ev.add(ev)
        seen_clm.add(clm)
        rows.append((clm, ev, aid, fname, pg, quote, status))

    cache: dict = {}
    verified_cnt = 0
    pending_cnt = 0
    pypdf_fail = []
    pdftotext_fail = []
    hash_fail = []
    modes: dict[str, int] = {}
    checked_hashes: set[str] = set()

    for clm, ev, aid, fname, pg, quote, status in rows:
        if status != "VERIFIED":
            pending_cnt += 1
            continue
        verified_cnt += 1
        pdf = pdf_dir / fname
        if not pdf.exists():
            pypdf_fail.append((ev, "missing_pdf"))
            pdftotext_fail.append((ev, "missing_pdf"))
            continue
        if fname not in checked_hashes:
            checked_hashes.add(fname)
            m = manifest_by_fname.get(fname)
            if not m or hashlib.sha256(pdf.read_bytes()).hexdigest() != m["sha256"]:
                hash_fail.append(fname)
        ok1, _ = vc.verify_quote_in_pdf(pdf, pg, quote, cache)
        if not ok1:
            pypdf_fail.append((ev, aid, pg))
        ok2, mode2 = verify_pdftotext(pdf, pg, quote)
        modes[mode2] = modes.get(mode2, 0) + 1
        if not ok2:
            pdftotext_fail.append((ev, aid, pg))

    # 1-to-1 parity check vs research/papers/*/analysis.md
    an_map = {}
    paper_dirs = sorted(
        p for p in (ROOT / "research/papers").iterdir() if p.is_dir() and p.name != "_template"
    )
    for pdir in paper_dirs:
        ap = pdir / "analysis.md"
        for ln in ap.read_text(encoding="utf-8").splitlines():
            if ln.startswith("|") and "`ev-" in ln:
                c = [x.strip() for x in ln.strip().strip("|").split("|")]
                if len(c) == 6:
                    an_map[c[0].strip("`")] = (c[1].strip("`"), int(c[2]), c[4].strip("\""))

    mat_map = {ev: (clm, pg, quote) for clm, ev, aid, fname, pg, quote, st in rows}
    only_matrix = sorted(set(mat_map) - set(an_map))
    only_analysis = sorted(set(an_map) - set(mat_map))
    val_mismatch = sorted(k for k in set(mat_map) & set(an_map) if mat_map[k] != an_map[k])

    report = {
        "total_rows": len(rows),
        "verified_rows": verified_cnt,
        "pending_rows": pending_cnt,
        "unique_pdfs_covered": len(checked_hashes),
        "paper_folders": len(paper_dirs),
        "collisions": collisions,
        "hash_fail": hash_fail,
        "pypdf_fail_count": len(pypdf_fail),
        "pypdf_fail": pypdf_fail,
        "pdftotext_fail_count": len(pdftotext_fail),
        "pdftotext_fail": pdftotext_fail,
        "pdftotext_modes": modes,
        "parity_only_matrix": only_matrix,
        "parity_only_analysis": only_analysis,
        "parity_value_mismatch": val_mismatch,
    }
    print(json.dumps(report, indent=2))
    ok = (
        len(collisions) == 0
        and len(hash_fail) == 0
        and len(pypdf_fail) == 0
        and len(pdftotext_fail) == 0
        and len(only_matrix) == 0
        and len(only_analysis) == 0
        and len(val_mismatch) == 0
        and verified_cnt > 0
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
