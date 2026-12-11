# Phase 6 Gate Evaluation & Decision Memo (`PROPOSED` — Development-Only)

- **Tanggal**: `2026-12-11`
- **Status Holdout**: **TERKUNCI KERAS** (CREMA-D fold 3–4 dan 2 penutur Emo-DB tidak pernah dibuka; `0` pelanggaran `HoldoutAccessError`).
- **Status Proposal & Publikasi**: `latex/proposal/` tetap `inactive`; status publikasi tetap **`NOT_READY`** (terpisah dari verdict ilmiah; 15 PDF `LOCAL_ONLY` belum dibersihkan oleh pengguna).
- **Kewenangan**: dokumen ini adalah memo keputusan berbasis bukti pilot untuk ditinjau **pengguna dan dosen pembimbing**. Seluruh arah lanjutan tetap berstatus **`PROPOSED`**.

---

## 1. Ringkasan Verdict Gate P1 – P4

| Gate | Tahap | Verdict Phase 6 | Bukti Utama Terukur |
| :--- | :---: | :---: | :--- |
| **P1** (Checkpoint & 4 GB CPU Memory) | 5B + 6E | **`PASS_ON_PROXY`** *(tetap `PARTIAL` di shared VPS Phase 5B; VPS Phase 6 `NOT_RUN`)* | Safe `weights_only=True` loader + exact `10`-key allowlist + `min_input = 400` sampel lulus **`2,621 / 2,621`** eksekusi online tanpa cache di `2 vCPU / 4.0 GB decimal / 0 swap`: `0` OOM, `0.0 MiB` swap, `3,267.8 MiB` cgroup HWM peak (`964.4 MiB` warm RSS). |
| **P2-full** (Uncached End-to-End CPU Speedup) | 6E | **`PASS_SPEEDUP_ON_MULTI_CHUNK_PROXY_WITH_B3_AND_QUALITY_CAVEAT`** | `B5` tanpa cache (`feat 5.2 ms + sel 0.38 ms`) secara nyata lebih cepat dari `B0` pada multi-chunk (`+86.7 ms` / `1.19x` CREMA-D; `+187.1 ms` / `1.43x` Emo-DB; `1.78x–2.10x` pada *synthetic* `5–12 s`) dan `100%` konsisten dengan offline (`60/60` exact `y_pred`). **Namun**: (a) `N = 1` negatif (`-60.4 ms`), (b) `B3` (RMS) lebih cepat secara berpasangan (`18.6–28.8 ms`, `1.26x–1.55x` vs `B0`), dan (c) penghematan ini dibayar penurunan Macro-F1 `-13.3` s.d. `-18.7` pp vs `B0`. |
| **P3** (Cross-Backbone Ranking Transfer) | 6D | **`FAIL_VS_B3_RMS_BASELINE`** *(lulus non-triviality vs random/bottom-K, tetapi gagal melampaui heuristik energi RMS tanpa pelatihan)* | `B5` jelas mengungguli `B5_bottom` (`+14.5` pp CREMA-D; `+8.3` pp Emo-DB), `B2` (`+7.4` / `+5.2` pp), dan `B_uniform` (`+10.6` / `+9.9` pp). **Namun** `B5` **identik dengan `B3` (RMS)** di CREMA-D (`Δ = +0.0006 [-0.0044, +0.0059]`, exact set match `84.9%–86.9%`) dan **kalah dari `B3`** di Emo-DB di semua budget & jendela (`-2.1` pp pada `r=0.50`, `-5.7` pp pada `r=0.25`, `-0.9` pp pada `r=0.75`, `-1.6` pp pada `w_c=1.5 s`), serta menurunkan recall kelas energi rendah (`SAD` CREMA-D jatuh ke `0.526`). |
| **P4** (Soft-to-Hard Gap & Context-Loss) | 6D | **`FAIL_DOMINATED_BY_CHUNKING_CONTEXT_LOSS`** | Internal soft-to-hard gap kecil (`-1.9` pp pada `r=0.50`), tetapi **`B0 -> B1` chunking context-loss sangat besar** (`-15.1` pp CREMA-D = `80.7%` total loss; `-7.3` pp Emo-DB = `55.3%` total loss pada `w_c=1.0 s`). Pelebaran `w_c = 1.5 s` memangkas `B0 -> B1` di Emo-DB menjadi `-3.9` pp (`B5` naik `+5.0` pp ke `0.8876`), tetapi menyusutkan `eligible_1_lt_K_lt_N` menjadi `32.6%` dan `B5` tetap kalah dari `B3` (`0.9036`). |

