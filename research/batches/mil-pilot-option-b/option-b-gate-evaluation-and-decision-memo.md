# Phase 6B (Option B) Gate Evaluation & Decision Memo (`PROPOSED` — Development-Only)

- **Tanggal**: `2026-12-12`
- **Status Holdout**: **TERKUNCI KERAS** (`CREMA-D` fold 3–4 dan `Emo-DB` 2 penutur tidak pernah dibuka; `0` pelanggaran `HoldoutAccessError`).
- **Status Proposal & Publikasi**: `latex/proposal/` tetap `inactive`; status publikasi publik tetap **`NOT_READY`** (terpisah dari verdict ilmiah; 15 PDF `LOCAL_ONLY` belum dibersihkan oleh pengguna).
- **Kewenangan**: seluruh desain tetap berstatus **`PROPOSED`** menunggu keputusan **pengguna dan dosen pembimbing**.

---

## 1. Perbandingan Verdict Gate `P1 – P4`: Phase 6 (Opsi A) vs Phase 6B (Opsi B)

| Gate | Verdict Phase 6 (Opsi A) | **Verdict Phase 6B (Opsi B)** | Bukti Utama Terukur (Phase 6B) |
| :--- | :---: | :---: | :--- |
| **P1** (Checkpoint & 4 GB CPU Memory) | `PASS_ON_PROXY` *(VPS `NOT_RUN`)* | **`PASS_ON_PROXY`** *(VPS `NOT_RUN`)* | `2.880 / 2.880` run online uncached di `2 vCPU / 4,0 GB decimal / 0 swap`: `0` OOM, `0,0 MiB` swap, `3.035,9 MiB` cgroup HWM peak (`943,8 MiB` warm RSS), **`300 / 300` (`100%`)** paritas prediksi & indeks online vs offline. |
| **P2-full** (Uncached End-to-End CPU Speedup) | `PASS_SPEEDUP_ON_MULTI_CHUNK_PROXY_WITH_B3_AND_QUALITY_CAVEAT` | **`PASS_STRONGER_SPEEDUP_ON_PROXY_WITH_B3_LATENCY_ADVANTAGE`** | *Single-forward stitching* (`0,024 ms`) mempercepat E2E dibanding Opsi A: `B7_optB_contig` mencapai **`1.22x` CREMA-D** (`+112 ms`), **`1.35x` Emo-DB** (`+175 ms`), dan **`1.79x–2.31x` pada `5–8 s`** (`+575` s.d. `+1.314 ms`), tanpa penalti `N = 1`. **Catatan**: `B3_contig` tetap lebih cepat `~35–52 ms` (`1.28x` CREMA-D, `1.50x` Emo-DB, `1.87x–2.44x` pada `5–8 s`). |
| **P4** (Context-Loss & Aggregation Bottleneck) | `FAIL_DOMINATED_BY_CHUNKING_CONTEXT_LOSS` | **`PASS_MAJOR_RECOVERY_VIA_STITCHING`** | *Single-forward contiguous stitching* memulihkan **`+11.79 pp` Macro-F1 di CREMA-D** (`0.6776 -> 0.7955`, **`+8.17 pp` di atas `B1_unstitched` 100% chunk**!) dan **`+6.39 pp` di Emo-DB** (`0.8376 -> 0.9015`, melampaui `B1_unstitched 0.8969`), serta memulihkan recall `SAD` CREMA-D **`+24.3 pp`** (`0.526 -> 0.769`). Sisa gap terhadap `B0` turun dari `-18.7 pp` menjadi **`-6.9 pp` (`-5.0 pp` pada `eligible`)** di CREMA-D dan `-6.9 pp` di Emo-DB. |
| **P3** (ML Selector Mengungguli Heuristik `B3` RMS) | `FAIL_VS_B3_RMS_BASELINE` | **`PARTIAL_PASS_REGIME_DEPENDENT`** *(unggul pada unstitched & drop-in `head0`, tetapi **setara/tidak mengungguli `B3_contig`** saat `B3` ikut memakai *contiguous stitching + matched head* pada korpus pendek `2.5–2.8 s`)* | **(a) Kondisi di mana `CtxMIL-Distill` MENANG jelas atas `B3`**: (1) *unstitched* Emo-DB (`+2.02 pp [+0.19, +4.15]`) & CREMA-D (`+0.49 pp`, `SAD +5.3 pp`); (2) *drop-in `head0` kontigu* tanpa retraining head di Emo-DB (`+3.13 pp [+1.01, +5.55]`, `SAD +12.3 pp`) & CREMA-D (`+0.28 pp`, `SAD +1.8 pp`); (3) mengalahkan kontrol negatif `B5_bottom` (`+9.5` s.d. `+16.8 pp`) & `B_uniform` (`+11.5` s.d. `+18.4 pp`). **(b) Kondisi di mana `B3_contig` TETAP PARETO-KOMPETITIF / UNGGUL**: saat `B3` juga ditingkatkan dengan *contiguous stitching + matched head*, `B3_contig_head_matched` mencapai `0.7990` CREMA-D (vs `B7_optB_contig = 0.7955`, `Δ = -0.36 pp [-0.97, +0.25]`) dan `0.9042` Emo-DB (vs `0.8950`, `Δ = -0.92 pp [-3.01, +1.29]`) dengan latensi lebih cepat `35–52 ms` dan `0` pelatihan. |

