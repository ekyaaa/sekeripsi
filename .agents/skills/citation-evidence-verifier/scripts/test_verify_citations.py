#!/usr/bin/env python3
"""Deterministic regression tests for verify_citations.py using synthetic fixtures."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parent / "verify_citations.py"


def build_minimal_pdf(text: str) -> bytes:
    """Create a valid minimal single-page PDF containing extractable Helvetica text."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET\n".encode("latin-1")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n"
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\n"
            b"endobj\n"
        ),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"endstream\nendobj\n"
        ),
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    out.extend(
        (
            f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
    )
    return bytes(out)


def run_verifier(repo_root: Path, *extra_args: str) -> tuple[int, dict]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--repo-root", str(repo_root), "--json", *extra_args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    data = json.loads(proc.stdout)
    return proc.returncode, data


class VerifyCitationsRegressionTests(unittest.TestCase):
    def _setup_base_repo(self, root: Path) -> Path:
        corpus = root / "articles" / "proposal"
        corpus.mkdir(parents=True, exist_ok=True)
        (root / "latex").mkdir(parents=True, exist_ok=True)
        return corpus

    def _write_inactive_proposal(self, root: Path) -> None:
        doc = root / "latex" / "proposal"
        doc.mkdir(parents=True, exist_ok=True)
        (doc / "document.json").write_text(
            json.dumps({"slug": "proposal", "active": False, "status": "inactive"}),
            encoding="utf-8",
        )
        (doc / "main.tex").write_text("\\documentclass{article}\\begin{document}Draft\\end{document}\n", encoding="utf-8")
        (doc / "references.bib").write_text("% empty\n", encoding="utf-8")
        (doc / "citations-evidence.json").write_text("{}\n", encoding="utf-8")

    def test_valid_corpus_with_allowed_missing_pendukung(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            pdf_name = "01 - Alpha (2025) - Audio Segment Selection Study.pdf"
            (corpus / pdf_name).write_bytes(build_minimal_pdf("Segment selection evaluates candidate audio chunks."))
            (corpus / "article-list.md").write_text(
                "# Catalog\n"
                f"- [x] **01. Alpha (2025) - Audio Segment Selection Study** - Utama. | **Status:** Tersedia (`{pdf_name}`, 1 hal.)\n"
                "- [ ] **02. Beta (2025) - Paywalled Supporting Paper** - Pendukung. | **Status:** Belum tersedia (paywall)\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertEqual(data["catalog_total"], 2)
            self.assertEqual(data["utama_available"], 1)
            self.assertEqual(data["missing_utama_ids"], [])
            self.assertEqual(data["missing_pendukung_ids"], ["02"])

    def test_missing_corpus_dir_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertFalse(data["catalog_present"])

    def test_missing_catalog_file_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._setup_base_repo(root)
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertFalse(data["catalog_present"])

    def test_empty_catalog_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            (corpus / "article-list.md").write_text("# Empty catalog\n", encoding="utf-8")
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertEqual(data["catalog_total"], 0)

    def test_malformed_checklist_entry_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            (corpus / "article-list.md").write_text(
                "- [x] malformed line without bold id\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertTrue(len(data["parse_errors"]) >= 1)

    def test_checked_entry_without_pdf_filename_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            (corpus / "article-list.md").write_text(
                "- [x] **01. Alpha (2025) - Missing Backtick PDF** - Utama. | **Status:** Tersedia\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertEqual(data["checked_without_pdf"], ["01"])

    def test_missing_empty_corrupt_and_unlisted_pdfs_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            (corpus / "02 - Empty.pdf").write_bytes(b"")
            (corpus / "03 - Corrupt.pdf").write_bytes(b"not a real pdf document")
            (corpus / "99 - Unlisted.pdf").write_bytes(build_minimal_pdf("Unlisted file text."))
            (corpus / "article-list.md").write_text(
                "- [x] **01. Missing (2025) - Absent** - Utama. | **Status:** Tersedia (`01 - Missing.pdf`, 1 hal.)\n"
                "- [x] **02. Empty (2025) - Zero** - Utama. | **Status:** Tersedia (`02 - Empty.pdf`, 1 hal.)\n"
                "- [x] **03. Corrupt (2025) - Bad** - Utama. | **Status:** Tersedia (`03 - Corrupt.pdf`, 1 hal.)\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertEqual(data["missing_on_disk"], ["01 - Missing.pdf"])
            self.assertEqual(data["empty_files"], ["02 - Empty.pdf"])
            self.assertEqual([c["file"] for c in data["corrupt_pdfs"]], ["03 - Corrupt.pdf"])
            self.assertEqual(data["unlisted_on_disk"], ["99 - Unlisted.pdf"])

    def test_duplicate_ids_and_duplicate_pdf_mappings_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            pdf_name = "01 - Shared.pdf"
            (corpus / pdf_name).write_bytes(build_minimal_pdf("Shared document body text."))
            (corpus / "article-list.md").write_text(
                f"- [x] **01. First (2025) - One** - Utama. | **Status:** Tersedia (`{pdf_name}`, 1 hal.)\n"
                f"- [x] **01. Duplicate (2025) - Two** - Pendukung. | **Status:** Tersedia (`{pdf_name}`, 1 hal.)\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertEqual(data["duplicate_ids"], ["01"])
            self.assertTrue(len(data["duplicate_pdf_mappings"]) >= 1)

    def test_missing_utama_article_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            (corpus / "article-list.md").write_text(
                "- [ ] **01. Required (2025) - Utama Missing** - Utama. | **Status:** Belum tersedia\n",
                encoding="utf-8",
            )
            code, data = run_verifier(root, "--check-corpus")
            self.assertNotEqual(code, 0)
            self.assertFalse(data["ok"])
            self.assertEqual(data["missing_utama_ids"], ["01"])

    def test_zero_active_documents_valid_and_invalid_corpus(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            self._write_inactive_proposal(root)
            pdf_name = "01 - Alpha.pdf"
            (corpus / pdf_name).write_bytes(build_minimal_pdf("Valid synthetic paper."))
            (corpus / "article-list.md").write_text(
                f"- [x] **01. Alpha (2025) - Valid** - Utama. | **Status:** Tersedia (`{pdf_name}`, 1 hal.)\n",
                encoding="utf-8",
            )

            code_ok, data_ok = run_verifier(root, "--strict")
            self.assertEqual(code_ok, 0)
            self.assertTrue(data_ok["ok"])
            self.assertEqual(data_ok["status"], "no_active_documents")
            self.assertEqual(data_ok["skipped_inactive"], ["proposal"])
            self.assertTrue(data_ok["corpus"]["ok"])

            # Break corpus while still having zero active documents
            (corpus / pdf_name).unlink()
            code_bad, data_bad = run_verifier(root, "--strict")
            self.assertNotEqual(code_bad, 0)
            self.assertFalse(data_bad["ok"])
            self.assertEqual(data_bad["status"], "no_active_documents")
            self.assertFalse(data_bad["corpus"]["ok"])
            self.assertGreater(data_bad["corpus_errors"], 0)

    def test_unused_bibtex_error_in_strict_warning_in_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            pdf1 = "01 - Cited.pdf"
            pdf2 = "02 - Uncited.pdf"
            quote_text = "Multiple instance learning scores candidate audio chunks before backbone inference."
            (corpus / pdf1).write_bytes(build_minimal_pdf(quote_text))
            (corpus / pdf2).write_bytes(build_minimal_pdf("Secondary paper text for uncited entry."))
            (corpus / "article-list.md").write_text(
                f"- [x] **01. Cited (2025) - First** - Utama. | **Status:** Tersedia (`{pdf1}`, 1 hal.)\n"
                f"- [x] **02. Uncited (2025) - Second** - Pendukung. | **Status:** Tersedia (`{pdf2}`, 1 hal.)\n",
                encoding="utf-8",
            )

            doc = root / "latex" / "draft"
            doc.mkdir(parents=True, exist_ok=True)
            (doc / "document.json").write_text(
                json.dumps({"slug": "draft", "active": True, "status": "active"}),
                encoding="utf-8",
            )
            (doc / "main.tex").write_text(
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "Claim \\citeev{Cited2025}{ev-01}.\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            (doc / "references.bib").write_text(
                "@article{Cited2025, title={First}, author={Alpha}, year={2025}}\n"
                "@article{Uncited2025, title={Second}, author={Beta}, year={2025}}\n",
                encoding="utf-8",
            )
            (doc / "citations-evidence.json").write_text(
                json.dumps(
                    {
                        "ev-01": {
                            "citekey": "Cited2025",
                            "pdf": pdf1,
                            "page": 1,
                            "quote": quote_text,
                        },
                        "ev-02": {
                            "citekey": "Uncited2025",
                            "pdf": pdf2,
                            "page": 1,
                            "quote": "Secondary paper text for uncited entry.",
                        },
                    }
                ),
                encoding="utf-8",
            )

            code_strict, data_strict = run_verifier(root, "--doc", "draft", "--strict")
            self.assertNotEqual(code_strict, 0)
            self.assertFalse(data_strict["ok"])
            self.assertTrue(
                any("Uncited2025" in err for err in data_strict["results"][0]["errors"]),
                data_strict,
            )

            code_fast, data_fast = run_verifier(root, "--doc", "draft", "--fast")
            self.assertEqual(code_fast, 0)
            self.assertTrue(data_fast["ok"])
            self.assertTrue(
                any("Uncited2025" in warn for warn in data_fast["results"][0]["warnings"]),
                data_fast,
            )

    def test_quote_verification_strict_pass_and_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            pdf1 = "01 - QuoteCheck.pdf"
            quote_text = "Hard top-k selection runs the frozen backbone only on selected chunks."
            (corpus / pdf1).write_bytes(build_minimal_pdf(quote_text))
            (corpus / "article-list.md").write_text(
                f"- [x] **01. QuoteCheck (2025) - Exact** - Utama. | **Status:** Tersedia (`{pdf1}`, 1 hal.)\n",
                encoding="utf-8",
            )

            doc = root / "latex" / "draft"
            doc.mkdir(parents=True, exist_ok=True)
            (doc / "document.json").write_text(
                json.dumps({"slug": "draft", "active": True, "status": "active"}),
                encoding="utf-8",
            )
            (doc / "main.tex").write_text(
                "\\documentclass{article}\\begin{document}\\citeev{QC2025}{ev-qc}\\end{document}\n",
                encoding="utf-8",
            )
            (doc / "references.bib").write_text(
                "@article{QC2025, title={Exact}, author={Gamma}, year={2025}}\n",
                encoding="utf-8",
            )
            (doc / "citations-evidence.json").write_text(
                json.dumps(
                    {
                        "ev-qc": {
                            "citekey": "QC2025",
                            "pdf": pdf1,
                            "page": 1,
                            "quote": quote_text,
                        }
                    }
                ),
                encoding="utf-8",
            )

            code_pass, data_pass = run_verifier(root, "--strict")
            self.assertEqual(code_pass, 0)
            self.assertTrue(data_pass["ok"])

            # Mismatch quote must fail in strict mode
            (doc / "citations-evidence.json").write_text(
                json.dumps(
                    {
                        "ev-qc": {
                            "citekey": "QC2025",
                            "pdf": pdf1,
                            "page": 1,
                            "quote": "This fabricated quote does not exist anywhere on page one.",
                        }
                    }
                ),
                encoding="utf-8",
            )
            code_fail, data_fail = run_verifier(root, "--strict")
            self.assertNotEqual(code_fail, 0)
            self.assertFalse(data_fail["ok"])

    def test_active_empty_template_passes_strict_while_missing_evidence_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = self._setup_base_repo(root)
            pdf1 = "01 - Valid.pdf"
            (corpus / pdf1).write_bytes(build_minimal_pdf("Valid reference corpus document."))
            (corpus / "article-list.md").write_text(
                f"- [x] **01. Valid (2025) - Corpus** - Utama. | **Status:** Tersedia (`{pdf1}`, 1 hal.)\n",
                encoding="utf-8",
            )

            doc = root / "latex" / "proposal"
            doc.mkdir(parents=True, exist_ok=True)
            (doc / "document.json").write_text(
                json.dumps(
                    {
                        "slug": "proposal",
                        "active": True,
                        "status": "active",
                        "academicStatus": "draft-template",
                    }
                ),
                encoding="utf-8",
            )
            (doc / "main.tex").write_text(
                "\\documentclass{article}\\begin{document}[Draft kosong]\\end{document}\n",
                encoding="utf-8",
            )
            (doc / "references.bib").write_text("% empty\n", encoding="utf-8")
            (doc / "citations-evidence.json").write_text("{}\n", encoding="utf-8")

            code_ok, data_ok = run_verifier(root, "--doc", "proposal", "--strict")
            self.assertEqual(code_ok, 0)
            self.assertTrue(data_ok["ok"])
            self.assertEqual(data_ok["results"][0]["cited_keys_count"], 0)

            # Negative case: citation to unregistered evidence ID must still fail closed
            (doc / "main.tex").write_text(
                "\\documentclass{article}\\begin{document}\\citeev{Missing2025}{ev-missing}\\end{document}\n",
                encoding="utf-8",
            )
            code_bad, data_bad = run_verifier(root, "--doc", "proposal", "--strict")
            self.assertNotEqual(code_bad, 0)
            self.assertFalse(data_bad["ok"])


if __name__ == "__main__":
    unittest.main()
