# Incremental P0 Full-Text Review Completion Report (`47`, `48`, `49`)

## 1. Baseline Aktual & Before/After

- **Tanggal eksekusi**: `2026-12-10`
- **Branch & Commit Baseline**: `main` @ `ad600a0fa5f07eae50cf274ac982d83a08eb05ca` (`ahead 1` dari `origin/main` @ `f2fd134a01c2afc223de356012951c796482b49a`). Seluruh perubahan dibiarkan **uncommitted** di working tree lokal untuk ditinjau pengguna (tanpa `commit`, `push`, `deploy`, `reset`, `clean`, maupun `stash`).
- **Status Proposal LaTeX**: `latex/proposal/document.json` tetap `"active": false`, `"status": "inactive"` (tidak disentuh).

| Indikator | Sebelum (Recovery `85d2980`) | Sesudah (Incremental P0 `ad600a0+`) | Delta |
| :--- | :---: | :---: | :---: |
| Total PDF fisik terverifikasi (`articles/proposal/`) | `46` | **`49`** | `+3` (`47`, `48`, `49`) |
| Prioritas Katalog (`article-list.md`) | `26` Utama, `20` Pendukung | **`29` Utama, `20` Pendukung** | `+3` Utama |
| Hak Akses (`corpus-access.json`) | `34` `PUBLIC_ALLOWED`, `12` `LOCAL_ONLY` | **`34` `PUBLIC_ALLOWED`, `15` `LOCAL_ONLY`** | `+3` `LOCAL_ONLY` |
| Cakupan P0 (`14` total) | `11/14` `COMPLETE` (`3` paywalled) | **`14/14` `COMPLETE` (`0` paywalled)** | **`+3` P0 tuntas** |
| Folder Telaah (`research/papers/`) | `46/46 COMPLETE` | **`49/49 COMPLETE`** | `+3` folder |
| Bukti Verbatim (`evidence-matrix.md`) | `338 VERIFIED`, `0 PENDING` | **`374 VERIFIED`, `0 PENDING`** | **`+36 VERIFIED`** (`0` dihapus) |
| Bukti Batch A (`batch-a-closest-work`) | `53 VERIFIED` (`5` PDF) | **`89 VERIFIED` (`8` PDF)** | `+36 VERIFIED` (`+3` PDF) |
| Total Lead Unik (`L01-L76`) | `76` (`34/12/9/8/13`) | **`76` (`34/15/9/5/13`)** | `0` lead baru (`3` naik status) |
| Phase 5A Dataset Feasibility | `Emo-DB` (`535`) & `CREMA-D` (`7,442`) | **Tetap valid** (dipertahankan tanpa diulang) | Flag batas atas *unpadded* |
| **Scientific Readiness Verdict** | `READY_FOR_GAP_REVIEW_CONDITIONAL` | **`READY_FOR_GAP_REVIEW_CONDITIONAL`** | Blocker P0 tuntas (`0`); syarat sisa: dataset eksternal, EmoBox overlap, CPU pilot |
| **Public Publication Verdict** | `NOT_READY` | **`NOT_READY`** | `14` `LOCAL_ONLY` di `origin/main` (`f2fd134`), `15` lokal, CI belum `--public-mode` |

---

## 2. Ringkasan 3 Paper P0 Baru & Jawaban Audit Kritis

