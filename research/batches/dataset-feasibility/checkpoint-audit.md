# Checkpoint Technical & Lineage Audit (`Emotion2Vec+ Large`, Phase 5A)

Dokumen ini mengintegrasikan audit teknis dan *lineage* dari Batch C (`research/batches/batch-c-backbone/checkpoint-lineage-and-risk.md`, pinned revision diakses `2026-12-09`) dengan pemetaan klasifikasi paparan hulu untuk seluruh korpus kandidat Phase 5A, serta status *smoke test* CPU lokal (`2026-12-10`).

> **Disiplin Sumber Non-PDF**: Informasi model card Hugging Face, `config.yaml`, `configuration.json`, `tokens.txt`, dan `FunASR` adalah **dokumentasi teknis resmi**, bukan bukti ilmiah PDF peer-reviewed dan tidak dimasukkan ke `research/synthesis/evidence-matrix.md`.

---

## 1. Spesifikasi Teknis Resmi (`emotion2vec/emotion2vec_plus_large`)

| Atribut | Nilai Terverifikasi (Dokumentasi Resmi) | Sumber & Revisi Pinned | Status Verifikasi |
| :--- | :--- | :--- | :---: |
| **Identitas Checkpoint** | `emotion2vec/emotion2vec_plus_large` (ModelScope mirror: `iic/emotion2vec_plus_large`) | HF commit `6c303ba987b86b93193de93e34bb2b077a6bedc4` (`2024-06-24`) | Terverifikasi (metadata) |
| **Pemisahan dari Paper ACL 2024** | Paper `02` Ma et al. (2024) mendokumentasikan `emotion2vec` **base** (`93.79M`, `768d`, SSL `262h`), **bukan** `Emotion2Vec+ Large` (`42,526h` pseudo-labeled, belum ada paper peer-reviewed terpisah) | PDF `02` (`ev-ma-02-01`, `ev-ma-02-03`, `ev-ma-02-06`) vs HF README `6c303ba9` | Terverifikasi |
| **Lisensi Bobot & Kode** | Bobot: `FunASR Model Open Source License Agreement v1.1`; Kode `FunASR` & `ddlBoJack/emotion2vec`: `MIT License` | `FunASR` commit `a88f2d15`; `ddlBoJack/emotion2vec` commit `a0e606c6` | Aman untuk riset akademik dengan atribusi; jangan commit `model.pt` |
| **Format Input & Preprocessing** | Audio mono **`16 kHz`**; `normalize: true` -> **`F.layer_norm(source, source.shape)` per input audio**; CNN feature encoder `320x` downsampling -> `50 Hz` frame rate | `config.yaml` & `FunASR` `funasr/models/emotion2vec/model.py` | Terverifikasi (kode/config) |
| **Dimensi & Arsitektur** | `data2vec_multi`: `embed_dim: 1024`, `num_heads: 16`, `mlp_ratio: 4.0`, `ALiBi`; **diskrepansi**: README menyebut `~300M` param & `average_top_k_layers: 16`, sedangkan `config.yaml` menulis `depth: 8` + `prenet_depth: 4` (12 blok) | `README.md` vs `config.yaml` (`6c303ba9`) | **Jumlah parameter aktual `PENDING` inspeksi `state_dict` `model.pt` saat pilot** |
| **Output & `tokens.txt`** | 9 kelas (`angry, disgusted, fearful, happy, neutral, other, sad, surprised, <unk>`); `scores` adalah probabilitas **pasca-softmax** (`self.proj(x.mean(dim=1))`); `extract_embedding=True` mengembalikan embedding `1024`-dim (`utterance`) atau `T x 1024` (`frame`) | `tokens.txt` & `FunASR` `model.py` baris 286-298 | Terverifikasi (kode/config) |
| **Kebijakan Frozen / Head (`PROPOSED`)** | **Mode A (Utama `PROPOSED`)**: Backbone dibekukan sebagai ekstraktor embedding `1024`-dim (`extract_embedding=True`) + agregasi identik `B1-B6` + *linear/MLP head* dilatih per fold *train-only* (menghindari pemakaian langsung 9-class head hasil fine-tuning EmoBox dan mengisolasi efek `F.layer_norm` per chunk lewat `B1`). | `checkpoint-lineage-and-risk.md` Sec. 7 & `system-pipeline.md` | `PROPOSED` (uji pilot) |
| **Perilaku Inference Loop FunASR** | `Emotion2vec.inference()` memproses daftar audio secara **sekuensial 1-per-1** (`for i, wav in enumerate(...)`). Memanggil `K` chunk via API standar memicu `K` panggilan sekuensial; perlu audit perbandingan sekuensial vs *controlled mini-batch* saat pilot. | `FunASR` `model.py` | Terverifikasi (kode) |
| **Catatan Bug Metadata HF** | `configuration.json` masih mencantumkan `"ms": "iic/emotion2vec_base"` pada `model_name_in_hub`; skrip pilot wajib me-load dengan *pinned revision* eksplisit. | `configuration.json` (`6c303ba9`) | Terverifikasi |

