# Unified Recovery Completion Report (Phase 2B-3H & Readiness Gate Phase 4)

Laporan ini merangkum seluruh eksekusi recovery terpadu pada repositori lokal `ekyaaa/sekeripsi` sebagai satu penulis sekuensial, lengkap dengan kondisi awal/akhir berbasis hitungan nyata, hasil audit fisik dataset, validasi tool aktual, serta verdict terpisah untuk Phase 4 dan publikasi publik.

---

## 1. Baseline, Kondisi Git/Worktree, & Inventaris Reuse vs Eksekusi

- **Tanggal eksekusi**: `2026-12-10`
- **Branch aktif**: `main` (uncommitted untuk tinjauan pengguna; tanpa `commit`, `push`, `reset`, `clean`, `stash`, atau `deploy`)
- **Commit baseline**: `85d29800758fa68aa05985bd0638d22708e8960a` (`feat: phase 3H integrate batch evidence and validate canonical context`)
- **Kondisi worktree**: Seluruh `9` sibling worktree historis (`batch-a..g`, `dataset`, `integration`) berada pada status `prunable` pada commit lama `8d5b2924652e95e2fcb573bb1a733da678f7c051`; tidak ditemukan artefak Batch G, Phase 5A, maupun manifest 02B yang belum terintegrasi pada branch atau worktree lain ([`recovery-inventory.md`](recovery-inventory.md)).
- **Klasifikasi pekerjaan**:
  - **`REUSE_VALID`**: `batch-b-mil` (`39`), `batch-c-backbone` (`50`), `batch-d-efficiency` (`62`), `batch-e-theory` (`43`, + perbaikan editorial `ERR-03`), `batch-f-statistics` (`45`), `06` Xia & `33` SEAEI-MIL di Batch A, serta audit teknis HF Batch C (`checkpoint-lineage-and-risk.md`).
  - **`REPAIR`**: `batch-a-closest-work` (`14` baris `PENDING` pada `01`, `04`, `05` + `4` baris paritas `analysis.md` + SHA-256 `completion-report.md`), metadata penulis ke-3 ID `17` (*Avinash Kumar Sharma*), salah ID silang `ERR-03` di `batch-e`, dan link stale `research/README.md`.
  - **`MISSING_EXECUTE`**: Manifest [`research/parallel-review-assignment.md`](../../parallel-review-assignment.md), manifest [`research/corpus-access.json`](../../corpus-access.json), gate fail-closed `--public-mode` di `sync_docs.py`, akuisisi legal 3 paper primer dataset (`44` IEMOCAP, `45` Emo-DB, `46` MSP-IMPROV), seluruh **Batch G** (`8` PDF, `46` bukti), seluruh **Phase 5A** (audit fisik Emo-DB + CREMA-D + `160` baris simulasi chunk/budget), dan re-integrasi kanonis Phase 3H.
  - **`BLOCKED` / `CONDITIONAL` eksternal**: `3` P0 paywalled (`L07, L28, L43`), akses audio fisik `IEMOCAP` & `MSP-IMPROV` (formulir rilis / EULA), CPU smoke test (`torch`/`funasr`/`model.pt` belum terpasang -> `NOT_RUN`), dan remediasi riwayat Git / `gh-pages` untuk PDF `LOCAL_ONLY`.

---

## 2. Perbandingan Before vs After (Hitungan Nyata)