---

## 2. Implikasi Langsung terhadap Pohon Keputusan Opsi A / Opsi B / Opsi C

Mengacu pada pohon keputusan pra-registrasi di [decision-memo.md](../gap-validation/decision-memo.md) dan [pilot-contract.md](../design-alignment/pilot-contract.md):

### 2.1 Mengapa **Opsi A (`Standard Utterance-CE MIL + Hard Top-K` pada `w_c = 1.0 s`) = `NO-GO`**
Opsi A **tidak dapat dipertahankan** sebagai kontribusi optimasi ML utama karena dua alasan empiris yang tak terbantahkan pada data *development*:
1. **Dominasi Pareto oleh `B3` (RMS Energy)**: pada *hardware* CPU yang sama dan budget chunk yang sama, heuristik zero-training `B3` lebih cepat (`-18.6` s.d. `-28.8 ms`), jauh lebih sederhana (tanpa ekstraksi 34-dim MFCC/F0, tanpa training, tanpa bobot), dan **sama atau lebih akurat** dibanding `B5` di seluruh 9 run (`CREMA-D` dan `Emo-DB`). Ini secara langsung melanggar motivasi dosen ("bukan sekadar heuristik manual") jika dibiarkan tanpa perbaikan formulasi.
2. **Hambatan Struktural `B0 -> B1` Context-Loss**: pemotongan audio menjadi potongan independen `1.0 s` lalu rata-rata uniform merusak konteks prosodi temporal `Emotion2Vec+ Large` (`-15.1` pp di CREMA-D bahkan saat `100%` chunk dikirim), sehingga tidak ada selector chunk `1.0 s` mana pun—bahkan oracle sempurna di atas `B1`—yang dapat mendekati `B0` (`0.8648`) jika hanya merata-ratakan chunk independen `1.0 s`!

### 2.2 Evaluasi Jalur Lanjutan yang Tersedia (Untuk Keputusan Pengguna & Pembimbing)

