# Completion Report: Phase 6 MIL Pilot Experiment (Development-Only)

- **Tanggal**: `2026-12-11`
- **Git Baseline**: `4b389cfacc6c2eded84a8e68ed6e95608130eef4` (`main`, tanpa commit/push/deploy/reset otomatis)
- **Proposal Status**: `latex/proposal/` tetap **`inactive`** (tidak tersentuh; nol klaim hasil pada naskah proposal)
- **Holdout Status**: **TERKUNCI KERAS** (CREMA-D fold 3–4 dan 2 penutur Emo-DB tidak pernah dibuka; `0` pelanggaran `HoldoutAccessError`)
- **Publication Readiness (Terpisah)**: **`NOT_READY`** (tidak berubah dari Phase 4B/5B; nol bobot model, nol audio mentah, nol cache `.npz`, nol PDF baru, dan nol path/IP privat masuk ke Git)

---

## 1. Ringkasan Gate Verdicts Phase 6

| Gate | Verdict | Ringkasan Bukti |
| :--- | :---: | :--- |
| **P1 (Checkpoint & 4 GB CPU Memory)** | **`PASS_ON_PROXY`** *(shared VPS Phase 5B `PARTIAL`; VPS Phase 6 `NOT_RUN`)* | `2,621 / 2,621` inferensi online tanpa cache lulus di `2 vCPU / 4.0 GB decimal / 0 swap`: `0` OOM, `0.0 MiB` swap, `3,267.8 MiB` cgroup HWM peak, `964.4 MiB` warm RSS, `10`-key allowlist exact, `min_input = 400` sampel terverifikasi. |
| **P2-full (Uncached End-to-End CPU Speedup)** | **`PASS_SPEEDUP_ON_MULTI_CHUNK_PROXY_WITH_B3_AND_QUALITY_CAVEAT`** | `B5` (`feat 5.2 ms + sel 0.38 ms`) lebih cepat dari `B0` pada multi-chunk (`+86.7 ms` / `1.19x` CREMA-D; `+187.1 ms` / `1.43x` Emo-DB; `1.78x–2.10x` pada *synthetic* `5–12 s`), `100%` paritas prediksi online vs offline (`60/60`), `0` pelanggaran `backbone_items == K`. **Caveat**: `N = 1` negatif (`-60.4 ms`), `B3` (RMS) lebih cepat secara berpasangan (`18.6–28.8 ms`), dan disertai penurunan kualitas besar vs `B0`. |
| **P3 (Cross-Backbone Ranking Transfer)** | **`FAIL_VS_B3_RMS_BASELINE`** | `B5` mengungguli `B5_bottom` (`+14.5` / `+8.3` pp), `B2` (`+7.4` / `+5.2` pp), dan `B_uniform` (`+10.6` / `+9.9` pp), namun **identik dengan `B3` (RMS)** di CREMA-D (`+0.0006 [-0.0044, +0.0059]`, exact match `84.9%–86.9%`) dan **kalah dari `B3`** di Emo-DB pada semua budget/jendela (`-2.1` pp `r=0.50`, `-5.7` pp `r=0.25`, `-0.9` pp `r=0.75`, `-1.6` pp `w=1.5 s`), serta menjatuhkan recall kelas energi rendah (`SAD` `0.526`). |
| **P4 (Soft-to-Hard Gap & Context-Loss)** | **`FAIL_DOMINATED_BY_CHUNKING_CONTEXT_LOSS`** | `B0 -> B1` chunking context-loss mendominasi (`-15.1` pp / `80.7%` loss CREMA-D; `-7.3` pp / `55.3%` loss Emo-DB pada `w_c = 1.0 s`). Pelebaran `w_c = 1.5 s` memangkas `B0 -> B1` Emo-DB menjadi `-3.9` pp (`B5 = 0.8876`), tetapi `eligible_1_lt_K_lt_N` menyusut ke `32.6%` dan `B5` tetap kalah dari `B3` (`0.9036`). |
| **Next Research Action** | **`OPTIONS_B_OR_C_REQUIRED_AFTER_OPTION_A_PILOT`** | **Opsi A standar = `NO-GO`** untuk lanjut ke holdout. Diperlukan keputusan pengguna & pembimbing antara **Opsi B** (*teacher-aligned distillation* + *context-preserving/stitched audio* pada pilot dev tambahan) atau **Opsi C** (studi empiris-diagnostik dengan revisi judul). |

---

## 2. Daftar Eksekusi, Uji Otomatis, dan Verifikasi

