# Phase 5B CPU Feasibility & Technical Break-Even Report

- **Date**: `2026-12-11`
- **Scope**: Gate **P1** (checkpoint loading, output contract, memory feasibility on 2 vCPU / 4 GB) and Gate **P2-technical** (wall-clock latency, RTF, sequential vs validated batching, deterministic subset proxy `P-K-det` / `P-K-full` / `P-K-tail`, lightweight feature extraction overhead, and selector headroom).
- **Non-claims**: Phase 5B does **not** train MIL (`B5`), does **not** measure SER classification accuracy (`Macro F1`/`UAR`), and does **not** prove Gate `P2-full`, `P3`, or `P4` (all remain `PENDING_PHASE_6`). `mil_selector_ms` is strictly `NOT_MEASURED`.

---

## 1. Executive Summary of Measured Findings

1. **Stock FunASR `AutoModel` OOMs at 4 GB (Both Decimal & Binary) Zero-Swap, but a Safe `weights_only=True` Loader Fits Comfortably**:
   - Inspecting `model.pt` (`1,945.8 MB`, SHA-256 verified) revealed that the model itself has only **`162.14M` FP32 parameters (`618.5 MiB`, `4` prenet + `8` main blocks, resolving the README `~300M` discrepancy)** plus **`~1.30 GB` of dead Fairseq `last_optimizer_state`**.
   - Stock `funasr==1.2.6` (`AutoModel`) executes `copy.deepcopy(ori_state)` over the entire 1.95 GB checkpoint dictionary, spiking to **`4,621 MiB` RSS / `4,646 MiB` cgroup HWM** and crashing with **`exit 137` (OOM kill)** on both `4.0 GB decimal` and `4.0 GiB binary` zero-swap containers.
   - Our non-invasive local loader (`torch.load(..., weights_only=True)` + official `Emotion2vec` class, zero edits to `model.pt` or FunASR, numerically equivalent within `max_abs_diff = 3.58e-7`, cosine `1.000000`) cuts startup cgroup peak to **`3,104.38 MiB` (`0.0 MiB` swap, `0` OOM)** inside `3,999,997,952 B` (4.0 GB decimal), then drops to **`905-1,072 MiB` warm resident RSS** and peaks at **`1,381-1,675 MiB` RSS** even on `12.0 s` audio across **`2,844/2,844`** successful runs (`0%` error/OOM/timeout).
   - **Shared-VPS Caveat (`ACTUAL_TARGET_VPS`)**: On the live `3.777 GiB` KVM VPS sharing memory with 6 active EVA containers (`~1,609 MiB` baseline used, `~2,258 MiB` available RAM), cold loading spilled **`735.86 MiB`** transiently into host swap (`65.2 s` cold load + batch validation), then dropped to `904.7 MiB` warm RSS (`78.4 MiB` residual swap) with zero OOM and zero disruption to EVA.
2. **Hardware Gap Between Proxy and Actual Target VPS Is ~2.7x-3.7x**:
   - The `HARD_LIMITED_CONTAINER_PROXY` (11th Gen Core i5 with AVX-512/VNNI capped at 2.0 vCPU) achieves `B0` `RTF = 0.23-0.31`, whereas the **`ACTUAL_TARGET_VPS`** (Broadwell KVM 2.0 GHz, AVX2 only) exhibits `B0` **`RTF = 0.71-0.86`** (`1.68 s` for `2.0 s` audio; `4.12 s` for `5.0 s`; `8.47 s` for `12.0 s`). Proxy timings must never be mislabeled as VPS timings.
3. **True Mini-Batching Is Validated ONLY for Equal-Length Buckets (`BATCHING_SAME_LENGTH_BUCKET_ONLY`)**:
   - FunASR's `Emotion2vec.inference()` processes lists sequentially (`1` forward call per chunk).
   - Same-length mini-batching (`batch_size = K`, per-item `F.layer_norm` before stacking) matches sequential output to FP32 machine precision (`max_abs_diff <= 5.96e-7`, cosine `1.000000`).
   - Mixed-length zero-padded batching (even with `padding_mask` and masked output pooling) suffers **`0.1538` max abs drift** on the short item due to CNN/positional Conv1D (`width=95` frames) boundary bleed across zero-padding, and is therefore disallowed.