| ID | Lead | Penulis, Tahun, Venue, & DOI | Nama Berkas Standar (`articles/proposal/`) | Versi / Akses / Status | Bukti | Temuan Utama & Status Klaim Kunci |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **`47`** | `L07` | Li, D., Yang, H., Song, Z., & Wang, Z. (2025), *IEEE Trans. Consumer Electronics* 71(3):7539-7550, `10.1109/TCE.2025.3596056` | `47 - Li (2025) - MSMF-MIL Multi-Scale Mixed Feature-Based MIL for SER.pdf` | VoR / `LOCAL_ONLY` / `COMPLETE` | `13` (`ev-li-47-01`..`13`) | **Klaim Consensus "top-K 30%" = `NOT_SUPPORTED_BY_REVIEWED_FULLTEXT` (`0` kemunculan).** Ensemble 3 cabang penuh (`Frame 0.415 s` + `Utterance 6-blok` *soft gated attention* + `Segment 2 s ResNet18` label utterance diwariskan); `0%` hard pruning; `14.0M` param, `4.61 ms/smp` test paling lambat di Table V, nol CPU benchmark. |
| **`48`** | `L28` | Gil-Pita, R., López-Garrido, B., Zhu-Zhou, F., Utrilla-Manso, M., & Rosa-Zurera, M. (2025), *IEEE ICSPCC*, `10.1109/ICSPCC66825.2025.11194503` | `48 - Gil-Pita (2025) - SER Using Transfer Learning and Adaptive Timeframe Segmentation.pdf` | VoR / `LOCAL_ONLY` / `COMPLETE` | `10` (`ev-gilpita-48-01`..`10`) | **100% rule-based uniform spacing** ($W$ jendela `0.96 s` merata pada YAMNet; pemfokusan emosi masih *future work*, `ev-gilpita-48-10`). **Angka `~29%` adalah estimasi FLOPs teoretis** (`532.8` vs `750.5 MFLOPs`) melawan baseline redundan `85%`-overlap `STS` (`13.19` win), bukan runtime CPU (`W=8` = `~2.76x` durasi `B0`). |
| **`49`** | `L43` | Zhang, S., Chen, C., Wang, D., Tao, X., & Zhao, X. (2026), *Computer Speech & Language* 99:101946, `10.1016/j.csl.2026.101946` | `49 - Zhang (2026) - Two-Stage MIL Networks with Attention-Based Hybrid Aggregation for SER.pdf` | VoR / `LOCAL_ONLY` / `COMPLETE` | `13` (`ev-zhang-49-01`..`13`) | **Terkonfirmasi 100% pasca-encoder.** Stage-1 menjalankan fine-tuned `Wav2vec2` + `AlexNet` + `Bi-LSTM` pada 100% segmen `3 s`; Stage-2 memakai heuristik non-learned `std` top-3 (`Stdtop3`/`Std3top`), sementara 70% prediksi akhir (`beta=0.3`) tetap memakai seluruh $n$ segmen (`0%` skipped compute, nol efisiensi/CPU). Peringatan penting: **`beta=1.0` (pseudo-bag saja) memberi performa terburuk** (`ev-zhang-49-13`). |

---

## 3. Hasil Validasi Nyata (Commands, Exit Codes, & Batas Verifikasi)

Seluruh skrip validasi dijalankan langsung dari root repositori menggunakan `/usr/bin/python3` (`pypdf 6.21.2` + `pdftotext`):

| # | Perintah Aktual | Exit Code | Ringkasan Output Nyata |
| :---: | :--- | :---: | :--- |
| 1 | `PYTHONDONTWRITEBYTECODE=1 python3 research/batches/recovery/scripts/verify_evidence_matrix.py` | **`0`** | `total_rows=374`, `verified_rows=374`, `pending_rows=0`, `unique_pdfs_covered=49`, `paper_folders=49`, `collisions=[]`, `hash_fail=[]`, `pypdf_fail_count=0`, `pdftotext_fail_count=0` (`normalized=294, compact=64, exact=6, raw_normalized=8, raw_compact=2`), `parity_only_matrix=[]`, `parity_only_analysis=[]`, `parity_value_mismatch=[]`. (Diaudit: skrip dinamis, nol asumsi hard-coded `46/338`.) |
| 2 | `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus` | **`0`** | `PDF Corpus Check (articles/proposal/) -> PASS`; `Catalog entries: 49 (checked: 49, unchecked: 0)`; `Utama 29/29, Pendukung 20/20`; `Physical PDFs on disk: 49 (format check: pypdf_readable)`; `Missing/Unlisted/Empty/Corrupt: []`. |
| 3 | `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` | **`0`** | `Tidak ada naskah/sitasi aktif untuk divalidasi (scaffold nonaktif dilewati: proposal). Pemeriksaan korpus articles/proposal/: PASS (49 PDF fisik, format check: pypdf_readable).` |
| 4 | `git diff --check` | **`0`** | Nol error trailing whitespace / conflict markers. |
| 5 | Audit entailment & visual render (`pdftoppm`) | **`PASS`** | Seluruh diagram, persamaan, dan tabel raster (`47` Fig. 1-3 & Table II-VIII; `48` Eq. 1-6, Fig. 1-3, Table I-II; `49` Fig. 1-2, 4-6, Table 3) diinspeksi visual; seluruh 36 klaim diverifikasi entailment semantiknya. |

