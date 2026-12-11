# Phase 6E CPU Efficiency & Gate P2-full Report (Uncached End-to-End)

- **Run ID**: `cpu_local_cgrp_2vcpu_4gb_w1_r0.5`
- **Lingkungan Uji**: `local_cgrp_2vcpu_4gb` — **`HARD_LIMITED_CONTAINER_PROXY`** (`Docker cgroup v2`, `--cpus=2`, `--memory=4000000000b` = `3,999,997,952 B`, `--memory-swap=4000000000b` -> `0 B` swap, `OMP/MKL/OPENBLAS/NUMEXPR=2`, `torch.set_num_threads(2)`, `torch.set_num_interop_threads(1)`, FP32, concurrency `1`)
- **Host Fisik**: `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz` (`x86_64`, AVX2/AVX-512/VNNI, tanpa GPU)
- **Status Target VPS Aktual**: **`NOT_RUN`** (tidak ada otorisasi terpisah Phase 6 untuk menyentuh host VPS produksi/EVA; seluruh angka di dokumen ini berlaku hanya untuk `HARD_LIMITED_CONTAINER_PROXY` dan tidak boleh disamakan dengan VPS Broadwell bersama).
- **Integritas Tanpa Cache**: `quality_path_cache_flag = NO_CACHE` pada seluruh `2,621` baris; kontainer hanya me-mount `/private/models:ro` (folder cache `.npz` tidak di-mount ke dalam kontainer); `online_pipeline.py` tidak mengimpor `cache_build`.
- **Batas Pengukuran (*Timing Boundary*)**: `waveform ndarray` 16 kHz mono `float32` (sudah terdekode di memori) $\rightarrow$ prediksi kelas; WAV disk I/O dikecualikan secara konsisten untuk seluruh metode (`B0, B1, B2, B3, B4, B5, B7, B_uniform`).
- **Model Terlatih**: selector MIL (`seed = 17`) dan head Mode A (`head0` untuk `B0`, shared `head1` untuk `B1–B7`) dimuat dari fold *outer* yang **tidak melihat** utterance uji selama pelatihan (`d1_cremad_w1_r0.5` dan `d1_emodb_w1_r0.5`).

---

## 1. Memori, Cold Start, Keandalan, dan Invarian Runtime

| Metrik | Nilai Terukur (`local_cgrp_2vcpu_4gb`) | Keterangan |
| :--- | :---: | :--- |
| **Total baris terukur** (`metrics-raw.csv`) | **`2,621`** (`1` cold + `2,620` warm) | `2,400` real dev (`60` utt × `8` kondisi × `5` rep) + `100` ablasi sekuensial + `120` synthetic scaling (`1–12 s`) |
| **Status `ok` / `oom` / `timeout` / `error`** | **`2,621` / `0` / `0` / `0`** | `0.0%` kegagalan; `cgroup_oom_events = 0`, `cgroup_oom_kill_events = 0` |
| **Swap kontainer (`cgroup_swap_peak_mb`)** | **`0.0 MiB`** | `memory_swap_max_bytes = 0` ditegakkan keras oleh cgroup v2 |
| **Cold load `Emotion2Vec+ Large` (safe `weights_only=True`)** | **`11.677 s`** | Sebelum load: RSS `228.41 MiB`, cgroup `299.48 MiB` |
| **Load peak memory (`cgroup_hwm_peak_mb`, cumulative)** | **`3,267.77 MiB`** (`3,426,500,608 B`) | Di bawah batas `3,814.70 MiB` (`4.0 GB decimal`); load peak RSS `2,818.10 MiB` |
| **Warm resident memory (pasca-load & GC)** | RSS **`964.41 MiB`** / cgroup **`1,219.50 MiB`** | Post-benchmark (akhir `26.4` menit): RSS `1,336.52 MiB`, cgroup `1,352.76 MiB` |
| **Cold first forward (`B5`, CREMA-D `1001_IEO_FEA_HI`)** | **`430.41 ms`** | `feat=16.94 ms`, `sel=28.16 ms`, `bb=286.76 ms`, peak RSS `1,047.60 MiB` |
| **Invarian `backbone_items == K`** | **`2,621 / 2,621` (`100%`)** | `0` pelanggaran; backbone tidak pernah melihat chunk di luar subset terpilih |
| **Paritas Prediksi Online (6E, no cache) vs Offline (6D, cached)** | **`100.0%`** (`30/30` CREMA-D, `30/30` Emo-DB) | Exact `y_pred` match untuk `B0, B1, B3, B4, B5, B7, B_uniform`; exact `selected_idx` match `30/30` untuk `B1, B3, B5, B7, B_uniform` *(B4: `30/30` CREMA-D, `27/30` Emo-DB karena seed K-means `17` vs `101`, `y_pred` tetap `30/30`)* |

---

