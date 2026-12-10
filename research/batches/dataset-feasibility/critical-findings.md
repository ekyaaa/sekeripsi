# Critical Findings: Dataset Feasibility & Checkpoint Audit (Phase 5A)

Dokumen ini merangkum risiko kritis, temuan negatif empiris, serta pertanyaan terbuka dari audit fisik dataset (**Emo-DB** `535` WAV, **CREMA-D** `7.442` WAV) dan audit lineage/teknis checkpoint `Emotion2Vec+ Large`. Seluruh rekomendasi berstatus **`PROPOSED`** dan tidak mengunci desain Phase 4.

## 1. Temuan Negatif & Risiko Kritis (Berbasis Pengukuran Fisik)

1. **`w_c = 3,0 s` kolaps pada mayoritas utterance Emo-DB & CREMA-D (risiko kegagalan mekanisme MIL)**
   - **Bukti fisik**: `65,42%` Emo-DB dan `83,18%` CREMA-D berdurasi `<= 3,0 s` (`N = 1`, nol pruning mungkin terjadi). Pada `r = 0,50, ov = 0%`, rasio durasi input ber-padding terhadap `B0` justru **`1,0894x`** (Emo-DB) dan **`1,1798x`** (CREMA-D) -> **lebih boros** dari `B0`!
   - **Implikasi `PROPOSED`**: `w_c = 3,0 s` tidak boleh dikunci sebagai parameter tunggal; wajib evaluasi `w_c in {1.0, 1.5, 2.0} s` non-overlap serta mengupayakan korpus berdurasi lebih panjang (IEMOCAP atau stratifikasi panjang utterance) tanpa membuang audio pendek diam-diam.

2. **Bias durasi antar-kelas (*Class-Duration Confounding*) pada seleksi berbasis panjang**
   - **Bukti fisik**: Pada `w_c = 3,0 s (ov=0%)`, proporsi $N \ge 2$ di Emo-DB sangat timpang (`fear` `13,04%`, `neutral` `20,25%` vs `sadness` `75,81%`), demikian pula di CREMA-D (`happiness` `7,47%`, `neutral` `9,29%` vs `disgust` `31,47%`).
   - **Implikasi `PROPOSED`**: Pada `w_c` terlalu besar, pemangkasan hanya mengenai kelas berdurasi panjang sehingga metrik `UAR/Macro F1` dapat terdistorsi secara tidak simetris. Penggunaan `w_c = 1,0 s` atau `1,5 s` (ov `0%`) menyamakan chunkability ke `91,3% - 100,0%` di semua kelas.

3. **Pajak Overlap (`Overlap Tax`) membatalkan penghematan komputasi terhadap `B0`**
   - **Bukti fisik**: Pada `ov = 50%` dan `r = 50%`, meskipun `global_chunk_reduction_pct` tampak besar (`40,15% - 44,70%`), total durasi audio yang masuk ke backbone justru **`0,99x - 1,03x`** lebih besar daripada `B0` (*full raw utterance*)! Penghematan bersih terhadap `B0` pada `ov = 50%` baru terjadi pada `r = 0,25` (`0,57x - 0,62x`).
   - **Implikasi `PROPOSED`**: Jangan melaporkan "% reduksi chunk" tanpa melaporkan `input_vs_B0_ratio` (unpadded/padded) dan latensi dinding CPU aktual terhadap `B0`. Prioritaskan `ov = 0%` pada desain awal.

4. **Anomali kebersihan data fisik pada CREMA-D**
   - **Bukti fisik**: Ditemukan `1` berkas PCM all-zero (`1076_MTI_SAD_XX.wav`, `rms = 0.0`, durasi `2,569 s`) dan `3` pasangan berkas SHA-256 bit-identik berlabel bertentangan (`1006_TIE_HAP/NEU`, `1013_WSI_DIS/SAD`, `1017_IWW_ANG/FEA`).
   - **Implikasi `PROPOSED`**: Wajib mencatat aturan karantina/eksklusi 1 berkas silent dan 3 pasang duplikat secara eksplisit dalam manifest preprocessing agar eksperimen reprodusibel.