| Indikator | Before (`85d2980`) | After (Recovery `2026-12-10`) | Catatan Perubahan |
| :--- | :---: | :---: | :--- |
| PDF fisik valid di `articles/proposal/` | `43` | **`46`** | `+3` paper primer dataset (`44` IEMOCAP, `45` Emo-DB, `46` MSP-IMPROV), `0` corrupt, `0` SHA-256 drift |
| Distribusi hak redistribusi (`corpus-access.json`) | `34` `PUBLIC_CC` + `9` `LOCAL_ONLY` (tanpa manifest JSON) | **`34` `PUBLIC_ALLOWED` + `12` `LOCAL_ONLY` (`0` `UNKNOWN`)** | Manifest JSON + gate fail-closed `--public-mode` di `sync_docs.py` (`7/7` uji PASS) |
| Cakupan P0 (`14` total) | `11` lokal (`8` COMPLETE, `3` PARTIAL), `3` paywalled | **`11` lokal (`11` COMPLETE, `0` PARTIAL), `3` paywalled** | `01`, `04`, `05` selesai direpair; `L07`, `L28`, `L43` tetap `PENDING_FULLTEXT` |
| Folder telaah `research/papers/` | `38/43` (`35` COMPLETE, `3` PARTIAL, `5` UNREVIEWED) | **`46/46` (`46` COMPLETE, `0` PARTIAL, `0` UNREVIEWED)** | `+8` folder Batch G selesai penuh |
| Baris bukti di `evidence-matrix.md` | `288` (`274` VERIFIED, `14` PENDING) | **`338` (`338` VERIFIED, `0` PENDING)** | `14/14` Batch A ditangani (`12` verbatim repair + `2` klaim disempitkan), `+4` paritas Batch A, `+46` Batch G |
| Paritas `analysis.md` vs `evidence-matrix.md` | `3` mismatch Batch A | **`0` mismatch (`46/46` sinkron 1-ke-1)** | Diverifikasi otomatis oleh `verify_evidence_matrix.py` |
| Manifest 02B (`parallel-review-assignment.md`) | `MISSING` | **`COMPLETE` (`46/46` ID, 1 owner/ID)** | Dibuat sebagai rekonsiliasi recovery |
| Audit dataset fisik (Phase 5A) | `MISSING` (`0` korpus diukur) | **`2` korpus penuh diukur fisik (`7.977` WAV)** | Emo-DB (`535` WAV) & CREMA-D (`7.442` WAV); `160` baris simulasi; IEMOCAP & MSP-IMPROV metadata-only |
| Tooling Python `pypdf` | Dilaporkan `header_only` di log awal; terpasang `pypdf 6.21.2` | **`pypdf 6.21.2` + `pdftotext` aktif** | `338/338` lulus kedua engine, `46/46` `pypdf_readable` |

---

## 3. Ringkasan Audit Dataset Fisik & Smoke Test CPU (Phase 5A)

Rincian penuh tersedia di [`../dataset-feasibility/dataset-audit.md`](../dataset-feasibility/dataset-audit.md), [`../dataset-feasibility/chunk-budget-simulation.csv`](../dataset-feasibility/chunk-budget-simulation.csv), dan [`../dataset-feasibility/checkpoint-audit.md`](../dataset-feasibility/checkpoint-audit.md).

