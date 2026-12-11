# Completion Report: Phase 4B Design Alignment (`PROPOSED`)

- **Tanggal**: 2026-12-11. **Baseline**: `d57d648` (`main`, sinkron `origin/main`, tree bersih di awal). Tidak ada commit, push, atau deploy. Worktree lain (`prunable`) tidak disentuh.
- **Verdict ilmiah**: `READY_FOR_TECHNICAL_SMOKE_TEST_CONDITIONAL`.
- **Verdict publikasi**: `PUBLICATION_NOT_READY` (15 PDF `LOCAL_ONLY`, CI public-mode, riwayat Git: tidak diubah, butuh otorisasi terpisah).

## 1. Syarat kondisional

1. Smoke test model `NOT_RUN` (`torch`, `funasr`, bobot belum terpasang).
2. Definisi byte 4 GB belum dipilih pengguna.
3. Dukungan padding mask FunASR `UNKNOWN`.
4. Provenance mirror CREMA-D terhadap distribusi resmi `PENDING`.
5. IEMOCAP dan MSP-IMPROV belum tersedia sebagai audio.
6. Persetujuan pembimbing atas semua keputusan `PROPOSED` belum ada.

## 2. Koreksi material

1. Kontiguitas B5 vs B7 hanya pada `1 < K < N`, bukan `N >= 3`. Contoh: CREMA-D bersih pada `1,0 s` memberi eligible 88,23% (`r = 0,50`) tetapi hanya 1,13% (`r = 0,25`); pada `1,5 s, r = 0,50` hanya 16,84%.
2. Kolom `unpadded` Phase 5A adalah batas atas berbasis jumlah chunk. Batas yang benar dihitung dari panjang chunk aktual.
3. CREMA-D 7.435 terhitung dari 7 berkas eksklusi (1 silent, 6 duplikat lintas label), bukan fakta awal.
4. Head B0 berbeda bobotnya dari head B1..B7.
5. B7 didefinisikan ulang sebagai same-scorer contiguous constraint.
6. Gate dipecah ke Phase 5B (P1, P2-technical) dan Phase 6 (P2-full, P3, P4).
7. Memo tidak diubah; errata ditambahkan.

## 3. File

Baru di `research/batches/design-alignment/`: `decision-register.md`, `methodology-corrections.md`, `pilot-contract.md`, `experiment-matrix.md`, `completion-report.md`, `eligibility-audit.csv`, `crema-d-exclusion-manifest.csv`, `scripts/{bag_budget,test_bag_budget,eligibility_audit}.py`.

Diubah: `research/{research-requirements,system-pipeline,methodology,statistical-analysis,research-status,change-log,README}.md`, errata append pada `research/batches/gap-validation/decision-memo.md` dan `research/synthesis/research-gap.md`. Tidak diubah: PDF, evidence matrix, `articles/`, `latex/` (proposal `inactive`), `web/`, `revisions/`, `audit_dataset.py`.

## 4. Validasi nyata

| Perintah | Exit | Hasil |
| :--- | :---: | :--- |
| `python3 research/batches/design-alignment/scripts/test_bag_budget.py` | 0 | 25 uji lulus |
| `python3 research/batches/design-alignment/scripts/eligibility_audit.py ...` | 0 | Emo-DB 535, CREMA-D 7.442, eksklusi 7, bersih 7.435, 36 baris |
| `verify_evidence_matrix.py` | 0 | 0 gagal `pdftotext`, 0 mismatch paritas |
| `verify_citations.py --check-corpus` | 0 | 0 PDF kosong/rusak |
| `verify_citations.py --strict` | 0 | 49 PDF `pypdf_readable`; proposal `inactive` dilewati (bukan validasi naskah) |
| `git diff --check` | 0 | bersih |
| Audit Evidence ID file berubah | 0 | semua ID ada di matrix; 0 em dash; 0 path privat |

Audio dibaca dari cache privat di luar Git. Tidak ada audio atau model yang masuk repo. Smoke test model tidak dijalankan.

## 5. Tindakan berikutnya

Pengguna: tinjau register (6 unresolved), pilih definisi byte 4 GB, ajukan akses IEMOCAP/MSP-IMPROV, minta persetujuan pembimbing.
Phase 5B: venv privat (`torch` CPU, `funasr`), inspeksi `state_dict`, Gate P1, P2-technical sesuai [pilot-contract.md](pilot-contract.md).