4. **Positive Net Selector Headroom vs Both `B0` and `B1` Is Observed Across All Multi-Chunk Regimes (`N >= 2, K < N`, `ov = 0%`)**:
   - Vectorized candidate lightweight acoustic feature extraction (`34`-dim `MFCC+F0+RMS+ZCR`, non-GeMAPS, across ALL `N` chunks) costs only **`4.1 ms`** on CREMA-D/Emo-DB (`local_cgrp_2vcpu_4gb`) and **`6.0-49.2 ms`** (`1-12 s`) on `ACTUAL_TARGET_VPS` (`< 0.8%` of `B0` wall time).
   - Even after subtracting full-bag feature extraction cost, deterministic `P-K-det` (`w in {1.0, 1.5} s, ov=0%, r=0.50`) achieves **`1.32x-2.32x` vs `B0`** on real CREMA-D/Emo-DB development speech (`+133.9` to `+333.0 ms` net headroom on proxy) and **`1.75x-2.47x` vs `B0`** on `3.0-8.0 s` audio on `ACTUAL_TARGET_VPS` with exact-length-bucketed batching (`+965 ms` to `+4,074 ms` net headroom!).
   - **Three critical negative/tight regimes proven empirically**:
     1. `L <= w` (`N = 1, K = 1`): zero pruning -> negative net headroom (`-68` to `-91 ms` on VPS `1.0 s`; `-24` to `-38 ms` on proxy `2.0 s @ w=2.0 s`).
     2. `50%` overlap (`w=1.0 s, ov=0.5, r=0.50, seq`): **negative headroom vs `B0` across `3.0-8.0 s`** (`0.84x-0.90x` vs `B0`, `-117` to `-239 ms`) due to the overlap tax.
     3. **Tail-vs-Full Sensitivity (`P-K-full` vs `P-K-tail`) on real speech**: On CREMA-D (`w=1.0 s, r=0.50, seq`), `P-K-det` (`valR=0.541`) gives `+133.9 ms` (`1.32x`), but forcing full `1.0 s` chunks (`P-K-full`, `valR=0.729`, worst-case when trained MIL avoids short trailing tails) narrows sequential headroom vs `B0` to **`+66.5 ms` (`1.12x`)**! Exact-length batching of those full chunks is therefore critical on short utterances.

---

## 2. Memory Profile: Cold Load vs Warm Inference (Gate P1)

| Environment / Loader | Hard Limit Verified | Cold Load Peak RSS / Cgroup HWM | Cold Load Swap Peak | Warm Resident RSS | Warm Inference Peak RSS (up to 12 s) | OOM / Fail Rate |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `local_cgrp_2vcpu_4gb` (Stock `AutoModel`) | `3,999,997,952 B` (0 swap) & `4,294,967,296 B` (0 swap) | `4,620.9 / 4,646.4 MiB` *(8 GiB diag)* | `0.0 MiB` | `915.8 MiB` *(8 GiB diag)* | `1,209.1 MiB` *(8 GiB diag)* | **100% OOM (`exit 137`) at 4 GB & 4 GiB** |
| `local_cgrp_2vcpu_4gb` (Safe `weights_only=True`) | `2.0 vCPU`, `3,999,997,952 B`, `0 B` swap | `2,856.2 / 3,104.4 MiB` | `0.0 MiB` | `1,072.0 MiB` | `1,450.8` (real) / `1,675.2 MiB` (12 s) | **`0 / 2,483` (`0.0%`)** |
| `vps_2vcpu_4gb` (Safe `weights_only=True`, shared host) | `2.0 vCPU`, `3.2 GB` cap / `3.777 GiB` VPS + `3 GiB` swap | `2,261.8 / 2,589.2 MiB` | **`735.9 MiB`** *(transient load)* | `904.7 MiB` | `1,380.9` (1-5 s) / `1,618.5 MiB` (12 s) | **`0 / 361` (`0.0%`)** |

*Note*: Zero OOM across 22 real + 14 synthetic utterances under single-worker concurrency (`concurrency=1`) does not guarantee production headroom under concurrent requests or shared-host spikes; startup memory on a co-located 4 GB VPS remains tight without swap or an inference-only stripped weight file.

---

