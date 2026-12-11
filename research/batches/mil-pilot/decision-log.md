# Phase 6 Decision Log (`PROPOSED` — Pilot Operational Record)

Catatan ini memisahkan secara eksplisit: (1) keputusan operasional pilot yang disetujui pengguna, (2) default teknis yang dipilih agent/prompt selama eksekusi pilot, dan (3) keputusan desain riset yang **tetap berstatus `PROPOSED` / menunggu persetujuan pembimbing**.

Persetujuan pengguna atas pilot Phase 6 **bukan** persetujuan pembimbing, bukan otorisasi membuka holdout, bukan izin mengubah layanan EVA, dan bukan izin publikasi.

---

## 1. Keputusan Operasional Pilot (Disetujui Pengguna untuk Development-Only Pilot)

| ID | Keputusan Operasional Pilot | Status |
| :--- | :--- | :---: |
| P6-U1 | Menjalankan Opsi A terlebih dahulu: lightweight attention-based MIL + hard top-K, frozen `Emotion2Vec+ Large`, Mode A (1024-d embedding + classifier train-only per fold) | `APPROVED_FOR_PILOT_ONLY` (desain riset tetap `PROPOSED`) |
| P6-U2 | CREMA-D primer sementara, Emo-DB pendukung; tidak menunggu akses IEMOCAP/MSP-IMPROV | `APPROVED_FOR_PILOT_ONLY` |
| P6-U3 | 16 kHz mono, `w_c = 1.0 s`, `overlap = 0%`, `r = 0.50` utama; `1.5 s` / `2.0 s` alternatif, `r = 0.25` stress, `r = 0.75` eksploratif, `r = 1.00` kontrol (bukan Cartesian grid penuh) | `APPROVED_FOR_PILOT_ONLY` |
| P6-U4 | Mulai dari 34-dim fitur akustik ringan Phase 5B (`MFCC + F0/voiced + RMS + ZCR`, non-GeMAPS) | `APPROVED_FOR_PILOT_ONLY` |
| P6-U5 | Safe loader Phase 5B (`weights_only=True` + official `Emotion2vec`, tanpa `deepcopy`), FP32, pinned checkpoint, same-length bucket batching only | `APPROVED_FOR_PILOT_ONLY` |
| P6-U6 | `N = 1` bypass MIL; `K = N` bypass ranking di inference dengan accounting eksplisit; B1–B7 memakai shared head B1 (bukan diam-diam head B0) | `APPROVED_FOR_PILOT_ONLY` |
| P6-U7 | Proxy CPU hard limit `2 vCPU / 4,000,000,000 B / 0 swap`; VPS aktual lingkungan terpisah (tidak disamakan; `NOT_RUN` tanpa otorisasi khusus Phase 6) | `APPROVED_FOR_PILOT_ONLY` |
| P6-U8 | Holdout CREMA-D fold 3–4 dan 2 speaker Emo-DB tetap terkunci keras | `LOCKED` |

---

## 2. Default Agent / Prompt (Tidak Terbukti Optimal; Dicatat untuk Audit)

| Parameter | Nilai Default Pilot | Alasan & Status |
| :--- | :--- | :--- |
| Kebijakan tail `< 400` sampel | Right zero-pad lokal ke tepat `400` sampel (`25 ms`), identik untuk semua metode (B1–B7), sambil mencatat `valid_len` dan `proc_len` terpisah | Ditemukan melalui probe nyata `backbone-probe.json`: CNN backbone error untuk `1..399` sampel dan valid mulai `400` sampel. Status `PROPOSED`; merge-tail dicatat sebagai alternatif terpisah. |
| Arsitektur & optimasi MIL | `phi`: Linear(34→64)+ReLU+Dropout(0.1), scalar attention `V`(64→32)→`tanh`→`w`(32→1), linear classifier(64→C); AdamW `lr=1e-3`, `wd=1e-2`, batch 32, max 50 epoch, patience 8 pada inner-val CE loss, tanpa refit pada outer train | Default sederhana dan reprodusibel sesuai prompt; bukan hiperparameter optimal teruji. |
| Classifier head Mode A | Multinomial logistic regression (L-BFGS) atas embedding 1024-d terstandarisasi train-only; `L2 in {1e-4, 1e-3, 1e-2, 1e-1}` dipilih via inner-val Macro-F1 lalu refit pada seluruh outer-train; tanpa class weights | Titik awal linear teratur tanpa tuning pada outer test fold. |
| Inner validation split | CREMA-D: ~20% speaker outer-train (`7` speaker per fold); Emo-DB: `2` dari `7` speaker outer-train; seed deterministik per fold dari `20261211` | Mencegah kebocoran outer evaluation fold pada early stopping, scaler, dan L2 head. |
| Seeds | Split: `20261211` (locked); Selector MIL: `17, 42, 73`; Random B2: `11, 23, 37, 53, 71`; B4 K-means: `101` | Memenuhi minimal `>= 3` seed selector dan `>= 5` seed random. |
| Bin durasi pra-test | `< 2.0 s`, `2.0–3.0 s`, `>= 3.0 s` | Ditetapkan sebelum melihat hasil kualitas pilot. |
| Sampel benchmark CPU Phase 6E | `30` dev CREMA-D + `30` dev Emo-DB (stratifikasi kuantil durasi, penutur, kelas, fold; seed `20261211`) + `6` synthetic scaling (`1, 2, 3, 5, 8, 12 s`), `warmup = 2`, `R = 5`, order interleaved seed `20261219`, `max_batch = 8` | Ditetapkan sebelum pengukuran timing; subset ablasi sequential `10` utterance dipasangkan. |
| Label CREMA-D | Label *intended* (kode nama berkas, 6 kelas native); label *perceived* tidak dicampur | Default usulan sesuai mandat; tingkat kesepakatan `intended` vs `VoiceVote` (`45.4%`) dan `MultiModalVote` (`74.9%`) dilaporkan di `dataset-split-report.md`. |

---

## 3. Keputusan Akademik yang Tetap `PENDING` Pembimbing / Phase 7

1. Persetujuan formal judul kerja (atau alternatif judul Opsi C jika hasil menuntut framing diagnostik/feasibility).
2. Margin praktis kualitas (toleransi penurunan Macro-F1/UAR) untuk klaim efisiensi/optimasi sebelum eksperimen konfirmatori.
3. Keputusan final antara Opsi A, Opsi B (budget-aware / teacher-aligned distillation dengan B6), atau Opsi C (empirical feasibility study).
4. Keputusan final mengenai penggunaan label *intended* vs *perceived* CREMA-D, serta apakah menunggu akses IEMOCAP/MSP-IMPROV untuk eksperimen konfirmatori.
5. Keputusan publikasi & pembersihan repositori (`15` PDF `LOCAL_ONLY`, `deploy-pages.yml --public-mode`).
