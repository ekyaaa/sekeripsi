# Arsitektur Sistem & Pipeline Teknis SER (`PROPOSED`)

Dokumen ini mendefinisikan arsitektur teknis yang diusulkan untuk eksperimen seleksi segmen audio sebelum inferensi `Emotion2Vec+ Large`. Seluruh spesifikasi arsitektur, fitur, checkpoint, dan konfigurasi deployment berstatus `PROPOSED` atau `PENDING` hingga diverifikasi melalui audit dokumentasi resmi dan uji pilot.

## 1. Alur Pipeline Inferensi yang Diusulkan (`PROPOSED`)

```text
Audio utterance (offline / utterance-level)
    -> preprocessing yang konsisten (sample rate, kanal, normalisasi sesuai audit checkpoint)
    -> pembentukan candidate chunks (grid non-overlap 1,0 / 1,5 / 2,0 s; N = 1 jika L <= w, selain itu N = 1 + ceil((L - w) / h); tail dipertahankan dengan valid_len; 3,0 s hanya pembanding historis)
    -> ekstraksi fitur akustik ringan per chunk (MFCC, pitch/F0 + flag voiced, RMS, ZCR, dst.)
    -> lightweight attention-based MIL selector (softmax bertopeng atas instance valid)
    -> skor/ranking relevansi -> pemilihan subset hard top-K, K = min(N, max(1, ceil(r * N))), tie-break indeks terkecil, indeks diurutkan kronologis
    -> Emotion2Vec+ Large frozen (dipanggil hanya pada chunk terpilih, tiap chunk terpisah, tanpa penyambungan waveform)
    -> agregasi output / classifier yang dikendalikan
    -> prediksi emosi utterance-level
```

### Prinsip Desain Utama
1. **Fixed-length chunking sebagai pembangkit kandidat**: Pembagian audio menjadi *candidate chunks* berdurasi tetap bukan kontribusi utama ML, melainkan cara sistematis menghasilkan himpunan instance. Model belajar memilih subset chunk terbaik, bukan belajar batas segmentasi temporal kontinu secara otomatis.
2. **Pemisahan fitur selector dari backbone saat inferensi**: Fitur yang dipakai selector pada fase inferensi tidak boleh bergantung pada *embedding* atau *logits* `Emotion2Vec+ Large` dari seluruh chunk. Jika seluruh chunk harus melewati backbone lebih dahulu, penghematan inferensi menjadi batal.
3. **Hard top-K untuk penghematan komputasi aktual**: *Soft attention* pada seluruh chunk semata tidak mengurangi biaya komputasi backbone. Saat inferensi, skor attention digunakan untuk memilih subset *hard top-K* sehingga `Emotion2Vec+ Large` hanya memproses chunk terpilih.
4. **Mode operasi awal adalah *offline / utterance-level***: Seluruh utterance tersedia sebelum pemilihan top-K. Pipeline ini tidak boleh disebut *real-time causal streaming*. Perluasan ke *streaming* kausal bersifat opsional dan menuntut protokol keputusan tanpa melihat masa depan (*no future lookahead*) serta pengukuran *latency* end-to-end terpisah.
5. **Budget bukan hanya K**: kondisi dilaporkan dengan `r` nominal, `K/N`, sampel valid dan padded terpilih, durasi unik (overlap), item encoder, jumlah forward call, dan overhead. `K` sama tidak otomatis berarti durasi sama. Cache embedding hanya untuk eksperimen kualitas yang ekuivalen, tidak untuk latency/RTF/RAM.
6. **Kontiguitas**: B5 vs B7 hanya berbeda pada `1 < K < N`; untuk `N = 1` atau `K = N` fallback identik antar selector. Lihat [batches/design-alignment/methodology-corrections.md](batches/design-alignment/methodology-corrections.md).

## 2. Pemisahan Fase Training vs Fase Deployment/Inference

Pemisahan biaya dan informasi antara tahap pelatihan dan tahap inferensi wajib dijaga ketat:

| Tahap | Komponen & Sumber Daya | Aturan Kontrol |
| :--- | :--- | :--- |
| **Training Selector (MIL `B5`)** | Encoder ringan per instance + *attention pooling* dilatih dengan *bag-level emotion classification loss* (1 bag = 1 utterance, instances = candidate chunks, label = label utterance). Dapat dijalankan pada GPU/Colab bila tersedia. | Dilarang menyalin label utterance sebagai *ground truth* masing-masing chunk. Parameter scaler, fitur, dan selector hanya dilatih pada *train split*. |
| **Training Pembanding (`B6`, opsional)** | Regressor ringan (Random Forest / XGBoost / MLP) dengan target *leave-one-segment-out* (LOO) dari teacher `Emotion2Vec+ Large` frozen. | Target LOO dihitung secara *offline* hanya pada *train split*. Biaya komputasi teacher/ablation dicatat terpisah sebagai biaya training, bukan biaya inferensi deployment. |
| **Inference & Benchmark CPU** | Preprocessing -> candidate chunks -> fitur akustik ringan -> selector -> hard top-K -> `Emotion2Vec+ Large` frozen (subset terpilih saja) -> agregasi/classifier. | Dijalankan pada lingkungan CPU terbatas terkontrol (target awal: 2 vCPU / 4 GB RAM, `PROPOSED`). Seluruh tahap diukur waktunya secara terpisah agar *overhead* selector transparan. |

## 3. Audit Backbone `Emotion2Vec+ Large` (`PARTIAL`: dokumentasi diaudit, inspeksi `state_dict` dan smoke test CPU `PENDING`)

Ringkasan audit dokumentasi resmi (bukan bukti PDF; rinci di [batches/dataset-feasibility/checkpoint-audit.md](batches/dataset-feasibility/checkpoint-audit.md)): checkpoint `emotion2vec/emotion2vec_plus_large` revisi HF `6c303ba987b86b93193de93e34bb2b077a6bedc4`; bobot berlisensi FunASR Model Open Source License v1.1; input 16 kHz mono; `F.layer_norm` diterapkan per input audio (sehingga `B0` vs `B1` berbeda dalam normalisasi); `embed_dim` 1024; README menyebut `~300M` parameter sedangkan `config.yaml` menyebut `depth: 8 + prenet_depth: 4` (diskrepansi, diselesaikan lewat inspeksi `state_dict` pada Gate P1); `inference()` FunASR memproses daftar audio sekuensial; status lineage `POTENTIAL_OVERLAP` (EmoBox) sehingga tidak ada klaim *zero-shot*. Mode A (`extract_embedding=True` + head per fold train-only) diusulkan; bobot head 9-kelas bawaan tidak dipakai. Paper `02` Ma (2024) mendokumentasikan `emotion2vec` base, bukan `Plus Large`.

Item yang tetap `PENDING` sebelum protokol dikunci:

- Jumlah parameter dan blok aktual dari `state_dict`, serta kebutuhan memori pada inferensi CPU (belum diukur; jangan mengarang angka).
- Panjang maksimum utterance tanpa OOM pada batas 4 GB dan kebutuhan padding/mask pada batch (apakah FunASR mendukung padding mask: `UNKNOWN`).
- Dukungan CPU (`dtype`, *threading*, batching vs berurutan) diukur pada P2-technical ([batches/design-alignment/pilot-contract.md](batches/design-alignment/pilot-contract.md)).

## 4. Kontrak Pengukuran Overhead per Tahap

Untuk menjawab RQ2 secara akurat, pipeline benchmark wajib mencatat waktu eksekusi dan penggunaan sumber daya secara terpisah untuk lima komponen:

1. `preprocess_ms`: pemuatan audio, resampling/normalisasi, dan pembentukan *candidate chunks*.
2. `feature_ms`: ekstraksi fitur akustik ringan per chunk.
3. `selector_ms`: inferensi selector dan operasi ranking/top-K.
4. `backbone_ms`: inferensi `Emotion2Vec+ Large` frozen pada subset chunk terpilih (atau full utterance pada `B0`).
5. `aggregation_ms`: agregasi representasi/skor dan prediksi label emosi akhir.

Pengurangan jumlah chunk tidak otomatis setara dengan pengurangan waktu *end-to-end* atau *peak RAM* (karena bobot backbone besar tetap dimuat di memori dan *overhead* fitur/selector dapat signifikan pada utterance pendek).

## 5. Posisi Aplikasi Luna/EVA

Aplikasi Luna/EVA hanya berfungsi sebagai motivasi skenario deployment inferensi SER pada server CPU terbatas. Luna/EVA bukan objek evaluasi sistem dalam skripsi ini, tidak memerlukan data percakapan pengguna nyata, dan tidak ada angka benchmark historis Luna/EVA yang boleh dimasukkan sebagai hasil eksperimen skripsi tanpa log dan prosedur yang terverifikasi ulang.
