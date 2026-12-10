# Research Change Log

Dokumen ini mencatat perubahan substansial tingkat `Moderate` dan `Major` pada arah riset, metodologi, korpus literatur, dan artefak penelitian.

## 2026-12-10 - `[MODERATE]` Recovery Terpadu Phase 2B-3H, Batch G, Audit Fisik Phase 5A & Gate Phase 4

- **Klasifikasi**: `Moderate` (rekonsiliasi korpus dan manifest akses/assignment, perbaikan 14 baris bukti Batch A, penyelesaian telaah full-text Batch G atas 8 PDF, audit fisik dataset Emo-DB dan CREMA-D, implementasi fail-closed public gate pada `sync_docs.py`, serta re-integrasi kanonis Phase 3H; tidak mengubah judul, metode/baseline final, `research-requirements.md`, `system-pipeline.md`, `methodology.md`, `statistical-analysis.md`, maupun status nonaktif `latex/proposal/`).
- **Ringkasan perubahan**:
  - Mengakuisisi secara legal dan meng-intake `3` paper primer dataset (`LOCAL_ONLY`) ke `articles/proposal/`: `44` Busso (2008, IEMOCAP), `45` Burkhardt (2005, Emo-DB, diverifikasi bukan Emofilt), dan `46` Busso (2017, MSP-IMPROV), memperbarui korpus menjadi **`46` PDF** (`26` Utama, `20` Pendukung; `34` `PUBLIC_ALLOWED`, `12` `LOCAL_ONLY`). Mengonfirmasi `3` P0 (`L07`, `L28`, `L43`) tetap paywalled (`PENDING_FULLTEXT`).
  - Membuat [corpus-access.json](corpus-access.json) (`46/46` SHA-256 terverifikasi), [parallel-review-assignment.md](parallel-review-assignment.md) (`1` owner/ID untuk `46` PDF), serta fail-closed public packaging gate (`--public-mode`) pada `.agents/skills/latex-to-web-sync/scripts/sync_docs.py` (`7/7` uji sintetis/dry-run PASS).
  - Memperbaiki seluruh `14` baris `PENDING` Batch A (`01`, `04`, `05`), menyempitkan `2` klaim yang tidak didukung PDF (`ev-zhao-01-08` tanpa `F1`; `ev-mustaqeem-04-05` tanpa angka `5531` di prosa p. 6), dan menyelaraskan `4` baris paritas `analysis.md` (`53/53` Batch A `VERIFIED`, tercatat di [batch-a-repair-log.md](batches/recovery/batch-a-repair-log.md)).
  - Menyelesaikan Batch G (`8` PDF: `11, 30, 31, 32, 39, 44, 45, 46`) dengan `46/46` bukti verbatim `VERIFIED` dan `8` folder telaah lengkap di `research/papers/` serta `5` artefak di `research/batches/batch-g-dataset/`.
  - Menjalankan audit fisik Phase 5A (`research/batches/dataset-feasibility/`) secara penuh pada **Emo-DB** (`535` WAV) dan **CREMA-D** (`7.442` WAV, `91` aktor; ditemukan 1 berkas silent `1076_MTI_SAD_XX.wav` dan 3 pasang duplikat SHA-256 lintas label) serta simulasi chunk/budget `160` baris ([chunk-budget-simulation.csv](batches/dataset-feasibility/chunk-budget-simulation.csv)); membuktikan kolaps `N=1` (`65,4%-83,2%`) pada `w_c = 3,0 s` dan *overlap tax* pada `ov = 50%`. Audit checkpoint mencatat CPU smoke test **`NOT_RUN`** secara eksplisit.
  - Menyelesaikan perbaikan editorial lintas batch (`ERR-03` salah ID di `batch-e-theory/critical-findings.md`, `ERR-04` penulis ke-3 ID `17` *Avinash Kumar Sharma*, dan link stale `research/README.md`).
  - Mere-integrasi [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) menjadi **`338/338` `VERIFIED`** (`0` `PENDING`, `46/46` `COMPLETE`, `0` collision, `0` parity mismatch, lolos dual-engine `pypdf` + `pdftotext`) dan menetapkan verdict terpisah di [readiness-report.md](batches/recovery/readiness-report.md): Ilmiah **`READY_FOR_GAP_REVIEW_CONDITIONAL`**, Publik **`NOT_READY`**.

## 2026-12-10 - `[MODERATE]` Phase 3H: Integrasi Bukti 6 Batch (A-F) & Validasi Independen Konteks Kanonis

- **Klasifikasi**: `Moderate` (penggabungan dan verifikasi independen bukti full-text dari `batch-a` sampai `batch-f` ke `evidence-matrix.md`, penyusunan sintesis sementara `research-gap.md`, pembaruan `research-status.md`, serta laporan integrasi; tidak mengubah judul, metode, baseline final, `methodology.md`, `system-pipeline.md`, `statistical-analysis.md`, `research-requirements.md`, maupun status nonaktif `latex/proposal/`).
- **Ringkasan perubahan**:
  - Mengaudit secara independen seluruh `43` PDF fisik di `articles/proposal/` (`34` `PUBLIC_CC` + `9` `LOCAL_ONLY`, `0` SHA-256 drift) serta `38` folder telaah di `research/papers/` (`35` `COMPLETE`, `3` `PARTIAL`, `5` `PENDING` menunggu Batch G: `11, 30, 31, 32, 39`).
  - Mengintegrasikan `288` baris kandidat bukti dari 6 batch (`batch-a` sampai `batch-f`) ke [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) dengan verifikasi verbatim independen (`pdftotext` + `normalize_text` dari `verify_citations.py`): **`274` baris `VERIFIED`** (`0` collision Evidence ID / Claim ID, `0` multi-owner ID) dan **`14` baris Batch A diturunkan ke `PENDING`** (13 kutipan parafrase/ejaan pada `01` dan `04`, serta 1 kutipan lintas halaman pada `05`).
  - Memperbarui [synthesis/research-gap.md](synthesis/research-gap.md) menjadi sintesis gap sementara berbasis Evidence IDs terverifikasi (bukan gap final) dan menyelaraskan [research-status.md](research-status.md) dengan angka aktual, open decisions, serta status audit dataset/checkpoint.
  - Menambahkan artefak integrasi di `research/batches/integration/`: [completion-report.md](batches/integration/completion-report.md) (verdict: `PARTIAL`), [cross-batch-conflicts.md](batches/integration/cross-batch-conflicts.md), dan [coverage-matrix.md](batches/integration/coverage-matrix.md).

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
