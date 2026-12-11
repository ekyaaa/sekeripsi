# Phase 6 — MIL Pilot Experiment (Development-Only)

Direktori ini memuat kode modular, uji otomatis, konfigurasi ter-pin, laporan preflight/split, hasil kualitas development-only (`B0..B7, B_uniform`), hasil benchmark CPU end-to-end tanpa cache (`P2-full`), dan laporan gate (`P1, P2-full, P3, P4`) untuk **Phase 6 MIL Pilot**.

> **Status & Batas Klaim**: seluruh eksperimen pada direktori ini bersifat **development-only** (holdout CREMA-D fold 3–4 dan 2 penutur Emo-DB terkunci keras). Tidak ada hasil konfirmatori, tidak ada persetujuan pembimbing otomatis, dan `latex/proposal/` tetap `inactive`.

---

## 1. Prasyarat & Cache Privat (Di Luar Git)

Jangan pernah menaruh `model.pt`, berkas `.wav`, embedding cache `.npz`, bobot selector `.pt`, virtualenv, atau path home/IP privat ke dalam repositori Git.

Siapkan direktori privat di luar repo (`MIL_PILOT_PRIVATE_DIR`, mis. `$HOME/ser-pilot-private`):
1. **Docker image Phase 5B** (`ser-smoke-5b:latest`, Python 3.11 + `requirements.txt`):
   ```bash
   docker build -t ser-smoke-5b:latest research/batches/technical-smoke-test/docker/
   ```
2. **Checkpoint ter-pin** (`emotion2vec/emotion2vec_plus_large`, HF rev `6c303ba987b86b93193de93e34bb2b077a6bedc4`, `model.pt` SHA-256 `be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4`) disimpan di `$CKPT_DIR`.
3. **Dataset lokal legal** disimpan di `$DATASET_DIR/{cremad,emodb}` (opsional `$DATASET_DIR/cremad_official` untuk verifikasi LFS pointer CREMA-D).

---

## 2. Perintah Eksekusi Reprodusibel (Single CLI Entrypoint)

Jalankan seluruh perintah dari root repositori `sekeripsi`.

### 2.1 Bantuan CLI & Uji Penerimaan Otomatis

```bash
# Phase 4B math contract tests (host Python)
python3 research/batches/design-alignment/scripts/test_bag_budget.py

# Phase 5B harness tests + Phase 6 unit & acceptance tests (Docker, read-only repo mount)
docker run --rm --cpus=2 --memory=4000000000b --memory-swap=4000000000b \
  -v "$PWD:/workspace:ro" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  ser-smoke-5b:latest bash -c "\
    python3 /workspace/research/batches/mil-pilot/scripts/cli.py --help && \
    python3 -m unittest discover -s /workspace/research/batches/technical-smoke-test/tests -v && \
    python3 -m unittest discover -s /workspace/research/batches/mil-pilot/tests -v"
```

### 2.2 Phase 6A — Preflight, Provenance, dan Split Lock

```bash
docker run --rm --cpus=2 --memory=3g \
  -v "$PWD:/workspace:rw" \
  -v "$DATASET_DIR:/data:ro" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  -e MIL_PILOT_GIT_HEAD="$(git rev-parse HEAD)" \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/cli.py preflight \
    --dataset-dir /data \
    --cremad-official-dir /data/cremad_official
```

### 2.3 Phase 6B — Probe Minimum Input Backbone & Allowlist

```bash
docker run --rm --cpus=2 --memory=6g \
  -v "$PWD:/workspace:rw" \
  -v "$CKPT_DIR:/ckpt:ro" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/probe_backbone.py \
    --checkpoint-dir /ckpt \
    --out /workspace/research/batches/mil-pilot/backbone-probe.json
```

### 2.4 Phase 6D — Jalur Kualitas Offline (Cache -> D0 Sanity -> D1 Minimum -> D2 Terbatas)

