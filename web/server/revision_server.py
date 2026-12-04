#!/usr/bin/env python3
"""Local SQLite revision & frozen LaTeX build snapshot API server."""

from __future__ import annotations

import argparse
import contextlib
import json
import mimetypes
import re
import shutil
import sqlite3
import subprocess
import threading
import uuid
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
VALID_MODES = {"text", "area"}
VALID_COLORS = {"red", "amber", "blue"}
VALID_CATEGORIES = {"concept", "clarity", "typo", "citation", "layout"}
VALID_STATUSES = {"open", "in_progress", "resolved", "wont_fix"}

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


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def local_date_iso() -> str:
    return datetime.now().date().isoformat()


def validate_safe_id(value: str, field_name: str) -> str:
    if not value or not SAFE_ID_RE.fullmatch(value) or ".." in value:
        raise ValueError(f"Nilai {field_name} tidak valid.")
    return value


class RevisionStore:
    """Thread-safe SQLite persistence and frozen snapshot file manager."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.revisions_dir = self.repo_root / "revisions"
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
            conn.execute("PRAGMA journal_mode = DELETE;")
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        schema_sql = self.schema_path.read_text(encoding="utf-8")
        with self._lock, self._connect() as conn:
            conn.executescript(schema_sql)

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
                return val or None
        except OSError:
            return None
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

    def _serialize_snapshot(self, row: sqlite3.Row, counts: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
        c = counts or {"open": 0, "in_progress": 0, "resolved": 0, "wont_fix": 0}
        return {
            "id": row["id"],
            "docSlug": row["doc_slug"],
            "sourceHash": row["source_hash"],
            "label": row["label"],
            "reviewer": row["reviewer"],
            "sessionDate": row["session_date"],
            "gitCommit": row["git_commit"],
            "totalPages": row["total_pages"],
            "pdfUrl": f"/api/snapshots/{row['id']}/pdf",
            "docUrl": f"/api/snapshots/{row['id']}/doc",
            "pinned": bool(row["pinned"]),
            "createdAt": row["created_at"],
            "counts": c,
        }

    def _get_snapshot_counts(self, conn: sqlite3.Connection, doc_slug: Optional[str] = None) -> Dict[str, Dict[str, int]]:
        counts_map: Dict[str, Dict[str, int]] = {}
        query = "SELECT snapshot_id, status, COUNT(*) AS cnt FROM highlights"
        params: List[Any] = []
        if doc_slug:
            query += " WHERE doc_slug = ?"
            params.append(doc_slug)
        query += " GROUP BY snapshot_id, status"
        for row in conn.execute(query, params):
            sid = row["snapshot_id"]
            if sid not in counts_map:
                counts_map[sid] = {"open": 0, "in_progress": 0, "resolved": 0, "wont_fix": 0}
            counts_map[sid][row["status"]] = int(row["cnt"])
        return counts_map

    def list_snapshots(self, doc_slug: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._lock, self._connect() as conn:
            counts_map = self._get_snapshot_counts(conn, doc_slug)
            if doc_slug:
                safe_slug = validate_safe_id(doc_slug, "docSlug")
                rows = conn.execute(
                    "SELECT * FROM snapshots WHERE doc_slug = ? ORDER BY created_at DESC",
                    (safe_slug,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM snapshots ORDER BY created_at DESC").fetchall()
            return [self._serialize_snapshot(r, counts_map.get(r["id"])) for r in rows]

    def ensure_snapshot(
        self,
        doc_slug: str,
        expected_source_hash: Optional[str] = None,
        label: str = "",
        reviewer: str = "",
        session_date: Optional[str] = None,
        pin: bool = False,
    ) -> Dict[str, Any]:
        safe_slug = validate_safe_id(doc_slug, "docSlug")
        with self._lock, self._connect() as conn:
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
            snap_label = label.strip() or f"Bimbingan {sess_date}"
            git_commit = self._current_git_commit()
            pdf_rel = pdf_dest.relative_to(self.revisions_dir).as_posix()
            json_rel = json_dest.relative_to(self.revisions_dir).as_posix()

            conn.execute(
                """
                INSERT INTO snapshots (
                  id, doc_slug, source_hash, label, reviewer, session_date,
                  git_commit, total_pages, pdf_rel_path, json_rel_path, pinned, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    snapshot_id,
                    safe_slug,
                    live_hash,
                    snap_label,
                    reviewer.strip(),
                    sess_date,
                    git_commit,
                    total_pages,
                    pdf_rel,
                    json_rel,
                    1 if pin else 0,
                    now_iso,
                ),
            )
            row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (snapshot_id,)).fetchone()
            return self._serialize_snapshot(row)

    def update_snapshot(self, snapshot_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        safe_id = validate_safe_id(snapshot_id, "snapshotId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Snapshot tidak ditemukan.")
            label = str(payload.get("label", row["label"])).strip()
            reviewer = str(payload.get("reviewer", row["reviewer"])).strip()
            session_date = str(payload.get("sessionDate", row["session_date"])).strip() or row["session_date"]
            pinned = int(bool(payload["pinned"])) if "pinned" in payload else int(row["pinned"])
            conn.execute(
                "UPDATE snapshots SET label = ?, reviewer = ?, session_date = ?, pinned = ? WHERE id = ?",
                (label, reviewer, session_date, pinned, safe_id),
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

    def _serialize_highlight(
        self,
        row: sqlite3.Row,
        snap_row: Optional[sqlite3.Row],
        events: List[sqlite3.Row],
    ) -> Dict[str, Any]:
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
            "resolvedSourceHash": row["resolved_source_hash"],
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
            "snapshot": {
                "id": snap_row["id"],
                "sourceHash": snap_row["source_hash"],
                "label": snap_row["label"],
                "sessionDate": snap_row["session_date"],
                "gitCommit": snap_row["git_commit"],
            }
            if snap_row
            else None,
            "events": [
                {
                    "id": int(ev["id"]),
                    "highlightId": ev["highlight_id"],
                    "eventType": ev["event_type"],
                    "fromStatus": ev["from_status"],
                    "toStatus": ev["to_status"],
                    "note": ev["note"],
                    "sourceHash": ev["source_hash"],
                    "createdAt": ev["created_at"],
                }
                for ev in events
            ],
        }

    def list_highlights(
        self,
        doc_slug: Optional[str] = None,
        snapshot_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        clauses: List[str] = []
        params: List[Any] = []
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

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM highlights {where_sql} ORDER BY created_at DESC",
                params,
            ).fetchall()
            if not rows:
                return []

            snap_ids = sorted({r["snapshot_id"] for r in rows})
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
                self._serialize_highlight(r, snap_by_id.get(r["snapshot_id"]), events_by_hl.get(r["id"], []))
                for r in rows
            ]

    def create_highlight(self, payload: Dict[str, Any]) -> Dict[str, Any]:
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
        quoted_text = str(payload.get("quotedText") or "").strip()
        section_id = str(payload.get("sectionId") or "").strip() or None
        section_label = str(payload.get("sectionLabel") or "").strip() or None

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
            else:
                snap = self.ensure_snapshot(
                    doc_slug=doc_slug,
                    expected_source_hash=expected_hash,
                    label=session_label,
                    reviewer=reviewer,
                    pin=False,
                )
                snapshot_id = snap["id"]
                snap_source_hash = snap["sourceHash"]

            hl_id = f"rev-{uuid.uuid4().hex[:10]}"
            now_iso = utc_now_iso()
            conn.execute(
                """
                INSERT INTO highlights (
                  id, snapshot_id, doc_slug, page, mode, rects_json, quoted_text,
                  section_id, section_label, color, category, reviewer, comment,
                  status, resolution_note, resolved_source_hash, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', '', NULL, ?, ?)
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
                    now_iso,
                    now_iso,
                ),
            )
            conn.execute(
                """
                INSERT INTO revision_events (
                  highlight_id, event_type, from_status, to_status, note, source_hash, created_at
                ) VALUES (?, 'created', NULL, 'open', ?, ?, ?)
                """,
                (hl_id, comment, snap_source_hash, now_iso),
            )

        items = self.list_highlights(doc_slug=doc_slug, snapshot_id=snapshot_id)
        for item in items:
            if item["id"] == hl_id:
                return item
        raise RuntimeError("Gagal membaca highlight yang baru dibuat.")

    def update_highlight(self, highlight_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")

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
            next_resolved_hash = row["resolved_source_hash"]
            if next_status == "resolved":
                next_resolved_hash = active_source_hash or next_resolved_hash
            elif "status" in payload and next_status != "resolved":
                next_resolved_hash = None

            now_iso = utc_now_iso()
            conn.execute(
                """
                UPDATE highlights
                SET status = ?, color = ?, category = ?, comment = ?, reviewer = ?,
                    resolution_note = ?, resolved_source_hash = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    next_status,
                    next_color,
                    next_category,
                    next_comment,
                    next_reviewer,
                    next_resolution_note,
                    next_resolved_hash,
                    now_iso,
                    safe_id,
                ),
            )

            status_changed = next_status != row["status"]
            text_changed = (
                next_comment != row["comment"]
                or next_resolution_note != row["resolution_note"]
                or next_category != row["category"]
            )
            if status_changed:
                ev_type = "resolved" if next_status == "resolved" else "status_changed"
                ev_note = next_resolution_note or f"Status diubah ke {STATUS_LABELS.get(next_status, next_status)}"
                conn.execute(
                    """
                    INSERT INTO revision_events (
                      highlight_id, event_type, from_status, to_status, note, source_hash, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (safe_id, ev_type, row["status"], next_status, ev_note, active_source_hash, now_iso),
                )
            elif text_changed:
                ev_note = next_resolution_note or next_comment
                conn.execute(
                    """
                    INSERT INTO revision_events (
                      highlight_id, event_type, from_status, to_status, note, source_hash, created_at
                    ) VALUES (?, 'edited', ?, ?, ?, ?, ?)
                    """,
                    (safe_id, row["status"], next_status, ev_note, active_source_hash, now_iso),
                )

            snap_row = conn.execute("SELECT * FROM snapshots WHERE id = ?", (row["snapshot_id"],)).fetchone()
            updated_row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            ev_rows = conn.execute(
                "SELECT * FROM revision_events WHERE highlight_id = ? ORDER BY id ASC",
                (safe_id,),
            ).fetchall()
            return self._serialize_highlight(updated_row, snap_row, ev_rows)

    def delete_highlight(self, highlight_id: str) -> Dict[str, Any]:
        safe_id = validate_safe_id(highlight_id, "highlightId")
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM highlights WHERE id = ?", (safe_id,)).fetchone()
            if row is None:
                raise FileNotFoundError("Highlight revisi tidak ditemukan.")
            snapshot_id = row["snapshot_id"]
            conn.execute("DELETE FROM highlights WHERE id = ?", (safe_id,))

            remaining = conn.execute(
                "SELECT COUNT(*) AS cnt FROM highlights WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()["cnt"]
            snap = conn.execute("SELECT * FROM snapshots WHERE id = ?", (snapshot_id,)).fetchone()
            pruned_snapshot = False
            if snap is not None and int(remaining) == 0 and int(snap["pinned"]) == 0:
                snap_folder = (self.revisions_dir / snap["pdf_rel_path"]).parent
                conn.execute("DELETE FROM snapshots WHERE id = ?", (snapshot_id,))
                if snap_folder.is_dir() and str(snap_folder.resolve()).startswith(str(self.snapshots_dir.resolve())):
                    shutil.rmtree(snap_folder, ignore_errors=True)
                pruned_snapshot = True

            return {"deletedId": safe_id, "prunedSnapshot": pruned_snapshot}

    def export_markdown(self, doc_slug: Optional[str] = None, status: Optional[str] = None) -> str:
        items = self.list_highlights(doc_slug=doc_slug, status=status)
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
                loc_parts.append(f"Snapshot: {snap['label']} ({snap.get('sourceHash', '')[:8]})")
            reviewer_part = f" | Pengirim: {item['reviewer']}" if item.get("reviewer") else ""
            lines.append(f"## {idx}. [{status_lbl}] {cat_lbl} - {' | '.join(loc_parts)}{reviewer_part}")
            if item.get("quotedText"):
                lines.append(f"> {item['quotedText']}")
            lines.append(f"- Catatan dospem: {item['comment']}")
            if item.get("resolutionNote"):
                lines.append(f"- Tindakan revisi: {item['resolutionNote']}")
            lines.append("")
        return "\n".join(lines)

    def export_static(self, out_dir: Path) -> Dict[str, Any]:
        """Export snapshots, highlights, and frozen snapshot files for read-only static builds."""
        out_dir = out_dir.resolve()
        if out_dir.exists():
            shutil.rmtree(out_dir)
        snapshots_out = out_dir / "snapshots"
        snapshots_out.mkdir(parents=True, exist_ok=True)

        snapshots = self.list_snapshots()
        highlights = self.list_highlights()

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


def make_handler(store: RevisionStore) -> type[BaseHTTPRequestHandler]:
    class RevisionHandler(BaseHTTPRequestHandler):
        server_version = "SekeripsiRevisionAPI/1.0"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, data: Any) -> None:
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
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
                "public, max-age=31536000, immutable" if immutable else "no-store",
            )
            self.end_headers()
            self.wfile.write(data)

        def _read_json_body(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0:
                return {}
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Body JSON harus berupa objek.")
            return data

        def _handle_error(self, exc: Exception) -> None:
            if isinstance(exc, FileNotFoundError):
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
                    self._send_json(HTTPStatus.OK, {"ok": True, "engine": "sqlite3"})
                    return

                if parsed.path == "/api/snapshots":
                    doc_slug = qs.get("doc", [None])[0]
                    self._send_json(HTTPStatus.OK, {"snapshots": store.list_snapshots(doc_slug)})
                    return

                snap_pdf_m = re.fullmatch(r"/api/snapshots/([^/]+)/pdf", parsed.path)
                if snap_pdf_m:
                    path = store.get_snapshot_file(snap_pdf_m.group(1), "pdf")
                    self._send_file(path, immutable=True)
                    return

                snap_doc_m = re.fullmatch(r"/api/snapshots/([^/]+)/doc", parsed.path)
                if snap_doc_m:
                    path = store.get_snapshot_file(snap_doc_m.group(1), "doc")
                    self._send_file(path, immutable=True)
                    return

                if parsed.path == "/api/highlights":
                    items = store.list_highlights(
                        doc_slug=qs.get("doc", [None])[0],
                        snapshot_id=qs.get("snapshotId", [None])[0],
                        status=qs.get("status", [None])[0],
                    )
                    self._send_json(HTTPStatus.OK, {"highlights": items})
                    return

                if parsed.path == "/api/highlights/export":
                    md = store.export_markdown(
                        doc_slug=qs.get("doc", [None])[0],
                        status=qs.get("status", [None])[0],
                    )
                    self._send_text(HTTPStatus.OK, md)
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                body = self._read_json_body()
                if parsed.path == "/api/snapshots":
                    doc_slug = str(body.get("docSlug") or "")
                    snap = store.ensure_snapshot(
                        doc_slug=doc_slug,
                        expected_source_hash=str(body.get("sourceHash") or "").strip() or None,
                        label=str(body.get("label") or ""),
                        reviewer=str(body.get("reviewer") or ""),
                        session_date=str(body.get("sessionDate") or "").strip() or None,
                        pin=True,
                    )
                    self._send_json(HTTPStatus.CREATED, {"snapshot": snap})
                    return

                if parsed.path == "/api/highlights":
                    item = store.create_highlight(body)
                    self._send_json(HTTPStatus.CREATED, {"highlight": item})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_PATCH(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                body = self._read_json_body()
                snap_m = re.fullmatch(r"/api/snapshots/([^/]+)", parsed.path)
                if snap_m:
                    snap = store.update_snapshot(snap_m.group(1), body)
                    self._send_json(HTTPStatus.OK, {"snapshot": snap})
                    return

                hl_m = re.fullmatch(r"/api/highlights/([^/]+)", parsed.path)
                if hl_m:
                    item = store.update_highlight(hl_m.group(1), body)
                    self._send_json(HTTPStatus.OK, {"highlight": item})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

        def do_DELETE(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                hl_m = re.fullmatch(r"/api/highlights/([^/]+)", parsed.path)
                if hl_m:
                    result = store.delete_highlight(hl_m.group(1))
                    self._send_json(HTTPStatus.OK, result)
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:  # noqa: BLE001
                self._handle_error(exc)

    return RevisionHandler


def main() -> int:
    default_root = Path(__file__).resolve().parent.parent.parent
    parser = argparse.ArgumentParser(description="Local SQLite revision & snapshot server.")
    parser.add_argument("--repo-root", default=str(default_root), help="Repository root path.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host.")
    parser.add_argument("--port", type=int, default=5174, help="Bind port.")
    parser.add_argument("--export-open", action="store_true", help="Print open revisions as Markdown and exit.")
    parser.add_argument(
        "--export-static",
        default=None,
        help="Export frozen snapshots and revision manifest JSON for static read-only builds.",
    )
    parser.add_argument("--doc", default=None, help="Filter doc slug for --export-open.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    if args.export_static:
        out_dir = Path(args.export_static)
        if not out_dir.is_absolute():
            out_dir = (Path.cwd() / out_dir).resolve()
        db_file = repo_root / "revisions" / "revisions.db"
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
        store = RevisionStore(repo_root)
        summary = store.export_static(out_dir)
        print(
            f"Exported {summary['snapshotCount']} snapshot(s) and {summary['highlightCount']} highlight(s) to {summary['outDir']}"
        )
        return 0

    store = RevisionStore(repo_root)
    if args.export_open:
        print(store.export_markdown(doc_slug=args.doc, status="open"))
        return 0

    server = ThreadingHTTPServer((args.host, args.port), make_handler(store))
    print(f"Revision API listening on http://{args.host}:{args.port} (db: {store.db_path})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