## 2. Latensi End-to-End Nyata pada Real Dev Speech (`w_c = 1.0 s`, `ov = 0%`, `r = 0.50`)

Agregasi mengikuti kontrak Phase 4B/6: **median per utterance** lintas `R = 5` repetisi *interleaved* (`seed = 20261219`) terlebih dahulu, lalu `p50` dan `p95` lintas `30` utterance; `req p95` (*request-level*) dilaporkan pada kolom terpisah. Delta (`Δ`) dan *speedup* dihitung secara **berpasangan per utterance** (`B0 - metode` dan `B1 - metode`; nilai positif = lebih cepat daripada pembanding).

### 2.1 CREMA-D Real Dev (`n = 30` utterance terstratifikasi; `3` `K1_lt_N` + `27` `eligible_1_lt_K_lt_N`)

| Kondisi | Batch Policy | `e2e p50` (ms) | `e2e p95` (ms) | `req p95` (ms) | `feat p50` (ms) | `sel p50` (ms) | `bb p50` (ms) | `RTF p50` | Paired vs `B0` (`Δ p50`, speedup, % lebih cepat) | Paired vs `B1` (`Δ p50`, speedup, % lebih cepat) | Max RSS (MiB) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B0`** | `single_full_utterance` | `587.3` | `798.2` | `916.6` | `0.00` | `0.00` | `587.2` | `0.238` | `0.0 ms` (`1.00x`) | — | `1,214.3` |
| **`B1`** | `same_length_bucket` | `709.4` | `913.5` | `973.8` | `0.00` | `0.00` | `709.2` | `0.281` | `-83.2 ms` (`0.89x`, `6.7%`) | `0.0 ms` (`1.00x`) | `1,203.6` |
| **`B2`** (random) | `same_length_bucket` | `451.8` | `577.8` | `631.0` | `0.00` | `0.05` | `451.5` | `0.171` | `+168.5 ms` (`1.36x`, `93.3%`) | `+262.7 ms` (`1.65x`, `100%`) | `1,203.6` |
| **`B_uniform`** | `same_length_bucket` | `453.5` | `571.4` | `680.7` | `0.00` | `0.01` | `453.3` | `0.186` | `+148.7 ms` (`1.35x`, `100%`) | `+265.5 ms` (`1.61x`, `100%`) | `1,200.8` |
| **`B3`** (RMS) | `same_length_bucket` | **`491.6`** | **`572.3`** | `641.3` | **`0.15`** | **`0.04`** | `491.2` | **`0.190`** | **`+128.7 ms` (`1.26x`, `100%`)** | `+243.4 ms` (`1.48x`, `100%`) | `1,203.6` |
| **`B4`** (K-means) | `same_length_bucket` | `504.4` | `578.9` | `669.7` | `5.12` | `0.30` | `498.3` | `0.195` | `+99.3 ms` (`1.21x`, `93.3%`) | `+250.4 ms` (`1.49x`, `100%`) | `1,203.7` |
| **`B5`** (MIL) | `same_length_bucket` | **`517.1`** | `631.3` | `706.4` | **`5.17`** | **`0.38`** | `505.5` | `0.204` | **`+86.7 ms` (`1.19x`, `90.0%`)** | **`+193.4 ms` (`1.38x`, `96.7%`)** | `1,203.6` |
| **`B7`** (contig.) | `same_length_bucket` | `522.1` | `607.7` | `743.1` | `5.09` | `0.38` | `511.5` | `0.215` | `+81.8 ms` (`1.15x`, `80.0%`) | `+174.8 ms` (`1.34x`, `96.7%`) | `1,203.5` |

### 2.2 Emo-DB Real Dev (`n = 30` utterance terstratifikasi; `8` `K1_lt_N` + `22` `eligible_1_lt_K_lt_N`)

| Kondisi | Batch Policy | `e2e p50` (ms) | `e2e p95` (ms) | `req p95` (ms) | `feat p50` (ms) | `sel p50` (ms) | `bb p50` (ms) | `RTF p50` | Paired vs `B0` (`Δ p50`, speedup, % lebih cepat) | Paired vs `B1` (`Δ p50`, speedup, % lebih cepat) | Max RSS (MiB) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B0`** | `single_full_utterance` | `601.7` | `949.3` | `1,109.1` | `0.00` | `0.00` | `601.5` | `0.239` | `0.0 ms` (`1.00x`) | — | `1,218.1` |
| **`B1`** | `same_length_bucket` | `685.9` | `1,038.8` | `1,118.4` | `0.00` | `0.00` | `685.7` | `0.266` | `-63.7 ms` (`0.92x`, `13.3%`) | `0.0 ms` (`1.00x`) | `1,206.5` |
| **`B_uniform`** | `same_length_bucket` | `449.7` | `584.6` | `680.8` | `0.00` | `0.01` | `449.5` | `0.157` | `+204.2 ms` (`1.59x`, `100%`) | `+254.0 ms` (`1.70x`, `100%`) | `1,203.6` |
| **`B2`** (random) | `same_length_bucket` | `452.8` | `620.3` | `670.5` | `0.00` | `0.05` | `452.5` | `0.152` | `+212.3 ms` (`1.55x`, `100%`) | `+273.8 ms` (`1.75x`, `100%`) | `1,203.7` |
| **`B3`** (RMS) | `same_length_bucket` | **`462.1`** | `638.8` | `691.2` | **`0.15`** | **`0.04`** | `461.7` | **`0.161`** | **`+172.3 ms` (`1.55x`, `96.7%`)** | `+238.8 ms` (`1.65x`, `100%`) | `1,200.7` |
| **`B4`** (K-means) | `same_length_bucket` | `484.2` | `605.2` | `687.3` | `5.42` | `0.30` | `477.6` | `0.178` | `+139.8 ms` (`1.39x`, `96.7%`) | `+213.6 ms` (`1.54x`, `100%`) | `1,203.6` |
| **`B5`** (MIL) | `same_length_bucket` | **`491.0`** | **`597.7`** | **`662.1`** | **`5.24`** | **`0.38`** | `485.3` | `0.174` | **`+187.1 ms` (`1.43x`, `90.0%`)** | **`+226.6 ms` (`1.55x`, `100%`)** | `1,203.6` |
| **`B7`** (contig.) | `same_length_bucket` | `506.2` | `640.5` | `709.5` | `5.42` | `0.40` | `494.5` | `0.179` | `+162.7 ms` (`1.41x`, `93.3%`) | `+216.9 ms` (`1.53x`, `96.7%`) | `1,203.6` |

