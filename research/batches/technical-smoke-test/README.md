# Phase 5B: Emotion2Vec+ Large Technical Smoke Test & CPU Feasibility

Direktori ini menyimpan harness benchmark reprodusibel, uji unit, audit checkpoint aktual, profil lingkungan, data mentah per repetisi, dan laporan kelayakan CPU untuk **Phase 5B** (Gate **P1** dan **P2-technical**) pada repositori `sekeripsi`.

Phase 5B **tidak** melatih selector MIL (`B5`), tidak mengukur akurasi SER sebagai klaim keberhasilan, dan tidak mengeksekusi eksperimen konfirmatori (Gate `P2-full`, `P3`, dan `P4` tetap `PENDING_PHASE_6`). Seluruh subset `P-K-det`, `P-K-full`, dan `P-K-tail` hanyalah *deterministic proxy* untuk memprofilkan biaya komputasi CPU sebelum selector MIL dilatih.

---

## 1. Struktur Berkas

```text
research/batches/technical-smoke-test/
├── README.md                  # Panduan reproduksi & batasan
├── docker/
│   ├── Dockerfile             # Image CPU-only Python 3.11 + PyTorch + FunASR
│   └── requirements.txt       # Versi paket ter-pin yang benar-benar terverifikasi
├── scripts/
│   ├── env_probe.py           # Fingerprint lingkungan, deteksi cgroup v2/v1, ResourceSampler
│   ├── workload_builder.py    # Generator sintetis deterministik + selector dev-only CREMA-D/Emo-DB
│   ├── features.py            # Ekstraktor fitur akustik ringan kandidat (MFCC+F0+RMS+ZCR, non-GeMAPS)
│   ├── audit_checkpoint.py    # Verifikasi SHA-256, inspeksi model.pt weights_only=True, audit FunASR
│   ├── backbone_runner.py     # Loader aman weights_only=True, spy counter, kebijakan sekuensial vs batch
│   ├── run_benchmark.py       # Entrypoint CLI benchmark utama
│   └── summarize_results.py   # Agregasi metrics-raw.csv -> metrics-summary.csv & analisis headroom
├── tests/
│   └── test_harness.py        # Uji unit logika harness (bukan bukti kelayakan model nyata)
├── environment.json           # Fingerprint terukur untuk seluruh lingkungan uji
├── environment.md             # Ringkasan spesifikasi lingkungan & perbandingan limit
├── checkpoint-audit.md        # Hasil audit aktual checkpoint pinned HF commit 6c303ba9
├── workload-manifest.json     # Manifest teranonimisasi lengkap dengan SHA-256
├── workload-manifest.md       # Ringkasan workload sintetis & development-only real speech
├── benchmark-config.json      # Konfigurasi uji, batas timing, kebijakan batch, & parameter fitur
├── metrics-raw.csv            # Seluruh repetisi mentah (termasuk cold_first_forward & edge cases)
├── metrics-summary.csv        # Agregasi p50/p95, speedup vs B0/B1, dan headroom proxy
├── cpu-feasibility-report.md  # Analisis kelayakan RAM, latency, break-even, & rekomendasi Phase 6
└── completion-report.md       # Ringkasan eksekusi, exit code, uji unit, scope, & verdict Gate 5B
```

---

## 2. Prasyarat & Cache Privat (Di Luar Git)

Jangan pernah meletakkan `model.pt`, audio `.wav`, virtualenv, atau kredensial di dalam repositori Git.

1. **Bangun image Docker terisolasi**:
   ```bash
   docker build -t ser-smoke-5b:latest research/batches/technical-smoke-test/docker/
   ```

2. **Unduh checkpoint resmi ter-pin ke cache privat di luar repo** (`emotion2vec/emotion2vec_plus_large`, commit `6c303ba987b86b93193de93e34bb2b077a6bedc4`):
   - Pastikan lisensi `FunASR Model Open Source License Agreement v1.1` dipatuhi dan tidak melewati akses berbayar/gated.
   - Verifikasi SHA-256 `model.pt` wajib cocok dengan LFS OID:
     `be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4`.

3. **Dataset real speech development-only (opsional, di luar repo)**:
   - Letakkan salinan legal lokal CREMA-D dan Emo-DB pada direktori privat di luar repo (mis. `$DATASET_CACHE_DIR/{cremad,emodb}`).
   - Harness secara otomatis menerapkan manifest eksklusi 7 berkas CREMA-D (`research/batches/design-alignment/crema-d-exclusion-manifest.csv`) serta mengunci fold/penutur *holdout* sesuai `pilot-contract.md` Sec. 7 (`seed=20261211`).

---

## 3. Menjalankan Uji Unit & Audit

1. **Uji unit Phase 4B (kontrak matematis `bag_budget.py`) dan Phase 5B (harness)**:
   ```bash
   python3 research/batches/design-alignment/scripts/test_bag_budget.py

   docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b \
     -v "$PWD:/workspace:ro" \
     ser-smoke-5b:latest \
     python3 -m unittest discover -s /workspace/research/batches/technical-smoke-test/tests -v
   ```