| Dataset | Status Akses & Audit | Cakupan Fisik / Metadata | Profil Durasi & `N=1` (`w_c=3,0 s, ov=0%`) | Profil `w_c=1,5 s` vs `1,0 s` (`ov=0%, r=0,50`) | Risiko Lineage `Emotion2Vec+ Large` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Emo-DB** | Terbuka (`PHYSICALLY_AUDITED_FULL`) | `535/535` WAV valid (`16 kHz` mono), `10` penutur, `0,413 jam`, `0` silent/duplikat | Mean `2,78 s`, median `2,59 s`; **`65,42%` `N=1`**; `padVsB0=1,089x`; bias kelas (`fear` `13,0%` vs `sadness` `75,8%` $N \ge 2$) | `1,5 s`: `97,94%` $K<N$, `unpadVsB0=0,731x`; `1,0 s`: `100%` $K<N$, `unpadVsB0=0,672x` | `POTENTIAL_OVERLAP` (masuk 32 korpus EmoBox) |
| **CREMA-D** | Terbuka ODbL v1.0 (`PHYSICALLY_AUDITED_FULL`) | `7.442` WAV (`16 kHz` mono), **`91` penutur**, `5,257 jam`; **`1` silent all-zero** (`1076_MTI_SAD_XX.wav`) + **`3` pasang duplikat SHA-256 lintas label** | Mean `2,54 s`, median `2,50 s`; **`83,18%` `N=1`**; `padVsB0=1,180x`; bias kelas (`happiness` `7,5%` vs `disgust` `31,5%` $N \ge 2$) | `1,5 s`: `99,80%` $K<N$, `unpadVsB0=0,689x`; `1,0 s`: `100%` $K<N$, `unpadVsB0=0,745x` | `POTENTIAL_OVERLAP` (masuk 32 korpus EmoBox) |
| **IEMOCAP** | Terbatas USC SAIL (`METADATA_ONLY_RESTRICTED`) | Metadata paper `44` (`10.039` turns, `10` aktor/`5` sesi; standar 4-kelas `5.531` utt) | Rata-rata literatur `4,5 s`; histogram fisik belum diukur | Belum disimulasikan (menunggu rilis akademik) | `POTENTIAL_OVERLAP` (masuk EmoBox + pretraining `emotion2vec`) |
| **MSP-IMPROV** | Terbatas UT Dallas (`METADATA_ONLY_RESTRICTED`) | Metadata paper `46` (`8.438` turns, `12` aktor/`6` sesi) | Rata-rata literatur `1,9 s` target / `3,0 s` non-target | Belum disimulasikan (menunggu EULA opsional) | `NO_OVERLAP_FOUND_WITHIN_AUDITED_SOURCES` (kandidat korpus eksternal non-EmoBox) |
| **E-SERAVD & IndoWaveSentiment** | `REJECTED_AS_PRIMARY_BENCHMARK` | Audit full-text Batch G (`31`, `32`) | `31`: tanpa speaker ID, 6 film berhak cipta, `1,0-2,5 s`; `32`: `300` rekaman 1 kalimat + leakage augmentasi | Tidak disimulasikan | Tidak relevan (ditolak) |

- **Temuan kunci overlap**: Pada `ov = 50%` dan `r = 50%`, meskipun `global_chunk_reduction_pct` mencapai `40,15%-44,70%`, total durasi audio input backbone justru **`0,99x-1,03x` lebih besar** daripada `B0` (*overlap tax*).
- **Status CPU Smoke Test `Emotion2Vec+ Large`**: **`NOT_RUN`** (paket `torch`, `torchaudio`, `funasr`, `modelscope` tidak terpasang di lingkungan recovery saat ini; bobot besar `model.pt` sengaja tidak diunduh sebelum Phase 4/5B).

---

## 4. Paper Belum Tersedia & Tindakan Pengguna

- **3 P0 Paywalled (`PENDING_FULLTEXT`)** (OpenAlex `is_oa: false`, arXiv `0`):
  1. `L07` Li et al. (2025), *MSMF-MIL* (`https://doi.org/10.1109/TCE.2025.3596056`): belum terverifikasi posisi top-K (pra- vs pasca-encoder) dan angka 30% frame yang tidak konsisten di laporan Consensus.
  2. `L43` Zhang et al. (2026), *Two-stage MIL Networks with Attention-Based Hybrid Aggregation* (`https://doi.org/10.1016/j.csl.2026.101946`): perlu konfirmasi penuh bahwa seleksi instance terjadi pasca-encoder segmen serta biaya komputasinya.
  3. `L28` Gil-Pita et al. (2025), *Adaptive Timeframe Segmentation* (`https://doi.org/10.1109/ICSPCC66825.2025.11194503`): perlu konfirmasi mekanisme segmentasi adaptif, supervisi, dan ada/tidaknya pengukuran runtime.
- **Tindakan pengguna yang disarankan**: lihat daftar lengkap pada [`readiness-report.md`](readiness-report.md) Bagian 3 (pengajuan formulir IEMOCAP/MSP-IMPROV, akses kampus legal opsional untuk `L07/L43/L28`, dan remediasi manual Git/public-packaging untuk `12` PDF `LOCAL_ONLY`).

---

## 5. Validasi Nyata, Scope Audit, & Batasan

Seluruh perintah berikut benar-benar dijalankan dari root repositori pada `2026-12-10`:

