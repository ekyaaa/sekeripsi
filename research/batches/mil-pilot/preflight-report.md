# Phase 6A Preflight Report (Development-Only Pilot)

- **Tanggal**: `2026-12-11`
- **Git Baseline**: `4b389cfacc6c2eded84a8e68ed6e95608130eef4` (`add VPS benchmarking reports`, `main`, tidak ada checkout/reset otomatis)
- **Proposal Status**: `latex/proposal/` tetap `inactive` (tidak tersentuh)
- **Publication Readiness (Terpisah)**: `PUBLICATION_NOT_READY` (15 PDF `LOCAL_ONLY` masih tracked dari riwayat awal; tidak ditambah/diubah pada fase ini)

---

## 1. Kondisi Awal & Rekonsiliasi Artefak Historis (Errata/Pointer)

Artefak historis tidak dimodifikasi secara destruktif; konflik yang masih tertulis pada dokumen lama direkonsiliasi di sini terhadap bukti Phase 5B dan probe Phase 6:

| Klaim Historis (Dokumen Lama) | Bukti Aktual Terverifikasi (Phase 5B & Phase 6) | Lokasi Sumber Terverifikasi |
| :--- | :--- | :--- |
| `NOT_RUN` pada smoke test / `UNKNOWN` pada dukungan padding mask (`pilot-contract.md` Sec. 3 & 8, `decision-register.md` Sec. 2) | **Selesai pada Phase 5B**: `BATCHING_SAME_LENGTH_BUCKET_ONLY` terverifikasi (`max_abs_diff <= 6e-7` pada same-length; mixed-length padded drift `0.153804` akibat Conv1D bleed) | `research/batches/technical-smoke-test/checkpoint-audit.md` |
| README HF menyebut `~300M` parameter (`checkpoint-audit` awal Phase 5A) | **Aktual**: `162,140,185` parameter tersimpan (`185` tensor FP32, `618.52 MiB`, `4` prenet + `8` main Transformer blocks); `164,048,921` saat diinstansiasi FunASR karena `10` key decoder tak terpakai (`1,908,736` params) | `research/batches/technical-smoke-test/checkpoint-audit.md` & `research/batches/mil-pilot/backbone-probe.json` |
| Gate P1–P4 seluruhnya belum dijalankan | P1 **`PASS_ON_PROXY`** (`4.0 GB decimal` zero-swap dengan safe `weights_only=True` loader; stock `AutoModel` OOM `exit 137`; shared VPS `PARTIAL` karena load-time swap); P2-technical **`HEADROOM_OBSERVED_VS_B0`**; P2-full, P3, P4 dievaluasi di Phase 6 | `research/batches/technical-smoke-test/completion-report.md` |
| `summarize_results.py` Phase 5B memetakan profil fitur memakai kunci `(environment, sample, chunk_s)` tanpa `overlap` | **Errata Phase 6**: seluruh timing Phase 6 diukur langsung end-to-end tanpa lookup eksternal; fungsi `feature_profile_key()` di `scripts/summarize.py` memakai kunci komposit penuh `(environment_id, workload_kind, sample_id, w_c, overlap, r, feature_cfg_hash, batch_policy)` dengan uji regresi otomatis | `research/batches/mil-pilot/scripts/summarize.py` & `tests/test_pipeline_and_timing.py` |
| Tail 1 sampel dianggap dapat langsung masuk backbone (`bag_budget.py` mempertahankan tail 1 sampel) | **Probe nyata Phase 6 (`backbone-probe.json`)**: CNN `AudioEncoder` gagal (`RuntimeError: Kernel size can't be greater than actual input size`) untuk panjang `1..399` sampel dan lolos finite mulai **`400` sampel (`25 ms`)**. Kebijakan seragam `PROPOSED`: right zero-pad lokal khusus chunk `< 400` sampel ke tepat `400` sampel untuk seluruh jalur (B1–B7) sambil mencatat `valid_len` dan `proc_len` secara terpisah | `research/batches/mil-pilot/backbone-probe.json` & `scripts/geometry.py` |

---

## 2. Audit Lingkungan, Toolchain, dan Checkpoint