## 3. Synthetic Scaling: `ACTUAL_TARGET_VPS` vs `HARD_LIMITED_CONTAINER_PROXY`

All values below are warm medians (`p50` of per-utterance medians over `R = 5` warm repetitions; `p95_req` = linear request-level 95th percentile across `n = 5` VPS / `n = 10` proxy requests, small-sample caveat applies).

### 3.1 `ACTUAL_TARGET_VPS` (`vps_2vcpu_4gb`, Broadwell 2.0 GHz KVM, `n = 1` seed x `R = 5` reps per duration)

| Dur | Condition (`w, r, policy`) | `N / K / calls` | `p50 e2e` (ms) | `p95_req` (ms) | `feat_all_N` (ms) | `RTF_e2e` | `Speedup vs B0` | `Speedup vs B1` | `Net Headroom vs B0` (ms) | `Net Headroom vs B1` (ms) |
| :---: | :--- | :---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | ---: |
| `1.0 s` | `B0-tech` | `1 / 1 / 1` | `844.9` | `1,592.1` | `N/A` | `0.845` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `1.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `1 / 1 / 1` | `906.9` | `1,706.5` | `6.0` | `0.907` | `0.93x` | `1.22x` | **`-67.9`** | `+194.1` |
| `2.0 s` | `B0-tech` | `1 / 1 / 1` | `1,680.5` | `2,291.5` | `N/A` | `0.840` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `2.0 s` | `B1-tech (1.0s, seq)` | `2 / 2 / 2` | `2,133.9` | `3,765.0` | `11.0` | `1.067` | `0.79x` | `1.00x` | `-464.4` | `-11.0` |
| `2.0 s` | `B1-tech (1.0s, bat)` | `2 / 2 / 1` | `1,468.9` | `1,601.7` | `11.0` | `0.735` | `1.14x` | `1.00x` | `+200.6` | `-11.0` |
| `2.0 s` | `P-K-det (1.0s, r=0.50, seq)` | `2 / 1 / 1` | `933.9` | `1,838.8` | `11.0` | `0.467` | **`1.80x`** | `2.28x` | **`+735.6`** | `+1,189.0` |
| `2.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `2 / 1 / 1` | `861.2` | `1,542.7` | `11.0` | `0.431` | **`1.95x`** | `1.71x` | **`+808.3`** | `+596.7` |
| `3.0 s` | `B0-tech` | `1 / 1 / 1` | `2,282.2` | `3,047.6` | `N/A` | `0.761` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `3.0 s` | `B1-tech (1.0s, seq)` | `3 / 3 / 3` | `2,891.5` | `3,956.0` | `11.6` | `0.964` | `0.79x` | `1.00x` | `-620.9` | `-11.6` |
| `3.0 s` | `B1-tech (1.0s, bat)` | `3 / 3 / 1` | `2,796.7` | `3,456.2` | `11.6` | `0.932` | `0.82x` | `1.00x` | `-526.1` | `-11.6` |
| `3.0 s` | `P-K-det (1.0s, r=0.50, seq)` | `3 / 2 / 2` | `1,720.6` | `2,162.2` | `11.6` | `0.574` | **`1.33x`** | `1.68x` | **`+550.0`** | `+1,159.3` |
| `3.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `3 / 2 / 1` | `1,305.6` | `2,037.0` | `11.6` | `0.435` | **`1.75x`** | `2.14x` | **`+965.0`** | `+1,479.5` |
| `3.0 s` | `P-K-det (1.5s, r=0.50, bat)` | `2 / 1 / 1` | `1,108.8` | `1,761.4` | `13.0` | `0.370` | **`2.06x`** | `1.94x` | **`+1,160.3`** | `+1,033.3` |
| `5.0 s` | `B0-tech` | `1 / 1 / 1` | `4,120.2` | `4,383.9` | `N/A` | `0.824` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `5.0 s` | `B1-tech (1.0s, seq)` | `5 / 5 / 5` | `6,155.3` | `7,439.6` | `19.2` | `1.231` | `0.67x` | `1.00x` | `-2,054.2` | `-19.2` |
| `5.0 s` | `B1-tech (1.0s, bat)` | `5 / 5 / 1` | `3,018.6` | `4,002.1` | `19.2` | `0.604` | `1.37x` | `1.00x` | `+1,082.5` | `-19.2` |
| `5.0 s` | `P-K-det (1.0s, r=0.50, seq)` | `5 / 3 / 3` | `3,282.8` | `3,472.9` | `19.2` | `0.657` | **`1.26x`** | `1.88x` | **`+818.2`** | `+2,853.2` |
| `5.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `5 / 3 / 1` | `2,143.0` | `2,490.2` | `19.2` | `0.429` | **`1.92x`** | `1.41x` | **`+1,958.0`** | `+856.3` |
| `5.0 s` | `P-K-det (1.0s, r=0.25, bat)` | `5 / 2 / 1` | `1,831.6` | `1,964.5` | `19.2` | `0.366` | **`2.25x`** | `1.65x` | **`+2,269.4`** | `+1,167.8` |
| `8.0 s` | `B0-tech` | `1 / 1 / 1` | `6,886.5` | `8,813.7` | `N/A` | `0.861` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `8.0 s` | `B1-tech (1.0s, seq)` | `8 / 8 / 8` | `9,143.7` | `11,174.4` | `29.6` | `1.143` | `0.75x` | `1.00x` | `-2,286.7` | `-29.6` |
| `8.0 s` | `B1-tech (1.0s, bat)` | `8 / 8 / 1` | `4,384.7` | `7,003.6` | `29.6` | `0.548` | `1.57x` | `1.00x` | `+2,472.3` | `-29.6` |
| `8.0 s` | `P-K-det (1.0s, r=0.50, seq)` | `8 / 4 / 4` | `4,794.6` | `7,175.0` | `29.6` | `0.599` | **`1.44x`** | `1.91x` | **`+2,062.4`** | `+4,319.5` |
| `8.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `8 / 4 / 1` | `2,783.5` | `3,657.1` | `29.6` | `0.348` | **`2.47x`** | `1.58x` | **`+4,073.5`** | `+1,571.7` |
| `12.0 s` | `B0-tech` | `1 / 1 / 1` | `8,469.9` | `10,312.2` | `N/A` | `0.706` | `1.00x` | `N/A` | `N/A` | `N/A` |
| `12.0 s` | `B1-tech (1.0s, seq)` | `12 / 12 / 12` | `11,804.4` | `14,359.8` | `49.2` | `0.984` | `0.72x` | `1.00x` | `-3,383.6` | `-49.2` |
| `12.0 s` | `B1-tech (1.0s, bat)` | `12 / 12 / 1` | `8,051.7` | `9,081.4` | `49.2` | `0.671` | `1.05x` | `1.00x` | `+369.0` | `-49.2` |
| `12.0 s` | `P-K-det (1.0s, r=0.50, seq)` | `12 / 6 / 6` | `6,540.9` | `8,293.6` | `49.2` | `0.545` | **`1.29x`** | `1.80x` | **`+1,879.8`** | `+5,214.2` |
| `12.0 s` | `P-K-det (1.0s, r=0.50, bat)` | `12 / 6 / 1` | `4,753.5` | `4,978.3` | `49.2` | `0.396` | **`1.78x`** | `1.69x` | **`+3,667.2`** | `+3,249.0` |
| `12.0 s` | `P-K-det (1.0s, r=0.25, bat)` | `12 / 3 / 1` | `1,794.5` | `3,380.4` | `49.2` | `0.150` | **`4.72x`** | `4.49x` | **`+6,626.3`** | `+6,208.0` |

### 3.2 `HARD_LIMITED_CONTAINER_PROXY` (`local_cgrp_2vcpu_4gb`) Synthetic Scaling & Sanity Checks

- **Core trend (`w = 1.0 s, ov = 0%, r = 0.50`)**:
  - `1.0 s` (`N=1, K=1`, no pruning): `B0 = 312.3 ms`; `P-K-det seq = 343.0 ms` (`0.91x`, `-32.3 ms` net headroom; host CPU jitter `~30 ms` explains minor fluctuations around `1.0x` on identical 1-chunk forwards).
  - `2.0 s` (`N=2, K=1`): `B0 = 451.8 ms`, `B1 seq = 598.8 ms` (`0.75x`), `P-K-det bat = 264.0 ms` (`1.75x` vs B0, `+184.7 ms` net headroom).
  - `3.0 s` (`N=3, K=2`): `B0 = 687.9 ms`, `B1 seq = 794.5 ms` (`0.87x`), `P-K-det bat = 553.7 ms` (`1.25x` vs B0, `+129.3 ms` net headroom).
  - `5.0 s` (`N=5, K=3`): `B0 = 1,209.6 ms`, `B1 seq = 1,431.5 ms` (`0.84x`), `B1 bat = 1,163.3 ms` (`1.04x`), `P-K-det bat = 631.8 ms` (`1.91x` vs B0, `+569.7 ms` net headroom).
  - `8.0 s` (`N=8, K=4`): `B0 = 2,057.8 ms`, `B1 bat = 1,862.8 ms` (`1.12x`), `P-K-det bat = 947.8 ms` (`2.17x` vs B0, `+1,097.4 ms` net headroom).
  - `12.0 s` (`N=12, K=6`): `B0 = 3,448.5 ms`, `B1 bat = 2,877.1 ms` (`1.20x`), `P-K-det bat = 1,426.7 ms` (`2.42x` vs B0, `+2,002.6 ms` net headroom).
- **Historical `50%` Overlap Sanity Check (`w = 1.0 s, ov = 0.50, r = 0.50, seq`)**:
  - `3.0 s` (`N=5, K=3`): `800.3 ms` (`0.86x` vs B0, **`-117.3 ms` net headroom**).
  - `5.0 s` (`N=9, K=5`): `1,440.9 ms` (`0.84x` vs B0, **`-239.3 ms` net headroom**).
  - `8.0 s` (`N=15, K=8`): `2,279.6 ms` (`0.90x` vs B0, **`-234.3 ms` net headroom**).
  - **Conclusion**: Confirms the Phase 5A *overlap tax* in actual CPU wall-clock time; `ov = 50%` destroys break-even against `B0` and must remain an ablation only.
- **Historical `3.0 s` Non-Overlap Sanity Check (`w = 3.0 s, ov = 0%, r = 0.50, seq`)**:
  - `3.0 s` (`N=1, K=1`): `673.5 ms` (`1.02x` vs B0, zero pruning).
  - `5.0 s` (`N=2, K=1`): `496.1 ms` (`2.45x` vs B0, because `uniform_k(2,1) = [1]` picks the `2.0 s` tail).
  - `8.0 s` (`N=3, K=2`): `1,150.2 ms` (`1.79x` vs B0).
- **Edge-Case Robustness (`synthetic_edge`, `local_cgrp_2vcpu_4gb`)**: All 12 runs (`0.5 s` short, `2.05 s` tiny tail, `2.0 s` all-zero silence, `2.0 s` single impulse across `B0-tech`, `B1-tech`, `P-K-det`) completed with `status = ok`, finite 1024-d embeddings, and zero errors.

---

## 4. Real Speech Development-Only Results (`local_cgrp_2vcpu_4gb`, `22` Utterances)

Real speech metrics are reported strictly separately from synthetic signals. `end_to_end_ms` includes measured WAV disk-read + int16-to-float32 decode overhead (`< 0.3 ms`), chunking, deterministic selection, backbone inference, and proxy mean pooling.

### 4.1 CREMA-D Development Subset (`n = 12` utterances, folds `0..2`, `12` speakers, `1.77-3.60 s`)

| Stratum (`n`) | Condition (`w, r, policy`) | `valR vs B0` | `p50 e2e` (ms) | `feat_all_N` (ms) | `RTF_e2e` | `Speedup vs B0` | `Speedup vs B1` | `Net Headroom vs B0` (ms) |
| :--- | :--- | :---: | ---: | ---: | :---: | :---: | :---: | ---: |
| `all_dev (12)` | `B0-tech` | `1.000` | `574.1` | `N/A` | `0.245` | `1.00x` | `N/A` | `N/A` |
| `all_dev (12)` | `B1-tech (1.0s, seq)` | `1.000` | `725.6` | `4.1` | `0.298` | `0.80x` | `1.00x` | `-146.3` |
| `all_dev (12)` | `B1-tech (1.0s, bat)` | `1.000` | `673.7` | `4.1` | `0.275` | `0.89x` | `1.00x` | `-69.1` |
| `all_dev (12)` | `P-K-det (1.0s, r=0.50, seq)` | `0.541` | `449.2` | `4.1` | `0.184` | **`1.32x`** | `1.64x` | **`+133.9`** |
| `all_dev (12)` | `P-K-det (1.0s, r=0.50, bat)` | `0.541` | `447.7` | `4.1` | `0.184` | **`1.38x`** | `1.57x` | **`+183.8`** |
| `all_dev (12)` | **`P-K-full (1.0s, r=0.50, seq)`** *(worst-case full chunks)* | **`0.729`** | **`545.2`** | `4.1` | `0.220` | **`1.12x`** | `1.49x` | **`+66.5`** |
| `all_dev (12)` | **`P-K-tail (1.0s, r=0.50, seq)`** *(includes short tail)* | **`0.541`** | **`415.2`** | `4.1` | `0.172` | **`1.45x`** | `1.74x` | **`+187.2`** |
| `all_dev (12)` | `P-K-det (1.0s, r=0.25, bat)` | `0.397` | `283.0` | `4.1` | `0.108` | **`2.14x`** | `2.51x` | **`+298.6`** |
| `all_dev (12)` | `P-K-det (1.5s, r=0.50, bat)` | `0.394` | `263.4` | `4.0` | `0.110` | **`2.32x`** | `2.23x` | **`+312.2`** |
| `gt_3s (2)` | `B0-tech` | `1.000` | `816.1` | `N/A` | `0.242` | `1.00x` | `N/A` | `N/A` |
| `gt_3s (2)` | `P-K-det (1.0s, r=0.50, bat)` | `0.585` | `446.2` | `5.5` | `0.133` | **`1.84x`** | `2.10x` | **`+364.3`** |

### 4.2 Emo-DB Development Subset (`n = 10` utterances, `8` dev speakers, `1.56-4.49 s`)

| Stratum (`n`) | Condition (`w, r, policy`) | `valR vs B0` | `p50 e2e` (ms) | `feat_all_N` (ms) | `RTF_e2e` | `Speedup vs B0` | `Speedup vs B1` | `Net Headroom vs B0` (ms) |
| :--- | :--- | :---: | ---: | ---: | :---: | :---: | :---: | ---: |
| `all_dev (10)` | `B0-tech` | `1.000` | `607.7` | `N/A` | `0.243` | `1.00x` | `N/A` | `N/A` |
| `all_dev (10)` | `B1-tech (1.0s, seq)` | `1.000` | `740.9` | `4.2` | `0.299` | `0.80x` | `1.00x` | `-177.6` |
| `all_dev (10)` | `B1-tech (1.0s, bat)` | `1.000` | `675.5` | `4.2` | `0.268` | `0.89x` | `1.00x` | `-99.6` |
| `all_dev (10)` | `P-K-det (1.0s, r=0.50, seq)` | `0.509` | `437.1` | `4.2` | `0.143` | **`1.70x`** | `2.10x` | **`+228.7`** |
| `all_dev (10)` | `P-K-det (1.0s, r=0.50, bat)` | `0.509` | `418.5` | `4.2` | `0.149` | **`1.58x`** | `1.80x` | **`+203.5`** |
| `all_dev (10)` | **`P-K-full (1.0s, r=0.50, seq)`** *(worst-case full chunks)* | **`0.673`** | **`536.5`** | `4.2` | `0.189` | **`1.31x`** | `1.60x` | **`+131.9`** |
| `all_dev (10)` | **`P-K-tail (1.0s, r=0.50, seq)`** *(includes short tail)* | **`0.509`** | **`437.9`** | `4.2` | `0.166` | **`1.45x`** | `1.85x` | **`+230.6`** |
| `all_dev (10)` | `P-K-det (1.0s, r=0.25, bat)` | `0.392` | `276.3` | `4.2` | `0.104` | **`2.32x`** | `2.62x` | **`+333.6`** |
| `gt_3s (3)` | `B0-tech` | `1.000` | `873.7` | `N/A` | `0.239` | `1.00x` | `N/A` | `N/A` |
| `gt_3s (3)` | `P-K-det (1.0s, r=0.50, bat)` | `0.460` | `461.6` | `5.9` | `0.138` | **`1.60x`** | `1.98x` | **`+401.6`** |

### Critical Analytical Warning on `P-K-det` vs `P-K-full`

On real speech utterances whose lengths are non-integer multiples of `w_c`, `uniform_k(N, K)` often includes the trailing short tail chunk (`N - 1`), dropping `valR` from `0.729` (`P-K-full`) down to `0.541` (`P-K-tail`) on CREMA-D (`w=1.0 s, r=0.50`) and down to `0.294` on `le_3s` Emo-DB (`w=1.5 s, r=0.50`, where `uniform_k(2,1) = [1]` selects only the short tail!). In Phase 6, a trained MIL selector `B5` is likely to prefer speech-dense full chunks over short tails, meaning **actual MIL speedup on short `<= 3 s` utterances will track closer to `P-K-full` than to `P-K-tail`**. Under `P-K-full`, sequential headroom vs `B0` on CREMA-D is only `+66.5 ms` (`1.12x`), whereas batching all equal-length full `w` chunks (`BATCHING_SAME_LENGTH_BUCKET_ONLY`) removes the `K`-call sequential overhead and widens the margin substantially.

---

## 5. Observed Duration Regimes & Engineering Recommendations for Phase 6

Because benchmark durations are discrete (`1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0 s` synthetic; `1.56-4.49 s` real dev), no continuous exact break-even threshold is extrapolated. Instead, three empirical regimes are established:

1. **No-Pruning Regime (`L <= w`, `N = 1`)**: Negative net headroom vs `B0` (overhead only). Phase 6 should bypass feature extraction and MIL selection completely whenever `N == 1` or `K == N`.
2. **Short Real-Speech Regime (`1.5 s < L <= 3.0 s`, typical CREMA-D / Emo-DB)**: `B1` sequential is `11-25%` slower than `B0`, but `P-K-det` (`w=1.0 s, r=0.50`) achieves positive headroom (`+66.5 ms` conservative `P-K-full` sequential to `+183.8 ms` batched on proxy; `+736` to `+965 ms` on `ACTUAL_TARGET_VPS` at `2-3 s`). Exact-length-bucketed batching is strongly recommended here so multi-chunk `K = 2` full selections run in 1 forward pass.
3. **Medium-to-Long Regime (`L >= 5.0 s`, target IEMOCAP / long utterances)**: Quadratic attention cost in `B0` makes chunked exact-length batching faster than `B0` even at `r = 1.0` (`B1 bat` = `1.37x-1.57x` vs `B0` on VPS at `5-8 s`), while `P-K-det` (`r=0.50`, batched) reaches **`1.92x-2.47x` vs `B0`** (`+1,958` to `+4,074 ms` net headroom on `ACTUAL_TARGET_VPS`!).

### Concrete Phase 6 Engineering Design Recommendations (Pending User/Supervisor Approval)

1. **Adopt the safe `weights_only=True` loader** (official `Emotion2vec` class without FunASR's `copy.deepcopy`) in all Phase 6 CPU deployments; never rely on stock `AutoModel` on a 4 GB zero-swap container. For dedicated production deployment, consider also documenting an optional pre-stripped weights-only file (only after explicit approval; keep pinned original `model.pt` unmodified as canonical source).
2. **Enforce `BATCHING_SAME_LENGTH_BUCKET_ONLY`**: Batch equal-length full chunks together (`max_abs_diff <= 6e-7`), run any short tail in its own bucket without zero-padding, and explicitly report both sequential and exact-length-bucketed timings.
3. **Keep vectorized `numpy`/`scipy` lightweight features (`< 1%` of `B0`)** and keep MIL MLP inference lightweight (`< 5 ms` target) so selector overhead stays negligible relative to the `+66.5` to `+4,074 ms` observed headroom.
4. **No fallback to INT8 or `emotion2vec_plus_base` is forced**: FP32 `Emotion2Vec+ Large` runs with `0%` OOM and `< 1.68 GiB` warm peak RSS once loaded safely. INT8 dynamic quantization remains strictly an optional future contingency (unvalidated equivalence/accuracy) and is not mixed into FP32 results.
5. **Continue pursuing IEMOCAP/MSP-IMPROV release**: The largest CPU speedup regime (`>= 5 s`, `~2x-4.7x` on `ACTUAL_TARGET_VPS`) is underrepresented in CREMA-D (`max 5.0 s`, `83% <= 3 s`) and Emo-DB (`65% <= 3 s`).