- **Batas verifikasi eksplisit**: Kelulusan `--strict` dengan `proposal` berstatus `inactive` hanya membuktikan integritas korpus `49` PDF, **bukan** bukti bahwa sitasi naskah BAB I-IV sudah dibuat atau tervalidasi. Verifikasi 374 baris bukti dilakukan secara independen melalui `verify_evidence_matrix.py` (dual-engine) + audit semantik manual.

---

## 4. Daftar Berkas Baru & Diubah (Audit Scope)

- **Rename 3 PDF baru saja (diizinkan eksplisit oleh pengguna; nol PDF lama `01-46` disentuh)**:
  - `articles/proposal/47 - Li (2025) - MSMF-MIL Multi-Scale Mixed Feature-Based MIL for SER.pdf`
  - `articles/proposal/48 - Gil-Pita (2025) - SER Using Transfer Learning and Adaptive Timeframe Segmentation.pdf`
  - `articles/proposal/49 - Zhang (2026) - Two-Stage MIL Networks with Attention-Based Hybrid Aggregation for SER.pdf`
- **Folder & laporan baru**:
  - `research/papers/47-li-2025-msmf-mil/{metadata.md, source.md, analysis.md}`
  - `research/papers/48-gilpita-2025-adaptive-timeframe-segmentation/{metadata.md, source.md, analysis.md}`
  - `research/papers/49-zhang-2026-two-stage-mil-hybrid/{metadata.md, source.md, analysis.md}`
  - `research/batches/p0-incremental/{intake-report.md, closest-work-comparison.md, novelty-delta.md, completion-report.md, readiness-report.md}`
- **Berkas kanonis & batch yang disinkronkan (19 berkas Markdown/JSON)**:
  - `articles/proposal/article-list.md`, `research/corpus-access.json`, `research/literature-leads.md`, `research/pdf-acquisition-report.md`, `research/parallel-review-assignment.md`, `research/search-log.md`, `research/README.md`, `research/research-status.md`, `research/change-log.md`
  - `research/batches/batch-a-closest-work/{batch-summary.md, evidence-candidates.md, critical-findings.md, completion-report.md}`
  - `research/batches/integration/{completion-report.md, coverage-matrix.md, cross-batch-conflicts.md}`
  - `research/batches/recovery/readiness-report.md` (hanya pointer non-destruktif di bagian atas)
  - `research/synthesis/{evidence-matrix.md, research-gap.md}`
- **Tidak disentuh (sesuai batas mandat)**: `research/{research-requirements,system-pipeline,methodology,statistical-analysis}.md`, `latex/`, `web/`, `revisions/`, `.agents/`, serta seluruh PDF lama `01-46`.

---

## 5. Keputusan Lanjut Menuju Phase 4

- **Apakah prompt Phase 4 (`04_RESEARCH_GAP_VALIDATION.md`) dapat dijalankan berikutnya?** **YA (secara bersyarat)**, karena seluruh gate literatur lokal (termasuk **`14/14` P0 `COMPLETE`** dan **`374/374` `VERIFIED`**) dan audit fisik Phase 5A pada Emo-DB & CREMA-D telah **PASS**.
- **Wajib dibawa ke Phase 4 (jangan dikunci sebelum Phase 4)**: (1) komposisi baseline `B0-B6` + kenaikan `B4` + adaptasi `B7` (*learned contiguous*) + opsional `B_uniform` + kontrol negatif `B5-bottom-K`; (2) revisi grid durasi chunk `1.0 / 1.5 / 2.0 s` non-overlap + stratifikasi panjang; (3) status korpus utama CREMA-D & pendukung Emo-DB vs rencana akses IEMOCAP/MSP-IMPROV; (4) larangan klaim *zero-shot* (`POTENTIAL_OVERLAP` EmoBox); (5) kriteria pilot Phase 5B untuk *ranking transfer*, *context-loss* (`49` `beta=1.0`), durasi aktual MIL (menggantikan estimasi *unpadded* simulasi), dan *CPU break-even* (`2 vCPU / 4 GB RAM`).
