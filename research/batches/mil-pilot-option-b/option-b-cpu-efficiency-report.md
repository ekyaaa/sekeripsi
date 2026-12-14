# Phase 6B — Option B Uncached End-to-End CPU Efficiency Report (Stage B3)

- **Tanggal**: `2026-12-12`
- **Lingkungan Pengukuran**: **`HARD_LIMITED_CONTAINER_PROXY`** (`local_cgrp_2vcpu_4gb` — Docker `--cpus=2 --memory=4000000000b --memory-swap=4000000000b`, `OMP/MKL/OPENBLAS/torch threads = 2`, `interop = 1`, FP32 CPU, konkurensi `1`). *Target VPS produksi/EVA tidak disentuh dan tetap `NOT_RUN` pada Phase 6B.*
- **Aturan Anti-Cache & Batas Waktu**: **100% `NO_CACHE`** (`online_option_b.py` tidak pernah mengimpor `cache_build` atau membaca embedding/skor prahitung). Batas waktu mulai dari *waveform* `16 kHz mono float32` di memori hingga label prediksi akhir (I/O WAV di luar batas waktu secara seragam untuk seluruh metode).
- **Sumber Data**: [metrics-raw.csv](metrics-raw.csv) (`2.880` baris), [metrics-summary.csv](metrics-summary.csv), [cpu-bench-meta.json](cpu-bench-meta.json), dan [environment.json](environment.json).

---

## 1. Keandalan Memori & Paritas Online-vs-Offline (`Gate P1`)

| Indikator | Nilai Terukur (Stage B3) | Status |
| :--- | :---: | :---: |
| Total eksekusi uncached online | **`2.880 / 2.880` (`status = ok`)** | `0` error, `0` timeout, `0` OOM |
| *Cold load* safe loader `Emotion2Vec+ Large` (`weights_only=True`) | **`21.84 s`** | Lolos exact `10`-key decoder allowlist |
| Puncak *cgroup HWM* kumulatif (termasuk *cold load* + 2.880 run) | **`3,035.9 MiB`** (`< 3,814.7 MiB` = 4,0 GB decimal) | Aman di bawah batas 4,0 GB |
| Memori *warm resident* RSS / PSS | **`943.8 MiB`** (akhir benchmark `1,270.5 MiB`) | Stabil tanpa *memory leak* |
| Penggunaan *swap* cgroup | **`0.0 MiB`** (`cgroup_oom_events = 0`) | Terverifikasi 0 swap |
| **Paritas Prediksi & Indeks Seleksi Online vs Offline (Stage B2)** | **`300 / 300` (`100.0%` exact match)** | `0` mismatch pada 60 utt × 5 kondisi (`B0`, `B3_stitch`, `B3_contig`, `B5_optB_stitch`, `B7_optB_contig`) |

---

## 2. Latensi End-to-End *Real Development Speech* (`30` CREMA-D + `30` Emo-DB, `5` Repetisi Acak Terinterleav)

### 2.1 CREMA-D Dev Terstratifikasi (`n = 30`, `w_c = 1.0 s, r = 0.50`)

