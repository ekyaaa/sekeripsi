# Phase 5B Environment Fingerprint & Resource Isolation Audit

- **Date**: `2026-12-11`
- **Git Baseline**: `d57d648b33c963125446a4da431326ab1926d673`
- **Pinned Checkpoint**: `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba987b86b93193de93e34bb2b077a6bedc4`, `model.pt` SHA-256 `be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4`)
- **Machine-readable fingerprint**: [`environment.json`](environment.json) (all hostnames, IPs, and private paths redacted/omitted)

---

## 1. Byte Definitions for the `2 vCPU / 4 GB RAM` Target

To remove ambiguity from Phase 4B Decision D05, three explicit byte figures were tracked and verified directly from kernel/cgroup interfaces inside the running processes:

| Definition | Exact Bytes | MiB / GiB | Role in Phase 5B |
| :--- | ---: | ---: | :--- |
| **4 GB Decimal (strict proxy target)** | `4,000,000,000` | `3,814.70 MiB` (`3.725 GiB`) | Primary zero-swap hard cap on `local_cgrp_2vcpu_4gb` (kernel page-aligned to `3,999,997,952` B) |
| **4 GiB Binary** | `4,294,967,296` | `4,096.00 MiB` (`4.000 GiB`) | Tested zero-swap for stock `AutoModel` OOM verification (`exit 137`) |
| **Target VPS Kernel-Visible RAM + Swap** | `4,056,002,560` RAM + `3,221,217,280` Swap | `3,868.11 MiB` (`3.777 GiB`) RAM + `3,072.00 MiB` (`3.000 GiB`) Swap | Real 4 GiB KVM VPS (`vps_2vcpu_4gb`), sharing host RAM with active OS + 6 EVA containers (`~1.61 GiB` baseline used) |

---

## 2. Side-by-Side Verified Environments

Both environments ran the identical isolated container image (`ser-smoke-5b:latest`, Python `3.11`, CPU-only `torch 2.5.1+cpu`, `torchaudio 2.5.1+cpu`, `funasr 1.2.6`, `numpy 1.26.4`, `scipy 1.15.2`, `soundfile 0.13.1`, `psutil 7.0.0`, `PyYAML 6.0.2`), with `OMP_NUM_THREADS=2`, `MKL_NUM_THREADS=2`, `OPENBLAS_NUM_THREADS=2`, `NUMEXPR_NUM_THREADS=2`, `torch.set_num_threads(2)`, `torch.set_num_interop_threads(1)`, `device="cpu"`, `cuda_available=False`, `dtype=float32`, `eval()`, `requires_grad=False`, `torch.inference_mode()`, concurrency `1`.

| Attribute | `local_cgrp_2vcpu_4gb` | `vps_2vcpu_4gb` |
| :--- | :--- | :--- |
| **Verified Environment Label** | **`HARD_LIMITED_CONTAINER_PROXY`** | **`ACTUAL_TARGET_VPS`** |
| **OS / Kernel (Container / Host)** | Debian slim on Linux `7.2.11-200.nobara.fc44.x86_64` | Debian slim on Linux `6.8.0-147-generic` (Ubuntu 24.04 KVM host) |
| **CPU Model** | `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz` | `Intel Core Processor (Broadwell, IBRS)` (KVM, 2 sockets x 1 core) |
| **SIMD / ISA Flags (Key)** | `avx, avx2, fma, avx512f, avx512_vnni` | `avx, avx2, fma` (no AVX-512 / VNNI) |
| **Cgroup Version** | `cgroup v2` | `cgroup v2` |
| **Verified `cpu.max` Quota** | `200000 / 100000` (`2.0 vCPU` hard cap) | `200000 / 100000` (`2.0 vCPU` host + container cap) |
| **Verified `memory.max` Bytes** | `3,999,997,952` (`3,814.70 MiB`, 4.0 GB decimal) | `3,200,000,000` container cap inside `4,056,002,560` B VPS (`--oom-score-adj=900` protecting host services) |
| **Verified `memory.swap.max` Bytes** | **`0`** (strict zero swap) | `1,999,998,976` (`~1.86 GiB` container swap cap inside `3.00 GiB` VPS swap) |
| **Competing Workloads** | Host workstation background (isolated from benchmark by hard cgroup v2 CPU/RAM caps) | Active production stack (`6` EVA containers + OS daemons; host baseline `~1,609 MiB` used, `~2,258 MiB` available RAM pre-run; zero EVA containers touched or disrupted) |
| **Sampler Interval** | `25.0 ms` (`ResourceSampler` + kernel `memory.peak` & `ru_maxrss`) | `25.0 ms` (`ResourceSampler` + kernel `memory.peak` & `ru_maxrss`) |

---

## 3. Memory Accounting Methodology & Caveats

1. **Process RSS vs Process Tree RSS vs PSS vs Cgroup Peak**:
   - Single-process RSS (`psutil.Process().memory_info().rss`) and `ru_maxrss` capture one process only and understate total container/host footprint (excluding kernel page cache and other processes).
   - Process tree RSS sums self + child processes (`0` child processes spawned during single-worker benchmark; when children exist, summing RSS double-counts shared read-only pages such as `libtorch_cpu.so`, which is why PSS from `/proc/<pid>/smaps_rollup` is also sampled).
   - **Cgroup v2 `memory.peak` (high-water mark)** captures total container anonymous + file page-cache memory including short spikes between `25 ms` polling ticks; this is the authoritative hard-limit metric for container isolation.
   - **Host OS & competing-service baseline**: On `vps_2vcpu_4gb`, total physical RAM (`3,868 MiB`) is shared with the OS kernel, Docker daemon, and 6 active EVA containers (`~1,609 MiB` baseline used). Therefore, passing inside an empty `4.0 GB` proxy container (`3,104 MiB` cgroup peak) does NOT imply zero-swap startup on a shared 4 GB VPS whose free RAM is only `~2,258 MiB`.
2. **Cold Startup vs Warm Resident Separation**:
   - Startup load peak (`2,856 MiB` RSS / `3,104 MiB` cgroup HWM on proxy; `2,262 MiB` RSS + `735.9 MiB` swap on VPS) is strictly separated from steady-state warm resident RAM (`1,072 MiB` RSS on proxy; `905 MiB` RSS on VPS) and warm inference peaks (`1,450-1,675 MiB` RSS up to `12.0 s`).