- **Host CPU**: `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz` (`8` logical CPUs, tanpa GPU NVIDIA / `CUDA unavailable`).
- **RAM Host**: `15 GiB` RAM + swap; ruang disk bebas `~83 GiB`.
- **Container Runtime**: Docker tersedia dengan image Phase 5B terverifikasi `ser-smoke-5b:latest` (`Python 3.11`, `torch 2.5.1+cpu`, `torchaudio 2.5.1+cpu`, `funasr 1.2.6`, `numpy 1.26.4`, `scipy 1.15.2`, `soundfile 0.13.1`, `psutil 7.0.0`, `pyyaml 6.0.2`).
- **Checkpoint Lokal Privat (Di Luar Git)**: `emotion2vec/emotion2vec_plus_large` rev `6c303ba987b86b93193de93e34bb2b077a6bedc4`.
  - `model.pt`: `1,945,790,254` B, SHA-256 `be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4` (cocok exact).
  - `config.yaml`: SHA-256 `f4fa0eb82cc78bfebb43c56d68791afb01788085a18897d20999af7bc45d51d3` (cocok exact).
  - `tokens.txt`: SHA-256 `866121e470057b847d7a50e9923509141fb2924392f53385a186482a1ec0fb7f` (cocok exact).
  - **Fail-closed `load_state_dict(strict=False)` allowlist** (diturunkan langsung dari `probe_backbone.py`, tepat 10 kunci decoder tak terpakai, `0` unexpected keys):
    `modality_encoders.AUDIO.decoder.blocks.{0,1,2,3}.0.{weight,bias}` + `modality_encoders.AUDIO.decoder.proj.{weight,bias}`.
- **Korpus Literatur Terverifikasi**: 49/49 PDF lengkap (`verify_citations.py --strict` akan diverifikasi pada akhir fase).

---

## 3. Audit Provenance Dataset & Blocker

| Dataset | Sumber Lokal Privat (Di Luar Git) | Status Provenance | Catatan & Blocker |
| :--- | :--- | :---: | :--- |
| **CREMA-D** | Mirror HF `myleslinder/crema-d` (`data/crema_d.tar.gz`, `7,442` WAV, ODbL v1.0) diaudit terhadap repo resmi `CheyneyComputerScience/CREMA-D` (Git LFS pointers `7,442` WAV + `processedResults/summaryTable.csv`) | **`OFFICIAL_EQUIVALENT_ON_DEV_BY_SHA256_AND_ALL_BY_SIZE`** *(dengan 1 alias nama berkas)* | `4,491/4,491` berkas dev cocok **100% SHA-256** terhadap LFS OID resmi; `7,442/7,442` cocok exact ukuran byte; ditemukan 1 perbedaan nama berkas pada holdout fold 3 (`1040_ITH_SAD_X.wav` pada mirror vs `1040_ITH_SAD_XX.wav` pada resmi, ukuran byte identik `87,598` B; isi holdout **tidak dibuka** sehingga SHA-256 holdout sengaja `NOT_CHECKED`). 7 berkas manifest eksklusi diterapkan (`7,442 - 7 = 7,435`). |
| **Emo-DB** | Distribusi resmi TU Berlin `emodb.bilderbar.info/download/download.zip` (`535` WAV, 10 penutur) | **`OFFICIAL_SOURCE_DOWNLOAD`** | Seluruh 429 berkas dev diverifikasi 16 kHz mono 16-bit PCM non-silent; 106 berkas holdout (2 penutur) tidak dibuka. |
| **IEMOCAP** | Tidak tersedia (berlisensi akademik terbatas) | `METADATA_ONLY_RESTRICTED` | Tidak memblokir pilot; pengguna dapat mengajukan akses USC SAIL secara paralel (lihat `dataset-split-report.md`). |
| **MSP-IMPROV** | Tidak tersedia (berlisensi akademik terbatas) | `METADATA_ONLY_RESTRICTED` | Tidak memblokir pilot; pengguna dapat mengajukan akses UT Dallas MSP Lab secara paralel. |
| **Target VPS Produksi** | Belum ada otorisasi Phase 6 terpisah | **`NOT_RUN`** | Sesuai mandat, benchmark CPU Phase 6E dijalankan pada `HARD_LIMITED_CONTAINER_PROXY` (`2 vCPU / 4,000,000,000 B / 0 swap`) tanpa menyentuh VPS/EVA. |