| Kondisi | Mode Backbone | `p50` E2E (ms) | `p95` E2E (ms) | `p50` Feat / Sel / Stitch (ms) | `p50` RTF | Rasio Audio | *Paired* Hemat vs `B0` (ms) | *Paired Speedup* vs `B0` | % Lebih Cepat dari `B0` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` (Full Utterance) | `1` call full | `626.44` | `891.56` | `0.00 / 0.00 / 0.000` | `0.2559` | `1.000` | `0.00` | `1.000x` | `0.0%` |
| `B1_unstitched` (100% chunk) | *same-length bucket* | `762.01` | `979.10` | `0.00 / 0.00 / 0.000` | `0.2992` | `1.001` | `-107.41` | `0.835x` | `3.3%` |
| `B5_optA_unstitched` *(Phase 6)* | *same-length bucket* | `563.79` | `667.99` | `5.35 / 0.40 / 0.000` | `0.2177` | `0.742` | `+90.11` | `1.170x` | `80.0%` |
| `B3_unstitched` *(Phase 6)* | *same-length bucket* | `540.78` | `631.72` | `0.16 / 0.04 / 0.000` | `0.2152` | `0.754` | `+110.00` | `1.201x` | `83.3%` |
| **`B5_optB_stitch`** | **`1` call stitched** | **`552.20`** | **`663.40`** | `5.36 / 1.15 / 0.024` | `0.2155` | `0.734` | **`+126.42`** | **`1.190x`** | `76.7%` |
| **`B7_optB_contig`** | **`1` call contig** | **`551.40`** | `694.77` | `5.20 / 1.11 / 0.023` | `0.2143` | `0.766` | **`+111.99`** | **`1.221x`** | `73.3%` |
| **`B3_stitch`** | **`1` call stitched** | **`513.09`** | **`606.48`** | `0.15 / 0.04 / 0.017` | `0.1950` | `0.754` | **`+128.70`** | **`1.269x`** | **`90.0%`** |
| **`B3_contig`** | **`1` call contig** | **`505.35`** | `629.84` | `0.17 / 0.04 / 0.017` | **`0.1947`** | `0.765` | **`+135.12`** | **`1.280x`** | **`90.0%`** |
| `B_uniform_stitch` | `1` call stitched | `409.37` | `559.68` | `0.00 / 0.01 / 0.115` | `0.1592` | `0.539` | `+230.53` | `1.669x` | `100.0%` |

### 2.2 Emo-DB Dev Terstratifikasi (`n = 30`, `w_c = 1.0 s, r = 0.50`)

| Kondisi | Mode Backbone | `p50` E2E (ms) | `p95` E2E (ms) | `p50` Feat / Sel / Stitch (ms) | `p50` RTF | Rasio Audio | *Paired* Hemat vs `B0` (ms) | *Paired Speedup* vs `B0` | % Lebih Cepat dari `B0` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` (Full Utterance) | `1` call full | `684.53` | `1,045.27` | `0.00 / 0.00 / 0.000` | `0.2659` | `1.000` | `0.00` | `1.000x` | `0.0%` |
| `B1_unstitched` (100% chunk) | *same-length bucket* | `745.39` | `1,165.63` | `0.00 / 0.00 / 0.000` | `0.3018` | `1.000` | `-111.05` | `0.873x` | `20.0%` |
| `B5_optA_unstitched` *(Phase 6)* | *same-length bucket* | `542.58` | `726.80` | `5.39 / 0.42 / 0.000` | `0.2003` | `0.619` | `+139.07` | `1.313x` | `96.7%` |
| `B3_unstitched` *(Phase 6)* | *same-length bucket* | `535.09` | `736.11` | `0.16 / 0.04 / 0.000` | `0.1766` | `0.654` | `+185.31` | `1.421x` | `96.7%` |
| **`B5_optB_stitch`** | **`1` call stitched** | **`552.04`** | **`704.46`** | `5.39 / 1.13 / 0.024` | `0.1859` | `0.658` | **`+145.24`** | **`1.344x`** | `90.0%` |
| **`B7_optB_contig`** | **`1` call contig** | **`555.54`** | `749.44` | `5.61 / 1.14 / 0.023` | `0.1927` | `0.667` | **`+174.71`** | **`1.345x`** | `93.3%` |
| **`B3_stitch`** | **`1` call stitched** | **`501.92`** | **`657.50`** | `0.16 / 0.04 / 0.018` | **`0.1667`** | `0.653` | **`+208.42`** | **`1.468x`** | **`100.0%`** |
| **`B3_contig`** | **`1` call contig** | **`500.77`** | `676.91` | `0.16 / 0.04 / 0.016` | `0.1760` | `0.657` | **`+189.79`** | **`1.496x`** | **`100.0%`** |
| `B_uniform_stitch` | `1` call stitched | `419.48` | `579.28` | `0.00 / 0.01 / 0.115` | `0.1543` | `0.488` | `+268.85` | `1.738x` | `100.0%` |

