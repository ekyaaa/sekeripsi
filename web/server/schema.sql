PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
  version INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS snapshots (
  id TEXT PRIMARY KEY,
  doc_slug TEXT NOT NULL,
  version_number INTEGER NOT NULL DEFAULT 1,
  parent_snapshot_id TEXT REFERENCES snapshots(id) ON DELETE SET NULL,
  source_hash TEXT NOT NULL,
  label TEXT NOT NULL DEFAULT '',
  changelog TEXT NOT NULL DEFAULT '',
  reviewer TEXT NOT NULL DEFAULT '',
  session_date TEXT NOT NULL,
  git_commit TEXT,
  total_pages INTEGER NOT NULL DEFAULT 0,
  pdf_rel_path TEXT NOT NULL,
  json_rel_path TEXT NOT NULL,
  pinned INTEGER NOT NULL DEFAULT 0,
  created_by_user_id TEXT,
  created_by_name TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  UNIQUE(doc_slug, source_hash)
);

CREATE INDEX IF NOT EXISTS idx_snapshots_doc_created
  ON snapshots(doc_slug, created_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_snapshots_doc_version
  ON snapshots(doc_slug, version_number);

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

CREATE INDEX IF NOT EXISTS idx_magic_links_user
  ON magic_links(user_id);

CREATE TABLE IF NOT EXISTS auth_sessions (
  id TEXT PRIMARY KEY,
  token_hash TEXT NOT NULL UNIQUE,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  magic_link_id TEXT REFERENCES magic_links(id) ON DELETE SET NULL,
  user_agent TEXT NOT NULL DEFAULT '',
  created_ip TEXT NOT NULL DEFAULT '',
  expires_at TEXT NOT NULL,
  revoked_at TEXT,
  created_at TEXT NOT NULL,
  last_seen_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_user
  ON auth_sessions(user_id);

CREATE INDEX IF NOT EXISTS idx_sessions_expires
  ON auth_sessions(expires_at);

CREATE INDEX IF NOT EXISTS idx_sessions_magic_link
  ON auth_sessions(magic_link_id);

CREATE TABLE IF NOT EXISTS highlights (
  id TEXT PRIMARY KEY,
  snapshot_id TEXT NOT NULL REFERENCES snapshots(id) ON DELETE RESTRICT,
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
  resolved_snapshot_id TEXT REFERENCES snapshots(id) ON DELETE SET NULL,
  resolved_source_hash TEXT,
  resolved_git_commit TEXT,
  created_by_user_id TEXT,
  created_by_name TEXT NOT NULL DEFAULT '',
  created_by_role TEXT NOT NULL DEFAULT '',
  updated_by_user_id TEXT,
  updated_by_name TEXT NOT NULL DEFAULT '',
  deleted_at TEXT,
  deleted_by_user_id TEXT,
  deleted_by_name TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_highlights_doc_status
  ON highlights(doc_slug, status, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_highlights_doc_deleted
  ON highlights(doc_slug, deleted_at, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_highlights_snapshot_page
  ON highlights(snapshot_id, page);

CREATE TABLE IF NOT EXISTS revision_events (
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

CREATE INDEX IF NOT EXISTS idx_events_highlight_created
  ON revision_events(highlight_id, id ASC);

CREATE INDEX IF NOT EXISTS idx_events_created_desc
  ON revision_events(created_at DESC, id DESC);
