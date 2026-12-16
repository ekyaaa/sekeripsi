---
trigger: model_decision
description: Digunakan saat membaca catatan revisi dari VPS/dosen, mengelola snapshot versi, melakukan deploy VPS, atau mengubah sistem kontrol versi revisi di web/server/ agar bebas halusinasi dan tetap menjaga otoritas sumber riset.
---

# Revision Version Control & Anti-Hallucination Rules

Aturan ini mengikat Antigravity (dan helper script) saat bekerja dengan fitur **Version Control Riwayat Revisi** pada `web/server/`, `web/src/`, `deploy/`, dan produksi VPS (`172.93.219.133` / `https://sekeripsi.ekyamuhammad.com`).

## 1. Peta Lokasi Data Produksi vs Lokal (Pencegahan Halusinasi)

Jangan pernah mencampuradukkan lokasi data berikut:

1. **Database Produksi VPS**: `/var/lib/sekeripsi/revisions/revisions.db` + folder snapshot PDF `/var/lib/sekeripsi/revisions/snapshots/` di VPS `172.93.219.133`. Hanya berisi catatan revisi, komentar, timeline, akun, session hash, dan magic link hash yang sesungguhnya.
2. **Skeleton Terlacak Git**: `revisions/revisions.db` di repositori lokal HANYA kerangka kosong (0 baris pengguna/highlight) untuk `export-static` lokal. Jangan menganggap isinya sebagai feedback pembimbing dan jangan pernah menimpanya dengan database VPS.
3. **Cache Tarikan Lokal (Gitignored)**: `.revisions-cache/vps-revisions.json` dan `.revisions-cache/open-revisions.md` yang dihasilkan oleh `cd web && npm run revisions:pull` via SSH read-only (`export-bundle`, bebas token/hash/password). Ini satu-satunya sumber lokal untuk membaca catatan revisi terbaru dari VPS.
4. **Otoritas Naskah & Bukti Ilmiah**: Tetap mengikuti alur satu arah di `AGENTS.md`:
   `articles/proposal/*.pdf` + `research/*.md` -> `latex/<doc-slug>/*.tex` -> `web/dist/` -> VPS `/opt/sekeripsi/app`.

## 2. Kontrak Schema v2 & Version Control

Database SQLite memakai migrasi bernomor (`schema_migrations` dengan versi `1` dan `2`) serta backup otomatis `revisions.pre-m002-<timestamp>.bak` sebelum migrasi v1 -> v2 dijalankan:

- **`snapshots`**: `version_number` inkremental per `doc_slug` di SQLite (`versionTag` seperti `v1`, `v2`, ... dihitung pada output API/JSON), `parent_snapshot_id` (rantai versi), `changelog`, dan flag `pinned`. `highlights` mereferensikan `snapshots(id)` dengan `ON DELETE RESTRICT` sehingga snapshot historis yang masih memiliki revisi tidak dapat terhapus.
- **`magic_links` & `auth_sessions`**: `auth_sessions` menyimpan `magic_link_id` (`REFERENCES magic_links(id) ON DELETE SET NULL`). Saat tautan dosen dicabut (`revoke_magic_link`), seluruh sesi aktif yang lahir dari `magic_link_id` tersebut ikut dicabut seketika (API mengembalikan `revokedSessionsCount`, dan permintaan berikutnya mendapat HTTP `401`).
- **`highlights`**: Mendukung status `open | in_progress | resolved | wont_fix`, pelacakan resolusi (`resolved_snapshot_id`, `resolved_source_hash`, `resolved_git_commit`), serta soft-delete (`deleted_at`, `deleted_by_user_id`, `deleted_by_name`). Penghapusan tidak pernah membuang baris highlight atau snapshot dari database.
- **`revision_events`**: Audit log dengan 8 jenis peristiwa tervalidasi (`created`, `commented`, `edited`, `status_changed`, `resolved`, `reopened`, `deleted`, `restored`), dilengkapi `diff_json`, `snapshot_id`, `source_hash`, dan `git_commit`.

## 3. Hard Invariants (Wajib Ditaati Antigravity)

- **INV-1 (Read Before Acting)**: Sebelum merangkum, merencanakan, atau mengerjakan revisi skripsi berdasarkan masukan pembimbing, wajib jalankan `cd web && npm run revisions:pull` (atau periksa kesegaran `.revisions-cache/open-revisions.md` dan `.revisions-cache/vps-revisions.json`) terlebih dahulu. Dilarang menebak isi revisi dari memori percakapan atau membaca `revisions/revisions.db` lokal yang kosong.
- **INV-2 (Evidence & Scope Discipline)**: Sebutkan secara akurat `highlight id`, tag versi (`v1`, `v2`), nomor halaman, kutipan teks target, dan balasan dari `.revisions-cache/`. Hormati status item: abaikan item berstatus `deletedAt != null` atau `resolved` kecuali pengguna meminta membuka kembali atau meninjaunya.
- **INV-3 (Source Authority Gate)**: Komentar dosen di highlight PDF adalah instruksi perbaikan, BUKAN sumber primer kutipan ilmiah. Setiap perubahan klaim, angka, metodologi, atau sitasi di `latex/<doc-slug>/` tetap wajib diverifikasi ke PDF di `articles/proposal/`, diperbarui di `research/*.md` terlebih dahulu, dan lolos `verify_citations.py --strict`.
- **INV-4 (Soft-Delete & Audit Integrity)**: Penghapusan revisi di aplikasi hanya mengisi `deleted_at` dan mencatat event `'deleted'`; pemulihan mengisi event `'restored'`; membuka ulang item `resolved` mencatat event `'reopened'`. Dilarang melakukan hard-delete baris produksi maupun mengotak-atik histori `revision_events`.
- **INV-5 (VPS Ownership & Secret Safety)**:
  - Setiap perintah CLI ke `/var/lib/sekeripsi/revisions/` di VPS wajib dijalankan dengan `sudo -u sekeripsi` (bukan `root` langsung), agar file SQLite `-wal`/`-shm` tidak berubah kepemilikan menjadi `root` dan membuat `sekeripsi-api.service` gagal menulis.
  - Jangan pernah menyalin `revisions.db` produksi, token magic link mentah, `password_hash`, atau `token_hash` ke dalam repositori Git maupun `.revisions-cache/`.
  - `deploy:vps` hanya menyinkronkan `/opt/sekeripsi/app/web/{dist,server,src/generated,public/compiled}` dan tidak menyentuh `/var/lib/sekeripsi/` maupun konfigurasi situs Nginx lain (`/etc/nginx/sites-enabled/eva*`).
- **INV-6 (Auto-Versioning & Compile Pipeline)**:
  - Naskah LaTeX selalu dikompilasi di mesin lokal (`latexmk -xelatex`), lolos `verify_citations.py --strict`, lalu dideploy dengan `cd web && npm run deploy:vps -- --changelog "Ringkasan perubahan"`.
  - Deploy ke VPS otomatis membangun `build:vps` (memastikan `dist/revisions-static` tidak ada), me-restart `sekeripsi-api.service`, dan memanggil `snapshot ensure-version --pin --reviewer Deploy --changelog-stdin` untuk mencatat versi snapshot baru (`v1`, `v2`, ...) di VPS.
  - Setiap perubahan pada `web/` tetap wajib ditutup dengan `cd web && npm run build && npm run build:ci` dan pemeriksaan kesamaan SHA-256 antara `output/<doc-slug>/main.pdf` dan `web/public/compiled/<doc-slug>.pdf`.