### 2.3 Perbandingan Langsung `B5` vs `B3` (Overhead Fitur + Selector + Komposisi Chunk)

- **Overhead MIL aktual sangat kecil**: `feature_ms p50 = 5.17–5.24 ms` + `selector_ms p50 = 0.38 ms` = **`~5.6 ms`** (`~1.1%` dari total `e2e_ms` `B5`), dan `preprocess_ms` (`0.12 ms`) + `aggregation_ms` (`0.08 ms`) dapat diabaikan.
- **Namun `B3` (RMS) tetap lebih cepat secara berpasangan daripada `B5`**:
  - **CREMA-D** (`n = 30`): `B5 - B3` median **`+18.58 ms`** (mean `+28.60 ms`, `B3` lebih cepat pada `60.0%` utterance); `B3` hanya memerlukan `0.15 ms` fitur + `0.04 ms` ranking (`0.19 ms` total, tanpa ekstraksi 34-dim MFCC/F0 dan tanpa bobot MIL).
  - **Emo-DB** (`n = 30`): `B5 - B3` median **`+28.84 ms`** (mean `+23.16 ms`, `B3` lebih cepat pada `63.3%` utterance).
- **Catatan `B1` vs `B0`**: memproses seluruh chunk `B1` **lebih lambat** daripada `B0` (`-83.2 ms` / `0.89x` pada CREMA-D; `-63.7 ms` / `0.92x` pada Emo-DB) karena *tail chunk* tidak seukuran dengan chunk penuh (`1.0 s`) sehingga memaksa minimal 2 panggilan backbone pada `same_length_bucket`. Oleh karena itu, percepatan terhadap `B1` (`1.38x–1.55x`) **tidak boleh** disamakan dengan percepatan terhadap `B0` (`1.19x–1.43x`).

---

## 3. Ablasi `sequential_official` vs `same_length_bucket` (`n = 10` Utterance Berpasangan)

| Dataset | Kondisi | `n` | `sequential_official p50` (ms) | `same_length_bucket p50` (ms) | Paired `seq - bucket` (ms) | Speedup Bucket vs Seq | Paired `B5` Seq vs `B0` (`Δ`, speedup) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| CREMA-D | `B1` | `5` | `766.3` | `675.5` | `+4.5` | `1.01x` | — |
| CREMA-D | `B5` | `5` | `591.7` | `547.3` | `+8.6` | `1.02x` | `+35.2 ms` (`1.06x`, `4/5`) |
| Emo-DB | `B1` | `5` | `648.4` | `653.9` | `+32.4` | `1.08x` | — |
| Emo-DB | `B5` | `5` | `561.7` | `508.4` | `+53.3` | `1.10x` | `+134.1 ms` (`1.27x`, `4/5`) |

Pada utterance pendek (`2–3 s`, `K = 1–2`), keuntungan `same_length_bucket` atas `sequential_official` bersifat moderat (`1.02x–1.10x`) karena maksimal hanya 2 chunk penuh yang dapat digabung dalam satu batch. Namun pada `sequential_official`, margin `B5` terhadap `B0` di CREMA-D menyusut tajam ke `+35.2 ms` (`1.06x`).