| Perintah | Exit Code | Hasil Aktual |
| :--- | :---: | :--- |
| `PYTHONDONTWRITEBYTECODE=1 python3 research/batches/recovery/scripts/verify_evidence_matrix.py` | `0` | `total_rows=338`, `verified_rows=338`, `pending_rows=0`, `unique_pdfs_covered=46`, `paper_folders=46`, `collisions=[]`, `hash_fail=[]`, `pypdf_fail_count=0`, `pdftotext_fail_count=0`, `parity_only_matrix=[]`, `parity_only_analysis=[]`, `parity_value_mismatch=[]` |
| `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus` | `0` | `PASS` (`46/46` katalog `[x]`, `Utama 26/26`, `Pendukung 20/20`, `46` PDF `pypdf_readable`, `0` missing/unlisted/empty/corrupt) |
| `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` | `0` | `PASS` (scaffold nonaktif `proposal` dilewati; korpus `46` PDF `pypdf_readable`) |
| Uji gate publik `.agents/skills/latex-to-web-sync/scripts/sync_docs.py` (`--public-mode --access-manifest research/corpus-access.json`) | `0` | `7/7` skenario uji sintetis + dry-run PASS (allowed, restricted reject, unknown reject, missing manifest, hash mismatch, stale asset purge, inactive proposal) |
| `python3 research/batches/dataset-feasibility/scripts/audit_dataset.py --emodb-dir /tmp/ser_dataset_audit/emodb --cremad-dir /tmp/ser_dataset_audit/cremad --out-csv research/batches/dataset-feasibility/chunk-budget-simulation.csv --out-json /tmp/ser_dataset_audit/combined_summary.json` | `0` | Menulis `160` baris aktual/derived dari `535` WAV Emo-DB + `7.442` WAV CREMA-D |
| `git diff --check` | `0` | `0` kesalahan whitespace |
| Audit scope & kebersihan file baru/berubah | `0` | `0` file terlarang disentuh (`latex/`, `web/`, `research-requirements.md`, `system-pipeline.md`, `methodology.md`, `statistical-analysis.md` utuh); `0` private path di file `.md`; `46/46` SHA-256 `corpus-access.json` cocok disk |

- **Ringkasan file berubah/baru (`37` entri pada `git status --short` sebelum laporan akhir)**:
  - **Dimodifikasi (`21` file)**: `.agents/skills/latex-to-web-sync/scripts/sync_docs.py`, `articles/proposal/article-list.md`, `research/README.md`, `research/change-log.md`, `research/literature-leads.md`, `research/pdf-acquisition-report.md`, `research/research-status.md`, `research/search-log.md`, `research/synthesis/{evidence-matrix,research-gap}.md`, `research/batches/batch-a-closest-work/{batch-summary,completion-report,evidence-candidates}.md`, `research/batches/batch-e-theory/critical-findings.md`, `research/batches/integration/{completion-report,coverage-matrix,cross-batch-conflicts}.md`, `research/papers/{01,04,05}/analysis.md`, `research/papers/17/metadata.md`.
  - **Baru (`3` PDF + `2` manifest + `8` folder paper + `3` folder batch)**: `articles/proposal/{44,45,46}-*.pdf` (`LOCAL_ONLY`), `research/corpus-access.json`, `research/parallel-review-assignment.md`, `research/papers/{11,30,31,32,39,44,45,46}-*/`, `research/batches/batch-g-dataset/`, `research/batches/dataset-feasibility/`, `research/batches/recovery/`.

---

## 6. Verdict Akhir & Langkah Berikutnya

- **Scientific Readiness Verdict**: **`READY_FOR_GAP_REVIEW_CONDITIONAL`**
- **Public Publication Verdict**: **`NOT_READY`**
- **Next Step (setelah tinjauan diff dan keputusan commit lokal oleh pengguna)**:
  - Jalankan **`04_RESEARCH_GAP_VALIDATION.md`** dalam mode bersyarat (menggunakan `338/338` bukti `VERIFIED` + data fisik Emo-DB & CREMA-D, sambil mempertahankan batas klaim terhadap 3 P0 paywalled dan status `NOT_RUN` pilot CPU).
  - Jangan melakukan `git push` publik atau mengaktifkan `latex/proposal/` sebelum remediasi `12` PDF `LOCAL_ONLY` dan persetujuan desain Phase 4 selesai.