2. **Audit checkpoint aktual (Gate P1 Bagian A)**:
   Catatan: audit `stock AutoModel` memerlukan container diagnostik `8g` untuk mengukur puncak lonjakan `4.65 GiB` milik `copy.deepcopy` FunASR tanpa langsung terkena OOM kill (`exit 137`).
   ```bash
   docker run --rm --cpus=2 --memory=8g --memory-swap=8g \
     -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 \
     -v "$PWD:/workspace:rw" \
     -v "$CKPT_CACHE_DIR:/ckpt:ro" \
     ser-smoke-5b:latest \
     python3 /workspace/research/batches/technical-smoke-test/scripts/audit_checkpoint.py \
       --checkpoint-dir /ckpt --threads 2 --interop-threads 1 \
       --output-json /tmp/checkpoint-audit-data.json
   ```

---

## 4. Menjalankan Benchmark CPU

### A. Proxy Container Terbatas Keras (`HARD_LIMITED_CONTAINER_PROXY`: `2 vCPU / 4.0 GB decimal / 0 swap`)

```bash
docker run --rm \
  --cpus=2 \
  --memory=4000000000b \
  --memory-swap=4000000000b \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 \
  -e OPENBLAS_NUM_THREADS=2 -e NUMEXPR_NUM_THREADS=2 \
  -v "$PWD:/workspace:rw" \
  -v "$CKPT_CACHE_DIR:/ckpt:ro" \
  -v "$DATASET_CACHE_DIR:/datasets:ro" \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/technical-smoke-test/scripts/run_benchmark.py \
    --checkpoint-dir /ckpt \
    --output-dir /workspace/research/batches/technical-smoke-test/raw_artifacts \
    --environment-id local_cgrp_2vcpu_4gb \
    --memory-definition "4GB_DECIMAL_4000000000B" \
    --cremad-dir /datasets/cremad \
    --emodb-dir /datasets/emodb \
    --threads 2 --interop-threads 1 --seed 20261211 \
    --warmup 2 --repetitions 5 --synthetic-per-dur 2 \
    --cremad-n 12 --emodb-n 10 --timeout-s 180
```

### B. Target VPS 2 vCPU / 4 GB (`ACTUAL_TARGET_VPS`)

Jalankan hanya pada VPS eksperimen yang telah diizinkan, menggunakan `--oom-score-adj=900` dan batas container aman agar tidak mengganggu layanan aktif:

```bash
docker run --rm \
  --cpus=2 \
  --memory=3200000000b \
  --memory-swap=5200000000b \
  --oom-score-adj=900 \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 \
  -e OPENBLAS_NUM_THREADS=2 -e NUMEXPR_NUM_THREADS=2 \
  -v /tmp/ser_smoke_5b/work:/workspace:rw \
  -v /tmp/ser_smoke_5b/hf_checkpoint:/ckpt:ro \
  -v /tmp/ser_smoke_5b/out:/out:rw \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/technical-smoke-test/scripts/run_benchmark.py \
    --checkpoint-dir /ckpt \
    --output-dir /out \
    --environment-id vps_2vcpu_4gb \
    --is-target-vps \
    --threads 2 --interop-threads 1 --seed 20261211 \
    --warmup 2 --repetitions 5 --skip-real-audio --compact-vps-suite --timeout-s 180
```

### C. Agregasi Ringkasan

```bash
python3 research/batches/technical-smoke-test/scripts/summarize_results.py \
  --raw-csvs research/batches/technical-smoke-test/raw_artifacts/metrics-raw-*.csv \
  --feature-csvs research/batches/technical-smoke-test/raw_artifacts/feature-profile-*.csv \
  --out-merged-raw research/batches/technical-smoke-test/metrics-raw.csv \
  --out-summary-csv research/batches/technical-smoke-test/metrics-summary.csv \
  --out-analysis-json /tmp/phase5b_analysis.json
```

---

## 5. Batasan Penting

1. `mil_selector_ms` selalu berstatus `NOT_MEASURED` pada Phase 5B; headroom yang dilaporkan adalah batas atas proxy sebelum inferensi MLP/MIL terlatih diukur pada Phase 6.
2. Pengujian batching campuran dengan *zero-padding* terbukti menimbulkan drift `0.1538` pada item pendek akibat konvolusi lokal dan posisional FunASR; oleh karena itu kebijakan batching tervalidasi dibatasi pada `BATCHING_SAME_LENGTH_BUCKET_ONLY` (ekuivalen `< 6e-7`).
3. Uji pada `ACTUAL_TARGET_VPS` dilakukan berdampingan dengan stack kontainer aktif (baseline host ~`1.61 GiB` terpakai), sehingga puncak load menggunakan sebagian ruang swap sementara; hal ini dicatat eksplisit pada `environment.md` dan `cpu-feasibility-report.md`.
