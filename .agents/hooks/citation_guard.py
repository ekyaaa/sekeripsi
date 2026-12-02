#!/usr/bin/env python3
"""Non-blocking Antigravity lifecycle hook guarding PDF-only LaTeX citations."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import List, Optional


AGENTS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = AGENTS_DIR.parent
DIRTY_FILE = AGENTS_DIR / "logs" / "latex_dirty.json"
VERIFIER = AGENTS_DIR / "skills" / "citation-evidence-verifier" / "scripts" / "verify_citations.py"


def read_stdin_json() -> dict:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def detect_latex_doc_slug(target_path: str) -> Optional[str]:
    if not target_path:
        return None
    try:
        p = Path(target_path).resolve()
        rel = p.relative_to(REPO_ROOT / "latex")
    except ValueError:
        return None
    parts = rel.parts
    if len(parts) >= 2:
        return parts[0]
    return None


def handle_post_tool(payload: dict) -> None:
    args = payload.get("toolCall", {}).get("args", {})
    target_path = args.get("Path") or args.get("path") or ""
    slug = detect_latex_doc_slug(target_path)
    if slug:
        DIRTY_FILE.parent.mkdir(parents=True, exist_ok=True)
        existing: List[str] = []
        if DIRTY_FILE.exists():
            try:
                existing = json.loads(DIRTY_FILE.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = []
        if slug not in existing:
            existing.append(slug)
            DIRTY_FILE.write_text(json.dumps(existing), encoding="utf-8")
    print("{}")


def handle_post_invocation() -> None:
    if not DIRTY_FILE.exists():
        print("{}")
        return

    try:
        dirty_slugs: List[str] = json.loads(DIRTY_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        dirty_slugs = []
    DIRTY_FILE.unlink(missing_ok=True)

    if not dirty_slugs or not VERIFIER.is_file():
        print("{}")
        return

    summary_lines: List[str] = []
    for slug in dirty_slugs:
        proc = subprocess.run(
            [
                sys.executable,
                str(VERIFIER),
                "--repo-root",
                str(REPO_ROOT),
                "--doc",
                slug,
                "--fast",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            report = json.loads(proc.stdout)
        except json.JSONDecodeError:
            continue
        if report.get("ok"):
            continue
        total_err = report.get("total_errors", 0)
        errors: List[str] = []
        for item in report.get("results", []):
            errors.extend(item.get("errors", []))
        sample = errors[:6]
        summary_lines.append(f"latex/{slug}: {total_err} citation/PDF issue(s) detected:")
        for line in sample:
            summary_lines.append(f"  - {line}")
        if total_err > len(sample):
            summary_lines.append(f"  - ...and {total_err - len(sample)} more. Run verify_citations.py --doc {slug} --strict.")

    if not summary_lines:
        print("{}")
        return

    message = "[Citation Guard Warning]\n" + "\n".join(summary_lines)
    print(
        json.dumps(
            {
                "injectSteps": [{"systemMessage": {"systemMessage": message}}],
                "terminationBehavior": "",
            }
        )
    )


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    payload = read_stdin_json()
    if mode == "post-tool":
        handle_post_tool(payload)
    elif mode == "post-invocation":
        handle_post_invocation()
    else:
        print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
