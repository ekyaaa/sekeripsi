PRAGMA foreign_keys = ON;
PRAGMA journal_mode = DELETE;

CREATE TABLE IF NOT EXISTS snapshots (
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

CREATE INDEX IF NOT EXISTS idx_snapshots_doc_created
  ON snapshots(doc_slug, created_at DESC);

CREATE TABLE IF NOT EXISTS highlights (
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
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_highlights_doc_status
  ON highlights(doc_slug, status, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_highlights_snapshot_page
  ON highlights(snapshot_id, page);

CREATE TABLE IF NOT EXISTS revision_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  highlight_id TEXT NOT NULL REFERENCES highlights(id) ON DELETE CASCADE,
  event_type TEXT NOT NULL CHECK (event_type IN ('created', 'status_changed', 'edited', 'resolved')),
  from_status TEXT,
  to_status TEXT,
  note TEXT NOT NULL DEFAULT '',
  source_hash TEXT,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_events_highlight_created
  ON revision_events(highlight_id, id ASC);
