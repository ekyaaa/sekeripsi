#!/usr/bin/env python3
"""Regression tests for sync_docs.py covering template preview, frontmatter, citations, and fail-closed sync."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parent / "sync_docs.py"


def build_minimal_pdf(text: str) -> bytes:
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
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return bytes(out)


def run_sync(repo_root: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT_PATH),
            "--repo-root",
            str(repo_root),
            "--out-dir",
            "web/src/generated",
            "--public-dir",
            "web/public",
        ],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


class SyncDocsRegressionTests(unittest.TestCase):
    def _create_proposal_fixture(
        self,
        root: Path,
        *,
        active: bool = True,
        status: str = "active",
        title: str = "Judul Uji Template Penelitian",
        author: str = "Nama Peneliti Uji",
        nim: str = "2341720111",
        year: int = 2026,
        section_body: str = "[Draft kosong: isi belum ditulis.]",
        bib_content: str = "% empty\n",
        evidences: dict | None = None,
    ) -> Path:
        corpus = root / "articles" / "proposal"
        corpus.mkdir(parents=True, exist_ok=True)
        preset_dir = root / "docs" / "layout-presets"
        preset_dir.mkdir(parents=True, exist_ok=True)
        real_preset = Path(__file__).resolve().parents[4] / "docs" / "layout-presets" / "polinema-penelitian-proposal.json"
        (preset_dir / "polinema-penelitian-proposal.json").write_text(
            real_preset.read_text(encoding="utf-8"), encoding="utf-8"
        )
        doc = root / "latex" / "proposal"
        (doc / "sections").mkdir(parents=True, exist_ok=True)
        (doc / "tables").mkdir(parents=True, exist_ok=True)
        (doc / "document.json").write_text(
            json.dumps(
                {
                    "slug": "proposal",
                    "active": active,
                    "status": status,
                    "academicStatus": "draft-template",
                    "academicStatusLabel": "Draf Template Kosong (Belum Disahkan)",
                    "title": title,
                    "shortTitle": "Proposal Skripsi",
                    "type": "proposal",
                    "layoutPreset": "polinema-penelitian-proposal",
                    "author": author,
                    "nim": nim,
                    "programStudi": "PROGRAM STUDI TEKNIK INFORMATIKA",
                    "jurusan": "JURUSAN TEKNOLOGI INFORMASI",
                    "institution": "Politeknik Negeri Malang",
                    "year": year,
                    "order": 1,
                    "entry": "main.tex",
                    "bibliography": "references.bib",
                    "evidenceFile": "citations-evidence.json",
                }
            ),
            encoding="utf-8",
        )
        (doc / "main.tex").write_text(
            "\\documentclass[12pt,a4paper]{article}\n"
            "\\begin{document}\n"
            "\\begin{titlepage}\n"
            f"  {{\\fontsize{{14}}{{24}}\\selectfont\\bfseries {title.upper()}\\par}}\n"
            f"  {{\\fontsize{{12}}{{20.7}}\\selectfont\\bfseries {author} \\quad NIM. {nim}\\par}}\n"
            f"  {{\\fontsize{{14}}{{24}}\\selectfont\\bfseries {year}\\par}}\n"
            "\\end{titlepage}\n"
            "% WEB_SKIP_START\n"
            "HALAMAN PENGESAHAN\n"
            "Proposal Skripsi ini telah diuji pada tanggal [Tanggal Ujian]\n"
            "1. & Pembimbing & : \\underline{[Nama Pembimbing Utama]} & \\\\\n"
            "   & Utama      & \\phantom{: }NIP. [NIP Pembimbing Utama] & \\ldots \\\\\n"
            "2. & Pembahas I & : \\underline{[Nama Pembahas I]} & \\\\\n"
            "   &            & \\phantom{: }NIP. [NIP Pembahas I] & \\ldots \\\\\n"
            "3. & Pembahas II & : \\underline{[Nama Pembahas II]} & \\\\\n"
            "   &             & \\phantom{: }NIP. [NIP Pembahas II] & \\ldots \\\\\n"
            "Teknologi Informasi & Teknik Informatika \\\\[1.8cm]\n"
            "\\underline{[Nama Ketua Jurusan]} & \\underline{[Nama Ketua Program Studi]} \\\\\n"
            "NIP. [NIP Ketua Jurusan] & NIP. [NIP Ketua Program Studi]\n"
            "[Status naskah: Draf template kosong untuk konsultasi (belum disahkan)]\n"
            "% WEB_SKIP_END\n"
            "\\tableofcontents\n"
            "\\listoffigures\n"
            "\\listoftables\n"
            "\\input{sections/01-pendahuluan.tex}\n"
            "\\ifhasactivecitations\n"
            "  \\printbibliography[heading=polinemabib,title={DAFTAR PUSTAKA}]\n"
            "\\else\n"
            "  \\clearpage\n"
            "  DAFTAR PUSTAKA\n"
            "\\fi\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
        (doc / "sections" / "01-pendahuluan.tex").write_text(
            "\\section{BAB I. PENDAHULUAN}\n"
            "\\label{sec:bab1-pendahuluan}\n"
            "\\subsection{Latar Belakang}\n"
            f"{section_body}\n"
            "\\input{tables/penelitian-terdahulu.tex}\n",
            encoding="utf-8",
        )
        (doc / "tables" / "penelitian-terdahulu.tex").write_text(
            "\\begingroup\n"
            "\\singlespacing\\small\n"
            "\\renewcommand{\\arraystretch}{1.25}\n"
            "\\begin{longtable}{|p{3cm}|p{3cm}|}\n"
            "\\caption{Ringkasan Studi Literatur} \\label{tab:studi-literatur} \\\\\n"
            "\\hline\n"
            "\\textbf{Peneliti (Tahun)} & \\textbf{Metode} \\\\\n"
            "\\hline\n"
            "\\endfirsthead\n"
            "\\hline\n"
            "\\textbf{Peneliti (Tahun)} & \\textbf{Metode} \\\\\n"
            "\\hline\n"
            "\\endhead\n"
            "\\hline\n"
            "\\endlastfoot\n"
            "[Belum diisi] & [Belum diisi] \\\\\n"
            "\\end{longtable}\n"
            "\\endgroup\n",
            encoding="utf-8",
        )
        (doc / "references.bib").write_text(bib_content, encoding="utf-8")
        (doc / "citations-evidence.json").write_text(
            json.dumps(evidences or {}), encoding="utf-8"
        )
        return doc

    def test_active_draft_template_and_placeholder_approval_and_longtable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_proposal_fixture(root, active=True, status="active")

            # Add compiled output in output/proposal/
            out_dir = root / "output" / "proposal"
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "main.pdf").write_bytes(build_minimal_pdf("Compiled proposal draft."))
            (out_dir / "main.aux").write_text(
                "\\newlabel{sec:bab1-pendahuluan}{{1}{1}{}{}{}}\n"
                "\\newlabel{tab:studi-literatur}{{1.1}{1}{}{}{}}\n",
                encoding="utf-8",
            )
            (out_dir / "main.toc").write_text(
                "\\contentsline {section}{HALAMAN PENGESAHAN}{ii}{}\n"
                "\\contentsline {section}{DAFTAR ISI}{iii}{}\n"
                "\\contentsline {section}{DAFTAR GAMBAR}{iv}{}\n"
                "\\contentsline {section}{DAFTAR TABEL}{v}{}\n"
                "\\contentsline {section}{DAFTAR PUSTAKA}{2}{}\n",
                encoding="utf-8",
            )

            proc = run_sync(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)

            index = json.loads((root / "web/src/generated/index.json").read_text(encoding="utf-8"))
            self.assertEqual(len(index["documents"]), 1)
            self.assertEqual(index["documents"][0]["academicStatus"], "draft-template")
            self.assertEqual(index["documents"][0]["compiledPdfUrl"], "/compiled/proposal.pdf")

            payload = json.loads((root / "web/src/generated/proposal.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["layoutSpec"]["id"], "polinema-penelitian-proposal")
            self.assertEqual(payload["layoutSpec"]["marginsCm"]["left"], 4.0)
            approval = payload["frontmatter"]["approval"]
            self.assertEqual(approval["kajur"]["name"], "[Nama Ketua Jurusan]")
            self.assertEqual(approval["kaprodi"]["name"], "[Nama Ketua Program Studi]")
            self.assertEqual(approval["approvers"][0]["name"], "[Nama Pembimbing Utama]")
            self.assertIn("Draf template kosong", approval["draftNotice"])
            self.assertEqual(payload["compiledPagination"]["frontmatterPages"]["approval"], "ii")
            self.assertEqual(payload["compiledPagination"]["frontmatterPages"]["toc"], "iii")
            self.assertEqual(payload["compiledPagination"]["idToPage"]["tab:studi-literatur"], "1")

            table_blocks = [b for b in payload["blocks"] if b["type"] == "table"]
            self.assertEqual(len(table_blocks), 1)
            self.assertEqual(len(table_blocks[0]["headers"]), 2)
            self.assertEqual(len(table_blocks[0]["rows"]), 1)
            self.assertTrue((root / "web/public/compiled/proposal.pdf").is_file())
            self.assertIsNotNone(payload.get("pdfOverlay"))
            self.assertEqual(payload["pdfOverlay"]["totalPages"], 1)

    def test_inactive_document_produces_clean_empty_state_and_cleans_stale_assets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = self._create_proposal_fixture(root, active=True, status="active")
            self.assertEqual(run_sync(root).returncode, 0)
            self.assertTrue((root / "web/src/generated/proposal.json").is_file())

            # Deactivate document
            manifest = json.loads((doc / "document.json").read_text(encoding="utf-8"))
            manifest["active"] = False
            manifest["status"] = "inactive"
            (doc / "document.json").write_text(json.dumps(manifest), encoding="utf-8")

            proc = run_sync(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            index = json.loads((root / "web/src/generated/index.json").read_text(encoding="utf-8"))
            self.assertEqual(index, {"documents": []})
            self.assertFalse((root / "web/src/generated/proposal.json").exists())

    def test_metadata_drift_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = self._create_proposal_fixture(root, active=True, status="active")
            manifest = json.loads((doc / "document.json").read_text(encoding="utf-8"))
            manifest["title"] = "Judul Berbeda Yang Tidak Cocok Dengan Main Tex"
            (doc / "document.json").write_text(json.dumps(manifest), encoding="utf-8")

            proc = run_sync(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Metadata drift", proc.stderr)

    def test_citation_fixture_sync_and_cleanup_and_missing_pdf_negative_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf_name = "01 - Sample (2025) - Verified.pdf"
            self._create_proposal_fixture(
                root,
                section_body="Klaim uji \\citeclaim{teks klaim terverifikasi}{Sample2025}{ev-sample-01}.",
                bib_content="@article{Sample2025, author={Alpha, A.}, year={2025}, title={Verified Study}}\n",
                evidences={
                    "ev-sample-01": {
                        "citekey": "Sample2025",
                        "pdf": pdf_name,
                        "page": 1,
                        "quote": "Verified verbatim excerpt from local PDF.",
                    }
                },
            )

            # Negative case: missing PDF must fail closed
            proc_fail = run_sync(root)
            self.assertNotEqual(proc_fail.returncode, 0)
            self.assertIn("missing or empty", proc_fail.stderr)

            # Positive case: provide PDF -> sync succeeds and copies PDF
            (root / "articles/proposal" / pdf_name).write_bytes(
                build_minimal_pdf("Verified verbatim excerpt from local PDF.")
            )
            proc_ok = run_sync(root)
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stderr)
            self.assertTrue((root / "web/public/pdfs" / pdf_name).is_file())
            payload = json.loads((root / "web/src/generated/proposal.json").read_text(encoding="utf-8"))
            self.assertEqual(len(payload["bibliography"]), 1)
            self.assertIn("ev-sample-01", payload["evidences"])

            # Cleanup fixture -> synced PDF must be deleted cleanly
            (root / "latex/proposal/sections/01-pendahuluan.tex").write_text(
                "\\section{BAB I. PENDAHULUAN}\n[Draft kosong]\n", encoding="utf-8"
            )
            (root / "latex/proposal/references.bib").write_text("% empty\n", encoding="utf-8")
            (root / "latex/proposal/citations-evidence.json").write_text("{}\n", encoding="utf-8")
            proc_clean = run_sync(root)
            self.assertEqual(proc_clean.returncode, 0, proc_clean.stderr)
            self.assertFalse((root / "web/public/pdfs" / pdf_name).exists())

    def test_shared_layout_spec_matches_actual_latex_config(self) -> None:
        repo_root = Path(__file__).resolve().parents[4]
        spec = json.loads(
            (repo_root / "docs/layout-presets/polinema-penelitian-proposal.json").read_text(encoding="utf-8")
        )
        pkg = (repo_root / "latex/proposal/config/packages.tex").read_text(encoding="utf-8")
        fmt = (repo_root / "latex/proposal/config/formatting.tex").read_text(encoding="utf-8")
        self.assertIn(f"left={spec['marginsCm']['left']:.2f}cm", pkg)
        self.assertIn(f"right={spec['marginsCm']['right']:.2f}cm", pkg)
        self.assertIn(f"top={spec['marginsCm']['top']:.2f}cm", pkg)
        self.assertIn(f"bottom={spec['marginsCm']['bottom']:.2f}cm", pkg)
        self.assertIn(f"\\setlength{{\\parindent}}{{{spec['typography']['paragraphIndentCm']:.2f}cm}}", fmt)
        self.assertIn(f"\\setlength{{\\bibhang}}{{{spec['bibliography']['hangingIndentCm']:.2f}cm}}", fmt)
        self.assertIn(f"\\titlespacing*{{\\section}}{{0pt}}{{0pt}}{{{spec['headings']['h1']['afterPt']}pt}}", fmt)
        self.assertIn(f"\\titlespacing*{{\\subsection}}{{0pt}}{{{spec['headings']['h2']['beforePt']}pt}}{{0pt}}", fmt)
        self.assertIn(f"\\titlespacing*{{\\subsubsection}}{{0pt}}{{{spec['headings']['h3']['beforePt']}pt}}{{0pt}}", fmt)


if __name__ == "__main__":
    unittest.main()
