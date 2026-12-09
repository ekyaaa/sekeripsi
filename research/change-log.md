# Research Change Log

Dokumen ini mencatat perubahan substansial tingkat `Moderate` dan `Major` pada arah riset, metodologi, korpus literatur, dan artefak penelitian.

## 2026-12-09 - `[MODERATE]` Phase 2: Akuisisi PDF Legal, Deduplikasi Leads, & Audit Checkpoint Awal

- **Klasifikasi**: `Moderate` (pengisian korpus PDF fisik yang lolos hak redistribusi, deduplikasi master lead catalog, pencatatan log pencarian sistematis, serta audit awal dokumentasi resmi `Emotion2Vec+ Large` dan lisensi dataset; tidak mengubah judul, metode, maupun status nonaktif `latex/proposal/`).
- **Ringkasan perubahan**:
  - Menggabungkan dan mendeduplikasi 91 input kandidat (10 seed repo, 18 tabel prioritas, 30 bibliografi Consensus High, 12 P2 token pruning, dan 21 kandidat terarah G1–G8/*citation chasing*) menjadi **76 kandidat unik (`L01`–`L76`)** di [literature-leads.md](literature-leads.md), terverifikasi metadata lewat Crossref, OpenAlex, arXiv, dan halaman penerbit.
  - Mengunduh legal, memvalidasi (`%PDF-`, `pymupdf`, jumlah halaman, *text layer*, SHA-256), dan merapikan total **43 PDF fisik** (`24` Utama, `19` Pendukung; `34` `PUBLIC_CC` + `9` `LOCAL_ONLY` unduhan manual pengguna, termasuk `11/14` P0) ke `articles/proposal/` (`01`–`43`) serta memperbarui [articles/proposal/article-list.md](../articles/proposal/article-list.md); mengkarantina 1 berkas unduhan manual yang salah judul (`Emofilt`, bukan `Emo-DB`) ke luar korpus.
  - Memisahkan secara ketat `10` kandidat `PENDING_RIGHTS`, `10` kandidat `PENDING_FULLTEXT` (termasuk 3 P0 paywalled tersisa: `L07, L28, L43`), dan `13` kandidat `EXCLUDED` (12 preprint Audio-LLM/Omni-LLM + `L20` SLAM-LLM).
  - Menambahkan [pdf-acquisition-report.md](pdf-acquisition-report.md) (hash SHA-256, versi, lisensi, status P0, cakupan `G1`–`G8`, serta audit teknis awal `emotion2vec/emotion2vec_plus_large` termasuk risiko kontaminasi *upstream* EmoBox dan audit lisensi dataset) serta menautkannya di [README.md](README.md).
  - Memperbarui [search-log.md](search-log.md) dan [research-status.md](research-status.md); `references.bib`, `citations-evidence.json`, `evidence-matrix.md`, dan `latex/proposal/` (`inactive`) tetap tidak diisi sebelum Phase 3.

## 2026-12-09 - `[MAJOR]` Pivot Konteks Penelitian ke Speech Emotion Recognition (SER)

- **Klasifikasi**: `Major` (penggantian topik, masalah riset, korpus literatur, rancangan eksperimen, dan arsitektur evaluasi).
- **Alasan perubahan**: Kesulitan memperoleh data pada penelitian sebelumnya mendorong pivot menuju *Speech Emotion Recognition* (SER) dengan arah seleksi segmen audio berbasis *machine learning* (arahan dosen: tidak hanya manual/heuristik) untuk efisiensi inferensi `Emotion2Vec+ Large` pada lingkungan CPU terbatas.
- **Referensi backup konteks pra-pivot**:
  - Branch backup Git lokal: `archive/nexleads-pre-pivot-20261209-1250`
  - Commit SHA pra-pivot (`main`): `9e067df9d7fa37ed60a10375a7a4bb946a8211e7`
  - Branch kerja reset: `research/ser-context-reset`
- **Ringkasan perubahan**:
  - Menghapus 83 PDF korpus lama di `articles/proposal/`, 44 folder telaah di `research/papers/`, serta catatan topik lama; mereset `article-list.md`, `evidence-matrix.md`, `research-gap.md`, dan `search-log.md` ke keadaan awal kosong/tentatif.
  - Mengganti `research/business-logic.md` menjadi `research/system-pipeline.md` dan membangun ulang seluruh dokumen kanonis `research/` (`README.md`, `research-requirements.md`, `methodology.md`, `statistical-analysis.md`, `literature-leads.md`, `research-status.md`) serta templat eksperimen SER (`research/templates/`).
  - Menonaktifkan `latex/proposal/` (`active: false`, `status: inactive`, `academicStatus: draft-template`), mengosongkan prosa BAB I sampai IV menjadi scaffold valid, menghapus figure/tabel spesifik topik lama, serta mengosongkan `references.bib` dan `citations-evidence.json`.
  - Menginisialisasi ulang `revisions/revisions.db`, menghapus snapshot proposal lama di `revisions/snapshots/proposal/`, membersihkan `output/proposal/`, serta menyinkronkan ulang `web/` ke status nol dokumen aktif (*empty state*).
  - Memperbarui dokumentasi root (`README.md`, `AGENTS.md`) serta contoh/referensi domain pada `.agents/rules/` dan `.agents/skills/` tanpa melemahkan mekanisme verifikasi sitasi maupun infrastruktur pratinjau web.