| Tahap | Perintah / Cakupan | Status / Hasil |
| :--- | :--- | :--- |
| Phase 4B math tests | `python3 research/batches/design-alignment/scripts/test_bag_budget.py` | **PASS** (`25/25`) |
| Phase 5B + Phase 6 unit & acceptance tests | `docker run ... unittest discover` (`technical-smoke-test/tests` + `mil-pilot/tests`) | **PASS** (`10/10` + `36/36` = `46/46`; total **`71/71`** termasuk Phase 4B) |
| Phase 6A preflight & split lock | `cli.py preflight` (audit mirror CREMA-D vs official LFS pointers + Emo-DB + split lock seed `20261211`) | **PASS** (`4,491/4,491` dev CREMA-D 100% SHA-256 match, `0` speaker intersection, `0` holdout opened) |
| Phase 6B backbone probe | `probe_backbone.py` (`1..16,000` sampel + exact state_dict diff) | **PASS** (`min_input = 400` sampel, `10` allowlisted decoder keys, `0` unexpected) |
| Phase 6D offline cache | `cli.py cache` (`Emo-DB`: `b0`, `w=1.0`, `w=1.5`; `CREMA-D`: `b0`, `w=1.0`) | **PASS** (privat di `$MIL_PILOT_PRIVATE_DIR/cache/`, `5` stream, `0` masuk Git) |
| Phase 6D Stage D0 sanity | `cli.py d0` (`18` utt, cache vs fresh, `K = 5` batch parity, `N = 1`, `1-sample tail`, real MIL train) | **PASS** (`d0_pass = true`, `max_abs_diff = 1.29e-5`) |
| Phase 6D Stage D1 & D2 quality | `9` run (`CREMA-D` `w=1.0` `r ∈ {0.25, 0.50, 0.75, 1.00}`; `Emo-DB` `w=1.0` `r ∈ {0.25, 0.50, 0.75, 1.00}` + `w=1.5` `r=0.50`) | **PASS** (`1,624` baris `quality-summary.csv`, `186` kontras berpasangan, `0.0000` exact parity pada kontrol `r = 1.00`) |
| Phase 6E uncached CPU benchmark | `cli.py cpu` (`--cpus=2 --memory=4000000000b --memory-swap=4000000000b`, `/private/models:ro` tanpa mount cache) | **PASS** (`2,621/2,621 ok`, `0` OOM, `0.0 MiB` swap, `1,586.5 s`, `100%` online-vs-offline prediction match) |
| Aggregation & manifests | `cli.py summarize` + `write_manifests.py` | **PASS** (`7` tabel kualitas gabungan, `67` baris `metrics-summary.csv`, `cache-manifest.json`, `run-manifest.json`) |
| Strict citation & corpus verifier | `verify_citations.py --strict` | Diverifikasi akhir fase (lihat bagian verifikasi) |

---

## 3. Artefak yang Dibuat & Diperbarui

- **Dibuat di `research/batches/mil-pilot/`**:
  - Konfigurasi & manifest: `README.md`, `requirements.txt`, `pilot-config.json`, `backbone-probe.json`, `split-lock.json`, `split-manifest.csv`, `d0-sanity.json`, `environment.json`, `cpu-bench-meta.json`, `cache-manifest.json`, `run-manifest.json`.
  - Kode modular & uji: `scripts/{backbone,cache_build,chunk_selectors,cli,common,cpu_bench,dataio,geometry,heads,metrics,mil_model,model_store,online_pipeline,preflight,probe_backbone,quality_run,sanity_d0,summarize,write_manifests}.py`, `tests/{helpers,test_geometry_selectors,test_pipeline_and_timing,test_split_guard}.py`, `notebooks/colab_mil_pilot.ipynb`.
  - Hasil teragregasi & per-run: `quality-summary.csv`, `quality-by-class.csv`, `quality-by-stratum.csv`, `selection-diagnostics.csv`, `training-summary.csv`, `paired-contrasts.csv`, `confusion-pooled.csv`, `metrics-raw.csv`, `metrics-summary.csv`, dan `results/{d1_cremad_w1_r0.5, d1_emodb_w1_r0.5, d2_cremad_w1_r0.25, d2_cremad_w1_r0.75, d2_cremad_w1_r1, d2_emodb_w1_r0.25, d2_emodb_w1_r0.75, d2_emodb_w1_r1, d2_emodb_w1.5_r0.5}/`.
  - Laporan analisis & keputusan: `preflight-report.md`, `dataset-split-report.md`, `decision-log.md`, `cpu-efficiency-report.md`, `quality-and-diagnostics-report.md`, `gate-evaluation-and-decision-memo.md`, `completion-report.md`.
- **Diperbarui secara non-destruktif**: `research/research-status.md`, `research/change-log.md`, `research/README.md`.
- **Tidak disentuh**: seluruh PDF di `articles/proposal/`, `research/synthesis/evidence-matrix.md`, `latex/proposal/` (`inactive`), `web/`, `revisions/`, dan VPS produksi/EVA.
