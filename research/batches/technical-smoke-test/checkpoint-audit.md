# Gate P1 Part A: Actual Checkpoint Audit (`emotion2vec/emotion2vec_plus_large`)

- **Audit date**: `2026-12-11`
- **Repository & Pinned Revision**: `emotion2vec/emotion2vec_plus_large` (Hugging Face commit `6c303ba987b86b93193de93e34bb2b077a6bedc4`)
- **Framework Stack Inspected**: `Python 3.11`, `torch 2.5.1+cpu`, `torchaudio 2.5.1+cpu`, `funasr 1.2.6`, `numpy 1.26.4` (CPU-only, `eval()`, `requires_grad=False`, `torch.inference_mode()`)
- **License**: Weights under `FunASR Model Open Source License Agreement v1.1`; `FunASR` code under `MIT License`. Weights (`model.pt`) remain strictly in private cache outside Git.

> **Source Discipline**: Hugging Face model card, `config.yaml`, `configuration.json`, `tokens.txt`, `model.pt`, and `funasr 1.2.6` source code are technical artifacts, not peer-reviewed PDF evidence.

---

## 1. Artifact Integrity & SHA-256 Verification

All 5 pinned files were downloaded from Hugging Face commit `6c303ba987b86b93193de93e34bb2b077a6bedc4` into an isolated cache directory outside the repository and verified against SHA-256:

| File | Exact Bytes | SHA-256 | LFS Verification |
| :--- | ---: | :--- | :---: |
| `model.pt` | `1,945,790,254` | `be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4` | Exact match to HF LFS OID |
| `config.yaml` | `5,552` | `f4fa0eb82cc78bfebb43c56d68791afb01788085a18897d20999af7bc45d51d3` | Verified |
| `configuration.json` | `343` | `8b6a745213025c7d4565f9f074cfef1b5cd5ef76e38e2a8f7f8a3db271e735b2` | Verified (`ms` field still says `iic/emotion2vec_base`; pinned local load avoids alias bug) |
| `tokens.txt` | `119` | `866121e470057b847d7a50e9923509141fb2924392f53385a186482a1ec0fb7f` | Verified (9 labels) |
| `README.md` | `5,755` | `a5d484fb2712b4dfec8d9463ab9165c13343772936f92d93d59d653601081d01` | Verified |

---

## 2. Resolution of the `~300M` vs `config.yaml` Discrepancy and `1.95 GB` File Size

Direct safe inspection via `torch.load("model.pt", map_location="cpu", weights_only=True)` succeeded with zero pickle fallback (`weights_only_true_supported: true`), resolving both open questions from Phase 4B / Phase 5A:

1. **Actual Model Parameter Count is `162.14M` (not `~300M`)**:
   - The `model.pt["model"]` dictionary contains **185 FP32 tensors** totaling **`162,140,185` parameters (`648,560,740` bytes = `618.52 MiB`)**:
     - `d2v_model.blocks` (main Transformer blocks `0..7`): **8 blocks**, `96` tensors, `100,769,792` params (`403.08 MB`, `12,596,224` params/block, `embed_dim=1024`, `num_heads=16`, `mlp_ratio=4.0`).
     - `d2v_model.modality_encoders.AUDIO`: **7-layer CNN local encoder + 4 prenet (`context_encoder`) Transformer blocks (`0..3`) + positional conv + 10 extra tokens (`[1, 10, 1024]`)**, `87` tensors, `61,361,168` params (`245.44 MB`).
     - `proj.weight` (`[9, 1024]`) + `proj.bias` (`[9]`): `9,225` params (`36.9 KB`).
   - Total actual Transformer blocks = **`12` (`4` prenet + `8` main)**, confirming `config.yaml` (`depth: 8, prenet_depth: 4`) and contradicting the Hugging Face README's `~300M` figure.
   - When instantiated via FunASR `Emotion2vec`, `sum(p.numel())` is **`164,048,921` parameters (`656,195,684` bytes = `625.80 MiB`, `0` buffers, `100%` frozen `requires_grad=False`, `float32`, `cpu`)**. The extra `1,908,736` parameters come from an unused `modality_encoders.AUDIO.decoder` (`4` conv blocks + `proj`, producing `10` missing-key warnings during load and `0` unexpected keys) that is never executed during `features_only=True` inference.

2. **Why `model.pt` is `1.95 GB` on Disk (Critical Memory Finding)**:
   - Top-level keys in `model.pt`: `args`, `cfg`, `model`, `criterion`, `optimizer_history`, `task_state`, `extra_state`, and **`last_optimizer_state`**.
   - `model.pt` bundles the full Fairseq FP32 Adam `last_optimizer_state` (`~1.30 GB` of dead training optimizer moments alongside the `648.6 MB` model weights).

---

## 3. Startup Memory Spike Diagnosis: Stock FunASR `AutoModel` vs Safe `weights_only=True` Loader

Testing inside a hard-limited cgroup v2 container (`--cpus=2`, `memory.swap.max = 0`) exposed a severe upstream loader bottleneck in `funasr==1.2.6`:

| Loader Path | 4.0 GB Decimal (`4,000,000,000 B`, 0 Swap) | 4.0 GiB Binary (`4,294,967,296 B`, 0 Swap) | Measured Load Peak RSS / Cgroup HWM | Warm Resident RSS After Load | Output Equivalence vs Stock `AutoModel` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Stock `funasr.AutoModel(model="/ckpt")`** | **FAIL (`exit 137`, OOM kill)** | **FAIL (`exit 137`, OOM kill)** | `4,620.88 MiB` RSS / `4,646.45 MiB` cgroup HWM (measured in 8 GiB diagnostic container) | `915.78 MiB` RSS (`983.77 MiB` cgroup) | Reference |
| **Safe Local `weights_only=True` Loader** (official `Emotion2vec` class + `config.yaml`, no `deepcopy`) | **PASS (`exit 0`, 0 OOM, 0 swap)** | **PASS (`exit 0`, 0 OOM, 0 swap)** | `2,806.22 MiB` RSS / `3,208.65 MiB` cgroup HWM (`3,104.38 MiB` in full suite) | `957.01 MiB` RSS (`1,313.40 MiB` cgroup) | `max_abs_diff = 3.58e-7`, `cosine = 1.000000` |