---

## 2. Audit Lineage & Klasifikasi Risiko Paparan Hulu per Dataset

Rantai *lineage* yang diaudit: `LibriSpeech 960h -> data2vec 2.0` -> `emotion2vec base` (`02`, SSL `Emo-262`: IEMOCAP, MELD, MOSEI, MEAD, MSP-Podcast) -> `EmoBox` (`08`, 32 korpus, `294.4h`) -> `emotion2vec+ seed` (`201h` fine-tuned dari EmoBox) -> `emotion2vec+ base` (`4,788h` pseudo-labeled) -> `emotion2vec+ large` (`42,526h` terfilter dari `160,000h`, manifest sumber tidak dipublikasikan).

> **Prinsip Pembacaan Ketat**:
> 1. Keanggotaan tingkat korpus (*dataset membership*) **bukan** bukti *sample-level test contamination* karena manifest eksak `201h` (`seed`) dan `42,526h` (`large`) tidak dipublikasikan.
> 2. Melatih *downstream classifier head* baru per fold *speaker-independent* **tidak** menghapus paparan data yang sudah tersimpan pada bobot *frozen backbone* hulu.
> 3. Oleh sebab itu, klaim *zero-shot* atau *unseen-corpus generalization* **dilarang** pada korpus anggota EmoBox; fokus evaluasi adalah **perbandingan relatif berpasangan (`B0`–`B6`) pada *frozen backbone* identik**.

| Dataset Kandidat | Klasifikasi Lineage Resmi | Dasar Bukti Terverifikasi | Batas Penelusuran (*Audit Boundary*) | Implikasi Protokol (`PROPOSED`) |
| :--- | :---: | :--- | :--- | :--- |
| **IEMOCAP** (`5.531` utt, 10 spk) | **`POTENTIAL_OVERLAP`** *(confirmed corpus membership di `Emo-262` SSL `ev-ma-02-08` & `EmoBox` Table 1 `08`; `CONFIRMED_SAMPLE_OVERLAP` hanya untuk `emotion2vec base` SSL tanpa label, bukan bukti sampel test pada `plus_large`)* | Masuk `Emo-262` (`7.0h`, `ev-ma-02-08`) dan `EmoBox` (`5.531` utt, `08` Table 1); `emotion2vec+ seed` dilatih pada `201h` EmoBox lalu menghasilkan pseudo-label ke `base -> large`. | Manifest sampel/fold eksak `201h` (`seed`) dan `42,526h` (`large`) tidak dipublikasikan; tidak bisa memastikan maupun menyangkal overlap sampel test spesifik. | Sah untuk **perbandingan relatif terkontrol `B0-B6`** dengan Mode A (*frozen embedding* + head baru per fold); **dilarang** klaim *zero-shot / unseen generalization*. |
| **CREMA-D** (`7.442` klip, 91 spk) | **`POTENTIAL_OVERLAP`** *(confirmed corpus membership di `EmoBox` Table 1 `08`)* | Tercantum di `EmoBox` Table 1 (`7.442` utt, `5.3h`, 4-fold); terpapar minimal lewat jalur tidak langsung `EmoBox -> seed -> base -> large`. | Manifest eksak `201h` dan `42,526h` tidak dipublikasikan. | Sah untuk **perbandingan relatif terkontrol `B0-B6`** & *speaker-clustered bootstrap* (91 penutur); **dilarang** klaim *zero-shot / unseen*. |
| **Emo-DB** (`535` utt, 10 spk) | **`POTENTIAL_OVERLAP`** *(confirmed corpus membership di `EmoBox` Table 1 `08`)* | Tercantum di `EmoBox` Table 1 (`535` utt, `0.4h`, 4-fold); terpapar lewat jalur `EmoBox -> seed -> base -> large`. | Manifest eksak `201h` dan `42,526h` tidak dipublikasikan. | Sah sebagai korpus komplementer/uji cepat & audit konfound energi; **dilarang** klaim *zero-shot / unseen*. |
| **MSP-IMPROV** (`8.438` turns, 12 spk) | **`NO_OVERLAP_FOUND_WITHIN_AUDITED_SOURCES`** *(tetapi risiko pool `160k h` tetap `UNKNOWN`)* | Tidak tercantum pada daftar 5 korpus `Emo-262` (`02` Table 1) maupun 32 korpus `EmoBox` (`08` Table 1). | Daftar sumber `160,000h` audio mentah (`42,526h` terfilter) tidak dipublikasikan; tidak dapat menjamin 100% bebas paparan tak tercatat. | Kandidat **korpus eksternal paling kuat** (berbahasa Inggris diadik) bila EULA UT Dallas disetujui. |
| **E-SERAVD** & **IndoWaveSentiment** (Indonesia) | **`NO_OVERLAP_FOUND_WITHIN_AUDITED_SOURCES`** *(risiko pool `160k h` tetap `UNKNOWN`)* | Bahasa Indonesia tidak ada dalam 14 bahasa `EmoBox` (`08` Table 1) maupun `Emo-262` (`02`). | Daftar sumber `160k h` tidak dipublikasikan; **keduanya ditolak sebagai benchmark utama** karena keterbatasan kualitas/ID penutur/durasi pada Batch G (`31`, `32`). | Tidak direkomendasikan sebagai benchmark utama eksperimen seleksi segmen. |

