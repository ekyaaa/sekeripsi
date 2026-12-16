#!/usr/bin/env bash
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Harus dijalankan sebagai root (atau via sudo)." >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOMAIN="sekeripsi.ekyamuhammad.com"
APP_DIR="/opt/sekeripsi/app"
DATA_DIR="/var/lib/sekeripsi/revisions"
BACKUP_DIR="/var/backups/sekeripsi"
SITE_AVAIL="/etc/nginx/sites-available/${DOMAIN}"
SITE_EN="/etc/nginx/sites-enabled/${DOMAIN}"

if ! id -u sekeripsi >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/sekeripsi --shell /usr/sbin/nologin sekeripsi
  echo "[setup] Created system user 'sekeripsi'"
fi

mkdir -p \
  "${APP_DIR}/web/dist" \
  "${APP_DIR}/web/server" \
  "${APP_DIR}/web/src/generated" \
  "${APP_DIR}/web/public/compiled" \
  "${DATA_DIR}/snapshots" \
  "${BACKUP_DIR}" \
  /etc/sekeripsi

chmod 755 /opt/sekeripsi "${APP_DIR}" "${APP_DIR}/web"
chown -R sekeripsi:sekeripsi /var/lib/sekeripsi "${BACKUP_DIR}"
chmod 750 /var/lib/sekeripsi "${BACKUP_DIR}"

install -m 755 "${SCRIPT_DIR}/backup-revisions.sh" /opt/sekeripsi/backup-revisions.sh
install -m 644 "${SCRIPT_DIR}/systemd/sekeripsi-api.service" /etc/systemd/system/sekeripsi-api.service
install -m 644 "${SCRIPT_DIR}/systemd/sekeripsi-backup.service" /etc/systemd/system/sekeripsi-backup.service
install -m 644 "${SCRIPT_DIR}/systemd/sekeripsi-backup.timer" /etc/systemd/system/sekeripsi-backup.timer

systemctl daemon-reload
systemctl enable sekeripsi-api.service
systemctl enable --now sekeripsi-backup.timer

if [ -f "${APP_DIR}/web/server/revision_server.py" ]; then
  systemctl restart sekeripsi-api.service
  systemctl is-active --quiet sekeripsi-api.service
  echo "[setup] sekeripsi-api.service active"
else
  echo "[setup] revision_server.py belum ada di ${APP_DIR}; jalankan deploy-vps.mjs untuk menyalin aplikasi."
fi

if [ ! -f "${SITE_AVAIL}" ] || ! grep -q "managed by Certbot" "${SITE_AVAIL}"; then
  install -m 644 "${SCRIPT_DIR}/nginx/${DOMAIN}.conf" "${SITE_AVAIL}"
  echo "[setup] Installed Nginx vhost ${SITE_AVAIL}"
else
  echo "[setup] Keeping existing Certbot-managed Nginx vhost ${SITE_AVAIL}"
fi

ln -sfn "${SITE_AVAIL}" "${SITE_EN}"
nginx -t
systemctl reload nginx

if [ ! -f "/etc/letsencrypt/live/${DOMAIN}/fullchain.pem" ]; then
  if [ -d /etc/letsencrypt/accounts ] && [ -n "$(find /etc/letsencrypt/accounts -mindepth 1 -maxdepth 2 2>/dev/null)" ]; then
    certbot --nginx -d "${DOMAIN}" --non-interactive --agree-tos --redirect
  else
    certbot --nginx -d "${DOMAIN}" --non-interactive --agree-tos --register-unsafely-without-email --redirect
  fi
else
  echo "[setup] TLS certificate already exists for ${DOMAIN}"
fi

echo ""
echo "[setup] Selesai! Buat akun awal (jika belum ada) dengan:"
echo "  sudo -u sekeripsi PYTHONDONTWRITEBYTECODE=1 python3 ${APP_DIR}/web/server/revision_server.py --repo-root ${APP_DIR} --data-dir ${DATA_DIR} auth create-user --username <user> --display-name \"<Nama>\" --role student --admin"