5. **Keterbatasan spesifik Emo-DB (`45` Burkhardt 2005)**
   - **Bukti literatur + fisik**: Hanya `10` penutur (`535` utt, `0,41 jam`) dan gain perekaman pernah disesuaikan antara *anger* dan *sadness* (`ev-burkhardt-45-04`), sehingga fitur energi absolut berpotensi bias. Emo-DB layak sebagai korpus uji cepat/komplementer, bukan benchmark tunggal.

6. **Keterbatasan spesifik CREMA-D (`39` Cao 2014)**
   - **Bukti literatur + fisik**: Unggul pada jumlah klaster penutur (`91` aktor, kuat untuk *speaker-clustered bootstrap*), namun pengenalan manusia *audio-only* hanya `40,9%` (`ev-cao-39-02`), `< 15%` berkekuatan ekstrem (`ev-cao-39-03`), dan durasi pendek (`83,18% <= 3,0 s`).

7. **Risiko *Upstream Exposure* Backbone `Emotion2Vec+ Large` (`POTENTIAL_OVERLAP`)**
   - **Bukti audit (`checkpoint-audit.md`)**: Model card resmi menyebut `~42.526 jam` data training (termasuk dataset berlabel publik melalui ekosistem EmoBox; IEMOCAP, CREMA-D, dan Emo-DB termasuk dalam 32 korpus EmoBox `08`). Meskipun klasifikasi pada eksperimen ini memakai backbone *frozen* + head baru per fold, hal itu **tidak menghapus exposure hulu**.
   - **Implikasi `PROPOSED`**: Dilarang mengklaim evaluasi *zero-shot* atau *unseen-corpus generalization* pada IEMOCAP/CREMA-D/Emo-DB. Evaluasi tetap sah untuk **perbandingan efisiensi relatif intra-backbone** (`B0..B6` vs MIL selector pada backbone yang sama), dan MSP-IMPROV (`46`) dapat dipertimbangkan sebagai korpus eksternal komplementer karena belum ditemukan bukti inklusinya pada EmoBox (masih perlu verifikasi akhir saat akses diperoleh).

8. **Akses Terbatas IEMOCAP & MSP-IMPROV + Smoke Test CPU `NOT_RUN`**
   - IEMOCAP (`44`) dan MSP-IMPROV (`46`) berstatus `METADATA_ONLY_RESTRICTED` hingga pengguna mengajukan rilis akademik resmi.
   - Smoke test CPU `Emotion2Vec+ Large` berstatus **`NOT_RUN`** karena `torch`/`funasr`/`model.pt` belum terpasang di lingkungan recovery saat ini (`checkpoint-audit.md`). Pengukuran wall-clock `p50/p95`, `RTF`, `peak RSS`, dan *break-even* `K` sekuensial vs batched menjadi pekerjaan wajib pertama pada fase pilot pasca-Phase 4.

## 2. Pemisahan Risiko yang Dapat Diperbaiki vs Blocker Eksternal

| Kategori | Item | Status / Tindakan |
| :--- | :--- | :--- |
| **Dapat Diperbaiki di Desain Phase 4** | Revisi `w_c = 3,0 s` ke sweep `{1.0, 1.5, 2.0} s` non-overlap; stratifikasi panjang utterance; karantina 1 silent + 3 duplikat CREMA-D; koreksi narasi non-zero-shot | Siap dibahas pada `04_RESEARCH_GAP_VALIDATION.md` |
| **Blocker Akses Eksternal (Tindakan Pengguna)** | Formulir rilis akademik USC SAIL (IEMOCAP) dan opsional EULA UT Dallas (MSP-IMPROV) | Pengguna mengajukan permohonan akses resmi bila dataset tersebut dipilih |
| **Blocker Lingkungan Pilot (Pasca-Phase 4)** | Pemasangan `torch` CPU, `funasr`/`modelscope`, unduhan bobot `emotion2vec_plus_large` ke cache privat di luar Git, serta uji pada target CPU terisolasi (`2 vCPU / 4 GB RAM`) | Dilaksanakan di Phase 5B setelah desain dikunci |
