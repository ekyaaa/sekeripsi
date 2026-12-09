# Research Change Log

Dokumen ini mencatat perubahan substansial tingkat `Moderate` dan `Major` pada arah riset, metodologi, korpus literatur, dan artefak penelitian.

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
