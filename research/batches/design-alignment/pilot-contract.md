# Pilot Contract: Phase 5B dan Phase 6 (`PROPOSED`)

Kontrak ini mendefinisikan apa yang dikerjakan, diukur, dan dicatat. Tidak ada kode training pada fase ini. Pilot bukan hasil konfirmatori. Tidak ada angka hasil yang diasumsikan.

## 1. Pembagian Tahap

| Tahap | Isi | Tidak boleh diklaim |
| :--- | :--- | :--- |
| **5B** (backbone) | Gate P1 (checkpoint, memori) dan P2-technical (B0/B1 + subset K deterministik) | Optimasi oleh MIL, hasil B5 |
| **6** (selector) | Latih B5, gate P2-full, P3, P4 | Hasil konfirmatori |

MIL tidak dilatih sebelum P1 lulus.

## 2. Workload dan Lingkungan

- Backbone: `emotion2vec/emotion2vec_plus_large`, HF commit `6c303ba987b86b93193de93e34bb2b077a6bedc4`, FP32, `extract_embedding=True`, mode utterance. Versi `torch`, `funasr`, `modelscope`, Python, OS, CPU model dicatat. Bobot di cache privat di luar Git.
- Thread: `OMP_NUM_THREADS=2`, `MKL_NUM_THREADS=2`, `torch.set_num_threads(2)`.
- Audio: 16 kHz mono; durasi pilot teknis mencakup `1, 2, 3, 5, 8, 12 s` (potongan dari audio publik/teraudit; label tidak diperlukan untuk P1/P2-technical).
- Cold vs warm start dipisah; warm-up eksplisit; `R >= 5` repetisi; agregasi median per utterance.
- Kegagalan (OOM, timeout) dicatat sebagai kegagalan, bukan angka latency.

## 3. Definisi Bag, Budget, Head (ringkas; rinci di [methodology-corrections.md](methodology-corrections.md))

- Implementasi referensi: [scripts/bag_budget.py](scripts/bag_budget.py); pilot wajib memakai logika yang lolos [scripts/test_bag_budget.py](scripts/test_bag_budget.py).
- Chunk valid tanpa padding dikirim ke backbone pada panjang aslinya, kecuali P2-technical menunjukkan batch ber-padding didukung (bagaimana FunASR menangani padding mask `UNKNOWN`; wajib diinspeksi sebelum batch ber-padding digunakan). Bila padding tidak aman, batch dibentuk dengan bucketing panjang sama atau `batch_size = 1`.
- Agregasi: rata-rata uniform embedding utterance-level per chunk terpilih (varian bobot panjang valid sebagai ablasi). Head linear/MLP per fold, train-only: head B0 pada embedding B0; head bersama B1..B7 pada embedding B1.
- Selector B5: `h_i = phi(x_i)` MLP ringan; skor skalar atau gated; softmax bertopeng; CE utterance. Fitur ringan awal MFCC, F0 (+ flag voiced), RMS, ZCR, statistik temporal ringkas; set final `PENDING`.
- Deployment: backbone dipanggil hanya pada subset; penghitung memverifikasi `backbone_items == K` per utterance (uji otomatis).

## 4. Skema Metrik (satu baris per utterance per kondisi)

`run_id, git_commit, config_hash, dataset, fold, speaker_group, utt_id, condition (B0..B7, variant), w_c, overlap, r, seed, L_samples, N, K, stratum, selected_idx, selected_valid_samples, selected_padded_samples, unique_samples, backbone_items, backbone_calls, preprocess_ms, feature_ms, selector_ms, backbone_ms, aggregation_ms, e2e_ms, peak_rss_mb, cgroup_peak_mb, swap_mb, status (ok/oom/timeout/error), y_true, y_pred, score_vector_hash`.

Level pelaporan: kualitas per fold dan agregat OOF; efisiensi median per utterance; distribusi request-level `p95` dilabeli terpisah.

## 5. Gate

| Gate | Tahap | Kriteria teknis (tanpa ambang hasil arbitrer) | Bila gagal |
| :--- | :---: | :--- | :--- |
| P1 | 5B | Checkpoint benar (hash file, commit); jumlah parameter dan blok diinspeksi dari `state_dict` (README `~300M` vs config `depth 8 + prenet 4` diselesaikan); FP32 CPU valid; keluaran finite; batas memori diterapkan pada proses/cgroup; tidak ada OOM pada workload terdefinisi. Dicatat: headroom, memori dasar OS, peak cgroup, proses anak, swap. Batas 4 GB bukan hanya RSS satu proses. | Uji INT8 dinamis atau backbone lebih kecil sebagai Opsi C, setelah diskusi pembimbing |
| P2-technical | 5B | B0/B1 dan subset deterministik K (uniform/B_uniform): profil sequential vs batch yang benar-benar didukung. Hitung headroom penghematan selector sebagai proxy. Pisahkan "lebih cepat dari B1" dan "lebih cepat dari B0". | Temuan dilaporkan; menentukan relevansi Opsi C |
| P2-full | 6 | B5 terlatih end-to-end tanpa cache, termasuk feature + selector. GO optimasi terhadap B0 hanya jika pada rezim workload yang ditentukan wall-clock aktual lebih rendah dan kualitas dilaporkan. Speedup terhadap B1 saja adalah temuan terpisah. | Opsi C |
| P3 | 6 | Top-K vs bottom-K, random, dan B3/B4/B7 bila feasible; cek mask; recall per kelas; variasi seed. Diagnostik ranking, bukan kausalitas umum. | Opsi B |
| P4 | 6 | Soft-to-hard gap internal; B0/B1/context loss; stratum eligible; budget sweep. | Opsi B terarah; bila gagal permanen, evaluasi Opsi C |

Kriteria kualitas praktis dan kriteria "menang" ditinjau pengguna/pembimbing sebelum eksperimen konfirmatori. Tidak ditentukan setelah melihat test.

## 6. Reproducibility

Checkpoint ter-pin; versi library; hash manifest fold; config dan seed; spesifikasi hardware; log timing mentah (yang boleh dibagikan, tanpa audio); skrip uji; log kegagalan. Raw audio, model, venv, cache di luar Git.

## 7. Split dan Anti-Leakage (pilot)

- Manifest dibuat sebelum pilot dan dikunci: CREMA-D bersih 7.435 klip, 91 penutur, 5 fold penutur (penugasan berbasis seed `20261211`, stratifikasi gender bila memungkinkan) dengan fold 0 sampai 2 sebagai development dan fold 3 sampai 4 holdout terkunci; Emo-DB 10 penutur, 2 penutur holdout terkunci (seed yang sama) dan LOSO pada 8 penutur development.
- Selama pilot hanya development yang dilihat; model selection pada validation internal. Holdout dibuka hanya setelah protokol final disetujui. Bila holdout dipakai untuk desain, label eksploratif.
- Hash manifest dan duplikat lintas split diperiksa. IEMOCAP: leave-one-session-out bila tersedia; MSP-IMPROV: leave-one-session-out.

## 8. Batas

Smoke test model belum dijalankan (`NOT_RUN`). Kontrak ini tidak mengklaim hasil.
