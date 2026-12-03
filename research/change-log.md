# Research Change Log

Mencatat migrasi dan perubahan substansial pada konteks penelitian, tooling, dan struktur repositori.

## 2026-12-03: Targeted Post-Migration Audit Fixes

- **Klasifikasi perubahan**: Minor (perbaikan terarah pasca-audit commit `347520f`).
- **Ringkasan perbaikan**:
  - Melengkapi ID `35` (Bayat et al., FactBench) pada daftar baca 23 artikel `Utama` di [research-status.md](research-status.md).
  - Menyelaraskan hierarki pengujian (primary omnibus test pada `Relevance`, 6 primary planned contrasts pada `Relevance`, dan secondary analyses serta keputusan terbuka gatekeeping/fallback) pada [research-requirements.md](research-requirements.md), [statistical-analysis.md](statistical-analysis.md), [methodology.md](methodology.md), dan [research-status.md](research-status.md).
  - Memperketat [verify_citations.py](../.agents/skills/citation-evidence-verifier/scripts/verify_citations.py) agar fail-closed pada validasi korpus (termasuk cek keterbacaan PDF, duplikat ID/PDF, entri rusak/kosong, dan `Utama` yang hilang), tidak menyembunyikan kegagalan korpus pada zero-active-document state, menolak unused BibTeX pada mode `--strict`, serta menambahkan suite uji regresi sintetis [test_verify_citations.py](../.agents/skills/citation-evidence-verifier/scripts/test_verify_citations.py).
  - Menghapus artefak cache Python ter-track (`.agents/skills/citation-evidence-verifier/scripts/__pycache__/verify_citations.cpython-314.pyc`) dan menyesuaikan placeholder [jadwal-penelitian.tex](../latex/proposal/tables/jadwal-penelitian.tex) agar netral bagi penelitian eksperimen.

## 2026-12-03: Major Research Context Migration (Context Ablation Study)

- **Klasifikasi perubahan**: Major (reset penuh konteks penelitian).
- **Arah penelitian aktif baru**: Analisis Kontribusi Informasi Kontekstual terhadap Kualitas Pesan Penawaran B2B Menggunakan Context Ablation pada Large Language Model (lihat [research-requirements.md](research-requirements.md)).
- **Korpus literatur aktif**: `articles/proposal/` dengan indeks [../articles/proposal/article-list.md](../articles/proposal/article-list.md) (70 PDF tersedia dari 78 target; dijaga utuh tanpa modifikasi).
- **Path usang yang dihapus**:
  - `articles/article-review/`
  - `latex/article-review/`
  - `latex/proposal/main.pdf`
  - `research/papers/01-*` sampai `research/papers/20-*`
  - `research/source/`
  - `research/synthesis/comparison.md`, `research/synthesis/themes.md`, `research/synthesis/thesis-positioning.md`
  - `scratch/` (skrip dan JSON unduhan korpus lama)
  - `.agents/logs/` dan cache `__pycache__`
  - `output/article-review.pdf`, `output/proposal.pdf`
  - `web/src/generated/article-review.json`, `web/src/generated/proposal.json`
  - `web/public/assets/article-review/`, `web/public/assets/proposal/`, `web/public/compiled/`, `web/public/pdfs/`, `web/dist/`
- **Path ditulis ulang atau dibuat baru**:
  - Single Source of Truth baru di `research/`: `README.md`, `research-requirements.md`, `business-logic.md`, `methodology.md`, `statistical-analysis.md`, `synthesis/research-gap.md`, `synthesis/evidence-matrix.md`, `research-status.md`, `search-log.md`, `change-log.md`, dan templat `research/papers/_template/`.
  - Instruksi & aturan proyek: `AGENTS.md`, `README.md`, `.agents/rules/*.md`, `.agents/skills/*/SKILL.md` dan resource terkait.
  - Tooling: `.agents/skills/citation-evidence-verifier/scripts/verify_citations.py` dan `.agents/skills/latex-to-web-sync/scripts/sync_docs.py` diarahkan ke `articles/proposal/` serta mendukung status dokumen `inactive`.
  - Scaffold proposal: `latex/proposal/` dibersihkan dari judul, teks, tabel, BibTeX, dan evidence lama lalu ditandai `inactive` (tidak digenerate naskah proposal baru).
  - Preview web: `web/src/generated/index.json` disinkronkan menjadi zero-active-document state dan error path PDF viewer diperbarui ke `articles/proposal/`.
