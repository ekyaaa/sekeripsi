#!/usr/bin/env python3
"""SQLite revision version control, frozen LaTeX snapshot, and auth API server."""

from __future__ import annotations

import argparse
import contextlib
import getpass
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
from collections import deque
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Deque, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

SCHEMA_VERSION = 2
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
USERNAME_RE = re.compile(r"^[a-zA-Z0-9._-]{3,32}$")
VALID_MODES = {"text", "area"}
VALID_COLORS = {"red", "amber", "blue"}
VALID_CATEGORIES = {"concept", "clarity", "typo", "citation", "layout"}
VALID_STATUSES = {"open", "in_progress", "resolved", "wont_fix"}
VALID_ROLES = {"student", "supervisor"}
MIN_PASSWORD_LEN = 8
SESSION_COOKIE_NAME = "sekeripsi_session"

STATUS_LABELS = {
    "open": "Open",
    "in_progress": "In Progress",
    "resolved": "Resolved",
    "wont_fix": "Diabaikan",
}

CATEGORY_LABELS = {
    "concept": "Salah / Konsep",
    "clarity": "Perlu Diperjelas",
    "typo": "Typo / Bahasa",
    "citation": "Sitasi / Bukti",
    "layout": "Tata Letak",
}


class UnauthorizedError(Exception):
    """Raised when authentication is required or credentials are invalid."""


class ForbiddenError(Exception):
    """Raised when authenticated user lacks permission or CSRF check fails."""


class RateLimitError(Exception):
    """Raised when auth endpoint exceeds allowed attempt frequency."""

    def __init__(self, message: str, retry_after: int) -> None:
        super().__init__(message)
        self.retry_after = max(1, int(retry_after))


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def utc_now_iso() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")


