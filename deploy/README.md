# Panduan Deployment & Operasional VPS (`sekeripsi.ekyamuhammad.com`)

Server VPS target: `172.93.219.133` (Ubuntu + Nginx + systemd).
Kompilasi LaTeX tetap dijalankan di mesin lokal; hanya artefak build (`web/dist/`, `web/server/`, `web/src/generated/`, `web/public/compiled/`) yang dikirim ke `/opt/sekeripsi/app`.

Data revisi produksi (database SQLite WAL dan snapshot PDF beku) disimpan terpisah di `/var/lib/sekeripsi/revisions/` agar tidak pernah tertimpa saat deploy.

## 1. Deploy Pembaruan Naskah / Aplikasi dari Lokal

Jalankan dari folder `web/`:

```bash
cd web
npm run deploy:vps -- --changelog "Ringkasan perubahan bimbingan"
```

Skrip `deploy:vps` otomatis menjalankan validasi sitasi ketat, build VPS (`build:vps`), rsync artefak, restart `sekeripsi-api.service` (termasuk migrasi schema SQLite v1 -> v2 dengan backup `.bak` otomatis), dan membuat serta mem-pin snapshot versi baru (`v1`, `v2`, ...) di VPS.

Opsi CLI & variabel lingkungan opsional:
- `--changelog "..."` / `DEPLOY_CHANGELOG`: catatan versi snapshot (default: subjek commit git terakhir)
- `--skip-snapshot`: melewati pembuatan/pinning snapshot baru saat deploy
- `VPS_HOST` (default `172.93.219.133`)
- `VPS_USER` (default `root`)
- `VPS_PORT` (default `22`)
- `SITE_URL` (default `https://sekeripsi.ekyamuhammad.com`)

## 2. Tarik Daftar Revisi Pembimbing ke Lokal (Anti-Halusinasi)

Sebelum mengedit naskah `latex/` berdasarkan feedback di web, tarik snapshot, komentar, timeline, dan highlight terbuka dari VPS secara read-only ke folder gitignored `.revisions-cache/`:

```bash
cd web
npm run revisions:pull
# opsional filter per dokumen:
npm run revisions:pull -- --doc proposal
```

Perintah ini menulis:
- `.revisions-cache/vps-revisions.json`: bundel JSON Schema v2 lengkap tanpa token/hash rahasia
- `.revisions-cache/open-revisions.md`: ringkasan Markdown revisi berstatus `open` untuk dibaca Antigravity

Jangan menyalin database produksi ke `revisions/revisions.db` yang terlacak Git (database lokal hanya skeleton kosong untuk `export-static`).

## 3. Manajemen Akun & Tautan Login Cepat Dosen

Sebagian besar pengelolaan (tambah akun dosen baru, buat tautan login cepat `#login_token=...`, cabut tautan, dan reset/ganti password) bisa dilakukan langsung melalui UI setelah masuk sebagai admin lewat tombol akun di pojok kanan atas (**Akun & Kontrol Akses Revisi**).

Alternatif lewat CLI di VPS (**wajib gunakan `sudo -u sekeripsi`** agar kepemilikan berkas SQLite WAL tetap milik user `sekeripsi`):

```bash
# Daftar akun
sudo -u sekeripsi PYTHONDONTWRITEBYTECODE=1 python3 /opt/sekeripsi/app/web/server/revision_server.py \
  --repo-root /opt/sekeripsi/app --data-dir /var/lib/sekeripsi/revisions \
  auth list-users

# Buat akun baru (password diminta interaktif)
sudo -u sekeripsi PYTHONDONTWRITEBYTECODE=1 python3 /opt/sekeripsi/app/web/server/revision_server.py \
  --repo-root /opt/sekeripsi/app --data-dir /var/lib/sekeripsi/revisions \
  auth create-user --username dospem2 --display-name "Nama Dosen" --role supervisor

# Buat tautan login cepat dosen (berlaku 7 hari, maks 10 kali pakai)
sudo -u sekeripsi PYTHONDONTWRITEBYTECODE=1 python3 /opt/sekeripsi/app/web/server/revision_server.py \
  --repo-root /opt/sekeripsi/app --data-dir /var/lib/sekeripsi/revisions \
  auth create-magic-link --username <username> --label "Bimbingan Proposal" --days 7 --max-uses 10
```

## 4. Backup, Migrasi Schema, & Restore

- Backup otomatis berjalan setiap hari pukul 03:00 via `sekeripsi-backup.timer` ke `/var/backups/sekeripsi/` dengan retensi 14 hari.
- Setiap naik versi schema SQLite (mis. migrasi v1 -> v2), server otomatis membuat salinan atomik `/var/lib/sekeripsi/revisions/revisions.pre-m002-<timestamp>.bak` sebelum memodifikasi tabel, dan memverifikasi `PRAGMA foreign_key_check`.
- Backup manual: `sudo systemctl start sekeripsi-backup.service`
- Restore SQLite (termasuk rollback dari `revisions.pre-m002-*.bak`):
  1. `sudo systemctl stop sekeripsi-api`
  2. Salin `revisions-<stamp>.db` atau `revisions.pre-m002-<timestamp>.bak` ke `/var/lib/sekeripsi/revisions/revisions.db` (hapus `-wal`/`-shm` lama jika ada) dan ekstrak `snapshots-<stamp>.tar.gz` ke `/var/lib/sekeripsi/revisions/`
  3. `sudo chown -R sekeripsi:sekeripsi /var/lib/sekeripsi`
  4. `sudo systemctl start sekeripsi-api`