```bash
# 1. Ekstraksi cache embedding & fitur (resume-safe, privat di $MIL_PILOT_PRIVATE_DIR/cache/)
docker run --rm --cpus=6 --memory=7g \
  -v "$PWD:/workspace:rw" \
  -v "$DATASET_DIR:/data:ro" \
  -v "$MIL_PILOT_PRIVATE_DIR:/private:rw" \
  -v "$CKPT_DIR:/ckpt:ro" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  -e MIL_PILOT_PRIVATE_DIR=/private \
  -e MIL_PILOT_GIT_HEAD="$(git rev-parse HEAD)" \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/cli.py cache \
    --checkpoint-dir /ckpt --dataset-dir /data --datasets Emo-DB CREMA-D --w-c 1.0 --threads 6

# 2. Stage D0 sanity nyata (cache vs fresh sequential, N=1, 1-sample tail, real MIL training)
docker run --rm --cpus=2 --memory=4g \
  -v "$PWD:/workspace:rw" \
  -v "$DATASET_DIR:/data:ro" \
  -v "$MIL_PILOT_PRIVATE_DIR:/private:rw" \
  -v "$CKPT_DIR:/ckpt:ro" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  -e MIL_PILOT_PRIVATE_DIR=/private \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/cli.py d0 \
    --checkpoint-dir /ckpt --dataset-dir /data --threads 2

# 3. Stage D1 minimum pilot (w=1.0 s, ov=0%, r=0.50) + Stage D2 (r=0.25, 0.75, 1.00; opsional w=1.5 s)
docker run --rm --cpus=2 --memory=4g \
  -v "$PWD:/workspace:rw" \
  -v "$DATASET_DIR:/data:ro" \
  -v "$MIL_PILOT_PRIVATE_DIR:/private:rw" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  -e MIL_PILOT_PRIVATE_DIR=/private \
  -e MIL_PILOT_GIT_HEAD="$(git rev-parse HEAD)" \
  ser-smoke-5b:latest bash -c "\
    python3 /workspace/research/batches/mil-pilot/scripts/cli.py quality --dataset-dir /data --datasets Emo-DB CREMA-D --w-c 1.0 --r 0.5 --threads 2 --tag d1 && \
    python3 /workspace/research/batches/mil-pilot/scripts/cli.py quality --dataset-dir /data --datasets Emo-DB CREMA-D --w-c 1.0 --r 0.25 0.75 1.0 --threads 2 --tag d2"
```

### 2.5 Phase 6E — Benchmark CPU End-to-End Tanpa Cache (`HARD_LIMITED_CONTAINER_PROXY`)

```bash
docker run --rm \
  --cpus=2 \
  --memory=4000000000b \
  --memory-swap=4000000000b \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 \
  -e OPENBLAS_NUM_THREADS=2 -e NUMEXPR_NUM_THREADS=2 \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  -e MIL_PILOT_PRIVATE_DIR=/private \
  -e MIL_PILOT_GIT_HEAD="$(git rev-parse HEAD)" \
  -v "$PWD:/workspace:rw" \
  -v "$DATASET_DIR:/data:ro" \
  -v "$MIL_PILOT_PRIVATE_DIR:/private:rw" \
  -v "$CKPT_DIR:/ckpt:ro" \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/cli.py cpu \
    --checkpoint-dir /ckpt \
    --dataset-dir /data \
    --cremad-model-run d1_cremad_w1_r0.5 \
    --emodb-model-run d1_emodb_w1_r0.5 \
    --selector-seed 17 --w-c 1.0 --r 0.5 \
    --cremad-n 30 --emodb-n 30 --warmup 2 --repetitions 5 \
    --threads 2 --interop-threads 1 \
    --environment-id local_cgrp_2vcpu_4gb
```

### 2.6 Ringkasan Agregat

```bash
docker run --rm --cpus=2 --memory=2g \
  -v "$PWD:/workspace:rw" \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e PYTHONPATH=/workspace/research/batches/mil-pilot/scripts \
  ser-smoke-5b:latest \
  python3 /workspace/research/batches/mil-pilot/scripts/cli.py summarize
```

---

## 3. Runner Google Colab (Opsional untuk Kualitas Offline)

Lihat `notebooks/colab_mil_pilot.ipynb`. Transfer hanya berkas kode dan konfigurasi (jangan pernah menyertakan `articles/proposal/`, secret, atau data mentah):
```bash
tar -czf /tmp/mil_pilot_code_only.tar.gz \
  research/batches/mil-pilot/ \
  research/batches/design-alignment/scripts/bag_budget.py \
  research/batches/design-alignment/crema-d-exclusion-manifest.csv \
  research/batches/technical-smoke-test/scripts/backbone_runner.py \
  research/batches/technical-smoke-test/scripts/features.py
```