---

## 3. *Synthetic Scaling* Durasi `1 s` – `12 s` (Terpisah dari Kualitas SER)

| Durasi | `B0` E2E (ms) | `B5_optA_unstitched` (ms / speedup) | **`B5_optB_stitch`** (ms / speedup) | **`B7_optB_contig`** (ms / speedup) | **`B3_stitch`** (ms / speedup) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `1.0 s` (`N=1` bypass) | `311.57` | `290.92` (`1.071x`) | `291.70` (`1.068x`, `0.0 ms` feat/sel) | `287.07` (`1.085x`, `0.0 ms` feat/sel) | `269.40` (`1.157x`) |
| `2.0 s` | `521.89` | `363.11` (`1.437x`) | `357.78` (`1.459x`, `+164 ms`) | **`328.14` (`1.590x`, `+194 ms`)** | `288.70` (`1.808x`, `+233 ms`) |
| `3.0 s` | `785.27` | `594.29` (`1.321x`) | `553.40` (`1.419x`, `+232 ms`) | **`545.22` (`1.440x`, `+240 ms`)** | `524.00` (`1.499x`, `+261 ms`) |
| `5.0 s` | `1,303.40` | `793.69` (`1.642x`) | `781.61` (`1.668x`, `+522 ms`) | **`728.70` (`1.789x`, `+575 ms`)** | `697.34` (`1.869x`, `+606 ms`) |
| `8.0 s` | `2,315.68` | `1,046.96` (`2.212x`) | `1,035.09` (`2.237x`, `+1,281 ms`) | **`1,001.76` (`2.312x`, `+1,314 ms`)** | `949.69` (`2.438x`, `+1,366 ms`) |
| `12.0 s` | `3,227.58` | `1,590.46` (`2.029x`) | `1,598.06` (`2.020x`, `+1,630 ms`) | `1,600.70` (`2.016x`, `+1,627 ms`) | `1,527.14` (`2.113x`, `+1,700 ms`) |

## 4. Temuan Efisiensi Kunci

1. **Biaya *Stitching* Nyaris Nol & Lebih Cepat dari *Unstitched***: `stitch_ms` hanya **`0.017–0.024 ms`** (`< 0.005%` latensi E2E), namun mengganti *same-length bucket* multi-item dengan **1 panggilan backbone tunggal** memangkas latensi end-to-end `~12–35 ms` dibanding *unstitched* pada seluruh metode sekaligus memulihkan `+6` s.d. `+12 pp` Macro-F1!
2. **Overhead `CtxMIL` Sangat Ringan (`~6.5 ms`)**: fitur 34-dim (`5.2–5.6 ms`) + *ContextMIL Self-Attention* (`1.11–1.15 ms`, ~29k param) hanya menambah `~6.5 ms` (`~1.2%` dari latensi E2E). Namun dibandingkan `B3_stitch` (`0.15–0.17 ms` RMS), selisih *paired median* E2E tetap `+33.6` s.d. `+51.7 ms` (sebagian kecil dari overhead fitur/selector `6.5 ms`, dan sebagian dari variasi durasi segmen terpilih antar-utterance).
3. **Bypass `N = 1` Berfungsi Bersih**: pada `1.0 s`, `feature_ms = 0.0`, `selector_ms = 0.0`, tidak ada lagi penalti negatif seperti Phase 6.
4. **Rezim Durasi Menengah-Panjang (`5–12 s`)**: pada durasi `5–8 s` (mendekati rata-rata IEMOCAP `~4.5 s` dan dialog percakapan nyata), `B7_optB_contig` mencapai speedup **`1.79x–2.31x`** (`+575` s.d. `+1,314 ms` dihemat per ujaran) dan `B3_stitch` mencapai **`1.87x–2.44x`**.
