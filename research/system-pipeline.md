# Arsitektur dan pipeline teknis SER

Versi Phase 7B.1 · `PROPOSED`. Opsi B menjadi rancangan yang dipertimbangkan. [Kontrak metode dan diagram](batches/context-finalization/method-contract.md), [matriks kondisi](batches/context-finalization/experiment-matrix.md).

## 1. Alur offline dan online

- **Offline** — Split utterance menurut penutur, ekstrak DSP 34 dan embedding 1024 dari chunk dengan E frozen. Fit scaler hanya dari partisi fitting. Fit head teacher pada mean embedding dari speaker subfold lain, bentuk utility cached LOO OOF, dan train MLP skalar dengan KL. Inner-val memilih hyperparameter development dan early stopping. Refit konfigurasi yang dikunci hanya pada train/development, cross-fit ulang dan fit satu `head_aug_contig_v2` pada full dan exact-cap uniform crop dari data fitting.
- **Online** — Waveform mono 16 kHz float32 → candidate chunk nonoverlap → DSP per chunk valid → skor per bag (174 fitur dan self-attention pada kandidat opsional) → hard window dari jumlah skor → exact-cap crop kontigu → satu forward E → embedding 1024 → classifier → label. Seluruh utterance sudah tersedia. Untuk N=1/K=N jalur crop melewati scorer. Padding kanan hanya untuk input <400 sampel. Branch independent memakai mean embedding dari forward terpisah, branch unrestricted dapat raw concat atau crossfade sebagai pembanding.
- Hanya waveform dan parameter yang dibekukan diperlukan saat inferensi. Utility, full embedding tambahan, label, cache dan gradient berada di luar jalur inferensi. Perbandingan kualitas yang memakai cache perlu lineage; timing memakai jalur uncached. Biaya teacher dan student training dicatat terpisah. Head0, shared dan matched diperlakukan sebagai kondisi eksplisit.

## 2. Checkpoint dan status audit

Audit Phase 5B mengidentifikasi `emotion2vec/emotion2vec_plus_large` revisi `6c303ba987b86b93193de93e34bb2b077a6bedc4`, SHA-256 `model.pt` **`be501a01f26fcdc7663a062dff86af839afbaef7c4de32f5e42d7e1ad2784da4`**, 162.140.185 parameter FP32 checkpoint (4 prenet + 8 main blocks), embedding 1024, FunASR Model Open Source License v1.1. Mode A memakai embedding dan classifier ringan; paper Ma menjelaskan model base. Metadata alias dan optimizer state besar merupakan bagian audit historis. Stock FunASR loader pernah OOM di proxy 4 GB tanpa swap; gunakan loader aman yang diaudit dan batching hanya dalam bucket panjang sama untuk items independent. Catat normalisasi per input karena memengaruhi B0 vs B1. Potensi overlap hulu EmoBox/Emo-262 tetap berlaku. [Checkpoint 5B](batches/technical-smoke-test/checkpoint-audit.md), [lineage](batches/batch-c-backbone/checkpoint-lineage-and-risk.md), [profil proxy/VPS](batches/technical-smoke-test/cpu-feasibility-report.md).

## 3. Kontrak benchmark usulan

- CPU proxy terkontrol 2 vCPU, 4.000.000.000 byte, swap 0, FP32, intra-op 2, inter-op 1, concurrency 1. Catat CPU/ISA, library, pinning, batas cgroup, bucket batching, dan workload. Proxy AVX512 dengan batas terisolasi dan VPS shared Broadwell/EVA punya konteks berbeda. Benchmark VPS aktual membutuhkan izin terpisah.
- Pilih subset audio nyata sebelum prediksi dan timing dengan strata penutur, kelas, durasi dan eligibility (batas durasi ditetapkan di dev). Semua kondisi memakai waveform yang sama; warmup ditetapkan dan urutan kondisi diinterleave dengan seed tercatat, R≥5. Cold load diprofil terpisah. B0 dijalankan pada audio penuh dan head bersama untuk pembandingan biaya; pasangan learned/RMS memakai cap serta head identik.
- Mulai timer dari waveform decoded di memori sebelum preprocessing format/normalisasi yang menjadi kontrak bersama, akhiri pada prediksi kelas. Keluarkan decoding/I/O disk secara konsisten; laporkan preprocessing, fitur, scorer, seleksi, crop/stitch, backbone, agregasi/head, serta total wall-clock. Fail/timeout/OOM dicatat sebagai hasil, tanpa imputasi latensi. Synthetic scaling dilaporkan sebagai runtime-only. [Metrik](statistical-analysis.md).

## 4. Pemetaan historis dan batas penggunaan

Phase 6A menggunakan CE-only dan encode chunk independent; Phase 6B membandingkan CtxMIL hybrid, independent/stitched/kontigu dan beberapa head pada development dengan natural-K. B0→B1 menggabungkan dampak fragmentasi, normalisasi input, agregasi dan perubahan head historis. Inferensi dengan crop sekali forward tetap dipengaruhi panjang sequence dan overhead. Phase 6B menguji CPU proxy; evaluasi Opsi B pada VPS produksi belum dijalankan. Luna/EVA adalah latar motivasi sistem. [Rekonsiliasi pilot](batches/option-b-literature/pilot-6b-reconciliation.md).