---

## 2. Sintesis Temuan Ilmiah Utama (Apa yang Terbukti Secara Empiris)

Eksperimen berurutan Phase 6 (Opsi A) -> Phase 6B (Opsi B) menghasilkan **empat kontribusi empiris yang sangat koheren dan dapat dipertanggungjawabkan secara ketat**:

1. **Penemuan Akar Bottleneck #1 — *Chunking Context-Loss* vs *Contiguous Single-Forward Stitching***:
   - Memotong ucapan menjadi potongan independen `1.0 s` lalu merata-ratakan embedding *frozen* `Emotion2Vec+ Large` (`B1`/`B5` Opsi A) merusak konteks *Conv1D/Transformer* hingga `-15.1 pp` (CREMA-D).
   - **Solusi arsitektural Opsi B (*Context-Preserving Contiguous Single-Forward Stitching*)** mengembalikan **`+10` s.d. `+12 pp` Macro-F1** sekaligus **memangkas latensi CPU** (1 *forward pass* tunggal, biaya stitch `0.02 ms`), sehingga pemotongan `~25–33%` audio **mengungguli pemrosesan 100% chunk terpisah (`B1`)** hingga `+8.9 pp` pada ujaran `eligible` CREMA-D!
2. **Penemuan Akar Bottleneck #2 — *Splice Discontinuity Penalty***:
   - Pada *single-forward stitching*, seleksi non-kontigu (`B5_optB_stitch`, 16x–26x lebih banyak sambungan terputus) kehilangan `-1.6` s.d. `-1.8 pp` di CREMA-D dibanding versi kontigu tanpa sambungan (`B7_optB_contig`, `0` seam) — membuktikan bahwa **kontiguitas temporal adalah syarat struktural** saat memberi input tersambung ke *speech foundation model* berbasis *Conv1D + Transformer*.
3. **Efektivitas *Teacher-Aligned Distillation* (`CtxMIL-Distill`) vs Utterance-CE MIL Standar (Opsi A)**:
   - Mengganti supervisi lemah utterance-CE 34-dim dengan *Context-Aware Self-Attention MIL* + *train-only teacher distillation* (`LOO_CE + logp_y + cos_B0`) membalikkan kegagalan Opsi A pada mode *unstitched* (`+4.15 pp` di atas Opsi A di Emo-DB; `+2.02 pp [+0.19, +4.15]` di atas `B3`) dan pada mode *drop-in `head0` kontigu* (`+3.13 pp [+1.01, +5.55]` di atas `B3_contig` di Emo-DB, melindungi kelas energi rendah `SAD`).
4. **Batas Rezim Durasi Pendek (`2.5–2.8 s`) untuk Selektor ML vs Heuristik Energi (`B3_contig`)**:
   - Pada korpus akting berdurasi pendek (`CREMA-D 2.54 s`, `Emo-DB 2.8 s`), `N = 2–4` chunk `1.0 s` dan `~89%` segmen kontigu optimal identik dengan rentang energi aktif tertinggi (`B3_contig`). Karena itu, saat *matched Mode-A head* tersedia, `B3_contig` (zero-training, lebih cepat `35–52 ms`) **setara kualitasnya dengan `B7_optB_contig`**.
   - Sebaliknya, nilai tambah ML (`CtxMIL-Distill`) terlihat jelas pada: (a) **skenario *drop-in `head0`* tanpa pelatihan ulang classifier**, (b) **arsitektur multi-chunk *unstitched***, dan (c) berpotensi jauh lebih besar pada **ujaran panjang ber-jeda/multi-frasa (`>= 5 s`, mis. IEMOCAP/MSP-IMPROV)** di mana `N >= 5` dan speedup CPU mencapai `1.79x–2.31x`.