| Jalur | Formulasi Teknis & Alasan | Risiko Utama | Kecocokan untuk Skripsi D4 Polinema |
| :--- | :--- | :--- | :--- |
| **Opsi B — Redesain Selector & Agregasi (`B5-Distill / Teacher-Aligned + Context-Preserving`)** *(Rekomendasi teknis jika ingin tetap mempertahankan arah "seleksi ML mengungguli heuristik")* | Mengatasi **kedua** akar masalah secara terarah sebelum membuka holdout: (1) **Hilangkan bottleneck `B0 -> B1` context-loss**: alih-alih mengirim `K` chunk `1.0 s` terpisah ke backbone (yang memecah konteks Conv1D/Transformer dan memaksa *multi-call* overhead), gabungkan (*stitch* / *compact*) segmen terpilih sesuai urutan waktu (atau uji jendela lebih panjang `w_c = 1.5–2.0 s` + *learned attention/weighted pooling* + *boundary-aware stitching*) untuk melihat apakah `B1`/stitched-`B5` memulihkan gap ke `B0`; (2) **Ganti supervisi lemah utterance-CE 34-dim dengan supervisi *teacher-aligned* (`B6` LOO / cosine-to-`B0` / logit-KL distillation dari `Emotion2Vec+ Large` pada training folds)** agar selector belajar memilih segmen yang **penting bagi `Emotion2Vec+ Large`** (termasuk emosi berenergi rendah seperti `SAD`/`DIS`/`NEU`), bukan sekadar meniru RMS (`B3`). | Membutuhkan 1 siklus pilot tambahan (Phase 6B / 7-dev) untuk membuktikan bahwa *teacher-aligned* + *stitched/context-preserving* benar-benar melampaui `B3` (RMS) dan mendekati `B0` pada dev folds (serta sebaiknya diuji pada korpus berdurasi lebih panjang seperti IEMOCAP/MSP-IMPROV saat akses tersedia). | **Tinggi (jika lolos pilot Opsi B)**: menghasilkan kontribusi ML sejati yang lahir dari diagnosis empiris kegagalan Opsi A (bukan tebakan). |
| **Opsi C — Studi Empiris & Diagnostik Kelayakan Seleksi Segmen CPU untuk `Emotion2Vec+ Large`** *(Fallback kuat & paling rendah risiko jika Opsi B juga tidak mengungguli `B3` atau waktu sangat ketat)* | Memposisikan skripsi sebagai studi evaluatif-diagnostik komprehensif (*when does pre-encoder segment selection help or fail for frozen speech foundation models on constrained CPUs?*): memetakan secara sistematis (1) *memory wall* stock FunASR vs safe loader, (2) *Conv1D bleed* mixed-length batching vs same-length bucketing, (3) dekomposisi *context-loss* (`B0 -> B1`) vs *selection-loss* (`B1 -> B5`), (4) konvergensi MIL standar ke proksi RMS (`B3`) & kegagalan kelas energi rendah (`SAD`), serta (5) batas rezim durasi (*break-even* `N >= 2` vs `N = 1`, durasi `1–12 s`). | Memerlukan **revisi judul kerja** dan **persetujuan eksplisit dosen pembimbing** agar framing evaluatif/diagnostik diakui setara dengan target skripsi D4 TI. | **Sangat solid secara ilmiah** (bukti sudah hampir lengkap), namun wajib persetujuan framing dari pembimbing terlebih dahulu. |

---

## 3. Rekomendasi Konkret & Keputusan Terbuka untuk Pengguna / Pembimbing

1. **Verdict Ilmiah Phase 6**: **`OPTIONS_B_OR_C_REQUIRED_AFTER_OPTION_A_PILOT`** (Opsi A standar **NO-GO** untuk lanjut langsung ke eksperimen konfirmatori/holdout; holdout **tetap dikunci**).
2. **Langkah Praktis Terbaik (Saran untuk Pengguna)**:
   - **Sebelum menulis proposal (`latex/proposal/`)**: diskusikan hasil Phase 6 ini bersama dosen pembimbing dan putuskan salah satu dari:
     1. **Coba Pilot Terfokus Opsi B** (1 siklus cepat *development-only*): uji dua hipotesis perbaikan sekaligus — (a) **stitched/concatenated selected audio** (1 panggilan backbone tunggal pada segmen terpilih berurutan waktu, yang sekaligus menghilangkan overhead *multi-call* dan berpotensi memangkas `B0 -> B1` context-loss) dan (b) **teacher-aligned MIL distillation** (melatih selector 34-dim + fitur spektral-prosodi ringan dengan target *leave-one-out / similarity importance* dari `Emotion2Vec+ Large` train-only, serta penyeimbangan kelas untuk `SAD`/`DIS`/`NEU`) untuk menguji apakah `B5-v2` mengungguli `B3` (RMS) dan memangkas gap terhadap `B0`.
     2. **Pivot framing ke Opsi C** (studi empiris-diagnostik + rekomendasi arsitektur deployment CPU) jika pembimbing menyetujui studi evaluatif berbasis temuan negatif/diagnostik ini.
   - **Paralel (tetap direkomendasikan)**: ajukan akses akademik **IEMOCAP** (`mean ~4.5 s`) dan/atau **MSP-IMPROV**, karena pada durasi `>= 5 s` penghematan CPU mencapai `1.78x–2.10x` (jauh lebih relevan dibanding korpus `2–3 s`).
   - **Terpisah (Publikasi GitHub)**: bersihkan `15` PDF `LOCAL_ONLY` dari riwayat Git atau ubah repo ke privat sebelum publikasi (`PUBLICATION_NOT_READY`).
