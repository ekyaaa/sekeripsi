#!/usr/bin/env bash
set -euo pipefail

DATA_DIR="/var/lib/sekeripsi/revisions"
APP_DIR="/opt/sekeripsi/app"
BACKUP_DIR="/var/backups/sekeripsi"
STAMP="$(date -u +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP_DIR"
chmod 750 "$BACKUP_DIR"

if [ ! -f "$DATA_DIR/revisions.db" ]; then
  echo "[backup] Database not initialized at $DATA_DIR/revisions.db, skipping."
  exit 0
fi

/usr/bin/python3 "$APP_DIR/web/server/revision_server.py" \
  --repo-root "$APP_DIR" \
  --data-dir "$DATA_DIR" \
  backup --out "$BACKUP_DIR/revisions-${STAMP}.db"

if [ -d "$DATA_DIR/snapshots" ] && [ -n "$(ls -A "$DATA_DIR/snapshots")" ]; then
  tar -czf "$BACKUP_DIR/snapshots-${STAMP}.tar.gz" -C "$DATA_DIR" snapshots
fi

find "$BACKUP_DIR" -maxdepth 1 -type f \( -name "revisions-*.db" -o -name "snapshots-*.tar.gz" \) -mtime +14 -delete
echo "[backup] Completed backup for ${STAMP}"
