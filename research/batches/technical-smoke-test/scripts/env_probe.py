#!/usr/bin/env python3
"""Environment fingerprinting, cgroup limit verification, and memory sampling.

All hostnames, usernames, private IPs, and private absolute paths are excluded
from emitted JSON/Markdown reports so artifacts are safe for repository tracking.
"""

from __future__ import annotations

import os
import platform
import resource
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import psutil


BYTES_4GB_DECIMAL = 4_000_000_000
BYTES_4GIB_BINARY = 4 * 1024 * 1024 * 1024


def _read_text(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def _parse_int_or_max(raw: str | None) -> int | str | None:
    if raw is None:
        return None
    if raw == "max":
        return "max"
    try:
        return int(raw)
    except ValueError:
        return raw


def detect_cgroup_limits() -> dict[str, Any]:
    """Read actual cgroup v2 (or v1) CPU and memory limits from inside the process."""
    info: dict[str, Any] = {
        "cgroup_version": "unknown",
        "cpu_quota_us": None,
        "cpu_period_us": None,
        "effective_cpu_quota": None,
        "memory_max_bytes": None,
        "memory_swap_max_bytes": None,
        "memory_current_bytes": None,
        "memory_peak_bytes": None,
        "memory_swap_current_bytes": None,
        "memory_swap_peak_bytes": None,
        "memory_events": {},
        "hard_cpu_limited": False,
        "hard_memory_limited": False,
    }

    # Check cgroup v2 first
    v2_mem_max = _read_text("/sys/fs/cgroup/memory.max")
    v2_cpu_max = _read_text("/sys/fs/cgroup/cpu.max")
    if v2_mem_max is not None or v2_cpu_max is not None:
        info["cgroup_version"] = "v2"
        if v2_cpu_max:
            parts = v2_cpu_max.split()
            if len(parts) == 2:
                quota = _parse_int_or_max(parts[0])
                period = _parse_int_or_max(parts[1])
                info["cpu_quota_us"] = quota
                info["cpu_period_us"] = period
                if isinstance(quota, int) and isinstance(period, int) and period > 0:
                    info["effective_cpu_quota"] = round(quota / period, 4)
                    info["hard_cpu_limited"] = True

        mem_max = _parse_int_or_max(v2_mem_max)
        info["memory_max_bytes"] = mem_max
        if isinstance(mem_max, int) and mem_max > 0:
            info["hard_memory_limited"] = True

        info["memory_swap_max_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory.swap.max")
        )
        info["memory_current_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory.current")
        )
        info["memory_peak_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory.peak")
        )
        info["memory_swap_current_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory.swap.current")
        )
        info["memory_swap_peak_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory.swap.peak")
        )

        ev_raw = _read_text("/sys/fs/cgroup/memory.events")
        if ev_raw:
            events: dict[str, int] = {}
            for line in ev_raw.splitlines():
                kv = line.split()
                if len(kv) == 2 and kv[1].isdigit():
                    events[kv[0]] = int(kv[1])
            info["memory_events"] = events
        return info

    # Fallback: cgroup v1
    v1_mem_max = _read_text("/sys/fs/cgroup/memory/memory.limit_in_bytes")
    v1_quota = _read_text("/sys/fs/cgroup/cpu/cpu.cfs_quota_us")
    v1_period = _read_text("/sys/fs/cgroup/cpu/cpu.cfs_period_us")
    if v1_mem_max is not None or v1_quota is not None:
        info["cgroup_version"] = "v1"
        if v1_quota and v1_period:
            q, p = int(v1_quota), int(v1_period)
            info["cpu_quota_us"] = q
            info["cpu_period_us"] = p
            if q > 0 and p > 0:
                info["effective_cpu_quota"] = round(q / p, 4)
                info["hard_cpu_limited"] = True
        if v1_mem_max:
            m = int(v1_mem_max)
            # Kernel uses huge sentinel (~9e18) when unlimited in cgroup v1
            if m < (1 << 60):
                info["memory_max_bytes"] = m
                info["hard_memory_limited"] = True
            else:
                info["memory_max_bytes"] = "max"
        info["memory_current_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory/memory.usage_in_bytes")
        )
        info["memory_peak_bytes"] = _parse_int_or_max(
            _read_text("/sys/fs/cgroup/memory/memory.max_usage_in_bytes")
        )
    return info