---

## 4. Synthetic Scaling `1.0 – 12.0 s` (`w_c = 1.0 s`, `ov = 0%`, `r = 0.50`, Bukan Kualitas SER)

| Durasi (`s`) | `(N, K)` | `B0` (ms) | `B1` (ms) | `B5` (ms) | `B5 feat` (ms) | `B5 sel` (ms) | `B5 bb` (ms) | `B_uniform` (ms) | `B5` vs `B0` (`Δ`, speedup) | `B5` vs `B1` (`Δ`, speedup) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.0`** | `(1, 1)` | `261.9` | `272.6` | **`322.2`** | `0.00` *(bypass)* | `0.00` *(bypass)* | `322.0` | `276.5` | **`-60.4 ms` (`0.81x`)** | `-49.6 ms` (`0.85x`) |
| `2.0` | `(2, 1)` | `471.0` | `533.3` | `315.4` | `4.20` | `0.38` | `310.6` | `292.7` | `+155.6 ms` (`1.49x`) | `+218.0 ms` (`1.69x`) |
| `3.0` | `(3, 2)` | `656.8` | `637.3` | `515.5` | `6.04` | `0.38` | `484.2` | `519.8` | `+141.3 ms` (`1.27x`) | `+121.8 ms` (`1.24x`) |
| `5.0` | `(5, 3)` | `1,260.7` | `1,108.6` | `709.1` | `10.34` | `0.46` | `684.1` | `640.4` | `+551.6 ms` (`1.78x`) | `+399.5 ms` (`1.56x`) |
| `8.0` | `(8, 4)` | `2,132.9` | `1,938.9` | `1,016.8` | `27.84` | `0.43` | `965.5` | `914.7` | **`+1,116.2 ms` (`2.10x`)** | `+922.1 ms` (`1.91x`) |
| `12.0` | `(12, 6)` | `3,104.9` | `3,015.9` | `1,581.2` | `21.42` | `0.48` | `1,559.0` | `1,509.4` | **`+1,523.7 ms` (`1.96x`)** | `+1,434.7 ms` (`1.91x`) |

- **Rezim `N = 1` (`1.0 s`)**: tidak ada keuntungan kecepatan (justru fluktuasi negatif `-60.4 ms` pada pengukuran interleaved), memvalidasi aturan wajib *bypass* ke jalur penuh `B0` untuk utterance `<= w_c`.
- **Rezim durasi menengah–panjang (`>= 5.0 s`)**: penghematan latensi CPU nyata membesar secara konsisten hingga **`1.78x–2.10x`** terhadap `B0` (`+551.6` s.d. `+1,523.7 ms`), sementara `selector_ms` tetap `< 0.5 ms` (`0.43–0.48 ms`) dan puncak RSS tetap `1,412.4 MiB` (lebih rendah dari `B0` `1,562.9 MiB` pada `12 s`).

---

## 5. Kesimpulan Teknis Gate P2-full

- **Verdict Efisiensi Teknis `P2-full`**: **`PASS_SPEEDUP_ON_MULTI_CHUNK_PROXY_WITH_QUALITY_AND_B3_CAVEAT`**
  1. **Secara murni latensi CPU & memori**: `B5` terlatih tanpa cache lulus ketat pada `2 vCPU / 4.0 GB decimal / 0 swap` (`0/2,621` error, `0.0 MiB` swap, `3,267.8 MiB` cgroup HWM peak), dengan overhead fitur+selector hanya `~5.6 ms` (`selector_ms = 0.38 ms`), dan secara nyata lebih cepat daripada **`B0`** pada multi-chunk (`+86.7 ms` / `1.19x` CREMA-D, `+187.1 ms` / `1.43x` Emo-DB, hingga `+1,523.7 ms` / `1.96x–2.10x` pada `8–12 s`).
  2. **Caveat kritis (wajib dibaca bersama Gate P3 & P4)**:
     - **`B3` (RMS energy, tanpa pelatihan)** lebih cepat daripada `B5` secara berpasangan (`18.6–28.8 ms` lebih cepat; `1.26x–1.55x` vs `B0`) karena bebas ekstraksi fitur 34-dim dan bebas inferensi MLP MIL.
     - Percepatan `1.19x–1.43x` atas `B0` pada `w_c = 1.0 s, r = 0.50` disertai penurunan kualitas besar (`-18.7` pp Macro-F1 CREMA-D dan `-13.3` pp Emo-DB vs `B0`, didominasi *context-loss* `B0 -> B1`), sehingga **tidak memenuhi klaim optimasi Pareto kualitas-efisiensi** untuk Opsi A tanpa perbaikan arsitektur/formulasi.
     - Hasil ini **belum** diuji pada `ACTUAL_TARGET_VPS` (`NOT_RUN`).
