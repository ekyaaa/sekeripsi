# Research Status & Validation Backlog

Pembaruan terakhir: **2026-12-09** (pasca penyelesaian **Phase 2 — PDF Acquisition & Targeted Literature Completion**).

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :--- |
| PDF fisik terverifikasi di `articles/proposal/` | `43` | `34` `PUBLIC_CC` + `9` `LOCAL_ONLY` (ID `33`–`36`, `39`–`43`: khusus lokal, jangan publish ke repo publik); 100% ber-*text-layer*, `0` duplikat SHA-256 |
| Entri katalog di `articles/proposal/article-list.md` | `43` (`24` Utama, `19` Pendukung) | 100% `[x]` sinkron 1-ke-1 dengan disk |
| Folder telaah full-text di `research/papers/` (di luar `_template/`) | `0` | Menunggu Phase 3 (full-text review) |
| Baris bukti `VERIFIED` di `research/synthesis/evidence-matrix.md` | `0` | Menunggu Phase 3 (ekstraksi halaman 1-based & quote verbatim) |
| Total kandidat unik di `research/literature-leads.md` (`L01`–`L76`) | `76` | `34` `PDF_ACQUIRED`, `9` `PDF_LOCAL_ONLY`, `10` `PENDING_RIGHTS`, `10` `PENDING_FULLTEXT`, `13` `EXCLUDED` |
| Cakupan kandidat P0 (`14` total) | `11` tersedia lokal (`7` `PUBLIC_CC`, `4` `LOCAL_ONLY`), `3` `PENDING_FULLTEXT` | `Zhao 2026`, `Ma 2024`, `Ilse 2018`, `Mustaqeem 2020`, `Lin & Busso 2023`, `Xia 2020`, `Antoniou 2023`, `SEAEI-MIL`, `Mao 2019/2020/2022` tersedia; tersisa 3 P0 paywalled (`L07`, `L28`, `L43`) |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold tetap nonaktif hingga Phase 3 & persetujuan pembimbing |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih |

## 2. Daftar Keputusan (`DECIDED` / `PROPOSED` / `PENDING`)

| Kategori | Item | Status | Keterangan |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Mengikuti arahan dosen bahwa seleksi harus berbasis ML, bukan manual/heuristik saja. Pengesahan resmi proposal tetap `PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Sementara; belum diubah dan belum disahkan pembimbing. |
| Metode usulan | Lightweight attention-based MIL selector dari fitur akustik ringan + hard top-K -> `Emotion2Vec+ Large` frozen | `PROPOSED` | Belum dikunci; perlu validasi kebaruan terhadap pembanding P0 (terutama Zhao 2026, Mustaqeem 2020, MSMF-MIL, Zhang 2026) serta uji pilot. |
| Pembanding | `B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering (opsional), `B6` ablation-guided regressor (opsional) | `PROPOSED` | Evaluasi juga kelayakan pembanding *learned contiguous pre-selection* budget-matched (Zhao 2026) setelah telaah Phase 3. |
| Chunking & Budget | Durasi awal 3 detik; variasi stride/overlap/padding; budget K absolut dan/atau rasio 25%/50%/75%/100% | `PROPOSED` | Bukan asumsi optimal; diuji pada RQ3. |
| Dataset | IEMOCAP (kandidat utama, rilis USC SAIL terbatas); Emo-DB & CREMA-D (terbuka: CC0/CC BY & ODbL v1.0); MSP-IMPROV (EULA UT Dallas); IndoWaveSentiment / E-SERAVD (CC BY 4.0, opsional) | `PENDING` | Akses & lisensi awal sudah diaudit di [pdf-acquisition-report.md](pdf-acquisition-report.md), tetapi audio belum diunduh dan distribusi durasi/bag belum dihitung. |
| Audit checkpoint | Dokumentasi resmi `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba9`, FunASR Model License v1.1, ~300M param, 16 kHz, `embed_dim: 1024`, 9 kelas, CPU 4 GB didukung) | `PARTIAL` (dokumen resmi diaudit; uji pilot CPU `PENDING`) | **Temuan kritis:** `emotion2vec+` di-*fine-tune* iteratif dari **EmoBox** (yang mencakup IEMOCAP/Emo-DB/CREMA-D), sehingga evaluasi *zero-shot* pada korpus EmoBox berisiko kontaminasi data latih hulu. |
| Lingkungan benchmark | Target deployment `2 vCPU / 4 GB RAM`; training terpisah pada GPU/Colab bila tersedia | `PROPOSED` | Konfigurasi CPU, thread, dtype, warm-up, dan pengulangan belum dikunci. |
| Statistik & non-inferiority | Macro F1, UAR, p50/p95 latency, RTF, peak RAM, segment reduction rate; uji berpasangan menghormati klaster | `PROPOSED` / `PENDING` | Metode inferensi final dan margin non-inferiority (jika dipakai) ditetapkan sebelum melihat *test set*. |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal penelitian resmi, persetujuan pembimbing | `PENDING` | Tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi, Kategori Kurang, & P0 Terblokir

1. **P0 yang masih terblokir (3 dari 14 P0 masih paywalled)**:
   - **Paywalled (`PENDING_FULLTEXT`, 3 P0)**: `L07` Li et al. (2025) *MSMF-MIL* (IEEE TCE), `L28` Gil-Pita et al. (2025) *Adaptive Timeframe Segmentation* (IEEE ICSPCC), `L43` Zhang et al. (2026) *Two-stage MIL Hybrid* (Elsevier CSL).
   - **Catatan redistribusi publik (`LOCAL_ONLY`, 9 PDF)**: `33` (`L35` SEAEI-MIL), `34`–`36` (`L02/L03/L37` Mao 2019/2020/2022), `39` (`L25` CREMA-D), `40` (`L73` Interspeech 2009), `41` (`L21` LIGHT-SERNET), `42` (`L26` Vesper), `43` (`L75` DistilHuBERT) tersedia untuk telaah lokal, tetapi **jangan dipublikasikan di GitHub publik / GitHub Pages**.
2. **Item krusial tersisa pada G7 (Dataset Primer)**:
   - `L13` Busso et al. (2008) *IEMOCAP* (Springer paywalled) dan `L71` Burkhardt et al. (2005) *Emo-DB* (link resmi terkoreksi: `https://www.isca-archive.org/interspeech_2005/burkhardt05b_interspeech.pdf`; berkas sebelumnya `Emofilt` bukan Emo-DB sehingga telah dikarantina keluar dari `articles/proposal/`).
3. **Antrean Phase 3 (Full-Text Review & Ekstraksi Bukti Halaman 1-Based)**:
   - Mulai telaah full-text pada 11 P0 yang sudah fisik di `articles/proposal/` (urutan: `01` Zhao 2026 -> `33` SEAEI-MIL -> `02` Ma 2024 -> `34`–`36` Mao 2019/2020/2022 -> `04` Mustaqeem 2020 -> `05` Lin & Busso 2023 -> `06` Xia 2020 -> `03` Ilse 2018 -> `07` Antoniou 2023), lalu lanjut ke `08`–`32` dan `37`–`43`, catat ke `research/papers/<ID>-<slug>/`, dan isi `research/synthesis/evidence-matrix.md`.
4. **Audit dataset fisik & uji pilot CPU (`PENDING`)**:
   - Ajukan akses IEMOCAP (USC SAIL), audit durasi/bag pada CREMA-D/Emo-DB/IEMOCAP, tangani risiko kontaminasi hulu `EmoBox` -> `Emotion2Vec+ Large`, dan jalankan pilot CPU sebelum mengaktifkan `latex/proposal/`.
