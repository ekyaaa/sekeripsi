import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from revision_server import RevisionStore


class RevisionStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo_root = Path(self._tmp.name)
        (self.repo_root / "web" / "src" / "generated").mkdir(parents=True)
        (self.repo_root / "web" / "public" / "compiled").mkdir(parents=True)
        self._write_live_build("proposal", "hash_v1", b"%PDF-1.4 v1")
        self.store = RevisionStore(self.repo_root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_live_build(self, slug: str, source_hash: str, pdf_bytes: bytes) -> None:
        doc_json = {
            "meta": {"slug": slug, "title": "Test"},
            "sourceHash": source_hash,
            "pdfOverlay": {"totalPages": 12},
        }
        (self.repo_root / "web" / "src" / "generated" / f"{slug}.json").write_text(
            json.dumps(doc_json), encoding="utf-8"
        )
        (self.repo_root / "web" / "public" / "compiled" / f"{slug}.pdf").write_bytes(pdf_bytes)

    def test_journal_mode_is_delete_for_git_safety(self) -> None:
        with sqlite3.connect(str(self.store.db_path)) as conn:
            mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
        self.assertEqual(str(mode).lower(), "delete")

    def test_auto_freeze_dedup_and_rebuild_immutability(self) -> None:
        h1 = self.store.create_highlight(
            {
                "docSlug": "proposal",
                "sourceHash": "hash_v1",
                "page": 3,
                "mode": "text",
                "rects": [{"left": 0.1, "top": 0.2, "width": 0.5, "height": 0.03}],
                "quotedText": "Rumusan masalah belum fokus",
                "sectionId": "bab-1",
                "sectionLabel": "1.2 Rumusan Masalah",
                "color": "red",
                "category": "concept",
                "reviewer": "Dospem 1",
                "comment": "Pertajam rumusan masalah",
            }
        )
        h2 = self.store.create_highlight(
            {
                "docSlug": "proposal",
                "sourceHash": "hash_v1",
                "page": 4,
                "mode": "area",
                "rects": [{"left": 0.2, "top": 0.3, "width": 0.6, "height": 0.25}],
                "color": "blue",
                "category": "layout",
                "reviewer": "Dospem 1",
                "comment": "Tabel terpotong",
            }
        )
        self.assertEqual(h1["snapshotId"], h2["snapshotId"])
        snap_pdf = self.store.get_snapshot_file(h1["snapshotId"], "pdf")
        self.assertEqual(snap_pdf.read_bytes(), b"%PDF-1.4 v1")

        # Simulate LaTeX edit and rebuild changing live build to hash_v2
        self._write_live_build("proposal", "hash_v2", b"%PDF-1.4 v2 edited")

        # Frozen snapshot PDF must remain v1
        self.assertEqual(snap_pdf.read_bytes(), b"%PDF-1.4 v1")

        # Stale sourceHash in client must raise RuntimeError (409 Conflict)
        with self.assertRaises(RuntimeError):
            self.store.create_highlight(
                {
                    "docSlug": "proposal",
                    "sourceHash": "hash_v1",
                    "page": 2,
                    "mode": "text",
                    "rects": [{"left": 0.1, "top": 0.1, "width": 0.3, "height": 0.02}],
                    "color": "amber",
                    "category": "clarity",
                    "comment": "Stale build",
                }
            )

    def test_status_transition_events_and_prune_on_delete(self) -> None:
        h = self.store.create_highlight(
            {
                "docSlug": "proposal",
                "sourceHash": "hash_v1",
                "page": 2,
                "mode": "text",
                "rects": [{"left": 0.1, "top": 0.2, "width": 0.4, "height": 0.02}],
                "color": "amber",
                "category": "clarity",
                "comment": "Perjelas batasan",
            }
        )
        updated = self.store.update_highlight(
            h["id"],
            {
                "status": "resolved",
                "resolutionNote": "Sudah diperjelas di paragraf 2",
                "activeSourceHash": "hash_v2",
            },
        )
        self.assertEqual(updated["status"], "resolved")
        self.assertEqual(updated["resolvedSourceHash"], "hash_v2")
        self.assertEqual(len(updated["events"]), 2)
        self.assertEqual(updated["events"][1]["eventType"], "resolved")

        md = self.store.export_markdown(doc_slug="proposal")
        self.assertIn("Sudah diperjelas di paragraf 2", md)

        res = self.store.delete_highlight(h["id"])
        self.assertTrue(res["prunedSnapshot"])
        self.assertEqual(self.store.list_snapshots("proposal"), [])

    def test_export_static_bundle(self) -> None:
        h = self.store.create_highlight(
            {
                "docSlug": "proposal",
                "sourceHash": "hash_v1",
                "page": 2,
                "mode": "text",
                "rects": [{"left": 0.1, "top": 0.2, "width": 0.4, "height": 0.02}],
                "color": "red",
                "category": "concept",
                "comment": "Cek static export",
            }
        )
        export_dir = self.repo_root / "web" / "public" / "revisions-static"
        summary = self.store.export_static(export_dir)
        self.assertEqual(summary["snapshotCount"], 1)
        self.assertEqual(summary["highlightCount"], 1)
        manifest = json.loads((export_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["readOnly"])
        self.assertEqual(manifest["highlights"][0]["id"], h["id"])
        snap_pdf = export_dir / "snapshots" / "proposal" / h["snapshotId"] / "document.pdf"
        self.assertEqual(snap_pdf.read_bytes(), b"%PDF-1.4 v1")


class RevisionHttpServerTest(unittest.TestCase):
    def setUp(self) -> None:
        import threading
        from http.server import ThreadingHTTPServer
        from revision_server import make_handler

        self._tmp = tempfile.TemporaryDirectory()
        self.repo_root = Path(self._tmp.name)
        (self.repo_root / "web" / "src" / "generated").mkdir(parents=True)
        (self.repo_root / "web" / "public" / "compiled").mkdir(parents=True)
        (self.repo_root / "web" / "src" / "generated" / "proposal.json").write_text(
            json.dumps({"meta": {"slug": "proposal"}, "sourceHash": "http_hash_1", "pdfOverlay": {"totalPages": 5}}),
            encoding="utf-8",
        )
        (self.repo_root / "web" / "public" / "compiled" / "proposal.pdf").write_bytes(b"%PDF-1.4 http")

        self.store = RevisionStore(self.repo_root)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.store))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self._tmp.cleanup()

    def test_http_roundtrip(self) -> None:
        import urllib.request

        base = f"http://127.0.0.1:{self.port}"
        with urllib.request.urlopen(f"{base}/api/health") as resp:
            self.assertEqual(resp.status, 200)
            self.assertTrue(json.loads(resp.read().decode("utf-8"))["ok"])

        req = urllib.request.Request(
            f"{base}/api/highlights",
            data=json.dumps(
                {
                    "docSlug": "proposal",
                    "sourceHash": "http_hash_1",
                    "page": 1,
                    "mode": "text",
                    "rects": [{"left": 0.1, "top": 0.2, "width": 0.3, "height": 0.04}],
                    "quotedText": "Contoh kutipan",
                    "color": "red",
                    "category": "concept",
                    "reviewer": "Dospem 1",
                    "comment": "Cek kalimat ini",
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 201)
            created = json.loads(resp.read().decode("utf-8"))["highlight"]

        with urllib.request.urlopen(f"{base}/api/snapshots/{created['snapshotId']}/pdf") as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(resp.read(), b"%PDF-1.4 http")


if __name__ == "__main__":
    unittest.main()
