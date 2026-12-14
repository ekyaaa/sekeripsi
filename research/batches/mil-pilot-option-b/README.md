# Phase 6B — Option B Pilot (`CtxMIL-Distill` + *Context-Preserving Stitched Single-Forward*, Development-Only)

- **Tanggal**: `2026-12-12`
- **Status**: **`PROPOSED` — Development-Only** (holdout CREMA-D fold 3–4 dan 2 speaker Emo-DB **terkunci keras** via `dataio.HoldoutAccessError`; tidak pernah dibuka).
- **Dasar Pemicu**: Menindaklanjuti verdict Phase 6 Opsi A (`OPTIONS_B_OR_C_REQUIRED_AFTER_OPTION_A_PILOT` di [../mil-pilot/gate-evaluation-and-decision-memo.md](../mil-pilot/gate-evaluation-and-decision-memo.md)) untuk menguji secara terkontrol dua perbaikan akar masalah Opsi A sebelum membuka holdout atau menulis proposal.

## Peta Artefak

| Berkas | Deskripsi |
| :--- | :--- |
| [option-b-quality-and-diagnostics-report.md](option-b-quality-and-diagnostics-report.md) | Laporan kualitas penuh: Stage B0 (Oracle `B6` + *distillation*), Stage B1 (*stitch probe* `w_c=1.0 s` vs `0.5 s`), Stage B1b (*ContextMIL* ablasi), dan Stage B2 (evaluasi dev penuh `4.491` CREMA-D + `429` Emo-DB pada `head0`, `head_aug`, `head_matched`). |
| [option-b-cpu-efficiency-report.md](option-b-cpu-efficiency-report.md) | Laporan benchmark CPU *end-to-end* tanpa cache (Stage B3) pada proxy keras `2 vCPU / 4,0 GB decimal / 0 swap` (`2.880` eksekusi, `0` OOM, `0,0 MiB` swap, `300/300` paritas online vs offline). |
| [option-b-gate-evaluation-and-decision-memo.md](option-b-gate-evaluation-and-decision-memo.md) | Re-evaluasi Gate `P1–P4` pasca-Opsi B dan memo keputusan untuk pengguna & dosen pembimbing. |
| `stage-b0-diagnostic.json`, `stage-b1-stitch-probe.json`, `stage-b1b-contextmil.json` | Hasil numerik tahap diagnostik awal & ablasi. |
| `results/optb_emodb_w1_r0.5/`, `results/optb_cremad_w1_r0.5/` | Tabel OOF lengkap (`quality-summary.csv`, `quality-by-class.csv`, `quality-by-stratum.csv`, `paired-contrasts.csv`, `selection-diagnostics.csv`, `training-summary.csv`, `run-summary.json`). |
| `metrics-raw.csv`, `metrics-summary.csv`, `cpu-bench-meta.json`, `environment.json` | Data mentah & ringkasan benchmark CPU tanpa cache (Stage B3). |
| `scripts/` & `tests/test_option_b.py` | Implementasi modular `option_b_model.py`, `online_option_b.py`, `stage_b0`–`stage_b3`, dan 6 tes unit otomatis. |

## Pemisahan Artefak Privat (Di Luar Git)

Seluruh audio `.wav`, cache embedding `.npz` (`/private/cache_option_b/`), bobot selector/head `.pt` (`/private/models_option_b/`), dan prediksi per-utterance `.csv.gz` (`/private/out_option_b/`) disimpan eksklusif di direktori privat di luar repositori Git (`MIL_PILOT_PRIVATE_DIR`).