---

## 3. Status Smoke Test CPU Lokal (`2026-12-10`)

- **Status Smoke Test**: **`NOT_RUN`**
- **Alasan Factual (Audit Lingkungan `2026-12-10`)**:
  - Pemeriksaan paket Python aktif (`/usr/bin/python3`) menunjukkan `torch: NOT_INSTALLED`, `torchaudio: NOT_INSTALLED`, `funasr: NOT_INSTALLED`, `modelscope: NOT_INSTALLED`, `huggingface_hub: NOT_INSTALLED` (hanya `wave` stdlib + `numpy 2.4.6` + `pypdf 6.21.2` yang terpasang).
  - Sesuai batas recovery (tidak mengunduh bobot multi-GB atau menginstal stack ML berat global tanpa persetujuan serta tidak memalsukan mesin lokal sebagai VPS `2 vCPU / 4 GB RAM`), bobot `model.pt` tidak diunduh pada fase ini.
- **Rencana Smoke Test Terukur Pasca-Phase 4 (Pilot Gate)**:
  1. Buat virtualenv privat terisolasi (`torch` CPU-only + `funasr` + `soundfile` + `psutil`) dan unduh `emotion2vec/emotion2vec_plus_large` revisi pinned `6c303ba987b86b93193de93e34bb2b077a6bedc4` ke direktori cache privat di luar repo.
  2. Inspeksi `state_dict` `model.pt` untuk mencatat jumlah parameter eksak, jumlah blok Transformer aktual (`12` vs `24`), dan `dtype` (`fp32`).
  3. Jalankan smoke test *inference-only* (tanpa *test labels*, `OMP_NUM_THREADS=2`, `MKL_NUM_THREADS=2`, `torch.set_num_threads(2)`, dibatasi `cgroups` / `systemd-run --scope -p CPUQuota=200% -p MemoryMax=4G` bila tersedia) pada 20 sampel audio sintetis/publik berdurasi `1 s`, `2 s`, `3 s`, `5 s`, `8 s`, `12 s` untuk mengukur:
     - `p50` / `p95` wall-clock latency, `RTF`, dan `peak RSS` (verifikasi tidak OOM pada batas `4 GB RAM`);
     - Perbandingan 1 panggilan utuh (`B0`) vs $K$ panggilan sekuensial (`FunASR`) vs $K$ chunk ter-batch (`B1`/`B5`) untuk menentukan *break-even overhead* nyata.

---

## 4. Pembaruan Status Teknis Pasca-Phase 5B (`2026-12-11`, Non-Destruktif)

Catatan historis Bagian 1-3 di atas dipertahankan apa adanya. Pengujian teknis aktual **Phase 5B (Gate P1 & P2-technical)** telah dijalankan dan didokumentasikan lengkap pada [../technical-smoke-test/checkpoint-audit.md](../technical-smoke-test/checkpoint-audit.md) serta [../technical-smoke-test/cpu-feasibility-report.md](../technical-smoke-test/cpu-feasibility-report.md):

- **Status Smoke Test**: **`COMPLETED` (Phase 5B P1: `PASS_ON_PROXY`, `PARTIAL` pada shared `ACTUAL_TARGET_VPS`; P2-technical: `HEADROOM_OBSERVED_VS_B0`; P2-full/P3/P4: `PENDING_PHASE_6`)**.
- **Resolusi Diskrepansi Parameter**: `model.pt` (`1.945.790.254` B, SHA-256 cocok LFS OID) memuat **`162.140.185` parameter FP32** (`618,52 MiB`, `4` prenet + `8` main blok Transformer; `164.048.921` saat diinstansiasi FunASR bersama `10` kunci decoder tak terpakai) plus `~1,30 GB` `last_optimizer_state` Fairseq.
- **Temuan Kritis Loader & Batching**: Stock `funasr.AutoModel` mengalami OOM (`exit 137`) pada batas `4,0 GB decimal` dan `4,0 GiB` zero-swap akibat `copy.deepcopy(ori_state)`; loader lokal aman `weights_only=True` lolos batas `4,0 GB decimal / 0 swap` (`3.104 MiB` cgroup HWM peak, `1.072 MiB` warm RSS, `max_abs_diff = 3,58e-7`). Batching campuran ber-padding menghasilkan drift `0,1538` akibat bleed Conv1D, sehingga kebijakan yang divalidasi adalah `BATCHING_SAME_LENGTH_BUCKET_ONLY` (`<= 5,96e-7`).
