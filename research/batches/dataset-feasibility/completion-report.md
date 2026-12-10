# Phase 5A Completion Report: Physical Dataset Feasibility & Checkpoint Audit

- **Tanggal eksekusi**: `2026-12-10`
- **Commit baseline**: `85d29800758fa68aa05985bd0638d22708e8960a` (`main`)
- **Mode eksekusi**: Recovery terpadu Phase 5A (audit fisik legal di luar repositori + audit lineage/teknis checkpoint reuse Batch C)
- **Status Phase 5A**: **`COMPLETE_CONDITIONAL`** (2 korpus terbuka diaudit 100% secara fisik; 2 korpus terbatas pada level metadata; 2 korpus Indonesia ditolak sebagai benchmark utama berbasis bukti Batch G; CPU smoke test `NOT_RUN` terdokumentasi jujur)

## 1. Artefak yang Dihasilkan (`research/batches/dataset-feasibility/`)

1. [`scripts/audit_dataset.py`](scripts/audit_dataset.py): skrip Python reprodusibel (`wave` stdlib + `numpy`, tanpa data/angka fiktif) untuk audit integritas WAV, deteksi duplikat SHA-256, distribusi durasi per kelas/penutur, dan simulasi chunk/budget.
2. [`dataset-access-matrix.md`](dataset-access-matrix.md): matriks provenance, syarat akses, lisensi audio/anotasi, split anti-leakage, privasi, status audit fisik, dan tindakan manual untuk 6 kandidat dataset (`Emo-DB`, `CREMA-D`, `IEMOCAP`, `MSP-IMPROV`, `E-SERAVD`, `IndoWaveSentiment`).
3. [`dataset-audit.md`](dataset-audit.md): profil fisik lengkap `Emo-DB` (`535` WAV) dan `CREMA-D` (`7.442` WAV), temuan anomali fisik, distribusi per kelas, dan analisis simulasi chunk/budget.
4. [`chunk-budget-simulation.csv`](chunk-budget-simulation.csv): **`160` baris aktual/derived** (`2` dataset x `2` subset [`full`, `long_ge_3s`] x `5` durasi chunk [`1.0, 1.5, 2.0, 3.0, 5.0 s`] x `2` overlap [`0.0, 0.5`] x `4` rasio budget [`0.25, 0.50, 0.75, 1.00`]). Nol baris sintetis atau tebakan.
5. [`checkpoint-audit.md`](checkpoint-audit.md): audit teknis & lineage `Emotion2Vec+ Large` (reuse Batch C `checkpoint-lineage-and-risk.md`, klasifikasi overlap per dataset, status smoke test CPU **`NOT_RUN`**).
6. [`critical-findings.md`](critical-findings.md): sintesis 8 risiko/temuan negatif empiris dan pemisahan item yang dapat diperbaiki di Phase 4 vs blocker eksternal.
7. [`completion-report.md`](completion-report.md): laporan ini.

## 2. Ringkasan Eksekusi & Hasil Validasi Nyata

| Perintah / Pemeriksaan | Exit Code | Hasil Nyata |
| :--- | :---: | :--- |
| Unduh & ekstrak Emo-DB (`emodb.bilderbar.info/download/download.zip`) ke `/tmp/ser_dataset_audit/emodb` | `0` | `535/535` WAV 16 kHz mono 16-bit valid, `0` corrupt, `0` duplikat SHA-256, `0` near-silent |
| Unduh & ekstrak CREMA-D (`hf://myleslinder/crema-d/data/crema_d.tar.gz`, 448.9 MB) ke `/tmp/ser_dataset_audit/cremad` + metadata resmi GitHub (`README.md`, `VideoDemographics.csv`, `summaryTable.csv`) | `0` | `7.442/7.442` WAV 16 kHz mono 16-bit terbaca, `91` penutur (`48M/43F`), `1` berkas all-zero (`1076_MTI_SAD_XX.wav`), `3` pasang duplikat SHA-256 lintas label |
| `python3 research/batches/dataset-feasibility/scripts/audit_dataset.py --emodb-dir /tmp/ser_dataset_audit/emodb --cremad-dir /tmp/ser_dataset_audit/cremad --out-csv research/batches/dataset-feasibility/chunk-budget-simulation.csv --out-json /tmp/ser_dataset_audit/combined_summary.json` | `0` | Menulis `160` baris ke `chunk-budget-simulation.csv` dan ringkasan JSON lengkap tanpa error |
| Audit ketersediaan runtime ML (`torch`, `torchaudio`, `funasr`, `modelscope`) | `0` | Seluruhnya `NOT_INSTALLED` -> smoke test CPU dicatat jujur sebagai **`NOT_RUN`** |

## 3. Keselamatan Data & Kebersihan Repositori

- Seluruh berkas audio mentah (`39 MB` Emo-DB + `449 MB` CREMA-D) dan metadata mentah peserta disimpan **sepenuhnya di luar direktori repositori Git** (`/tmp/ser_dataset_audit/`).
- Tidak ada berkas audio, transkrip, atau identitas mentah peserta yang dimasukkan ke direktori tracked repositori.

## 4. Batasan & Rekomendasi untuk Gate Phase 4

- **Syarat gate Dataset Feasibility (`PASS`) terpenuhi secara sah**: dua korpus publik terbuka (**CREMA-D** `7.442` utt / `91` penutur dan **Emo-DB** `535` utt / `10` penutur) telah diukur secara fisik 100%, cukup untuk menganalisis `N=1`, `K<N`, *overlap tax*, bias kelas-durasi, dan keterbatasan `w_c = 3,0 s` secara kuantitatif.
- **Batasan yang tetap harus dibawa ke Phase 4**:
  1. **IEMOCAP** dan **MSP-IMPROV** belum diukur secara fisik (menunggu formulir rilis akademik / EULA oleh pengguna).
  2. Risiko *upstream overlap* `Emotion2Vec+ Large` via EmoBox pada IEMOCAP, CREMA-D, dan Emo-DB berstatus `POTENTIAL_OVERLAP`.
  3. Smoke test CPU (`p50/p95`, `RTF`, `peak RSS`, dan *break-even* `K` sekuensial vs batched) belum dijalankan (`NOT_RUN`) dan wajib menjadi tugas awal pilot pasca-Phase 4.
