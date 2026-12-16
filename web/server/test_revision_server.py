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

    def test_status_transition_soft_delete_restore_and_immutable_snapshot(self) -> None:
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
        self.assertTrue(res["softDeleted"])
        self.assertFalse(res["prunedSnapshot"])
        self.assertEqual(len(self.store.list_snapshots("proposal")), 1)
        self.assertEqual(self.store.list_highlights("proposal"), [])

        with_deleted = self.store.list_highlights("proposal", include_deleted=True)
        self.assertEqual(len(with_deleted), 1)
        self.assertIsNotNone(with_deleted[0]["deletedAt"])
        self.assertEqual(with_deleted[0]["events"][-1]["eventType"], "deleted")

        restored = self.store.restore_highlight(h["id"])
        self.assertIsNone(restored["deletedAt"])
        self.assertEqual(restored["events"][-1]["eventType"], "restored")
        self.assertEqual(len(self.store.list_highlights("proposal")), 1)

    def test_migration_from_v1_to_v2_preserves_data_and_creates_backup(self) -> None:
        v1_dir = Path(self._tmp.name) / "v1_data"
        v1_dir.mkdir(parents=True, exist_ok=True)
        v1_db = v1_dir / "revisions.db"
        with sqlite3.connect(str(v1_db)) as conn:
            conn.executescript(
                """
                PRAGMA foreign_keys = ON;
                CREATE TABLE snapshots (
                  id TEXT PRIMARY KEY,
                  doc_slug TEXT NOT NULL,
                  source_hash TEXT NOT NULL,
                  label TEXT NOT NULL DEFAULT '',
                  reviewer TEXT NOT NULL DEFAULT '',
                  session_date TEXT NOT NULL,
                  git_commit TEXT,
                  total_pages INTEGER NOT NULL DEFAULT 0,
                  pdf_rel_path TEXT NOT NULL,
                  json_rel_path TEXT NOT NULL,
                  pinned INTEGER NOT NULL DEFAULT 0,
                  created_at TEXT NOT NULL,
                  UNIQUE(doc_slug, source_hash)
                );
                CREATE TABLE users (
                  id TEXT PRIMARY KEY,
                  username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                  display_name TEXT NOT NULL,
                  role TEXT NOT NULL CHECK (role IN ('student', 'supervisor')),
                  is_admin INTEGER NOT NULL DEFAULT 0,
                  password_hash TEXT NOT NULL,
                  active INTEGER NOT NULL DEFAULT 1,
                  created_at TEXT NOT NULL,
                  updated_at TEXT NOT NULL
                );
                CREATE TABLE auth_sessions (
                  id TEXT PRIMARY KEY,
                  token_hash TEXT NOT NULL UNIQUE,
                  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                  user_agent TEXT NOT NULL DEFAULT '',
                  created_ip TEXT NOT NULL DEFAULT '',
                  expires_at TEXT NOT NULL,
                  revoked_at TEXT,
                  created_at TEXT NOT NULL,
                  last_seen_at TEXT NOT NULL
                );
                CREATE TABLE magic_links (
                  id TEXT PRIMARY KEY,
                  token_hash TEXT NOT NULL UNIQUE,
                  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                  label TEXT NOT NULL DEFAULT '',
                  expires_at TEXT NOT NULL,
                  max_uses INTEGER,
                  use_count INTEGER NOT NULL DEFAULT 0,
                  revoked_at TEXT,
                  created_by_user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
                  created_at TEXT NOT NULL,
                  last_used_at TEXT
                );
                CREATE TABLE highlights (
                  id TEXT PRIMARY KEY,
                  snapshot_id TEXT NOT NULL REFERENCES snapshots(id) ON DELETE CASCADE,
                  doc_slug TEXT NOT NULL,
                  page INTEGER NOT NULL,
                  mode TEXT NOT NULL CHECK (mode IN ('text', 'area')),
                  rects_json TEXT NOT NULL,
                  quoted_text TEXT NOT NULL DEFAULT '',
                  section_id TEXT,
                  section_label TEXT,
                  color TEXT NOT NULL CHECK (color IN ('red', 'amber', 'blue')),
                  category TEXT NOT NULL CHECK (category IN ('concept', 'clarity', 'typo', 'citation', 'layout')),
                  reviewer TEXT NOT NULL DEFAULT '',
                  comment TEXT NOT NULL,
                  status TEXT NOT NULL CHECK (status IN ('open', 'in_progress', 'resolved', 'wont_fix')) DEFAULT 'open',
                  resolution_note TEXT NOT NULL DEFAULT '',
                  resolved_source_hash TEXT,
                  created_by_user_id TEXT,
                  created_by_name TEXT NOT NULL DEFAULT '',
                  created_by_role TEXT NOT NULL DEFAULT '',
                  updated_by_user_id TEXT,
                  updated_by_name TEXT NOT NULL DEFAULT '',
                  created_at TEXT NOT NULL,
                  updated_at TEXT NOT NULL
                );
                CREATE TABLE revision_events (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  highlight_id TEXT NOT NULL REFERENCES highlights(id) ON DELETE CASCADE,
                  event_type TEXT NOT NULL CHECK (event_type IN ('created', 'status_changed', 'edited', 'resolved')),
                  from_status TEXT,
                  to_status TEXT,
                  note TEXT NOT NULL DEFAULT '',
                  source_hash TEXT,
                  actor_user_id TEXT,
                  actor_name TEXT NOT NULL DEFAULT '',
                  actor_role TEXT NOT NULL DEFAULT '',
                  created_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "INSERT INTO snapshots VALUES ('s1','proposal','h1','Draft 1','Bu Bella','2026-12-10','c111',10,'snapshots/proposal/s1/document.pdf','snapshots/proposal/s1/document.json',1,'2026-12-10T10:00:00Z')"
            )
            conn.execute(
                "INSERT INTO snapshots VALUES ('s2','proposal','h2','Draft 2','Ekya','2026-12-12','c222',12,'snapshots/proposal/s2/document.pdf','snapshots/proposal/s2/document.json',1,'2026-12-12T10:00:00Z')"
            )
            conn.execute(
                "INSERT INTO users VALUES ('u1','atmin','Ekya','student',1,'scrypt$16384$8$1$aa$bb',1,'2026-12-10T09:00:00Z','2026-12-10T09:00:00Z')"
            )
            conn.execute(
                "INSERT INTO users VALUES ('u2','bubella','Bu Bella','supervisor',0,'scrypt$16384$8$1$aa$bb',1,'2026-12-10T09:00:00Z','2026-12-10T09:00:00Z')"
            )
            conn.execute(
                "INSERT INTO magic_links VALUES ('ml1','thash','u2','Link Awal','2026-12-20T00:00:00Z',5,1,NULL,'u1','2026-12-10T09:00:00Z',NULL)"
            )
            conn.execute(
                "INSERT INTO auth_sessions VALUES ('ses1','shash','u2','UA','1.2.3.4','2026-12-30T00:00:00Z',NULL,'2026-12-10T09:05:00Z','2026-12-10T09:05:00Z')"
            )
            conn.execute(
                "INSERT INTO highlights VALUES ('hl1','s1','proposal',1,'text','[{\"left\":0.1,\"top\":0.1,\"width\":0.2,\"height\":0.02}]','q1','bab-1','Bab I','red','concept','Bu Bella','Perbaiki','resolved','Sudah','h2','u2','Bu Bella','supervisor','u1','Ekya','2026-12-10T10:05:00Z','2026-12-12T11:00:00Z')"
            )
            conn.execute(
                "INSERT INTO highlights VALUES ('hl2','s1','proposal',2,'text','[{\"left\":0.1,\"top\":0.2,\"width\":0.2,\"height\":0.02}]','q2','bab-1','Bab I','amber','clarity','Bu Bella','Perjelas','open','',NULL,'u2','Bu Bella','supervisor','u2','Bu Bella','2026-12-10T10:10:00Z','2026-12-10T10:10:00Z')"
            )
            conn.execute(
                "INSERT INTO revision_events (highlight_id, event_type, from_status, to_status, note, source_hash, actor_user_id, actor_name, actor_role, created_at) VALUES ('hl1','created',NULL,'open','Perbaiki','h1','u2','Bu Bella','supervisor','2026-12-10T10:05:00Z')"
            )
            conn.execute(
                "INSERT INTO revision_events (highlight_id, event_type, from_status, to_status, note, source_hash, actor_user_id, actor_name, actor_role, created_at) VALUES ('hl1','resolved','open','resolved','Sudah','h2','u1','Ekya','student','2026-12-12T11:00:00Z')"
            )
            conn.execute(
                "INSERT INTO revision_events (highlight_id, event_type, from_status, to_status, note, source_hash, actor_user_id, actor_name, actor_role, created_at) VALUES ('hl2','created',NULL,'open','Perjelas','h1','u2','Bu Bella','supervisor','2026-12-10T10:10:00Z')"
            )

        migrated = RevisionStore(self.repo_root, data_dir=v1_dir)
        backups = list(v1_dir.glob("revisions.pre-m002-*.bak"))
        self.assertEqual(len(backups), 1)

        with sqlite3.connect(str(migrated.db_path)) as conn:
            versions = [r[0] for r in conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()]
            snaps = conn.execute("SELECT id, version_number, parent_snapshot_id FROM snapshots ORDER BY version_number").fetchall()
            hl1 = conn.execute("SELECT resolved_snapshot_id, resolved_git_commit FROM highlights WHERE id = 'hl1'").fetchone()
            ev_count = conn.execute("SELECT COUNT(*) FROM revision_events").fetchone()[0]
        self.assertEqual(versions, [1, 2])
        self.assertEqual([(s[0], s[1], s[2]) for s in snaps], [("s1", 1, None), ("s2", 2, "s1")])
        self.assertEqual(hl1[0], "s2")
        self.assertEqual(hl1[1], "c222")
        self.assertEqual(ev_count, 3)

        # Verify new v2 event types work on migrated DB
        replied = migrated.add_comment("hl2", "Catatan balasan pasca migrasi", actor={"id": "u1", "displayName": "Ekya", "role": "student"})
        self.assertEqual(replied["events"][-1]["eventType"], "commented")
        reopened = migrated.update_highlight("hl1", {"status": "open", "resolutionNote": "Perlu dicek lagi"}, actor={"id": "u2", "displayName": "Bu Bella", "role": "supervisor"})
        self.assertEqual(reopened["events"][-1]["eventType"], "reopened")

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

    def test_legacy_schema_migration(self) -> None:
        legacy_dir = Path(self._tmp.name) / "legacy_data"
        legacy_dir.mkdir(parents=True, exist_ok=True)
        legacy_db = legacy_dir / "revisions.db"
        with sqlite3.connect(str(legacy_db)) as conn:
            conn.executescript(
                """
                CREATE TABLE snapshots (
                  id TEXT PRIMARY KEY,
                  doc_slug TEXT NOT NULL,
                  source_hash TEXT NOT NULL,
                  label TEXT NOT NULL DEFAULT '',
                  reviewer TEXT NOT NULL DEFAULT '',
                  session_date TEXT NOT NULL,
                  git_commit TEXT,
                  total_pages INTEGER NOT NULL DEFAULT 0,
                  pdf_rel_path TEXT NOT NULL,
                  json_rel_path TEXT NOT NULL,
                  pinned INTEGER NOT NULL DEFAULT 0,
                  created_at TEXT NOT NULL
                );
                CREATE TABLE highlights (
                  id TEXT PRIMARY KEY,
                  snapshot_id TEXT NOT NULL,
                  doc_slug TEXT NOT NULL,
                  page INTEGER NOT NULL,
                  mode TEXT NOT NULL,
                  rects_json TEXT NOT NULL,
                  quoted_text TEXT NOT NULL DEFAULT '',
                  section_id TEXT,
                  section_label TEXT,
                  color TEXT NOT NULL,
                  category TEXT NOT NULL,
                  reviewer TEXT NOT NULL DEFAULT '',
                  comment TEXT NOT NULL,
                  status TEXT NOT NULL DEFAULT 'open',
                  resolution_note TEXT NOT NULL DEFAULT '',
                  resolved_source_hash TEXT,
                  created_at TEXT NOT NULL,
                  updated_at TEXT NOT NULL
                );
                CREATE TABLE revision_events (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  highlight_id TEXT NOT NULL,
                  event_type TEXT NOT NULL,
                  from_status TEXT,
                  to_status TEXT,
                  note TEXT NOT NULL DEFAULT '',
                  source_hash TEXT,
                  created_at TEXT NOT NULL
                );
                """
            )
        migrated = RevisionStore(self.repo_root, data_dir=legacy_dir)
        with sqlite3.connect(str(migrated.db_path)) as conn:
            hl_cols = {r[1] for r in conn.execute("PRAGMA table_info(highlights)").fetchall()}
            ev_cols = {r[1] for r in conn.execute("PRAGMA table_info(revision_events)").fetchall()}
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        self.assertIn("created_by_user_id", hl_cols)
        self.assertIn("actor_name", ev_cols)
        self.assertTrue({"users", "auth_sessions", "magic_links"}.issubset(tables))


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


class RevisionAuthHttpServerTest(unittest.TestCase):
    def setUp(self) -> None:
        import http.cookiejar
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer
        from revision_server import make_handler

        self._tmp = tempfile.TemporaryDirectory()
        self.repo_root = Path(self._tmp.name) / "app"
        self.data_dir = Path(self._tmp.name) / "data"
        (self.repo_root / "web" / "src" / "generated").mkdir(parents=True)
        (self.repo_root / "web" / "public" / "compiled").mkdir(parents=True)
        (self.repo_root / "web" / "src" / "generated" / "proposal.json").write_text(
            json.dumps({"meta": {"slug": "proposal"}, "sourceHash": "auth_hash_1", "pdfOverlay": {"totalPages": 5}}),
            encoding="utf-8",
        )
        (self.repo_root / "web" / "src" / "generated" / "deploy-commit.txt").write_text("deadbeef\n", encoding="utf-8")
        (self.repo_root / "web" / "public" / "compiled" / "proposal.pdf").write_bytes(b"%PDF-1.4 auth")

        self.store = RevisionStore(self.repo_root, data_dir=self.data_dir)
        self.admin = self.store.create_user(
            username="atmin",
            display_name="Ekya (Mahasiswa)",
            role="student",
            password="pass-atmin-secure",
            is_admin=True,
        )
        self.dospem = self.store.create_user(
            username="bubella",
            display_name="Bu Bella",
            role="supervisor",
            password="pass-dospem-secure",
            is_admin=False,
        )

        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            make_handler(self.store, auth_mode="required", trust_proxy=True, secure_cookies=False),
        )
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

        self.admin_jar = http.cookiejar.CookieJar()
        self.admin_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.admin_jar))
        self.dospem_jar = http.cookiejar.CookieJar()
        self.dospem_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.dospem_jar))
        self.anon_opener = urllib.request.build_opener()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self._tmp.cleanup()

    def _req(
        self,
        opener,
        method: str,
        path: str,
        body=None,
        csrf: bool = True,
        extra_headers=None,
    ):
        import urllib.error
        import urllib.request

        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        else:
            data = None
        if csrf:
            headers["X-Requested-With"] = "sekeripsi-web"
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(f"{self.base}{path}", data=data, headers=headers, method=method)
        try:
            with opener.open(req) as resp:
                return resp.status, dict(resp.headers.items()), resp.read()
        except urllib.error.HTTPError as err:
            return err.code, dict(err.headers.items()), err.read()

    def test_wal_mode_and_git_commit_fallback(self) -> None:
        with sqlite3.connect(str(self.store.db_path)) as conn:
            mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
        self.assertEqual(str(mode).lower(), "wal")
        self.assertEqual(self.store._current_git_commit(), "deadbeef")

    def test_cli_data_dir_respected_for_auth_subcommands(self) -> None:
        import contextlib
        import io
        import os
        import revision_server

        cli_data_dir = Path(self._tmp.name) / "cli_custom_data"
        os.environ["TEST_CLI_PW"] = "cli-password-123"
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = revision_server.main(
                    [
                        "--repo-root",
                        str(self.repo_root),
                        "--data-dir",
                        str(cli_data_dir),
                        "auth",
                        "create-user",
                        "--username",
                        "cliuser",
                        "--display-name",
                        "CLI User",
                        "--role",
                        "supervisor",
                        "--password-env",
                        "TEST_CLI_PW",
                    ]
                )
            self.assertEqual(rc, 0)
        finally:
            os.environ.pop("TEST_CLI_PW", None)

        self.assertTrue((cli_data_dir / "revisions.db").is_file())
        self.assertFalse((self.repo_root / "revisions" / "revisions.db").exists())
        with sqlite3.connect(str(cli_data_dir / "revisions.db")) as conn:
            row = conn.execute("SELECT username, display_name FROM users WHERE username = 'cliuser'").fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[1], "CLI User")

    def test_auth_rbac_magic_link_csrf_ratelimit_and_backup(self) -> None:
        # 1. Anonymous requests must not access revisions
        code, _, raw = self._req(self.anon_opener, "GET", "/api/health")
        self.assertEqual(code, 200)
        health = json.loads(raw.decode("utf-8"))
        self.assertTrue(health["authRequired"])
        self.assertFalse(health["authenticated"])
        self.assertIsNone(health["user"])

        for protected in ("/api/highlights", "/api/snapshots", "/api/highlights/export"):
            c, _, _ = self._req(self.anon_opener, "GET", protected)
            self.assertEqual(c, 401, protected)

        # 2. CSRF protection rejects mutating request without X-Requested-With
        c_csrf, _, _ = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/login",
            {"username": "atmin", "password": "pass-atmin-secure"},
            csrf=False,
        )
        self.assertEqual(c_csrf, 403)

        # 3. Verify Secure cookie attribute when X-Forwarded-Proto=https, and normal HTTP cookie in test jar
        c_sec, hdrs_sec, _ = self._req(
            self.anon_opener,
            "POST",
            "/api/auth/login",
            {"username": "atmin", "password": "pass-atmin-secure"},
            extra_headers={"X-Forwarded-Proto": "https"},
        )
        self.assertEqual(c_sec, 200)
        sec_cookie = hdrs_sec.get("Set-Cookie", "")
        self.assertIn("HttpOnly", sec_cookie)
        self.assertIn("SameSite=Lax", sec_cookie)
        self.assertIn("Secure", sec_cookie)

        c_login, hdrs, raw = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/login",
            {"username": "atmin", "password": "pass-atmin-secure"},
        )
        self.assertEqual(c_login, 200)
        set_cookie = hdrs.get("Set-Cookie", "")
        self.assertIn("HttpOnly", set_cookie)
        self.assertIn("SameSite=Lax", set_cookie)
        self.assertEqual(json.loads(raw.decode("utf-8"))["user"]["username"], "atmin")

        # 4. Admin creates highlight & verifies snapshot PDF protection
        c_hl, _, raw_hl = self._req(
            self.admin_opener,
            "POST",
            "/api/highlights",
            {
                "docSlug": "proposal",
                "sourceHash": "auth_hash_1",
                "page": 1,
                "mode": "text",
                "rects": [{"left": 0.1, "top": 0.2, "width": 0.3, "height": 0.04}],
                "quotedText": "Kutipan awal",
                "color": "red",
                "category": "concept",
                "comment": "Perbaiki latar belakang",
            },
        )
        self.assertEqual(c_hl, 201)
        admin_hl = json.loads(raw_hl.decode("utf-8"))["highlight"]
        self.assertEqual(admin_hl["createdByName"], "Ekya (Mahasiswa)")
        self.assertTrue(admin_hl["canDelete"])

        snap_pdf_path = f"/api/snapshots/{admin_hl['snapshotId']}/pdf"
        c_anon_pdf, _, _ = self._req(self.anon_opener, "GET", snap_pdf_path)
        self.assertEqual(c_anon_pdf, 401)
        c_auth_pdf, pdf_hdrs, pdf_bytes = self._req(self.admin_opener, "GET", snap_pdf_path)
        self.assertEqual(c_auth_pdf, 200)
        self.assertEqual(pdf_bytes, b"%PDF-1.4 auth")
        self.assertIn("private", pdf_hdrs.get("Cache-Control", ""))

        # 5. Admin creates magic link (maxUses=1) for bubella; bubella redeems it
        c_ml, _, raw_ml = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/magic-links",
            {"userId": self.dospem["id"], "label": "Sesi Uji", "expiresInDays": 3, "maxUses": 1},
        )
        self.assertEqual(c_ml, 201)
        magic = json.loads(raw_ml.decode("utf-8"))["magicLink"]
        self.assertIn("rawToken", magic)

        c_redeem, _, raw_redeem = self._req(
            self.dospem_opener,
            "POST",
            "/api/auth/magic",
            {"token": magic["rawToken"]},
        )
        self.assertEqual(c_redeem, 200)
        self.assertEqual(json.loads(raw_redeem.decode("utf-8"))["user"]["username"], "bubella")

        # Second use on maxUses=1 fails
        c_redeem2, _, _ = self._req(self.anon_opener, "POST", "/api/auth/magic", {"token": magic["rawToken"]})
        self.assertEqual(c_redeem2, 401)

        # Revocation check on another magic link
        c_ml2, _, raw_ml2 = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/magic-links",
            {"userId": self.dospem["id"], "label": "Link Dicabut", "expiresInDays": 3, "maxUses": 5},
        )
        magic2 = json.loads(raw_ml2.decode("utf-8"))["magicLink"]
        c_rev, _, _ = self._req(self.admin_opener, "DELETE", f"/api/auth/magic-links/{magic2['id']}")
        self.assertEqual(c_rev, 200)
        c_rev_redeem, _, _ = self._req(self.anon_opener, "POST", "/api/auth/magic", {"token": magic2["rawToken"]})
        self.assertEqual(c_rev_redeem, 401)

        # 6. Supervisor (non-admin) cannot access admin endpoints
        c_users_forbidden, _, _ = self._req(self.dospem_opener, "GET", "/api/auth/users")
        self.assertEqual(c_users_forbidden, 403)

        # 7. RBAC delete & audit trail
        c_list, _, raw_list = self._req(self.dospem_opener, "GET", "/api/highlights?doc=proposal")
        self.assertEqual(c_list, 200)
        items = json.loads(raw_list.decode("utf-8"))["highlights"]
        self.assertFalse(items[0]["canDelete"])

        c_del_forbid, _, _ = self._req(self.dospem_opener, "DELETE", f"/api/highlights/{admin_hl['id']}")
        self.assertEqual(c_del_forbid, 403)

        c_upd, _, raw_upd = self._req(
            self.dospem_opener,
            "PATCH",
            f"/api/highlights/{admin_hl['id']}",
            {"status": "in_progress", "resolutionNote": "Sedang direvisi"},
        )
        self.assertEqual(c_upd, 200)
        upd_hl = json.loads(raw_upd.decode("utf-8"))["highlight"]
        self.assertEqual(upd_hl["events"][-1]["actorName"], "Bu Bella")

        # Supervisor creates and deletes her own highlight
        c_hl2, _, raw_hl2 = self._req(
            self.dospem_opener,
            "POST",
            "/api/highlights",
            {
                "docSlug": "proposal",
                "sourceHash": "auth_hash_1",
                "page": 2,
                "mode": "area",
                "rects": [{"left": 0.2, "top": 0.2, "width": 0.3, "height": 0.2}],
                "color": "amber",
                "category": "clarity",
                "comment": "Perjelas metode",
            },
        )
        self.assertEqual(c_hl2, 201)
        dospem_hl = json.loads(raw_hl2.decode("utf-8"))["highlight"]
        self.assertTrue(dospem_hl["canDelete"])
        c_del_own, _, _ = self._req(self.dospem_opener, "DELETE", f"/api/highlights/{dospem_hl['id']}")
        self.assertEqual(c_del_own, 200)

        # Admin can delete any highlight
        c_del_admin, _, _ = self._req(self.admin_opener, "DELETE", f"/api/highlights/{admin_hl['id']}")
        self.assertEqual(c_del_admin, 200)

        # 8. Backup database test
        backup_file = Path(self._tmp.name) / "backups" / "test-backup.db"
        saved_backup = self.store.backup_database(backup_file)
        self.assertTrue(saved_backup.is_file())
        with sqlite3.connect(str(saved_backup)) as bconn:
            user_count = bconn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        self.assertEqual(user_count, 2)

        # 9. Rate limiter triggers 429 after 10 failed attempts from same IP
        for _ in range(10):
            c_fail, _, _ = self._req(
                self.anon_opener,
                "POST",
                "/api/auth/login",
                {"username": "atmin", "password": "wrong-password"},
                extra_headers={"X-Real-IP": "203.0.113.55"},
            )
            self.assertEqual(c_fail, 401)
        c_429, hdrs_429, _ = self._req(
            self.anon_opener,
            "POST",
            "/api/auth/login",
            {"username": "atmin", "password": "wrong-password"},
            extra_headers={"X-Real-IP": "203.0.113.55"},
        )
        self.assertEqual(c_429, 429)
        self.assertIn("Retry-After", hdrs_429)

    def test_version_control_workflow_comments_reopen_diff_timeline_and_magic_link_cascade(self) -> None:
        import http.cookiejar
        import urllib.request

        # Login admin
        c_login, _, _ = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/login",
            {"username": "atmin", "password": "pass-atmin-secure"},
        )
        self.assertEqual(c_login, 200)

        # Pin v1 snapshot
        c_s1, _, raw_s1 = self._req(
            self.admin_opener,
            "POST",
            "/api/snapshots",
            {"docSlug": "proposal", "sourceHash": "auth_hash_1", "changelog": "Draf awal"},
        )
        self.assertEqual(c_s1, 201)
        s1 = json.loads(raw_s1.decode("utf-8"))["snapshot"]
        self.assertEqual(s1["versionTag"], "v1")

        # Create magic link for bubella and redeem it
        c_ml, _, raw_ml = self._req(
            self.admin_opener,
            "POST",
            "/api/auth/magic-links",
            {"userId": self.dospem["id"], "label": "Sesi Bu Bella", "expiresInDays": 7, "maxUses": 5},
        )
        self.assertEqual(c_ml, 201)
        magic = json.loads(raw_ml.decode("utf-8"))["magicLink"]

        bella_jar = http.cookiejar.CookieJar()
        bella_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(bella_jar))
        c_m_login, _, _ = self._req(bella_opener, "POST", "/api/auth/magic", {"token": magic["rawToken"]})
        self.assertEqual(c_m_login, 200)

        # Bubella creates highlight on v1
        c_hl, _, raw_hl = self._req(
            bella_opener,
            "POST",
            "/api/highlights",
            {
                "docSlug": "proposal",
                "sourceHash": "auth_hash_1",
                "page": 1,
                "mode": "text",
                "rects": [{"left": 0.1, "top": 0.2, "width": 0.3, "height": 0.04}],
                "quotedText": "Kutipan v1",
                "color": "red",
                "category": "concept",
                "comment": "Perbaiki rumusan masalah",
            },
        )
        self.assertEqual(c_hl, 201)
        hl = json.loads(raw_hl.decode("utf-8"))["highlight"]
        self.assertEqual(hl["snapshot"]["versionTag"], "v1")

        # Admin posts reply comment
        c_rep, _, raw_rep = self._req(
            self.admin_opener,
            "POST",
            f"/api/highlights/{hl['id']}/comments",
            {"note": "Baik Bu, segera saya perbaiki."},
        )
        self.assertEqual(c_rep, 201)
        hl_rep = json.loads(raw_rep.decode("utf-8"))["highlight"]
        self.assertEqual(hl_rep["events"][-1]["eventType"], "commented")
        self.assertEqual(hl_rep["events"][-1]["actorName"], "Ekya (Mahasiswa)")

        # Simulate new LaTeX build v2
        (self.repo_root / "web" / "src" / "generated" / "proposal.json").write_text(
            json.dumps({"meta": {"slug": "proposal"}, "sourceHash": "auth_hash_2", "pdfOverlay": {"totalPages": 6}}),
            encoding="utf-8",
        )
        (self.repo_root / "web" / "src" / "generated" / "deploy-commit.txt").write_text("cafe1234\n", encoding="utf-8")
        (self.repo_root / "web" / "public" / "compiled" / "proposal.pdf").write_bytes(b"%PDF-1.4 v2")

        c_s2, _, raw_s2 = self._req(
            self.admin_opener,
            "POST",
            "/api/snapshots",
            {"docSlug": "proposal", "sourceHash": "auth_hash_2", "changelog": "Perbaikan rumusan masalah"},
        )
        self.assertEqual(c_s2, 201)
        s2 = json.loads(raw_s2.decode("utf-8"))["snapshot"]
        self.assertEqual(s2["versionTag"], "v2")
        self.assertEqual(s2["parentSnapshotId"], s1["id"])

        # Admin edits & resolves on v2 -> diff captured + resolvedSnapshotId linked
        c_res, _, raw_res = self._req(
            self.admin_opener,
            "PATCH",
            f"/api/highlights/{hl['id']}",
            {
                "status": "resolved",
                "resolutionNote": "Sudah diperbaiki di Bab 1.2",
                "activeSourceHash": "auth_hash_2",
            },
        )
        self.assertEqual(c_res, 200)
        hl_res = json.loads(raw_res.decode("utf-8"))["highlight"]
        self.assertEqual(hl_res["resolvedSnapshotId"], s2["id"])
        self.assertEqual(hl_res["resolvedSnapshotVersionTag"], "v2")
        self.assertEqual(hl_res["resolvedGitCommit"], "cafe1234")
        self.assertIn("resolutionNote", hl_res["events"][-1]["diff"])

        # Bubella reopens
        c_reopen, _, raw_reopen = self._req(
            bella_opener,
            "PATCH",
            f"/api/highlights/{hl['id']}",
            {"status": "open", "resolutionNote": "Masih kurang tajam"},
        )
        self.assertEqual(c_reopen, 200)
        hl_reopen = json.loads(raw_reopen.decode("utf-8"))["highlight"]
        self.assertEqual(hl_reopen["events"][-1]["eventType"], "reopened")
        self.assertIsNone(hl_reopen["resolvedSnapshotId"])

        # Soft delete by admin -> snapshot s1 remains, hidden from default list, visible with includeDeleted=1
        c_del, _, raw_del = self._req(self.admin_opener, "DELETE", f"/api/highlights/{hl['id']}")
        self.assertEqual(c_del, 200)
        del_res = json.loads(raw_del.decode("utf-8"))
        self.assertTrue(del_res["softDeleted"])
        self.assertFalse(del_res["prunedSnapshot"])

        _, _, raw_active = self._req(self.admin_opener, "GET", "/api/highlights?doc=proposal")
        self.assertEqual(json.loads(raw_active.decode("utf-8"))["highlights"], [])

        _, _, raw_inc = self._req(self.admin_opener, "GET", "/api/highlights?doc=proposal&includeDeleted=1")
        inc_items = json.loads(raw_inc.decode("utf-8"))["highlights"]
        self.assertEqual(len(inc_items), 1)
        self.assertIsNotNone(inc_items[0]["deletedAt"])

        # Restore by creator (Bu Bella) succeeds
        c_rest, _, raw_rest = self._req(bella_opener, "POST", f"/api/highlights/{hl['id']}/restore", {})
        self.assertEqual(c_rest, 200)
        hl_rest = json.loads(raw_rest.decode("utf-8"))["highlight"]
        self.assertIsNone(hl_rest["deletedAt"])
        self.assertEqual(hl_rest["events"][-1]["eventType"], "restored")

        # Timeline API returns v2, v1 snapshots and reviewer events + reviewer filter
        c_tl, _, raw_tl = self._req(self.admin_opener, "GET", "/api/timeline?doc=proposal")
        self.assertEqual(c_tl, 200)
        tl_entries = json.loads(raw_tl.decode("utf-8"))["entries"]
        snap_tags = [e["versionTag"] for e in tl_entries if e["kind"] == "snapshot"]
        ev_types = [e["eventType"] for e in tl_entries if e["kind"] == "event"]
        self.assertEqual(set(snap_tags), {"v1", "v2"})
        self.assertTrue({"created", "commented", "resolved", "reopened", "deleted", "restored"}.issubset(set(ev_types)))

        c_tl_bella, _, raw_tl_bella = self._req(
            self.admin_opener,
            "GET",
            "/api/timeline?doc=proposal&reviewer=Bu%20Bella",
        )
        self.assertEqual(c_tl_bella, 200)
        bella_events = [e for e in json.loads(raw_tl_bella.decode("utf-8"))["entries"] if e["kind"] == "event"]
        self.assertTrue(len(bella_events) >= 3)
        self.assertTrue(all(e["actorName"] == "Bu Bella" for e in bella_events))

        # Revoking magic link immediately terminates active session cookie!
        c_rev_ml, _, raw_rev_ml = self._req(self.admin_opener, "DELETE", f"/api/auth/magic-links/{magic['id']}")
        self.assertEqual(c_rev_ml, 200)
        self.assertGreaterEqual(json.loads(raw_rev_ml.decode("utf-8"))["revokedSessionsCount"], 1)

        c_after_rev, _, _ = self._req(bella_opener, "GET", "/api/highlights?doc=proposal")
        self.assertEqual(c_after_rev, 401)

        # Export bundle redacts all secrets/hashes/sessions
        bundle = self.store.export_bundle(doc_slug="proposal", include_deleted=True)
        bundle_str = json.dumps(bundle)
        self.assertEqual(bundle["schemaVersion"], 2)
        self.assertNotIn("scrypt$", bundle_str)
        self.assertNotIn("password_hash", bundle_str)
        self.assertNotIn("token_hash", bundle_str)
        self.assertNotIn(magic["rawToken"], bundle_str)


if __name__ == "__main__":
    unittest.main()