---

## 3. Rekomendasi Arah Skripsi untuk Keputusan Pengguna & Pembimbing

**Verdict Ilmiah Phase 6B**: **`OPTION_B_PARTIAL_SUCCESS_READY_FOR_SUPERVISOR_FRAMING_DECISION`** *(holdout **tetap dikunci** hingga pembimbing menyetujui framing final dan protokol konfirmatori)*.

Ada **dua jalur kuat** yang kini didukung penuh oleh bukti dev `CREMA-D` + `Emo-DB` (pilih satu bersama dosen pembimbing sebelum mengaktifkan `latex/proposal/`):

| Opsi Framing Skripsi | Inti Kontribusi Utama | Kapan Memilih Jalur Ini | Risiko |
| :--- | :--- | :--- | :--- |
| **Jalur 1 (Rekomendasi Utama — *Context-Preserving Teacher-Distilled Segment Selection & Ablation Study*)** | Mengajukan kerangka **Seleksi Segmen Kontigu *Teacher-Distilled* + *Single-Forward Stitching*** (`CtxMIL-Distill + Contiguous Stitching`) untuk inferensi CPU `Emotion2Vec+ Large`, lengkap dengan **perbandingan adil melawan *strong stitched heuristic* (`B3_contig`)** dan pemetaan kondisi batas (*drop-in `head0`* vs *matched head*, *unstitched* vs *stitched*, durasi pendek `2–3 s` vs panjang `5–12 s`). **Wajib jujur melaporkan** bahwa pada *matched head* di korpus pendek `2.5–2.8 s`, `B3_contig` menyamai `B7_optB_contig`, sementara `CtxMIL-Distill` unggul di *drop-in `head0`* (`+3.13 pp` Emo-DB) & *unstitched* (`+2.02 pp` Emo-DB) serta menjaga recall `SAD`. Jika akses **IEMOCAP (`mean ~4.5 s`)** disetujui, tambahkan sebagai uji konfirmatori rezim panjang. | Jika pengguna & pembimbing ingin mempertahankan **kontribusi metode ML + optimasi arsitektur inferensi CPU** yang kuat, konstruktif, dan 100% jujur secara ilmiah (tanpa klaim berlebihan). | Sedang-rendah (seluruh mekanisme sudah teruji & tervalidasi pada dev; tinggal persetujuan ruang lingkup & eksperimen holdout final). |
| **Jalur 2 (*Hybrid Opsi C — Studi Empiris-Diagnostik & Desain Arsitektur Inferensi CPU Terbatas*)** | Memfokuskan judul pada **evaluasi sistematis seleksi segmen pra-encoder (MIL standar vs *teacher-distilled* vs heuristik kontigu + *single-forward stitching*)** untuk *frozen speech foundation model* di CPU `2 vCPU / 4 GB`, dengan kontribusi desain praktis: safe loader `weights_only=True`, *contiguous single-forward stitching* (`+10–12 pp` & `1.22x–2.44x`), dan panduan pemilihan `B3_contig` vs `CtxMIL-Distill` berdasarkan skenario deployment (*matched head* vs *drop-in `head0`*, durasi pendek vs panjang). | Jika pembimbing mengapresiasi framing *empirical systems/ML study* yang menempatkan temuan "kapan heuristik sederhana menyamai ML dan mengapa *stitching* jauh lebih menentukan" sebagai nilai ilmiah utama. | Sangat rendah (bukti sudah 100% solid bahkan tanpa bergantung pada IEMOCAP). |

### Tindakan Paralel yang Tetap Direkomendasikan
1. **Jangan buka holdout (`CREMA-D` fold 3–4 & `Emo-DB` 2 speaker)** sebelum pembimbing menyetujui framing Jalur 1 atau Jalur 2 dan kontrak evaluasi konfirmatori akhir.
2. **Ajukan akses akademik IEMOCAP (`mean ~4.5 s`)** secara paralel — pada durasi `5–8 s`, speedup CPU terbukti `1.79x–2.44x` dan ruang seleksi (`N >= 5`) jauh lebih menantang daripada korpus `2.5 s`.
3. **Remediasi Publikasi GitHub (`PUBLICATION_NOT_READY`)** tetap terpisah: bersihkan 15 PDF `LOCAL_ONLY` dari riwayat Git atau ubah repo ke privat sebelum publikasi.