**Root cause verified in `funasr/train_utils/load_pretrained_model.py`**:
Stock FunASR executes `ori_state = torch.load(path, map_location="cpu")` (loading the full `1.95 GB` dictionary including `last_optimizer_state`) and immediately runs `src_state = copy.deepcopy(ori_state)` BEFORE extracting `["model"]`. Holding `ori_state` (`~1.81 GiB`), `copy.deepcopy(ori_state)` (`~1.81 GiB`), the instantiated `Emotion2vec` (`~0.63 GiB`), and Python/PyTorch runtime (`~0.38 GiB`) simultaneously creates a `4.65 GiB` transient load spike that OOM-kills both 4.0 GB decimal and 4.0 GiB zero-swap containers.

By instantiating FunASR's unmodified `Emotion2vec` class directly with `config.yaml` and loading `model.pt` via `torch.load(..., map_location="cpu", weights_only=True)` without the redundant `deepcopy` (modifying neither `model.pt` nor global FunASR files), load time drops from `22.69 s` to `9.08 s`, load peak cgroup memory drops from `4,646 MiB` to `3,104-3,209 MiB` (`0` OOM, `0.0 MiB` swap inside `3,999,997,952 B`), and embeddings match stock `AutoModel` within FP32 rounding (`max_abs_diff = 3.58e-7`, cosine `0.9999999999999917`).

---

## 4. Input/Output Contract, Normalization, and Determinism

- **Input contract**: `16 kHz` mono float32 waveform. Per `config.yaml` (`normalize: true`) and `funasr/models/emotion2vec/model.py`, `F.layer_norm(source, source.shape)` is applied independently to each input audio tensor before `extract_features()`.
- **Mode A embedding output (verified on 2.0 s signal)**:
  - `granularity="utterance"`: shape `(1024,)`, dtype `float32`, `100%` finite.
  - `granularity="frame"`: shape `(99, 1024)` (`~49.5 Hz`, matching 320x CNN stride downsampling).
  - Exact frame-to-utterance aggregation parity: `max(abs(mean(frame_feats, axis=0) - utterance_feat)) = 0.0`.
- **Repeat determinism** (identical CPU/thread config, back-to-back calls): `max_abs_diff = 0.0`, `mean_abs_diff = 0.0`, `cosine = 1.000000`.
- **Built-in 9-class head smoke check** (diagnostic only, NOT ground truth and NOT used in Mode A): returns exact `tokens.txt` ordering (`angry, disgusted, fearful, happy, neutral, other, sad, surprised, <unk>`) with post-softmax probabilities summing to `1.0`.
- **Model fingerprint SHA-256**: `daa3c974dfedeadc5cee6913fef795f430db7dc0302cb8c82f12b4e2e9ca2c30`.

---

## 5. FunASR Inference Loop and Batching / `padding_mask` Compatibility

Source inspection of `funasr==1.2.6` (`Emotion2vec.inference`, `Emotion2vec.forward`, `ModalitySpecificEncoder.contextualized_features`) plus direct numerical testing established three concrete rules:

1. **Official `AutoModel.generate([chunk_0, ..., chunk_K])` is strictly sequential**: `Emotion2vec.inference()` iterates `for i, wav in enumerate(audio_sample_list):` and executes 1 forward pass per item. List input is NOT true batching.
2. **Same-length true mini-batching IS numerically equivalent (`< 1e-6`)**:
   - Tested on `K = 2` equal-length `2.0 s` chunks (`batch_size = 2`, per-chunk `F.layer_norm` before stacking, `padding_mask = None`):
     - `max_abs_diff_item0 = 5.36e-7`, `max_abs_diff_item1 = 5.96e-7`, `cosine = 1.000000` (finite, shape `[2, 99, 1024]`).
3. **Mixed-length zero-padded batching is NOT numerically equivalent (`0.1538` drift)**:
   - Tested on `2.0 s` + `1.25 s` (per-item `F.layer_norm` BEFORE zero-padding to `2.0 s`, explicit boolean `padding_mask` passed to `extract_features`, plus masked mean pooling over the returned `62` valid frames):
     - Long unpadded item: `max_abs_diff = 5.36e-7`, `cosine = 1.000000`.
     - **Short padded item**: **`max_abs_diff = 0.153804`**, `cosine = 0.996506` (exceeds `1e-3` equivalence tolerance; naive unmasked pooling gives `0.154989`).
   - **Code-level cause**: `AudioEncoder.local_features()` (7-layer CNN) and `ModalitySpecificEncoder.relative_positional_encoder` (5-layer Conv1D with kernel width `95` frames = `1.9 s`) convolve across the zero-padded frames without zeroing them out before convolution, causing boundary bleed into valid frames of shorter items.

**Validated Policy Enforced in Harness (`BATCHING_SAME_LENGTH_BUCKET_ONLY`)**:
Full equal-length `w`-sample chunks are batched together in a single true forward pass (`max_abs_diff <= 6e-7`), while any shorter tail chunk (`valid_len < w`) is executed in its own exact-length bucket without zero-padding. Raw waveform concatenation of non-contiguous chunks is never used.