def iso_from_dt(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso_utc(raw: Optional[str]) -> Optional[datetime]:
    if not raw:
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def local_date_iso() -> str:
    return datetime.now().date().isoformat()


def validate_safe_id(value: str, field_name: str) -> str:
    if not value or not SAFE_ID_RE.fullmatch(value) or ".." in value:
        raise ValueError(f"Nilai {field_name} tidak valid.")
    return value


def validate_username(value: str) -> str:
    cleaned = value.strip()
    if not USERNAME_RE.fullmatch(cleaned) or ".." in cleaned:
        raise ValueError("Username harus 3-32 karakter (huruf, angka, '.', '_', '-').")
    return cleaned.lower()


def hash_password(password: str) -> str:
    if len(password) < MIN_PASSWORD_LEN:
        raise ValueError(f"Password minimal {MIN_PASSWORD_LEN} karakter.")
    salt = secrets.token_bytes(16)
    n, r, p = 16384, 8, 1
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, n_s, r_s, p_s, salt_hex, dk_hex = stored_hash.split("$", 5)
        if scheme != "scrypt":
            return False
        n, r, p = int(n_s), int(r_s), int(p_s)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
    except (ValueError, TypeError):
        return False
    actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
    return hmac.compare_digest(actual, expected)


def hash_secret_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


_DUMMY_PASSWORD_HASH = hash_password("sekeripsi-dummy-timing-guard")


class AuthRateLimiter:
    """In-memory sliding-window IP rate limiter for login and magic-link endpoints."""

    def __init__(self, max_attempts: int = 10, window_seconds: int = 900) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._failures: Dict[str, Deque[float]] = {}
        self._lock = threading.Lock()

    def _prune(self, dq: Deque[float], now: float) -> None:
        cutoff = now - self.window_seconds
        while dq and dq[0] <= cutoff:
            dq.popleft()

    def check(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            dq = self._failures.get(key)
            if not dq:
                return
            self._prune(dq, now)
            if len(dq) >= self.max_attempts:
                retry_after = max(1, int(self.window_seconds - (now - dq[0])))
                raise RateLimitError(
                    f"Terlalu banyak percobaan login gagal. Coba lagi dalam {retry_after} detik.",
                    retry_after=retry_after,
                )

    def record_failure(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            dq = self._failures.setdefault(key, deque())
            self._prune(dq, now)
            dq.append(now)

    def clear(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)


class RevisionStore:
    """Thread-safe SQLite persistence, versioned snapshot manager, and auth store."""

    def __init__(
        self,
        repo_root: Path,
        data_dir: Optional[Path] = None,
        wal_mode: Optional[bool] = None,
    ) -> None:
        self.repo_root = repo_root.resolve()
        if data_dir is not None:
            self.revisions_dir = Path(data_dir).resolve()
            self.wal_mode = True if wal_mode is None else bool(wal_mode)
        else:
            self.revisions_dir = self.repo_root / "revisions"
            self.wal_mode = False if wal_mode is None else bool(wal_mode)

        self.snapshots_dir = self.revisions_dir / "snapshots"
        self.db_path = self.revisions_dir / "revisions.db"
        self.schema_path = Path(__file__).resolve().parent / "schema.sql"
        self.generated_dir = self.repo_root / "web" / "src" / "generated"
        self.compiled_dir = self.repo_root / "web" / "public" / "compiled"
        self._lock = threading.RLock()

        self.revisions_dir.mkdir(parents=True, exist_ok=True)
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextlib.contextmanager
    def _connect(self):
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA busy_timeout = 15000;")
            if self.wal_mode:
                conn.execute("PRAGMA journal_mode = WAL;")
                conn.execute("PRAGMA synchronous = NORMAL;")
            else:
                conn.execute("PRAGMA journal_mode = DELETE;")
            with conn:
                yield conn
        finally:
            conn.close()

    def _ensure_column(self, conn: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
        cols = {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl};")

    def _migration_001_initial_auth_and_audit(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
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
            CREATE TABLE IF NOT EXISTS magic_links (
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
            CREATE INDEX IF NOT EXISTS idx_magic_links_user ON magic_links(user_id);
            CREATE TABLE IF NOT EXISTS auth_sessions (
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
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON auth_sessions(user_id);
            CREATE INDEX IF NOT EXISTS idx_sessions_expires ON auth_sessions(expires_at);
            """
        )
        for col, ddl in [
            ("created_by_user_id", "TEXT"),
            ("created_by_name", "TEXT NOT NULL DEFAULT ''"),
            ("created_by_role", "TEXT NOT NULL DEFAULT ''"),
            ("updated_by_user_id", "TEXT"),
            ("updated_by_name", "TEXT NOT NULL DEFAULT ''"),
        ]:
            self._ensure_column(conn, "highlights", col, ddl)
        for col, ddl in [
            ("actor_user_id", "TEXT"),
            ("actor_name", "TEXT NOT NULL DEFAULT ''"),
            ("actor_role", "TEXT NOT NULL DEFAULT ''"),
        ]:
            self._ensure_column(conn, "revision_events", col, ddl)
        conn.execute(
            "INSERT OR IGNORE INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
            (1, "001_initial_auth_and_audit", utc_now_iso()),
        )

    def _migration_002_version_control_history(self) -> None:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA busy_timeout = 15000;")
            conn.execute("PRAGMA foreign_keys = OFF;")
            conn.execute("BEGIN IMMEDIATE;")

            for col, ddl in [
                ("version_number", "INTEGER NOT NULL DEFAULT 1"),
                ("parent_snapshot_id", "TEXT"),
                ("changelog", "TEXT NOT NULL DEFAULT ''"),
                ("created_by_user_id", "TEXT"),
                ("created_by_name", "TEXT NOT NULL DEFAULT ''"),
            ]:
                self._ensure_column(conn, "snapshots", col, ddl)

            self._ensure_column(conn, "auth_sessions", "magic_link_id", "TEXT")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_sessions_magic_link ON auth_sessions(magic_link_id);")

            for col, ddl in [
                ("resolved_snapshot_id", "TEXT"),
                ("resolved_git_commit", "TEXT"),
                ("deleted_at", "TEXT"),
                ("deleted_by_user_id", "TEXT"),
                ("deleted_by_name", "TEXT NOT NULL DEFAULT ''"),
            ]:
                self._ensure_column(conn, "highlights", col, ddl)
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_highlights_doc_deleted ON highlights(doc_slug, deleted_at, created_at DESC);"
            )

            slug_rows = conn.execute("SELECT DISTINCT doc_slug FROM snapshots").fetchall()
            for slug_row in slug_rows:
                slug = slug_row["doc_slug"]
                snap_rows = conn.execute(
                    "SELECT id FROM snapshots WHERE doc_slug = ? ORDER BY created_at ASC, id ASC",
                    (slug,),
                ).fetchall()
                prev_id: Optional[str] = None
                for ver_idx, srow in enumerate(snap_rows, start=1):
                    conn.execute(
                        "UPDATE snapshots SET version_number = ?, parent_snapshot_id = ? WHERE id = ?",
                        (ver_idx, prev_id, srow["id"]),
                    )
                    prev_id = srow["id"]
            conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_snapshots_doc_version ON snapshots(doc_slug, version_number);")

            conn.execute(
                """
                UPDATE highlights
                SET resolved_snapshot_id = (
                  SELECT s.id FROM snapshots s
                  WHERE s.doc_slug = highlights.doc_slug AND s.source_hash = highlights.resolved_source_hash
                  LIMIT 1
                ),
                resolved_git_commit = COALESCE(
                  resolved_git_commit,
                  (
                    SELECT s.git_commit FROM snapshots s
                    WHERE s.doc_slug = highlights.doc_slug AND s.source_hash = highlights.resolved_source_hash
                    LIMIT 1
                  )
                )
                WHERE status = 'resolved' AND resolved_source_hash IS NOT NULL AND resolved_snapshot_id IS NULL
                """
            )

            ev_ddl_row = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'revision_events'"
            ).fetchone()
            ev_ddl = str(ev_ddl_row["sql"] or "") if ev_ddl_row else ""
            if "'commented'" not in ev_ddl:
                conn.execute(
                    """
                    CREATE TABLE revision_events_v2 (
                      id INTEGER PRIMARY KEY AUTOINCREMENT,
                      highlight_id TEXT NOT NULL REFERENCES highlights(id) ON DELETE CASCADE,
                      event_type TEXT NOT NULL CHECK (
                        event_type IN (
                          'created', 'commented', 'edited', 'status_changed',
                          'resolved', 'reopened', 'deleted', 'restored'
                        )
                      ),
                      from_status TEXT,
                      to_status TEXT,
                      note TEXT NOT NULL DEFAULT '',
                      diff_json TEXT,
                      snapshot_id TEXT,
                      source_hash TEXT,
                      git_commit TEXT,
                      actor_user_id TEXT,
                      actor_name TEXT NOT NULL DEFAULT '',
                      actor_role TEXT NOT NULL DEFAULT '',
                      created_at TEXT NOT NULL
                    );
                    """
                )
                conn.execute(
                    """
                    INSERT INTO revision_events_v2 (
                      id, highlight_id, event_type, from_status, to_status, note,
                      diff_json, snapshot_id, source_hash, git_commit,
                      actor_user_id, actor_name, actor_role, created_at
                    )
                    SELECT
                      e.id,
                      e.highlight_id,
                      e.event_type,
                      e.from_status,
                      e.to_status,
                      e.note,
                      NULL,
                      h.snapshot_id,
                      e.source_hash,
                      s.git_commit,
                      e.actor_user_id,
                      e.actor_name,
                      e.actor_role,
                      e.created_at
                    FROM revision_events e
                    LEFT JOIN highlights h ON h.id = e.highlight_id
                    LEFT JOIN snapshots s ON s.id = h.snapshot_id;
                    """
                )
                conn.execute("DROP TABLE revision_events;")
                conn.execute("ALTER TABLE revision_events_v2 RENAME TO revision_events;")

            conn.execute("CREATE INDEX IF NOT EXISTS idx_events_highlight_created ON revision_events(highlight_id, id ASC);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_events_created_desc ON revision_events(created_at DESC, id DESC);")

            conn.execute(
                "INSERT OR IGNORE INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
                (2, "002_version_control_history", utc_now_iso()),
            )

            fk_issues = conn.execute("PRAGMA foreign_key_check;").fetchall()
            if fk_issues:
                raise RuntimeError(f"Foreign key check failed during migration 002: {[tuple(r) for r in fk_issues]}")

            conn.execute("COMMIT;")
            conn.execute("PRAGMA foreign_keys = ON;")
        except Exception:
            if conn.in_transaction:
                conn.execute("ROLLBACK;")
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        schema_sql = self.schema_path.read_text(encoding="utf-8")
        with self._lock:
            existing_db = self.db_path.is_file() and self.db_path.stat().st_size > 0
            with self._connect() as conn:
                has_snapshots = (
                    conn.execute(
                        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='snapshots'"
                    ).fetchone()
                    is not None
                )
                if not has_snapshots:
                    conn.executescript(schema_sql)
                    now_iso = utc_now_iso()
                    conn.execute(
                        "INSERT OR IGNORE INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
                        (1, "001_initial_auth_and_audit", now_iso),
                    )
                    conn.execute(
                        "INSERT OR IGNORE INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
                        (2, "002_version_control_history", now_iso),
                    )
                    return

                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                      version INTEGER PRIMARY KEY,
                      name TEXT NOT NULL,
                      applied_at TEXT NOT NULL
                    );
                    """
                )
                applied = {
                    int(r["version"])
                    for r in conn.execute("SELECT version FROM schema_migrations").fetchall()
                }

            if SCHEMA_VERSION not in applied and existing_db:
                stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
                bak_path = self.revisions_dir / f"revisions.pre-m{SCHEMA_VERSION:03d}-{stamp}.bak"
                if bak_path.exists():
                    bak_path = self.revisions_dir / f"revisions.pre-m{SCHEMA_VERSION:03d}-{stamp}-{uuid.uuid4().hex[:4]}.bak"
                self.backup_database(bak_path)

            if 1 not in applied:
                with self._connect() as conn:
                    self._migration_001_initial_auth_and_audit(conn)
                    applied.add(1)

            if 2 not in applied:
                self._migration_002_version_control_history()

    def _current_git_commit(self) -> Optional[str]:
        try:
            proc = subprocess.run(
                ["git", "-C", str(self.repo_root), "rev-parse", "--short", "HEAD"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            if proc.returncode == 0:
                val = proc.stdout.strip()
                if val:
                    return val
        except OSError:
            pass
        commit_marker = self.generated_dir / "deploy-commit.txt"
        if commit_marker.is_file():
            val = commit_marker.read_text(encoding="utf-8").strip()
            if val:
                return val
        return None

    def _load_live_doc(self, doc_slug: str) -> tuple[Path, Path, Dict[str, Any]]:
        safe_slug = validate_safe_id(doc_slug, "docSlug")
        json_path = self.generated_dir / f"{safe_slug}.json"
        pdf_path = self.compiled_dir / f"{safe_slug}.pdf"
        if not json_path.is_file():
            raise FileNotFoundError(f"Metadata live build untuk '{safe_slug}' tidak ditemukan.")
        if not pdf_path.is_file():
            raise FileNotFoundError(f"Berkas PDF live build untuk '{safe_slug}' tidak ditemukan.")
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        return json_path, pdf_path, payload

    # --- User, Session, & Magic Link Management ---

    def _serialize_user(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "username": row["username"],
            "displayName": row["display_name"],
            "role": row["role"],
            "isAdmin": bool(row["is_admin"]),
        }

    def _serialize_managed_user(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            **self._serialize_user(row),
            "active": bool(row["active"]),
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
        }

    def _serialize_magic_link(self, row: sqlite3.Row, raw_token: Optional[str] = None) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "id": row["id"],
            "userId": row["user_id"],
            "username": row["username"],
            "displayName": row["display_name"],
            "role": row["role"],
            "label": row["label"],
            "expiresAt": row["expires_at"],
            "maxUses": int(row["max_uses"]) if row["max_uses"] is not None else None,
            "useCount": int(row["use_count"]),
            "revokedAt": row["revoked_at"],
            "createdAt": row["created_at"],
            "lastUsedAt": row["last_used_at"],
        }
        if raw_token is not None:
            data["rawToken"] = raw_token
        return data

    def create_user(
        self,
        username: str,
        display_name: str,
        role: str,
        password: str,
        is_admin: bool = False,
    ) -> Dict[str, Any]:
        clean_username = validate_username(username)
        clean_display = display_name.strip()
        if not clean_display:
            raise ValueError("Nama tampilan wajib diisi.")
        if role not in VALID_ROLES:
            raise ValueError("Peran akun harus 'student' atau 'supervisor'.")
        pw_hash = hash_password(password)
        user_id = f"usr-{uuid.uuid4().hex[:10]}"
        now_iso = utc_now_iso()

        with self._lock, self._connect() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO users (
                      id, username, display_name, role, is_admin, password_hash, active, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        user_id,
                        clean_username,
                        clean_display,
                        role,
                        1 if is_admin else 0,
                        pw_hash,
                        now_iso,
                        now_iso,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError(f"Username '{clean_username}' sudah terdaftar.") from exc
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            return self._serialize_managed_user(row)

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        clean_username = validate_username(username)
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (clean_username,)).fetchone()
            return self._serialize_managed_user(row) if row else None

    def list_users(self) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute("SELECT * FROM users ORDER BY is_admin DESC, created_at ASC").fetchall()
            return [self._serialize_managed_user(r) for r in rows]

    def update_user(
        self,
        user_id: str,
        payload: Dict[str, Any],
        acting_user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        safe_id = validate_safe_id(user_id, "userId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Akun pengguna tidak ditemukan.")

            next_display = str(payload.get("displayName", row["display_name"])).strip()
            if not next_display:
                raise ValueError("Nama tampilan tidak boleh kosong.")
            next_role = str(payload.get("role", row["role"]))
            if next_role not in VALID_ROLES:
                raise ValueError("Peran akun tidak valid.")
            next_is_admin = int(bool(payload["isAdmin"])) if "isAdmin" in payload else int(row["is_admin"])
            next_active = int(bool(payload["active"])) if "active" in payload else int(row["active"])

            if acting_user_id and acting_user_id == safe_id:
                if next_active == 0:
                    raise ValueError("Tidak dapat menonaktifkan akun Anda sendiri.")
                if next_is_admin == 0 and int(row["is_admin"]) == 1:
                    raise ValueError("Tidak dapat mencabut hak admin dari akun Anda sendiri.")

            next_pw_hash = row["password_hash"]
            revoke_all_sessions = next_active == 0
            if "password" in payload and str(payload["password"]):
                next_pw_hash = hash_password(str(payload["password"]))
                revoke_all_sessions = True

            now_iso = utc_now_iso()
            conn.execute(
                """
                UPDATE users
                SET display_name = ?, role = ?, is_admin = ?, active = ?, password_hash = ?, updated_at = ?
                WHERE id = ?
                """,
                (next_display, next_role, next_is_admin, next_active, next_pw_hash, now_iso, safe_id),
            )
            if revoke_all_sessions:
                conn.execute(
                    "UPDATE auth_sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                    (now_iso, safe_id),
                )
            updated = conn.execute("SELECT * FROM users WHERE id = ?", (safe_id,)).fetchone()
            return self._serialize_managed_user(updated)

    def _create_session_conn(
        self,
        conn: sqlite3.Connection,
        user_row: sqlite3.Row,
        user_agent: str = "",
        ip: str = "",
        session_days: int = 30,
        magic_link_id: Optional[str] = None,
    ) -> Tuple[Dict[str, Any], str]:
        raw_token = secrets.token_urlsafe(32)
        token_hash = hash_secret_token(raw_token)
        sess_id = f"ses-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        now_iso = iso_from_dt(now)
        expires_iso = iso_from_dt(now + timedelta(days=max(1, int(session_days))))
        conn.execute(
            """
            INSERT INTO auth_sessions (
              id, token_hash, user_id, magic_link_id, user_agent, created_ip,
              expires_at, revoked_at, created_at, last_seen_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (
                sess_id,
                token_hash,
                user_row["id"],
                magic_link_id,
                user_agent[:250],
                ip[:64],
                expires_iso,
                now_iso,
                now_iso,
            ),
        )
        return self._serialize_user(user_row), raw_token

    def create_session(
        self,
        user_id: str,
        user_agent: str = "",
        ip: str = "",
        session_days: int = 30,
    ) -> Tuple[Dict[str, Any], str]:
        safe_id = validate_safe_id(user_id, "userId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (safe_id,)).fetchone()
            if row is None or int(row["active"]) != 1:
                raise UnauthorizedError("Akun pengguna tidak aktif atau tidak ditemukan.")
            return self._create_session_conn(conn, row, user_agent=user_agent, ip=ip, session_days=session_days)

    def authenticate_password(
        self,
        username: str,
        password: str,
        user_agent: str = "",
        ip: str = "",
        session_days: int = 30,
    ) -> Tuple[Dict[str, Any], str]:
        clean_username = username.strip().lower()
        if not clean_username or not password:
            verify_password("invalid-attempt", _DUMMY_PASSWORD_HASH)
            raise UnauthorizedError("Username dan password wajib diisi.")

        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (clean_username,)).fetchone()
            if row is None:
                verify_password(password, _DUMMY_PASSWORD_HASH)
                raise UnauthorizedError("Username atau password tidak sesuai.")
            if not verify_password(password, row["password_hash"]):
                raise UnauthorizedError("Username atau password tidak sesuai.")
            if int(row["active"]) != 1:
                raise UnauthorizedError("Akun ini sedang dinonaktifkan oleh admin.")
            return self._create_session_conn(conn, row, user_agent=user_agent, ip=ip, session_days=session_days)

    def get_session_user(self, raw_token: Optional[str]) -> Optional[Dict[str, Any]]:
        if not raw_token:
            return None
        token_hash = hash_secret_token(raw_token)
        now = utc_now()
        with self._lock, self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                  s.id AS session_id,
                  s.expires_at AS session_expires_at,
                  s.revoked_at AS session_revoked_at,
                  s.last_seen_at AS session_last_seen_at,
                  u.*
                FROM auth_sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()
            if row is None:
                return None
            if row["session_revoked_at"] is not None or int(row["active"]) != 1:
                return None
            exp_dt = parse_iso_utc(row["session_expires_at"])
            if exp_dt is None or exp_dt <= now:
                return None

            last_seen_dt = parse_iso_utc(row["session_last_seen_at"])
            if last_seen_dt is None or (now - last_seen_dt) > timedelta(minutes=5):
                conn.execute(
                    "UPDATE auth_sessions SET last_seen_at = ? WHERE id = ?",
                    (iso_from_dt(now), row["session_id"]),
                )
            return self._serialize_user(row)

    def revoke_session(self, raw_token: Optional[str]) -> None:
        if not raw_token:
            return
        token_hash = hash_secret_token(raw_token)
        with self._lock, self._connect() as conn:
            conn.execute(
                "UPDATE auth_sessions SET revoked_at = ? WHERE token_hash = ? AND revoked_at IS NULL",
                (utc_now_iso(), token_hash),
            )

    def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str,
        keep_token_hash: Optional[str] = None,
    ) -> None:
        safe_id = validate_safe_id(user_id, "userId")
        if not current_password:
            raise ValueError("Password saat ini wajib diisi.")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Akun pengguna tidak ditemukan.")
            if not verify_password(current_password, row["password_hash"]):
                raise ValueError("Password saat ini tidak sesuai.")
            next_hash = hash_password(new_password)
            now_iso = utc_now_iso()
            conn.execute(
                "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
                (next_hash, now_iso, safe_id),
            )
            if keep_token_hash:
                conn.execute(
                    """
                    UPDATE auth_sessions
                    SET revoked_at = ?
                    WHERE user_id = ? AND token_hash != ? AND revoked_at IS NULL
                    """,
                    (now_iso, safe_id, keep_token_hash),
                )
            else:
                conn.execute(
                    "UPDATE auth_sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                    (now_iso, safe_id),
                )

    def create_magic_link(
        self,
        user_id: str,
        label: str = "",
        expires_in_days: int = 7,
        max_uses: Optional[int] = 10,
        created_by_user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        safe_uid = validate_safe_id(user_id, "userId")
        days = max(1, min(30, int(expires_in_days)))
        uses: Optional[int] = None
        if max_uses is not None:
            uses = max(1, min(100, int(max_uses)))

        raw_token = secrets.token_urlsafe(32)
        token_hash = hash_secret_token(raw_token)
        link_id = f"mlk-{uuid.uuid4().hex[:10]}"
        now = utc_now()
        now_iso = iso_from_dt(now)
        expires_iso = iso_from_dt(now + timedelta(days=days))

        with self._lock, self._connect() as conn:
            user_row = conn.execute("SELECT * FROM users WHERE id = ?", (safe_uid,)).fetchone()
            if user_row is None:
                raise FileNotFoundError("Akun target tidak ditemukan.")
            if int(user_row["active"]) != 1:
                raise ValueError("Akun target sedang nonaktif.")

            conn.execute(
                """
                INSERT INTO magic_links (
                  id, token_hash, user_id, label, expires_at, max_uses, use_count,
                  revoked_at, created_by_user_id, created_at, last_used_at
                ) VALUES (?, ?, ?, ?, ?, ?, 0, NULL, ?, ?, NULL)
                """,
                (
                    link_id,
                    token_hash,
                    safe_uid,
                    label.strip()[:120],
                    expires_iso,
                    uses,
                    created_by_user_id,
                    now_iso,
                ),
            )
            joined = conn.execute(
                """
                SELECT m.*, u.username, u.display_name, u.role
                FROM magic_links m
                JOIN users u ON u.id = m.user_id
                WHERE m.id = ?
                """,
                (link_id,),
            ).fetchone()
            return self._serialize_magic_link(joined, raw_token=raw_token)

    def list_magic_links(self) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT m.*, u.username, u.display_name, u.role
                FROM magic_links m
                JOIN users u ON u.id = m.user_id
                ORDER BY m.created_at DESC
                """
            ).fetchall()
            return [self._serialize_magic_link(r) for r in rows]

    def revoke_magic_link(self, link_id: str) -> Dict[str, Any]:
        safe_id = validate_safe_id(link_id, "magicLinkId")
        now_iso = utc_now_iso()
        with self._lock, self._connect() as conn:
            existing = conn.execute("SELECT id, revoked_at FROM magic_links WHERE id = ?", (safe_id,)).fetchone()
            if existing is None:
                raise FileNotFoundError("Tautan login cepat tidak ditemukan.")
            if existing["revoked_at"] is None:
                conn.execute(
                    "UPDATE magic_links SET revoked_at = ? WHERE id = ?",
                    (now_iso, safe_id),
                )
            cur = conn.execute(
                "UPDATE auth_sessions SET revoked_at = ? WHERE magic_link_id = ? AND revoked_at IS NULL",
                (now_iso, safe_id),
            )
            revoked_sessions = int(cur.rowcount or 0)
            joined = conn.execute(
                """
                SELECT m.*, u.username, u.display_name, u.role
                FROM magic_links m
                JOIN users u ON u.id = m.user_id
                WHERE m.id = ?
                """,
                (safe_id,),
            ).fetchone()
            serialized = self._serialize_magic_link(joined)
            serialized["revokedSessionsCount"] = revoked_sessions
            return serialized

    def redeem_magic_link(
        self,
        raw_token: str,
        user_agent: str = "",
        ip: str = "",
        session_days: int = 30,
    ) -> Tuple[Dict[str, Any], str]:
        token = raw_token.strip()
        if not token:
            raise UnauthorizedError("Token tautan login tidak valid.")
        token_hash = hash_secret_token(token)
        now = utc_now()
        now_iso = iso_from_dt(now)

        with self._lock, self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                  m.id AS link_id,
                  m.user_id AS link_user_id,
                  m.expires_at AS link_expires_at,
                  m.max_uses AS link_max_uses,
                  m.use_count AS link_use_count,
                  m.revoked_at AS link_revoked_at,
                  u.*
                FROM magic_links m
                JOIN users u ON u.id = m.user_id
                WHERE m.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()
            if row is None:
                raise UnauthorizedError("Tautan login tidak valid atau sudah tidak berlaku.")
            if row["link_revoked_at"] is not None:
                raise UnauthorizedError("Tautan login ini sudah dicabut oleh admin.")
            exp_dt = parse_iso_utc(row["link_expires_at"])
            if exp_dt is None or exp_dt <= now:
                raise UnauthorizedError("Tautan login ini sudah kedaluwarsa.")
            max_uses = row["link_max_uses"]
            if max_uses is not None and int(row["link_use_count"]) >= int(max_uses):
                raise UnauthorizedError("Batas pemakaian tautan login ini sudah habis.")
            if int(row["active"]) != 1:
                raise UnauthorizedError("Akun untuk tautan ini sedang dinonaktifkan.")

            conn.execute(
                "UPDATE magic_links SET use_count = use_count + 1, last_used_at = ? WHERE id = ?",
                (now_iso, row["link_id"]),
            )
            return self._create_session_conn(
                conn,
                row,
                user_agent=user_agent,
                ip=ip,
                session_days=session_days,
                magic_link_id=row["link_id"],
            )

    def backup_database(self, out_path: Path) -> Path:
        target = Path(out_path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            src = sqlite3.connect(str(self.db_path), timeout=15.0)
            try:
                dst = sqlite3.connect(str(target))
                try:
                    src.backup(dst)
                finally:
                    dst.close()
            finally:
                src.close()
        return target

    # --- Snapshots & Version Control ---

    def _serialize_snapshot(self, row: sqlite3.Row, counts: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
        c = counts or {"open": 0, "in_progress": 0, "resolved": 0, "wont_fix": 0, "deleted": 0}
        ver_num = int(row["version_number"] or 1)
        return {
            "id": row["id"],
            "docSlug": row["doc_slug"],
            "versionNumber": ver_num,
            "versionTag": f"v{ver_num}",
            "parentSnapshotId": row["parent_snapshot_id"],
            "sourceHash": row["source_hash"],
            "label": row["label"],
            "changelog": row["changelog"],
            "reviewer": row["reviewer"],
            "sessionDate": row["session_date"],
            "gitCommit": row["git_commit"],
            "totalPages": row["total_pages"],
            "pdfUrl": f"/api/snapshots/{row['id']}/pdf",
            "docUrl": f"/api/snapshots/{row['id']}/doc",
            "pinned": bool(row["pinned"]),
            "createdByName": row["created_by_name"],
            "createdAt": row["created_at"],
            "counts": c,
        }

    def _get_snapshot_counts(self, conn: sqlite3.Connection, doc_slug: Optional[str] = None) -> Dict[str, Dict[str, int]]:
        counts_map: Dict[str, Dict[str, int]] = {}
        query = (
            "SELECT snapshot_id, "
            "CASE WHEN deleted_at IS NOT NULL THEN 'deleted' ELSE status END AS bucket, "
            "COUNT(*) AS cnt FROM highlights"
        )
        params: List[Any] = []
        if doc_slug:
            query += " WHERE doc_slug = ?"
            params.append(doc_slug)
        query += " GROUP BY snapshot_id, bucket"
        for row in conn.execute(query, params):
            sid = row["snapshot_id"]
            if sid not in counts_map:
                counts_map[sid] = {"open": 0, "in_progress": 0, "resolved": 0, "wont_fix": 0, "deleted": 0}
            counts_map[sid][row["bucket"]] = int(row["cnt"])
        return counts_map

    def list_snapshots(self, doc_slug: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            counts_map = self._get_snapshot_counts(conn, doc_slug)
            if doc_slug:
                safe_slug = validate_safe_id(doc_slug, "docSlug")
                rows = conn.execute(
                    "SELECT * FROM snapshots WHERE doc_slug = ? ORDER BY version_number DESC, created_at DESC",
                    (safe_slug,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM snapshots ORDER BY version_number DESC, created_at DESC").fetchall()
            return [self._serialize_snapshot(r, counts_map.get(r["id"])) for r in rows]

    def _ensure_snapshot_conn(
        self,
        conn: sqlite3.Connection,
        doc_slug: str,
        expected_source_hash: Optional[str] = None,
        label: str = "",
        changelog: str = "",
        reviewer: str = "",
        session_date: Optional[str] = None,
        pin: bool = False,
        actor: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        safe_slug = validate_safe_id(doc_slug, "docSlug")
        live_json_path, live_pdf_path, live_payload = self._load_live_doc(safe_slug)
        live_hash = str(live_payload.get("sourceHash") or "")
        if not live_hash:
            raise ValueError("sourceHash live build kosong.")
        if expected_source_hash and expected_source_hash != live_hash:
            raise RuntimeError(
                "Build LaTeX di disk telah berubah sejak halaman dimuat. Muat ulang pratinjau agar snapshot cocok dengan PDF terbaru."
            )

        existing = conn.execute(
            "SELECT * FROM snapshots WHERE doc_slug = ? AND source_hash = ?",
            (safe_slug, live_hash),
        ).fetchone()

        if existing is not None:
            pdf_target = self.revisions_dir / existing["pdf_rel_path"]
            json_target = self.revisions_dir / existing["json_rel_path"]
            if not pdf_target.is_file():
                pdf_target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(live_pdf_path, pdf_target)
            if not json_target.is_file():
                json_target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(live_json_path, json_target)

            updates: Dict[str, Any] = {}
            if pin and not existing["pinned"]:
                updates["pinned"] = 1
            if label.strip() and not existing["label"]:
                updates["label"] = label.strip()
            if changelog.strip() and not existing["changelog"]:
                updates["changelog"] = changelog.strip()
            if reviewer.strip() and not existing["reviewer"]:
                updates["reviewer"] = reviewer.strip()
            if updates:
                set_clause = ", ".join(f"{k} = ?" for k in updates)
                conn.execute(
                    f"UPDATE snapshots SET {set_clause} WHERE id = ?",
                    (*updates.values(), existing["id"]),
                )
                existing = conn.execute(
                    "SELECT * FROM snapshots WHERE id = ?",
                    (existing["id"],),
                ).fetchone()
            counts_map = self._get_snapshot_counts(conn, safe_slug)
            return self._serialize_snapshot(existing, counts_map.get(existing["id"]))

        prev_row = conn.execute(
            "SELECT id, version_number FROM snapshots WHERE doc_slug = ? ORDER BY version_number DESC LIMIT 1",
            (safe_slug,),
        ).fetchone()
        next_ver = int(prev_row["version_number"]) + 1 if prev_row else 1
        parent_id = prev_row["id"] if prev_row else None

        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        short_hash = live_hash[:8]
        snapshot_id = f"{stamp}-{short_hash}"
        if conn.execute("SELECT 1 FROM snapshots WHERE id = ?", (snapshot_id,)).fetchone():
            snapshot_id = f"{stamp}-{short_hash}-{uuid.uuid4().hex[:4]}"

        snap_folder = self.snapshots_dir / safe_slug / snapshot_id
        snap_folder.mkdir(parents=True, exist_ok=True)
        pdf_dest = snap_folder / "document.pdf"
        json_dest = snap_folder / "document.json"
        shutil.copy2(live_pdf_path, pdf_dest)
        shutil.copy2(live_json_path, json_dest)

        total_pages = int((live_payload.get("pdfOverlay") or {}).get("totalPages") or 0)
        now_iso = utc_now_iso()
        sess_date = (session_date or "").strip() or local_date_iso()
        snap_label = label.strip() or f"v{next_ver} - Bimbingan {sess_date}"
        git_commit = self._current_git_commit()
        pdf_rel = pdf_dest.relative_to(self.revisions_dir).as_posix()
        json_rel = json_dest.relative_to(self.revisions_dir).as_posix()
        creator_id = actor.get("id") if actor else None
        creator_name = str(actor.get("displayName") or "") if actor else (reviewer.strip() or "")

        conn.execute(
            """
            INSERT INTO snapshots (
              id, doc_slug, version_number, parent_snapshot_id, source_hash, label, changelog,
              reviewer, session_date, git_commit, total_pages, pdf_rel_path, json_rel_path,
              pinned, created_by_user_id, created_by_name, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                snapshot_id,
                safe_slug,
                next_ver,
                parent_id,
                live_hash,
                snap_label,
                changelog.strip(),
                reviewer.strip(),
                sess_date,
                git_commit,
                total_pages,
                pdf_rel,
                json_rel,
                1 if pin else 0,
                creator_id,
                creator_name,
                now_iso,
            ),
        )
        row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (snapshot_id,)).fetchone()
        return self._serialize_snapshot(row)

    def ensure_snapshot(
        self,
        doc_slug: str,
        expected_source_hash: Optional[str] = None,
        label: str = "",
        changelog: str = "",
        reviewer: str = "",
        session_date: Optional[str] = None,
        pin: bool = False,
        actor: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        with self._lock, self._connect() as conn:
            return self._ensure_snapshot_conn(
                conn,
                doc_slug=doc_slug,
                expected_source_hash=expected_source_hash,
                label=label,
                changelog=changelog,
                reviewer=reviewer,
                session_date=session_date,
                pin=pin,
                actor=actor,
            )

    def update_snapshot(self, snapshot_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        safe_id = validate_safe_id(snapshot_id, "snapshotId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Snapshot tidak ditemukan.")
            label = str(payload.get("label", row["label"])).strip()
            changelog = str(payload.get("changelog", row["changelog"])).strip()
            reviewer = str(payload.get("reviewer", row["reviewer"])).strip()
            session_date = str(payload.get("sessionDate", row["session_date"])).strip() or row["session_date"]
            pinned = int(bool(payload["pinned"])) if "pinned" in payload else int(row["pinned"])
            conn.execute(
                "UPDATE snapshots SET label = ?, changelog = ?, reviewer = ?, session_date = ?, pinned = ? WHERE id = ?",
                (label, changelog, reviewer, session_date, pinned, safe_id),
            )
            updated = conn.execute("SELECT * FROM snapshots WHERE id = ?", (safe_id,)).fetchone()
            counts_map = self._get_snapshot_counts(conn, updated["doc_slug"])
            return self._serialize_snapshot(updated, counts_map.get(safe_id))

    def get_snapshot_file(self, snapshot_id: str, kind: str) -> Path:
        safe_id = validate_safe_id(snapshot_id, "snapshotId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT pdf_rel_path, json_rel_path FROM snapshots WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Snapshot tidak ditemukan.")
            rel = row["pdf_rel_path"] if kind == "pdf" else row["json_rel_path"]
            target = (self.revisions_dir / rel).resolve()
            if not str(target).startswith(str(self.revisions_dir.resolve())):
                raise ValueError("Path snapshot tidak sah.")
            if not target.is_file():
                raise FileNotFoundError("Berkas snapshot tidak ditemukan di disk.")
            return target

    # --- Highlights, Replies, Soft-Delete, & Timeline ---

    def _can_delete_highlight(
        self,
        row: sqlite3.Row,
        actor: Optional[Dict[str, Any]],
        enforce_rbac: bool,
    ) -> bool:
        if not enforce_rbac:
            return True
        if actor is None:
            return False
        if actor.get("isAdmin"):
            return True
        creator_id = row["created_by_user_id"]
        return bool(creator_id and creator_id == actor.get("id"))

    def _serialize_highlight(
        self,
        row: sqlite3.Row,
        snap_row: Optional[sqlite3.Row],
        events: List[sqlite3.Row],
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
        resolved_snap_row: Optional[sqlite3.Row] = None,
    ) -> Dict[str, Any]:
        can_manage = self._can_delete_highlight(row, actor, enforce_rbac)
        is_deleted = row["deleted_at"] is not None
        snap_summary = None
        if snap_row is not None:
            ver_num = int(snap_row["version_number"] or 1)
            snap_summary = {
                "id": snap_row["id"],
                "versionNumber": ver_num,
                "versionTag": f"v{ver_num}",
                "sourceHash": snap_row["source_hash"],
                "label": snap_row["label"],
                "sessionDate": snap_row["session_date"],
                "gitCommit": snap_row["git_commit"],
            }

        resolved_ver_tag = None
        if resolved_snap_row is not None:
            resolved_ver_tag = f"v{int(resolved_snap_row['version_number'] or 1)}"

        serialized_events: List[Dict[str, Any]] = []
        for ev in events:
            diff_val = None
            if ev["diff_json"]:
                try:
                    diff_val = json.loads(ev["diff_json"])
                except ValueError:
                    diff_val = None
            serialized_events.append(
                {
                    "id": int(ev["id"]),
                    "highlightId": ev["highlight_id"],
                    "eventType": ev["event_type"],
                    "fromStatus": ev["from_status"],
                    "toStatus": ev["to_status"],
                    "note": ev["note"],
                    "diff": diff_val,
                    "snapshotId": ev["snapshot_id"],
                    "sourceHash": ev["source_hash"],
                    "gitCommit": ev["git_commit"],
                    "actorName": ev["actor_name"],
                    "actorRole": ev["actor_role"],
                    "createdAt": ev["created_at"],
                }
            )

        return {
            "id": row["id"],
            "snapshotId": row["snapshot_id"],
            "docSlug": row["doc_slug"],
            "page": int(row["page"]),
            "mode": row["mode"],
            "rects": json.loads(row["rects_json"]),
            "quotedText": row["quoted_text"],
            "sectionId": row["section_id"],
            "sectionLabel": row["section_label"],
            "color": row["color"],
            "category": row["category"],
            "reviewer": row["reviewer"],
            "comment": row["comment"],
            "status": row["status"],
            "resolutionNote": row["resolution_note"],
            "resolvedSnapshotId": row["resolved_snapshot_id"],
            "resolvedSnapshotVersionTag": resolved_ver_tag,
            "resolvedSourceHash": row["resolved_source_hash"],
            "resolvedGitCommit": row["resolved_git_commit"],
            "createdByUserId": row["created_by_user_id"],
            "createdByName": row["created_by_name"],
            "createdByRole": row["created_by_role"],
            "updatedByName": row["updated_by_name"],
            "deletedAt": row["deleted_at"],
            "deletedByName": row["deleted_by_name"],
            "canDelete": can_manage and not is_deleted,
            "canRestore": can_manage and is_deleted,
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
            "snapshot": snap_summary,
            "events": serialized_events,
        }

    def _load_serialized_highlight(
        self,
        conn: sqlite3.Connection,
        highlight_id: str,
        actor: Optional[Dict[str, Any]],
        enforce_rbac: bool,
    ) -> Dict[str, Any]:
        row = conn.execute("SELECT * FROM highlights WHERE id = ?", (highlight_id,)).fetchone()
        if row is None:
            raise FileNotFoundError("Highlight revisi tidak ditemukan.")
        snap_row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (row["snapshot_id"],)).fetchone()
        resolved_snap_row = None
        if row["resolved_snapshot_id"]:
            resolved_snap_row = conn.execute(
                "SELECT * FROM snapshots WHERE id = ?",
                (row["resolved_snapshot_id"],),
            ).fetchone()
        ev_rows = conn.execute(
            "SELECT * FROM revision_events WHERE highlight_id = ? ORDER BY id ASC",
            (highlight_id,),
        ).fetchall()
        return self._serialize_highlight(
            row,
            snap_row,
            ev_rows,
            actor=actor,
            enforce_rbac=enforce_rbac,
            resolved_snap_row=resolved_snap_row,
        )

    def list_highlights(
        self,
        doc_slug: Optional[str] = None,
        snapshot_id: Optional[str] = None,
        status: Optional[str] = None,
        reviewer: Optional[str] = None,
        include_deleted: bool = False,
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> List[Dict[str, Any]]:
        clauses: List[str] = []
        params: List[Any] = []
        if not include_deleted:
            clauses.append("deleted_at IS NULL")
        if doc_slug:
            clauses.append("doc_slug = ?")
            params.append(validate_safe_id(doc_slug, "docSlug"))
        if snapshot_id:
            clauses.append("snapshot_id = ?")
            params.append(validate_safe_id(snapshot_id, "snapshotId"))
        if status and status != "all":
            if status not in VALID_STATUSES:
                raise ValueError("Status filter tidak valid.")
            clauses.append("status = ?")
            params.append(status)
        if reviewer and reviewer != "all":
            clean_rev = reviewer.strip()
            if clean_rev:
                clauses.append("(LOWER(created_by_name) = LOWER(?) OR LOWER(reviewer) = LOWER(?))")
                params.extend([clean_rev, clean_rev])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM highlights {where_sql} ORDER BY created_at DESC",
                params,
            ).fetchall()
            if not rows:
                return []

            snap_ids = sorted(
                {r["snapshot_id"] for r in rows}
                | {r["resolved_snapshot_id"] for r in rows if r["resolved_snapshot_id"]}
            )
            snap_placeholders = ",".join("?" for _ in snap_ids)
            snap_rows = conn.execute(
                f"SELECT * FROM snapshots WHERE id IN ({snap_placeholders})",
                snap_ids,
            ).fetchall()
            snap_by_id = {s["id"]: s for s in snap_rows}

            hl_ids = [r["id"] for r in rows]
            hl_placeholders = ",".join("?" for _ in hl_ids)
            ev_rows = conn.execute(
                f"SELECT * FROM revision_events WHERE highlight_id IN ({hl_placeholders}) ORDER BY id ASC",
                hl_ids,
            ).fetchall()
            events_by_hl: Dict[str, List[sqlite3.Row]] = {hid: [] for hid in hl_ids}
            for ev in ev_rows:
                events_by_hl[ev["highlight_id"]].append(ev)

            return [
                self._serialize_highlight(
                    r,
                    snap_by_id.get(r["snapshot_id"]),
                    events_by_hl.get(r["id"], []),
                    actor=actor,
                    enforce_rbac=enforce_rbac,
                    resolved_snap_row=snap_by_id.get(r["resolved_snapshot_id"]) if r["resolved_snapshot_id"] else None,
                )
                for r in rows
            ]

    def create_highlight(
        self,
        payload: Dict[str, Any],
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> Dict[str, Any]:
        doc_slug = validate_safe_id(str(payload.get("docSlug") or ""), "docSlug")
        page = int(payload.get("page") or 0)
        if page < 1:
            raise ValueError("Nomor halaman harus >= 1.")
        mode = str(payload.get("mode") or "")
        if mode not in VALID_MODES:
            raise ValueError("Mode highlight tidak valid.")
        color = str(payload.get("color") or "red")
        if color not in VALID_COLORS:
            raise ValueError("Warna highlight tidak valid.")
        category = str(payload.get("category") or "concept")
        if category not in VALID_CATEGORIES:
            raise ValueError("Kategori highlight tidak valid.")
        comment = str(payload.get("comment") or "").strip()
        if not comment:
            raise ValueError("Catatan masukan dospem wajib diisi.")

        rects = payload.get("rects")
        if not isinstance(rects, list) or len(rects) == 0:
            raise ValueError("Koordinat highlight wajib ada.")
        norm_rects: List[Dict[str, float]] = []
        for rect in rects:
            if not isinstance(rect, dict):
                raise ValueError("Format rect tidak valid.")
            left = max(0.0, min(1.0, float(rect["left"])))
            top = max(0.0, min(1.0, float(rect["top"])))
            width = max(0.002, min(1.0 - left, float(rect["width"])))
            height = max(0.002, min(1.0 - top, float(rect["height"])))
            norm_rects.append({"left": left, "top": top, "width": width, "height": height})

        requested_snapshot_id = payload.get("snapshotId")
        expected_hash = str(payload.get("sourceHash") or "").strip() or None
        session_label = str(payload.get("snapshotLabel") or "")
        reviewer = str(payload.get("reviewer") or "").strip()
        if not reviewer and actor:
            reviewer = str(actor.get("displayName") or "")
        quoted_text = str(payload.get("quotedText") or "").strip()
        section_id = str(payload.get("sectionId") or "").strip() or None
        section_label = str(payload.get("sectionLabel") or "").strip() or None

        actor_id = actor.get("id") if actor else None
        actor_name = str(actor.get("displayName") or "") if actor else reviewer
        actor_role = str(actor.get("role") or "") if actor else ""

        with self._lock, self._connect() as conn:
            if requested_snapshot_id:
                safe_snap_id = validate_safe_id(str(requested_snapshot_id), "snapshotId")
                snap_row = conn.execute(
                    "SELECT * FROM snapshots WHERE id = ? AND doc_slug = ?",
                    (safe_snap_id, doc_slug),
                ).fetchone()
                if snap_row is None:
                    raise FileNotFoundError("Snapshot target tidak ditemukan.")
                snapshot_id = snap_row["id"]
                snap_source_hash = snap_row["source_hash"]
                snap_git_commit = snap_row["git_commit"] or self._current_git_commit()
            else:
                snap = self._ensure_snapshot_conn(
                    conn,
                    doc_slug=doc_slug,
                    expected_source_hash=expected_hash,
                    label=session_label,
                    reviewer=reviewer,
                    pin=False,
                    actor=actor,
                )
                snapshot_id = snap["id"]
                snap_source_hash = snap["sourceHash"]
                snap_git_commit = snap.get("gitCommit") or self._current_git_commit()

            hl_id = f"rev-{uuid.uuid4().hex[:10]}"
            now_iso = utc_now_iso()
            conn.execute(
                """
                INSERT INTO highlights (
                  id, snapshot_id, doc_slug, page, mode, rects_json, quoted_text,
                  section_id, section_label, color, category, reviewer, comment,
                  status, resolution_note, resolved_snapshot_id, resolved_source_hash, resolved_git_commit,
                  created_by_user_id, created_by_name, created_by_role,
                  updated_by_user_id, updated_by_name, deleted_at, deleted_by_user_id, deleted_by_name,
                  created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', '', NULL, NULL, NULL, ?, ?, ?, ?, ?, NULL, NULL, '', ?, ?)
                """,
                (
                    hl_id,
                    snapshot_id,
                    doc_slug,
                    page,
                    mode,
                    json.dumps(norm_rects),
                    quoted_text,
                    section_id,
                    section_label,
                    color,
                    category,
                    reviewer,
                    comment,
                    actor_id,
                    actor_name,
                    actor_role,
                    actor_id,
                    actor_name,
                    now_iso,
                    now_iso,
                ),
            )
            conn.execute(
                """
                INSERT INTO revision_events (
                  highlight_id, event_type, from_status, to_status, note, diff_json,
                  snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                ) VALUES (?, 'created', NULL, 'open', ?, NULL, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    hl_id,
                    comment,
                    snapshot_id,
                    snap_source_hash,
                    snap_git_commit,
                    actor_id,
                    actor_name,
                    actor_role,
                    now_iso,
                ),
            )
            return self._load_serialized_highlight(conn, hl_id, actor, enforce_rbac)

    def update_highlight(
        self,
        highlight_id: str,
        payload: Dict[str, Any],
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        actor_id = actor.get("id") if actor else None
        actor_name = str(actor.get("displayName") or "") if actor else ""
        actor_role = str(actor.get("role") or "") if actor else ""

        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")
            if row["deleted_at"] is not None:
                raise ValueError("Catatan sudah dihapus. Pulihkan terlebih dahulu sebelum mengubahnya.")

            next_status = str(payload.get("status", row["status"]))
            if next_status not in VALID_STATUSES:
                raise ValueError("Status revisi tidak valid.")
            next_color = str(payload.get("color", row["color"]))
            if next_color not in VALID_COLORS:
                raise ValueError("Warna highlight tidak valid.")
            next_category = str(payload.get("category", row["category"]))
            if next_category not in VALID_CATEGORIES:
                raise ValueError("Kategori highlight tidak valid.")

            next_comment = str(payload.get("comment", row["comment"])).strip()
            if not next_comment:
                raise ValueError("Catatan masukan tidak boleh kosong.")
            next_reviewer = str(payload.get("reviewer", row["reviewer"])).strip()
            next_resolution_note = str(payload.get("resolutionNote", row["resolution_note"])).strip()
            active_source_hash = str(payload.get("activeSourceHash") or "").strip() or None

            resolved_snap_row = None
            if active_source_hash:
                resolved_snap_row = conn.execute(
                    "SELECT id, git_commit FROM snapshots WHERE doc_slug = ? AND source_hash = ?",
                    (row["doc_slug"], active_source_hash),
                ).fetchone()

            next_resolved_hash = row["resolved_source_hash"]
            next_resolved_snap_id = row["resolved_snapshot_id"]
            next_resolved_git = row["resolved_git_commit"]
            if next_status == "resolved":
                next_resolved_hash = active_source_hash or next_resolved_hash
                if resolved_snap_row is not None:
                    next_resolved_snap_id = resolved_snap_row["id"]
                    next_resolved_git = resolved_snap_row["git_commit"] or self._current_git_commit()
                else:
                    next_resolved_git = next_resolved_git or self._current_git_commit()
            elif "status" in payload and next_status != "resolved":
                next_resolved_hash = None
                next_resolved_snap_id = None
                next_resolved_git = None

            next_updated_by_id = actor_id if actor else row["updated_by_user_id"]
            next_updated_by_name = actor_name if actor else row["updated_by_name"]

            diff: Dict[str, Dict[str, str]] = {}
            if next_comment != row["comment"]:
                diff["comment"] = {"from": row["comment"], "to": next_comment}
            if next_resolution_note != row["resolution_note"]:
                diff["resolutionNote"] = {"from": row["resolution_note"], "to": next_resolution_note}
            if next_category != row["category"]:
                diff["category"] = {"from": row["category"], "to": next_category}
            if next_color != row["color"]:
                diff["color"] = {"from": row["color"], "to": next_color}
            if next_reviewer != row["reviewer"]:
                diff["reviewer"] = {"from": row["reviewer"], "to": next_reviewer}
            diff_json = json.dumps(diff, ensure_ascii=False) if diff else None

            now_iso = utc_now_iso()
            conn.execute(
                """
                UPDATE highlights
                SET status = ?, color = ?, category = ?, comment = ?, reviewer = ?,
                    resolution_note = ?, resolved_snapshot_id = ?, resolved_source_hash = ?,
                    resolved_git_commit = ?, updated_by_user_id = ?, updated_by_name = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    next_status,
                    next_color,
                    next_category,
                    next_comment,
                    next_reviewer,
                    next_resolution_note,
                    next_resolved_snap_id,
                    next_resolved_hash,
                    next_resolved_git,
                    next_updated_by_id,
                    next_updated_by_name,
                    now_iso,
                    safe_id,
                ),
            )

            status_changed = next_status != row["status"]
            ev_snap_id = (resolved_snap_row["id"] if resolved_snap_row else None) or row["snapshot_id"]
            ev_git_commit = (
                (resolved_snap_row["git_commit"] if resolved_snap_row else None)
                or self._current_git_commit()
            )
            if status_changed:
                if next_status == "resolved":
                    ev_type = "resolved"
                elif row["status"] in {"resolved", "wont_fix"} and next_status in {"open", "in_progress"}:
                    ev_type = "reopened"
                else:
                    ev_type = "status_changed"
                ev_note = next_resolution_note or f"Status diubah ke {STATUS_LABELS.get(next_status, next_status)}"
                conn.execute(
                    """
                    INSERT INTO revision_events (
                      highlight_id, event_type, from_status, to_status, note, diff_json,
                      snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        safe_id,
                        ev_type,
                        row["status"],
                        next_status,
                        ev_note,
                        diff_json,
                        ev_snap_id,
                        active_source_hash,
                        ev_git_commit,
                        actor_id,
                        actor_name,
                        actor_role,
                        now_iso,
                    ),
                )
            elif diff_json:
                ev_note = next_resolution_note or next_comment
                conn.execute(
                    """
                    INSERT INTO revision_events (
                      highlight_id, event_type, from_status, to_status, note, diff_json,
                      snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                    ) VALUES (?, 'edited', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        safe_id,
                        row["status"],
                        next_status,
                        ev_note,
                        diff_json,
                        ev_snap_id,
                        active_source_hash,
                        ev_git_commit,
                        actor_id,
                        actor_name,
                        actor_role,
                        now_iso,
                    ),
                )

            return self._load_serialized_highlight(conn, safe_id, actor, enforce_rbac)

    def add_comment(
        self,
        highlight_id: str,
        note: str,
        active_source_hash: Optional[str] = None,
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        clean_note = str(note or "").strip()
        if not clean_note:
            raise ValueError("Komentar balasan wajib diisi.")
        clean_hash = str(active_source_hash or "").strip() or None
        actor_id = actor.get("id") if actor else None
        actor_name = str(actor.get("displayName") or "") if actor else ""
        actor_role = str(actor.get("role") or "") if actor else ""
        now_iso = utc_now_iso()

        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")
            if row["deleted_at"] is not None:
                raise ValueError("Catatan sudah dihapus. Pulihkan terlebih dahulu sebelum memberi komentar.")

            snap_row = None
            if clean_hash:
                snap_row = conn.execute(
                    "SELECT id, git_commit FROM snapshots WHERE doc_slug = ? AND source_hash = ?",
                    (row["doc_slug"], clean_hash),
                ).fetchone()
            ev_snap_id = (snap_row["id"] if snap_row else None) or row["snapshot_id"]
            ev_git = (snap_row["git_commit"] if snap_row else None) or self._current_git_commit()

            conn.execute(
                """
                INSERT INTO revision_events (
                  highlight_id, event_type, from_status, to_status, note, diff_json,
                  snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                ) VALUES (?, 'commented', ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    safe_id,
                    row["status"],
                    row["status"],
                    clean_note,
                    ev_snap_id,
                    clean_hash,
                    ev_git,
                    actor_id,
                    actor_name,
                    actor_role,
                    now_iso,
                ),
            )
            conn.execute(
                """
                UPDATE highlights
                SET updated_by_user_id = COALESCE(?, updated_by_user_id),
                    updated_by_name = CASE WHEN ? != '' THEN ? ELSE updated_by_name END,
                    updated_at = ?
                WHERE id = ?
                """,
                (actor_id, actor_name, actor_name, now_iso, safe_id),
            )
            return self._load_serialized_highlight(conn, safe_id, actor, enforce_rbac)

    def delete_highlight(
        self,
        highlight_id: str,
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        actor_id = actor.get("id") if actor else None
        actor_name = str(actor.get("displayName") or "") if actor else ""
        actor_role = str(actor.get("role") or "") if actor else ""
        now_iso = utc_now_iso()

        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")
            if enforce_rbac:
                if actor is None:
                    raise UnauthorizedError("Silakan masuk terlebih dahulu.")
                if not self._can_delete_highlight(row, actor, True):
                    raise ForbiddenError("Anda hanya dapat menghapus catatan yang Anda buat sendiri.")

            if row["deleted_at"] is None:
                conn.execute(
                    """
                    UPDATE highlights
                    SET deleted_at = ?, deleted_by_user_id = ?, deleted_by_name = ?,
                        updated_by_user_id = COALESCE(?, updated_by_user_id),
                        updated_by_name = CASE WHEN ? != '' THEN ? ELSE updated_by_name END,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (now_iso, actor_id, actor_name, actor_id, actor_name, actor_name, now_iso, safe_id),
                )
                conn.execute(
                    """
                    INSERT INTO revision_events (
                      highlight_id, event_type, from_status, to_status, note, diff_json,
                      snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                    ) VALUES (?, 'deleted', ?, ?, ?, NULL, ?, NULL, ?, ?, ?, ?, ?)
                    """,
                    (
                        safe_id,
                        row["status"],
                        row["status"],
                        "Catatan dihapus (soft-delete)",
                        row["snapshot_id"],
                        self._current_git_commit(),
                        actor_id,
                        actor_name,
                        actor_role,
                        now_iso,
                    ),
                )

            serialized = self._load_serialized_highlight(conn, safe_id, actor, enforce_rbac)
            return {
                "deletedId": safe_id,
                "softDeleted": True,
                "prunedSnapshot": False,
                "highlight": serialized,
            }

    def restore_highlight(
        self,
        highlight_id: str,
        actor: Optional[Dict[str, Any]] = None,
        enforce_rbac: bool = False,
    ) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        actor_id = actor.get("id") if actor else None
        actor_name = str(actor.get("displayName") or "") if actor else ""
        actor_role = str(actor.get("role") or "") if actor else ""
        now_iso = utc_now_iso()

        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")
            if enforce_rbac:
                if actor is None:
                    raise UnauthorizedError("Silakan masuk terlebih dahulu.")
                if not self._can_delete_highlight(row, actor, True):
                    raise ForbiddenError("Anda hanya dapat memulihkan catatan yang Anda buat sendiri.")
            if row["deleted_at"] is None:
                raise ValueError("Catatan ini sudah aktif.")

            conn.execute(
                """
                UPDATE highlights
                SET deleted_at = NULL, deleted_by_user_id = NULL, deleted_by_name = '',
                    updated_by_user_id = COALESCE(?, updated_by_user_id),
                    updated_by_name = CASE WHEN ? != '' THEN ? ELSE updated_by_name END,
                    updated_at = ?
                WHERE id = ?
                """,
                (actor_id, actor_name, actor_name, now_iso, safe_id),
            )
            conn.execute(
                """
                INSERT INTO revision_events (
                  highlight_id, event_type, from_status, to_status, note, diff_json,
                  snapshot_id, source_hash, git_commit, actor_user_id, actor_name, actor_role, created_at
                ) VALUES (?, 'restored', ?, ?, ?, NULL, ?, NULL, ?, ?, ?, ?, ?)
                """,
                (
                    safe_id,
                    row["status"],
                    row["status"],
                    "Catatan dipulihkan",
                    row["snapshot_id"],
                    self._current_git_commit(),
                    actor_id,
                    actor_name,
                    actor_role,
                    now_iso,
                ),
            )
            return self._load_serialized_highlight(conn, safe_id, actor, enforce_rbac)

    def list_timeline(
        self,
        doc_slug: Optional[str] = None,
        reviewer: Optional[str] = None,
        limit: int = 200,
    ) -> List[Dict[str, Any]]:
        safe_limit = max(1, min(500, int(limit)))
        clean_slug = validate_safe_id(doc_slug, "docSlug") if doc_slug else None
        clean_reviewer = reviewer.strip() if reviewer and reviewer != "all" else None

        with self._lock, self._connect() as conn:
            counts_map = self._get_snapshot_counts(conn, clean_slug)
            if clean_slug:
                snap_rows = conn.execute(
                    "SELECT * FROM snapshots WHERE doc_slug = ? ORDER BY version_number DESC, created_at DESC",
                    (clean_slug,),
                ).fetchall()
            else:
                snap_rows = conn.execute(
                    "SELECT * FROM snapshots ORDER BY version_number DESC, created_at DESC"
                ).fetchall()

            entries: List[Tuple[str, int, int, Dict[str, Any]]] = []
            for srow in snap_rows:
                ver_num = int(srow["version_number"] or 1)
                counts = counts_map.get(srow["id"]) or {
                    "open": 0,
                    "in_progress": 0,
                    "resolved": 0,
                    "wont_fix": 0,
                    "deleted": 0,
                }
                entries.append(
                    (
                        srow["created_at"],
                        1,
                        ver_num,
                        {
                            "kind": "snapshot",
                            "id": f"snap-{srow['id']}",
                            "snapshotId": srow["id"],
                            "docSlug": srow["doc_slug"],
                            "versionNumber": ver_num,
                            "versionTag": f"v{ver_num}",
                            "parentSnapshotId": srow["parent_snapshot_id"],
                            "label": srow["label"],
                            "changelog": srow["changelog"],
                            "gitCommit": srow["git_commit"],
                            "sourceHash": srow["source_hash"],
                            "sessionDate": srow["session_date"],
                            "actorName": srow["created_by_name"] or srow["reviewer"],
                            "counts": counts,
                            "createdAt": srow["created_at"],
                        },
                    )
                )

            clauses: List[str] = []
            params: List[Any] = []
            if clean_slug:
                clauses.append("h.doc_slug = ?")
                params.append(clean_slug)
            if clean_reviewer:
                clauses.append("(LOWER(e.actor_name) = LOWER(?) OR (e.actor_name = '' AND LOWER(h.reviewer) = LOWER(?)))")
                params.extend([clean_reviewer, clean_reviewer])

            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            ev_rows = conn.execute(
                f"""
                SELECT
                  e.*,
                  h.doc_slug AS hl_doc_slug,
                  h.page AS hl_page,
                  h.section_label AS hl_section_label,
                  h.quoted_text AS hl_quoted_text,
                  h.category AS hl_category,
                  h.color AS hl_color,
                  h.reviewer AS hl_reviewer,
                  h.deleted_at AS hl_deleted_at,
                  s.id AS resolved_snap_id,
                  s.version_number AS snap_version_number,
                  s.source_hash AS snap_source_hash
                FROM revision_events e
                JOIN highlights h ON h.id = e.highlight_id
                LEFT JOIN snapshots s ON s.id = COALESCE(e.snapshot_id, h.snapshot_id)
                {where_sql}
                ORDER BY e.created_at DESC, e.id DESC
                LIMIT ?
                """,
                (*params, safe_limit),
            ).fetchall()

            for erow in ev_rows:
                diff_val = None
                if erow["diff_json"]:
                    try:
                        diff_val = json.loads(erow["diff_json"])
                    except ValueError:
                        diff_val = None
                snap_ver = f"v{int(erow['snap_version_number'])}" if erow["snap_version_number"] is not None else None
                entries.append(
                    (
                        erow["created_at"],
                        0,
                        int(erow["id"]),
                        {
                            "kind": "event",
                            "id": f"ev-{erow['id']}",
                            "eventId": int(erow["id"]),
                            "eventType": erow["event_type"],
                            "highlightId": erow["highlight_id"],
                            "docSlug": erow["hl_doc_slug"],
                            "page": int(erow["hl_page"]),
                            "sectionLabel": erow["hl_section_label"],
                            "quotedText": erow["hl_quoted_text"],
                            "category": erow["hl_category"],
                            "color": erow["hl_color"],
                            "fromStatus": erow["from_status"],
                            "toStatus": erow["to_status"],
                            "note": erow["note"],
                            "diff": diff_val,
                            "snapshotId": erow["resolved_snap_id"] or erow["snapshot_id"],
                            "snapshotVersionTag": snap_ver,
                            "sourceHash": erow["source_hash"] or erow["snap_source_hash"],
                            "gitCommit": erow["git_commit"],
                            "actorName": erow["actor_name"] or erow["hl_reviewer"],
                            "actorRole": erow["actor_role"],
                            "highlightDeleted": erow["hl_deleted_at"] is not None,
                            "createdAt": erow["created_at"],
                        },
                    )
                )

            entries.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
            return [item[3] for item in entries[:safe_limit]]

    def export_markdown(
        self,
        doc_slug: Optional[str] = None,
        status: Optional[str] = None,
        include_deleted: bool = False,
    ) -> str:
        items = self.list_highlights(doc_slug=doc_slug, status=status, include_deleted=include_deleted)
        title_suffix = f" ({doc_slug})" if doc_slug else ""
        lines: List[str] = [
            f"# Daftar Revisi Bimbingan{title_suffix}",
            "",
            f"Diekspor: {utc_now_iso()}",
            f"Total item: {len(items)}",
            "",
        ]
        if not items:
            lines.append("Belum ada catatan revisi yang cocok.")
            return "\n".join(lines) + "\n"

        for idx, item in enumerate(items, start=1):
            snap = item.get("snapshot") or {}
            status_lbl = STATUS_LABELS.get(item["status"], item["status"])
            cat_lbl = CATEGORY_LABELS.get(item["category"], item["category"])
            loc_parts = [f"Hal. {item['page']}"]
            if item.get("sectionLabel"):
                loc_parts.append(str(item["sectionLabel"]))
            if snap.get("label"):
                ver_prefix = f"{snap['versionTag']} " if snap.get("versionTag") else ""
                loc_parts.append(f"Snapshot: {ver_prefix}{snap['label']} ({snap.get('sourceHash', '')[:8]})")
            actor_disp = item.get("createdByName") or item.get("reviewer")
            reviewer_part = f" | Pengirim: {actor_disp}" if actor_disp else ""
            deleted_part = " [DIHAPUS]" if item.get("deletedAt") else ""
            lines.append(
                f"## {idx}. [{item['id']}] [{status_lbl}]{deleted_part} {cat_lbl} - {' | '.join(loc_parts)}{reviewer_part}"
            )
            if item.get("quotedText"):
                lines.append(f"> {item['quotedText']}")
            lines.append(f"- Catatan dospem: {item['comment']}")
            if item.get("resolutionNote"):
                lines.append(f"- Tindakan revisi: {item['resolutionNote']}")
            if item.get("resolvedSnapshotVersionTag") or item.get("resolvedGitCommit"):
                ver_tag = item.get("resolvedSnapshotVersionTag") or "-"
                commit_sha = item.get("resolvedGitCommit") or "-"
                lines.append(f"- Versi perbaikan: {ver_tag} (commit {commit_sha})")
            lines.append("")
        return "\n".join(lines)

    def export_bundle(
        self,
        doc_slug: Optional[str] = None,
        status: Optional[str] = None,
        include_deleted: bool = False,
    ) -> Dict[str, Any]:
        """Export redacted read-only JSON bundle (no passwords, sessions, or magic tokens)."""
        snapshots = self.list_snapshots(doc_slug=doc_slug)
        highlights = self.list_highlights(
            doc_slug=doc_slug,
            status=status,
            include_deleted=include_deleted,
            actor=None,
            enforce_rbac=False,
        )
        timeline = self.list_timeline(doc_slug=doc_slug, limit=500)
        return {
            "schemaVersion": SCHEMA_VERSION,
            "exportedAt": utc_now_iso(),
            "source": "vps",
            "snapshots": snapshots,
            "highlights": highlights,
            "timeline": timeline,
        }

    def export_static(self, out_dir: Path) -> Dict[str, Any]:
        """Export snapshots, active highlights, and frozen snapshot files for read-only static builds."""
        out_dir = out_dir.resolve()
        if out_dir.exists():
            shutil.rmtree(out_dir)
        snapshots_out = out_dir / "snapshots"
        snapshots_out.mkdir(parents=True, exist_ok=True)

        snapshots = self.list_snapshots()
        highlights = self.list_highlights(include_deleted=False)

        exported_snapshots: List[Dict[str, Any]] = []
        for snap in snapshots:
            slug = snap["docSlug"]
            sid = snap["id"]
            src_pdf = self.get_snapshot_file(sid, "pdf")
            src_doc = self.get_snapshot_file(sid, "doc")
            dest_dir = snapshots_out / slug / sid
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_pdf, dest_dir / "document.pdf")
            shutil.copy2(src_doc, dest_dir / "document.json")
            exported_snapshots.append(
                {
                    **snap,
                    "pdfUrl": f"revisions-static/snapshots/{slug}/{sid}/document.pdf",
                    "docUrl": f"revisions-static/snapshots/{slug}/{sid}/document.json",
                }
            )

        manifest = {
            "generatedAt": utc_now_iso(),
            "readOnly": True,
            "snapshots": exported_snapshots,
            "highlights": highlights,
        }
        (out_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return {
            "outDir": str(out_dir),
            "snapshotCount": len(exported_snapshots),
            "highlightCount": len(highlights),
        }


def make_handler(
    store: RevisionStore,
    auth_mode: str = "disabled",
    trust_proxy: bool = False,
    secure_cookies: bool = False,
    session_days: int = 30,
) -> type[BaseHTTPRequestHandler]:
    auth_required = auth_mode == "required"
    rate_limiter = AuthRateLimiter(max_attempts=10, window_seconds=900)

    class RevisionHandler(BaseHTTPRequestHandler):
        server_version = "SekeripsiRevisionAPI/2.1"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _client_ip(self) -> str:
            if trust_proxy:
                real_ip = (self.headers.get("X-Real-IP") or "").strip()
                if real_ip:
                    return real_ip
                xff = (self.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
                if xff:
                    return xff
            return self.client_address[0] if self.client_address else "unknown"

        def _is_secure_request(self) -> bool:
            if secure_cookies:
                return True
            if trust_proxy:
                proto = (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower()
                return proto == "https"
            return False

        def _get_session_token(self) -> Optional[str]:
            cookie_hdr = self.headers.get("Cookie")
            if not cookie_hdr:
                return None
            for part in cookie_hdr.split(";"):
                chunk = part.strip()
                if not chunk or "=" not in chunk:
                    continue
                k, v = chunk.split("=", 1)
                if k.strip() == SESSION_COOKIE_NAME:
                    val = v.strip().strip('"')
                    return val or None
            return None

        def _build_cookie_header(self, value: str, max_age: int, expired: bool = False) -> str:
            parts = [
                f"{SESSION_COOKIE_NAME}={value}",
                "HttpOnly",
                "Path=/",
                "SameSite=Lax",
                f"Max-Age={max_age}",
            ]
            if expired:
                parts.append("Expires=Thu, 01 Jan 1970 00:00:00 GMT")
            if self._is_secure_request():
                parts.append("Secure")
            return "; ".join(parts)

        def _current_user(self) -> Optional[Dict[str, Any]]:
            token = self._get_session_token()
            if not token:
                return None
            return store.get_session_user(token)

        def _require_auth(self) -> Optional[Dict[str, Any]]:
            if not auth_required:
                return None
            user = self._current_user()
            if user is None:
                raise UnauthorizedError("Silakan masuk untuk mengakses fitur revisi.")
            return user

        def _require_admin(self) -> Dict[str, Any]:
            user = self._current_user() if not auth_required else self._require_auth()
            if user is None:
                raise UnauthorizedError("Silakan masuk untuk mengakses pengaturan akun.")
            if not user.get("isAdmin"):
                raise ForbiddenError("Hanya akun mahasiswa (admin) yang dapat mengelola akses.")
            return user

        def _require_csrf(self) -> None:
            if not auth_required:
                return
            if self.headers.get("X-Requested-With") != "sekeripsi-web":
                raise ForbiddenError("Header keamanan permintaan tidak valid.")
            origin = (self.headers.get("Origin") or "").strip()
            if origin:
                origin_host = urlparse(origin).netloc.lower()
                raw_host = (
                    (self.headers.get("X-Forwarded-Host") or "").split(",")[0].strip()
                    if trust_proxy
                    else ""
                ) or (self.headers.get("Host") or "").strip()
                if not origin_host or not raw_host or origin_host != raw_host.lower():
                    raise ForbiddenError("Origin permintaan tidak diizinkan.")

        def _send_json(
            self,
            code: int,
            data: Any,
            extra_headers: Optional[List[Tuple[str, str]]] = None,
        ) -> None:
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            if extra_headers:
                for hk, hv in extra_headers:
                    self.send_header(hk, hv)
            self.end_headers()
            self.wfile.write(raw)

        def _send_text(self, code: int, text: str, content_type: str = "text/markdown; charset=utf-8") -> None:
            raw = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_file(self, path: Path, immutable: bool = True) -> None:
            data = path.read_bytes()
            ctype, _ = mimetypes.guess_type(str(path))
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header(
                "Cache-Control",
                "public, max-age=31536000, immutable" if immutable else "private, no-store",
            )
            self.end_headers()
            self.wfile.write(data)

        def _read_json_body(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0:
                return {}
            if length > 2 * 1024 * 1024:
                raise ValueError("Ukuran body JSON melebihi batas.")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Body JSON harus berupa objek.")
            return data

        def _handle_error(self, exc: Exception) -> None:
            if isinstance(exc, RateLimitError):
                self._send_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {"error": str(exc)},
                    extra_headers=[("Retry-After", str(exc.retry_after))],
                )
            elif isinstance(exc, UnauthorizedError):
                self._send_json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
            elif isinstance(exc, ForbiddenError):
                self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
            elif isinstance(exc, FileNotFoundError):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            elif isinstance(exc, RuntimeError):
                self._send_json(HTTPStatus.CONFLICT, {"error": str(exc)})
            elif isinstance(exc, ValueError):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            else:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            try:
                if parsed.path == "/api/health":
                    user = self._current_user() if auth_required else None
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "ok": True,
                            "engine": "sqlite3",
                            "schemaVersion": SCHEMA_VERSION,
                            "authRequired": auth_required,
                            "authenticated": bool(user) if auth_required else True,
                            "user": user,
                        },
                    )
                    return

                if parsed.path == "/api/auth/me":
                    user = self._current_user()
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "authRequired": auth_required,
                            "authenticated": bool(user) if auth_required else True,
                            "user": user,
                        },
                    )
                    return

                if parsed.path == "/api/auth/users":
                    self._require_admin()
                    self._send_json(HTTPStatus.OK, {"users": store.list_users()})
                    return

                if parsed.path == "/api/auth/magic-links":
                    self._require_admin()
                    self._send_json(HTTPStatus.OK, {"magicLinks": store.list_magic_links()})
                    return

                if parsed.path == "/api/snapshots":
                    self._require_auth()
                    doc_slug = qs.get("doc", [None])[0]
                    self._send_json(HTTPStatus.OK, {"snapshots": store.list_snapshots(doc_slug)})
                    return

                snap_pdf_m = re.fullmatch(r"/api/snapshots/([^/]+)/pdf", parsed.path)
                if snap_pdf_m:
                    self._require_auth()
                    path = store.get_snapshot_file(snap_pdf_m.group(1), "pdf")
                    self._send_file(path, immutable=not auth_required)
                    return

                snap_doc_m = re.fullmatch(r"/api/snapshots/([^/]+)/doc", parsed.path)
                if snap_doc_m:
                    self._require_auth()
                    path = store.get_snapshot_file(snap_doc_m.group(1), "doc")
                    self._send_file(path, immutable=not auth_required)
                    return

                if parsed.path == "/api/highlights":
                    actor = self._require_auth()
                    include_deleted = qs.get("includeDeleted", ["0"])[0] in {"1", "true"}
                    items = store.list_highlights(
                        doc_slug=qs.get("doc", [None])[0],
                        snapshot_id=qs.get("snapshotId", [None])[0],
                        status=qs.get("status", [None])[0],
                        reviewer=qs.get("reviewer", [None])[0],
                        include_deleted=include_deleted,
                        actor=actor,
                        enforce_rbac=auth_required,
                    )
                    self._send_json(HTTPStatus.OK, {"highlights": items})
                    return

                if parsed.path == "/api/highlights/export":
                    self._require_auth()
                    include_deleted = qs.get("includeDeleted", ["0"])[0] in {"1", "true"}
                    md = store.export_markdown(
                        doc_slug=qs.get("doc", [None])[0],
                        status=qs.get("status", [None])[0],
                        include_deleted=include_deleted,
                    )
                    self._send_text(HTTPStatus.OK, md)
                    return

                if parsed.path == "/api/timeline":
                    self._require_auth()
                    raw_limit = qs.get("limit", ["200"])[0]
                    limit_val = int(raw_limit) if raw_limit.isdigit() else 200
                    entries = store.list_timeline(
                        doc_slug=qs.get("doc", [None])[0],
                        reviewer=qs.get("reviewer", [None])[0],
                        limit=limit_val,
                    )
                    self._send_json(HTTPStatus.OK, {"entries": entries})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                self._require_csrf()
                body = self._read_json_body()

                if parsed.path == "/api/auth/login":
                    ip = self._client_ip()
                    rate_limiter.check(ip)
                    try:
                        user, raw_token = store.authenticate_password(
                            username=str(body.get("username") or ""),
                            password=str(body.get("password") or ""),
                            user_agent=str(self.headers.get("User-Agent") or ""),
                            ip=ip,
                            session_days=session_days,
                        )
                    except UnauthorizedError:
                        rate_limiter.record_failure(ip)
                        raise
                    rate_limiter.clear(ip)
                    cookie_val = self._build_cookie_header(raw_token, max_age=session_days * 86400)
                    self._send_json(
                        HTTPStatus.OK,
                        {"user": user},
                        extra_headers=[("Set-Cookie", cookie_val)],
                    )
                    return

                if parsed.path == "/api/auth/magic":
                    ip = self._client_ip()
                    rate_limiter.check(ip)
                    try:
                        user, raw_token = store.redeem_magic_link(
                            raw_token=str(body.get("token") or ""),
                            user_agent=str(self.headers.get("User-Agent") or ""),
                            ip=ip,
                            session_days=session_days,
                        )
                    except UnauthorizedError:
                        rate_limiter.record_failure(ip)
                        raise
                    rate_limiter.clear(ip)
                    cookie_val = self._build_cookie_header(raw_token, max_age=session_days * 86400)
                    self._send_json(
                        HTTPStatus.OK,
                        {"user": user},
                        extra_headers=[("Set-Cookie", cookie_val)],
                    )
                    return

                if parsed.path == "/api/auth/logout":
                    raw_token = self._get_session_token()
                    store.revoke_session(raw_token)
                    clear_hdr = self._build_cookie_header("", max_age=0, expired=True)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True},
                        extra_headers=[("Set-Cookie", clear_hdr)],
                    )
                    return

                if parsed.path == "/api/auth/change-password":
                    user = self._require_auth()
                    if user is None:
                        raise UnauthorizedError("Silakan masuk terlebih dahulu.")
                    raw_token = self._get_session_token()
                    keep_hash = hash_secret_token(raw_token) if raw_token else None
                    store.change_password(
                        user_id=user["id"],
                        current_password=str(body.get("currentPassword") or ""),
                        new_password=str(body.get("newPassword") or ""),
                        keep_token_hash=keep_hash,
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True})
                    return

                if parsed.path == "/api/auth/users":
                    self._require_admin()
                    created = store.create_user(
                        username=str(body.get("username") or ""),
                        display_name=str(body.get("displayName") or ""),
                        role=str(body.get("role") or "supervisor"),
                        password=str(body.get("password") or ""),
                        is_admin=bool(body.get("isAdmin", False)),
                    )
                    self._send_json(HTTPStatus.CREATED, {"user": created})
                    return

                if parsed.path == "/api/auth/magic-links":
                    admin = self._require_admin()
                    raw_max_uses = body.get("maxUses", 10)
                    max_uses = None if raw_max_uses in (None, "", 0) else int(raw_max_uses)
                    link = store.create_magic_link(
                        user_id=str(body.get("userId") or ""),
                        label=str(body.get("label") or ""),
                        expires_in_days=int(body.get("expiresInDays") or 7),
                        max_uses=max_uses,
                        created_by_user_id=admin["id"],
                    )
                    self._send_json(HTTPStatus.CREATED, {"magicLink": link})
                    return

                if parsed.path == "/api/snapshots":
                    actor = self._require_auth()
                    doc_slug = str(body.get("docSlug") or "")
                    default_reviewer = str(body.get("reviewer") or "") or (
                        str(actor.get("displayName") or "") if actor else ""
                    )
                    snap = store.ensure_snapshot(
                        doc_slug=doc_slug,
                        expected_source_hash=str(body.get("sourceHash") or "").strip() or None,
                        label=str(body.get("label") or ""),
                        changelog=str(body.get("changelog") or ""),
                        reviewer=default_reviewer,
                        session_date=str(body.get("sessionDate") or "").strip() or None,
                        pin=True,
                        actor=actor,
                    )
                    self._send_json(HTTPStatus.CREATED, {"snapshot": snap})
                    return

                if parsed.path == "/api/highlights":
                    actor = self._require_auth()
                    item = store.create_highlight(body, actor=actor, enforce_rbac=auth_required)
                    self._send_json(HTTPStatus.CREATED, {"highlight": item})
                    return

                hl_comment_m = re.fullmatch(r"/api/highlights/([^/]+)/comments", parsed.path)
                if hl_comment_m:
                    actor = self._require_auth()
                    item = store.add_comment(
                        hl_comment_m.group(1),
                        note=str(body.get("note") or ""),
                        active_source_hash=str(body.get("activeSourceHash") or "").strip() or None,
                        actor=actor,
                        enforce_rbac=auth_required,
                    )
                    self._send_json(HTTPStatus.CREATED, {"highlight": item})
                    return

                hl_restore_m = re.fullmatch(r"/api/highlights/([^/]+)/restore", parsed.path)
                if hl_restore_m:
                    actor = self._require_auth()
                    item = store.restore_highlight(
                        hl_restore_m.group(1),
                        actor=actor,
                        enforce_rbac=auth_required,
                    )
                    self._send_json(HTTPStatus.OK, {"highlight": item})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_PATCH(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                self._require_csrf()
                body = self._read_json_body()

                user_m = re.fullmatch(r"/api/auth/users/([^/]+)", parsed.path)
                if user_m:
                    admin = self._require_admin()
                    updated = store.update_user(user_m.group(1), body, acting_user_id=admin["id"])
                    self._send_json(HTTPStatus.OK, {"user": updated})
                    return

                snap_m = re.fullmatch(r"/api/snapshots/([^/]+)", parsed.path)
                if snap_m:
                    self._require_auth()
                    snap = store.update_snapshot(snap_m.group(1), body)
                    self._send_json(HTTPStatus.OK, {"snapshot": snap})
                    return

                hl_m = re.fullmatch(r"/api/highlights/([^/]+)", parsed.path)
                if hl_m:
                    actor = self._require_auth()
                    item = store.update_highlight(
                        hl_m.group(1),
                        body,
                        actor=actor,
                        enforce_rbac=auth_required,
                    )
                    self._send_json(HTTPStatus.OK, {"highlight": item})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_DELETE(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                self._require_csrf()

                mlk_m = re.fullmatch(r"/api/auth/magic-links/([^/]+)", parsed.path)
                if mlk_m:
                    self._require_admin()
                    revoked = store.revoke_magic_link(mlk_m.group(1))
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "magicLink": revoked,
                            "revokedSessionsCount": revoked.get("revokedSessionsCount", 0),
                        },
                    )
                    return

                hl_m = re.fullmatch(r"/api/highlights/([^/]+)", parsed.path)
                if hl_m:
                    actor = self._require_auth()
                    result = store.delete_highlight(
                        hl_m.group(1),
                        actor=actor,
                        enforce_rbac=auth_required,
                    )
                    self._send_json(HTTPStatus.OK, result)
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

    return RevisionHandler


def _resolve_cli_password(password_env: Optional[str], password_stdin: bool) -> str:
    if password_env:
        val = os.environ.get(password_env)
        if not val:
            raise ValueError(f"Environment variable '{password_env}' kosong atau tidak ditemukan.")
        return val
    if password_stdin:
        return sys.stdin.readline().rstrip("\r\n")
    pw = getpass.getpass("Password: ")
    pw2 = getpass.getpass("Ulangi password: ")
    if pw != pw2:
        raise ValueError("Konfirmasi password tidak cocok.")
    return pw


def _run_auth_cli(
    argv: List[str],
    default_repo_root: str,
    default_data_dir: Optional[str],
) -> int:
    sub_global = argparse.ArgumentParser(add_help=False)
    sub_global.add_argument("--repo-root", default=argparse.SUPPRESS, help="Repository root path.")
    sub_global.add_argument("--data-dir", default=argparse.SUPPRESS, help="Persistent revisions directory.")

    auth_parser = argparse.ArgumentParser(prog="revision_server.py auth", parents=[sub_global])
    auth_parser.set_defaults(repo_root=default_repo_root, data_dir=default_data_dir)
    sub = auth_parser.add_subparsers(dest="auth_cmd", required=True)

    p_create = sub.add_parser("create-user", parents=[sub_global], help="Buat akun pengguna baru.")
    p_create.add_argument("--username", required=True)
    p_create.add_argument("--display-name", required=True)
    p_create.add_argument("--role", choices=["student", "supervisor"], default="supervisor")
    p_create.add_argument("--admin", action="store_true")
    p_create.add_argument("--password-env", default=None)
    p_create.add_argument("--password-stdin", action="store_true")

    p_reset = sub.add_parser("reset-password", parents=[sub_global], help="Reset password akun.")
    p_reset.add_argument("--username", required=True)
    p_reset.add_argument("--password-env", default=None)
    p_reset.add_argument("--password-stdin", action="store_true")

    sub.add_parser("list-users", parents=[sub_global], help="Tampilkan daftar akun terdaftar.")

    p_magic = sub.add_parser("create-magic-link", parents=[sub_global], help="Buat tautan login cepat.")
    p_magic.add_argument("--username", required=True)
    p_magic.add_argument("--label", default="")
    p_magic.add_argument("--days", type=int, default=7)
    p_magic.add_argument("--max-uses", type=int, default=10)
    p_magic.add_argument("--base-url", default="https://sekeripsi.ekyamuhammad.com")

    args = auth_parser.parse_args(argv)
    repo_root = Path(args.repo_root).resolve()
    data_dir = Path(args.data_dir).resolve() if args.data_dir else None
    store = RevisionStore(repo_root, data_dir=data_dir)

    if args.auth_cmd == "create-user":
        pw = _resolve_cli_password(args.password_env, args.password_stdin)
        user = store.create_user(
            username=args.username,
            display_name=args.display_name,
            role=args.role,
            password=pw,
            is_admin=bool(args.admin),
        )
        print(json.dumps(user, ensure_ascii=False, indent=2))
        return 0

    if args.auth_cmd == "reset-password":
        target = store.get_user_by_username(args.username)
        if not target:
            raise FileNotFoundError(f"Username '{args.username}' tidak ditemukan.")
        pw = _resolve_cli_password(args.password_env, args.password_stdin)
        updated = store.update_user(target["id"], {"password": pw})
        print(json.dumps(updated, ensure_ascii=False, indent=2))
        return 0

    if args.auth_cmd == "list-users":
        print(json.dumps(store.list_users(), ensure_ascii=False, indent=2))
        return 0

    if args.auth_cmd == "create-magic-link":
        target = store.get_user_by_username(args.username)
        if not target:
            raise FileNotFoundError(f"Username '{args.username}' tidak ditemukan.")
        max_uses = None if args.max_uses <= 0 else args.max_uses
        link = store.create_magic_link(
            user_id=target["id"],
            label=args.label,
            expires_in_days=args.days,
            max_uses=max_uses,
        )
        base_url = args.base_url.rstrip("/")
        full_url = f"{base_url}/#login_token={link['rawToken']}"
        print(json.dumps({**link, "url": full_url}, ensure_ascii=False, indent=2))
        return 0

    return 1


def _run_snapshot_cli(
    argv: List[str],
    default_repo_root: str,
    default_data_dir: Optional[str],
) -> int:
    sub_global = argparse.ArgumentParser(add_help=False)
    sub_global.add_argument("--repo-root", default=argparse.SUPPRESS, help="Repository root path.")
    sub_global.add_argument("--data-dir", default=argparse.SUPPRESS, help="Persistent revisions directory.")

    snap_parser = argparse.ArgumentParser(prog="revision_server.py snapshot", parents=[sub_global])
    snap_parser.set_defaults(repo_root=default_repo_root, data_dir=default_data_dir)
    sub = snap_parser.add_subparsers(dest="snap_cmd", required=True)

    p_ensure = sub.add_parser("ensure-version", parents=[sub_global], help="Buat/pastikan versi snapshot terbaru.")
    p_ensure.add_argument("--doc", required=True, help="Target doc slug.")
    p_ensure.add_argument("--label", default="")
    p_ensure.add_argument("--changelog", default="")
    p_ensure.add_argument("--changelog-stdin", action="store_true")
    p_ensure.add_argument("--reviewer", default="Deploy")
    p_ensure.add_argument("--pin", action="store_true")

    args = snap_parser.parse_args(argv)
    repo_root = Path(args.repo_root).resolve()
    data_dir = Path(args.data_dir).resolve() if args.data_dir else None
    store = RevisionStore(repo_root, data_dir=data_dir)

    if args.snap_cmd == "ensure-version":
        changelog_val = args.changelog
        if args.changelog_stdin:
            changelog_val = sys.stdin.read().strip()
        snap = store.ensure_snapshot(
            doc_slug=args.doc,
            label=args.label,
            changelog=changelog_val,
            reviewer=args.reviewer,
            pin=bool(args.pin),
        )
        print(json.dumps(snap, ensure_ascii=False, indent=2))
        return 0

    return 1


def main(argv: Optional[List[str]] = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    default_root = Path(__file__).resolve().parent.parent.parent
    env_data_dir = os.environ.get("SEKERIPSI_DATA_DIR") or None
    env_auth_mode = os.environ.get("SEKERIPSI_AUTH_MODE") or "disabled"
    env_trust_proxy = os.environ.get("SEKERIPSI_TRUST_PROXY") == "1"
    env_secure_cookies = os.environ.get("SEKERIPSI_SECURE_COOKIES") == "1"

    global_parser = argparse.ArgumentParser(add_help=False)
    global_parser.add_argument("--repo-root", default=str(default_root), help="Repository root path.")
    global_parser.add_argument("--data-dir", default=env_data_dir, help="Persistent revisions directory.")

    known_global, rest = global_parser.parse_known_args(raw_argv)
    if rest and rest[0] == "auth":
        return _run_auth_cli(rest[1:], known_global.repo_root, known_global.data_dir)

    if rest and rest[0] == "snapshot":
        return _run_snapshot_cli(rest[1:], known_global.repo_root, known_global.data_dir)

    if rest and rest[0] == "backup":
        sub_global = argparse.ArgumentParser(add_help=False)
        sub_global.add_argument("--repo-root", default=argparse.SUPPRESS)
        sub_global.add_argument("--data-dir", default=argparse.SUPPRESS)
        backup_parser = argparse.ArgumentParser(prog="revision_server.py backup", parents=[sub_global])
        backup_parser.set_defaults(repo_root=known_global.repo_root, data_dir=known_global.data_dir)
        backup_parser.add_argument("--out", required=True, help="Destination SQLite backup file path.")
        b_args = backup_parser.parse_args(rest[1:])
        repo_root = Path(b_args.repo_root).resolve()
        data_dir = Path(b_args.data_dir).resolve() if b_args.data_dir else None
        store = RevisionStore(repo_root, data_dir=data_dir)
        saved = store.backup_database(Path(b_args.out))
        print(f"Backed up SQLite database to {saved}")
        return 0

    if rest and rest[0] == "export-bundle":
        sub_global = argparse.ArgumentParser(add_help=False)
        sub_global.add_argument("--repo-root", default=argparse.SUPPRESS)
        sub_global.add_argument("--data-dir", default=argparse.SUPPRESS)
        exp_parser = argparse.ArgumentParser(prog="revision_server.py export-bundle", parents=[sub_global])
        exp_parser.set_defaults(repo_root=known_global.repo_root, data_dir=known_global.data_dir)
        exp_parser.add_argument("--doc", default=None)
        exp_parser.add_argument("--status", default="all")
        exp_parser.add_argument("--include-deleted", action="store_true")
        exp_parser.add_argument("--format", choices=["json", "markdown"], default="json")
        e_args = exp_parser.parse_args(rest[1:])
        repo_root = Path(e_args.repo_root).resolve()
        data_dir = Path(e_args.data_dir).resolve() if e_args.data_dir else None
        store = RevisionStore(repo_root, data_dir=data_dir)
        if e_args.format == "markdown":
            print(
                store.export_markdown(
                    doc_slug=e_args.doc,
                    status=e_args.status,
                    include_deleted=bool(e_args.include_deleted),
                )
            )
        else:
            bundle = store.export_bundle(
                doc_slug=e_args.doc,
                status=e_args.status,
                include_deleted=bool(e_args.include_deleted),
            )
            print(json.dumps(bundle, ensure_ascii=False, indent=2))
        return 0

    parser = argparse.ArgumentParser(
        description="SQLite revision version control, frozen snapshot, and auth server.",
        parents=[global_parser],
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host.")
    parser.add_argument("--port", type=int, default=5174, help="Bind port.")
    parser.add_argument(
        "--auth-mode",
        choices=["disabled", "required"],
        default=env_auth_mode if env_auth_mode in {"disabled", "required"} else "disabled",
        help="Require authentication on revision endpoints.",
    )
    parser.add_argument(
        "--trust-proxy",
        action="store_true",
        default=env_trust_proxy,
        help="Trust X-Real-IP, X-Forwarded-For, X-Forwarded-Proto, X-Forwarded-Host headers.",
    )
    parser.add_argument(
        "--secure-cookies",
        action="store_true",
        default=env_secure_cookies,
        help="Always set Secure flag on session cookies.",
    )
    parser.add_argument("--session-days", type=int, default=30, help="Session lifetime in days.")
    parser.add_argument("--export-open", action="store_true", help="Print open revisions as Markdown and exit.")
    parser.add_argument(
        "--export-static",
        default=None,
        help="Export frozen snapshots and revision manifest JSON for static read-only builds.",
    )
    parser.add_argument("--doc", default=None, help="Filter doc slug for --export-open.")
    args = parser.parse_args(raw_argv)

    repo_root = Path(args.repo_root).resolve()
    data_dir = Path(args.data_dir).resolve() if args.data_dir else None

    if args.export_static:
        out_dir = Path(args.export_static)
        if not out_dir.is_absolute():
            out_dir = (Path.cwd() / out_dir).resolve()
        db_file = (data_dir / "revisions.db") if data_dir else (repo_root / "revisions" / "revisions.db")
        if not db_file.is_file():
            if out_dir.exists():
                shutil.rmtree(out_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            empty_manifest = {
                "generatedAt": utc_now_iso(),
                "readOnly": True,
                "snapshots": [],
                "highlights": [],
            }
            (out_dir / "manifest.json").write_text(
                json.dumps(empty_manifest, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"Exported empty read-only revision manifest to {out_dir}")
            return 0
        store = RevisionStore(repo_root, data_dir=data_dir)
        summary = store.export_static(out_dir)
        print(
            f"Exported {summary['snapshotCount']} snapshot(s) and {summary['highlightCount']} highlight(s) to {summary['outDir']}"
        )
        return 0

    store = RevisionStore(repo_root, data_dir=data_dir)
    if args.export_open:
        print(store.export_markdown(doc_slug=args.doc, status="open"))
        return 0

    handler_cls = make_handler(
        store,
        auth_mode=args.auth_mode,
        trust_proxy=bool(args.trust_proxy),
        secure_cookies=bool(args.secure_cookies),
        session_days=max(1, int(args.session_days)),
    )
    server = ThreadingHTTPServer((args.host, args.port), handler_cls)
    print(
        f"Revision API listening on http://{args.host}:{args.port} "
        f"(db: {store.db_path}, auth: {args.auth_mode}, wal: {store.wal_mode})",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