def classify_environment_label(
    cgroup: dict[str, Any],
    *,
    is_target_vps: bool = False,
    thread_limit_applied: bool = False,
    host_mem_total_bytes: int | None = None,
    host_cpu_count: int | None = None,
) -> str:
    """Assign strict environment label from verified runtime measurements."""
    if is_target_vps:
        # Only allow ACTUAL_TARGET_VPS when host itself actually matches <= 2 vCPU
        # and <= 4.3 GiB physical RAM (KVM 4 GB VM).
        if (
            host_cpu_count is not None
            and host_cpu_count <= 2
            and host_mem_total_bytes is not None
            and host_mem_total_bytes <= BYTES_4GIB_BINARY + 128 * 1024 * 1024
        ):
            return "ACTUAL_TARGET_VPS"
    if cgroup.get("hard_cpu_limited") and cgroup.get("hard_memory_limited"):
        return "HARD_LIMITED_CONTAINER_PROXY"
    if thread_limit_applied:
        return "THREAD_LIMITED_HOST"
    return "UNCONSTRAINED_HOST"


def _lscpu_fields() -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        res = subprocess.run(
            ["lscpu"], capture_output=True, text=True, check=False, timeout=5
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    out[k.strip()] = v.strip()
    except OSError:
        pass
    return out


def _package_version(name: str) -> str | None:
    try:
        import importlib.metadata as meta

        return meta.version(name)
    except Exception:
        return None


def _read_process_pss_bytes(pid: int) -> int | None:
    raw = _read_text(f"/proc/{pid}/smaps_rollup")
    if not raw:
        return None
    for line in raw.splitlines():
        if line.startswith("Pss:"):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                return int(parts[1]) * 1024
    return None


def read_memory_snapshot(cgroup_version: str = "v2") -> dict[str, Any]:
    """Read current process RSS, tree RSS, optional PSS, cgroup memory/swap, and host memory."""
    proc = psutil.Process(os.getpid())
    mem_info = proc.memory_info()
    rss_bytes = int(mem_info.rss)
    vms_bytes = int(mem_info.vms)

    # Process tree RSS (note: summing child RSS can double-count shared pages)
    tree_rss = rss_bytes
    child_count = 0
    for child in proc.children(recursive=True):
        try:
            tree_rss += int(child.memory_info().rss)
            child_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    pss_bytes = _read_process_pss_bytes(os.getpid())
    ru_maxrss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    ru_maxrss_bytes = int(ru_maxrss_kb) * 1024  # Linux reports KiB

    cg = detect_cgroup_limits()
    vm = psutil.virtual_memory()
    sm = psutil.swap_memory()

    return {
        "ts_monotonic_s": round(time.monotonic(), 6),
        "process_rss_bytes": rss_bytes,
        "process_rss_mb": round(rss_bytes / (1024 * 1024), 3),
        "process_vms_mb": round(vms_bytes / (1024 * 1024), 3),
        "process_pss_mb": round(pss_bytes / (1024 * 1024), 3)
        if pss_bytes is not None
        else None,
        "process_ru_maxrss_mb": round(ru_maxrss_bytes / (1024 * 1024), 3),
        "process_tree_rss_mb": round(tree_rss / (1024 * 1024), 3),
        "child_process_count": child_count,
        "cgroup_current_mb": round(cg["memory_current_bytes"] / (1024 * 1024), 3)
        if isinstance(cg["memory_current_bytes"], int)
        else None,
        "cgroup_peak_mb": round(cg["memory_peak_bytes"] / (1024 * 1024), 3)
        if isinstance(cg["memory_peak_bytes"], int)
        else None,
        "cgroup_swap_current_mb": round(
            cg["memory_swap_current_bytes"] / (1024 * 1024), 3
        )
        if isinstance(cg["memory_swap_current_bytes"], int)
        else None,
        "cgroup_swap_peak_mb": round(cg["memory_swap_peak_bytes"] / (1024 * 1024), 3)
        if isinstance(cg["memory_swap_peak_bytes"], int)
        else None,
        "cgroup_oom_events": cg.get("memory_events", {}).get("oom", None),
        "cgroup_oom_kill_events": cg.get("memory_events", {}).get("oom_kill", None),
        "host_mem_available_mb": round(vm.available / (1024 * 1024), 3),
        "host_mem_used_mb": round(vm.used / (1024 * 1024), 3),
        "host_swap_used_mb": round(sm.used / (1024 * 1024), 3),
    }


@dataclass
class ResourceSampler:
    """Periodic memory & cgroup sampler during a timed region."""

    interval_ms: float = 20.0
    _stop: threading.Event = field(default_factory=threading.Event, init=False)
    _thread: threading.Thread | None = field(default=None, init=False)
    samples: list[dict[str, Any]] = field(default_factory=list, init=False)

    def _run(self) -> None:
        interval_s = max(0.005, self.interval_ms / 1000.0)
        while not self._stop.is_set():
            try:
                self.samples.append(read_memory_snapshot())
            except Exception:
                pass
            self._stop.wait(interval_s)

    def __enter__(self) -> "ResourceSampler":
        self.samples = [read_memory_snapshot()]
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        try:
            self.samples.append(read_memory_snapshot())
        except Exception:
            pass

    def summary(self) -> dict[str, Any]:
        if not self.samples:
            return {}

        def _max_or_none(key: str) -> float | None:
            vals = [s[key] for s in self.samples if s.get(key) is not None]
            return round(max(vals), 3) if vals else None

        def _last_or_none(key: str) -> Any:
            return self.samples[-1].get(key)

        return {
            "sampler_interval_ms": self.interval_ms,
            "sample_count": len(self.samples),
            "peak_rss_mb": _max_or_none("process_rss_mb"),
            "end_rss_mb": _last_or_none("process_rss_mb"),
            "ru_maxrss_mb": _max_or_none("process_ru_maxrss_mb"),
            "peak_tree_rss_mb": _max_or_none("process_tree_rss_mb"),
            "peak_pss_mb": _max_or_none("process_pss_mb"),
            "cgroup_peak_sampled_mb": _max_or_none("cgroup_current_mb"),
            "cgroup_hwm_peak_mb": _max_or_none("cgroup_peak_mb"),
            "cgroup_swap_peak_mb": _max_or_none("cgroup_swap_peak_mb"),
            "cgroup_swap_end_mb": _last_or_none("cgroup_swap_current_mb"),
            "host_swap_peak_mb": _max_or_none("host_swap_used_mb"),
            "cgroup_oom_events": _last_or_none("cgroup_oom_events"),
            "cgroup_oom_kill_events": _last_or_none("cgroup_oom_kill_events"),
        }


def collect_environment_fingerprint(
    *,
    environment_id: str,
    is_target_vps: bool = False,
    competing_workload_note: str = "none_observed",
    memory_definition: str = "4GB_DECIMAL_4000000000B",
    git_commit: str | None = None,
    checkpoint_revision: str | None = None,
    checkpoint_sha256: str | None = None,
    dtype: str = "float32",
    concurrency: int = 1,
) -> dict[str, Any]:
    """Collect a complete sanitized hardware, cgroup, OS, and Python stack fingerprint."""
    lscpu = _lscpu_fields()
    cgroup = detect_cgroup_limits()
    vm = psutil.virtual_memory()
    sm = psutil.swap_memory()
    disk = psutil.disk_usage("/")

    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
    omp_threads = os.environ.get("OMP_NUM_THREADS")
    mkl_threads = os.environ.get("MKL_NUM_THREADS")
    openblas_threads = os.environ.get("OPENBLAS_NUM_THREADS")

    torch_info: dict[str, Any] = {
        "installed": False,
        "version": None,
        "cuda_available": None,
        "num_threads": None,
        "num_interop_threads": None,
        "mkldnn_enabled": None,
    }
    try:
        import torch

        torch_info = {
            "installed": True,
            "version": torch.__version__,
            "cuda_available": bool(torch.cuda.is_available()),
            "num_threads": int(torch.get_num_threads()),
            "num_interop_threads": int(torch.get_num_interop_threads()),
            "mkldnn_enabled": bool(torch.backends.mkldnn.is_available()),
            "config_summary": torch.__config__.show().splitlines()[:6],
        }
    except Exception:
        pass

    thread_limited = (
        omp_threads is not None
        or mkl_threads is not None
        or (torch_info.get("num_threads") is not None and torch_info["num_threads"] <= 2)
    )
    env_label = classify_environment_label(
        cgroup,
        is_target_vps=is_target_vps,
        thread_limit_applied=thread_limited,
        host_mem_total_bytes=int(vm.total),
        host_cpu_count=os.cpu_count(),
    )

    return {
        "environment_id": environment_id,
        "environment_label": env_label,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "memory_definition": memory_definition,
        "memory_definition_bytes": BYTES_4GB_DECIMAL
        if "4000000000" in memory_definition
        else BYTES_4GIB_BINARY,
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "distro": _read_text("/etc/os-release").splitlines()[0]
            if _read_text("/etc/os-release")
            else None,
        },
        "cpu": {
            "model_name": lscpu.get("Model name"),
            "architecture": lscpu.get("Architecture", platform.machine()),
            "logical_cpus_visible": os.cpu_count(),
            "sockets": lscpu.get("Socket(s)"),
            "cores_per_socket": lscpu.get("Core(s) per socket"),
            "threads_per_core": lscpu.get("Thread(s) per core"),
            "hypervisor": lscpu.get("Hypervisor vendor"),
            "affinity_cpus": affinity,
            "affinity_count": len(affinity) if affinity is not None else None,
            "flags_subset": [
                f
                for f in ("avx", "avx2", "fma", "avx512f", "avx512_vnni")
                if f in (lscpu.get("Flags") or "").split()
            ],
        },
        "cgroup": cgroup,
        "host_memory": {
            "total_bytes": int(vm.total),
            "available_bytes": int(vm.available),
            "used_bytes": int(vm.used),
            "swap_total_bytes": int(sm.total),
            "swap_used_bytes": int(sm.used),
            "swap_free_bytes": int(sm.free),
        },
        "disk_root": {
            "total_gb": round(disk.total / 1e9, 2),
            "free_gb": round(disk.free / 1e9, 2),
        },
        "threading": {
            "OMP_NUM_THREADS": omp_threads,
            "MKL_NUM_THREADS": mkl_threads,
            "OPENBLAS_NUM_THREADS": openblas_threads,
            "torch_num_threads": torch_info.get("num_threads"),
            "torch_num_interop_threads": torch_info.get("num_interop_threads"),
        },
        "runtime": {
            "python_version": platform.python_version(),
            "device": "cpu",
            "dtype": dtype,
            "concurrency": concurrency,
            "competing_workload": competing_workload_note,
            "torch": torch_info,
            "packages": {
                pkg: _package_version(pkg)
                for pkg in (
                    "torch",
                    "torchaudio",
                    "funasr",
                    "modelscope",
                    "huggingface-hub",
                    "numpy",
                    "scipy",
                    "soundfile",
                    "psutil",
                    "PyYAML",
                )
            },
        },
        "provenance": {
            "git_commit": git_commit,
            "checkpoint_revision": checkpoint_revision,
            "checkpoint_sha256": checkpoint_sha256,
        },
    }
