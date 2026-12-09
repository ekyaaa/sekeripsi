# Arsitektur Sistem & Pipeline Teknis SER (`PROPOSED`)

Dokumen ini mendefinisikan arsitektur teknis yang diusulkan untuk eksperimen seleksi segmen audio sebelum inferensi `Emotion2Vec+ Large`. Seluruh spesifikasi arsitektur, fitur, checkpoint, dan konfigurasi deployment berstatus `PROPOSED` atau `PENDING` hingga diverifikasi melalui audit dokumentasi resmi dan uji pilot.

## 1. Alur Pipeline Inferensi yang Diusulkan (`PROPOSED`)

```text
Audio utterance (offline / utterance-level)
    -> preprocessing yang konsisten (sample rate, kanal, normalisasi sesuai audit checkpoint)
    -> pembentukan candidate chunks (3 detik sebagai starting point; stride/overlap/padding diuji)
    -> ekstraksi fitur akustik ringan per chunk (MFCC, pitch/F0, RMS, ZCR, dst.)
    -> lightweight attention-based MIL selector
    -> skor/ranking relevansi -> pemilihan subset hard top-K sesuai budget K
    -> Emotion2Vec+ Large frozen (dipanggil hanya pada chunk terpilih)
    -> agregasi output / classifier yang dikendalikan
    -> prediksi emosi utterance-level
```

### Prinsip Desain Utama
1. **Fixed-length chunking sebagai pembangkit kandidat**: Pembagian audio menjadi *candidate chunks* berdurasi tetap bukan kontribusi utama ML, melainkan cara sistematis menghasilkan himpunan instance. Model belajar memilih subset chunk terbaik, bukan belajar batas segmentasi temporal kontinu secara otomatis.
2. **Pemisahan fitur selector dari backbone saat inferensi**: Fitur yang dipakai selector pada fase inferensi tidak boleh bergantung pada *embedding* atau *logits* `Emotion2Vec+ Large` dari seluruh chunk. Jika seluruh chunk harus melewati backbone lebih dahulu, penghematan inferensi menjadi batal.
3. **Hard top-K untuk penghematan komputasi aktual**: *Soft attention* pada seluruh chunk semata tidak mengurangi biaya komputasi backbone. Saat inferensi, skor attention digunakan untuk memilih subset *hard top-K* sehingga `Emotion2Vec+ Large` hanya memproses chunk terpilih.
4. **Mode operasi awal adalah *offline / utterance-level***: Seluruh utterance tersedia sebelum pemilihan top-K. Pipeline ini tidak boleh disebut *real-time causal streaming*. Perluasan ke *streaming* kausal bersifat opsional dan menuntut protokol keputusan tanpa melihat masa depan (*no future lookahead*) serta pengukuran *latency* end-to-end terpisah.

## 2. Pemisahan Fase Training vs Fase Deployment/Inference

Pemisahan biaya dan informasi antara tahap pelatihan dan tahap inferensi wajib dijaga ketat:

| Tahap | Komponen & Sumber Daya | Aturan Kontrol |
| :--- | :--- | :--- |
| **Training Selector (MIL `B5`)** | Encoder ringan per instance + *attention pooling* dilatih dengan *bag-level emotion classification loss* (1 bag = 1 utterance, instances = candidate chunks, label = label utterance). Dapat dijalankan pada GPU/Colab bila tersedia. | Dilarang menyalin label utterance sebagai *ground truth* masing-masing chunk. Parameter scaler, fitur, dan selector hanya dilatih pada *train split*. |
| **Training Pembanding (`B6`, opsional)** | Regressor ringan (Random Forest / XGBoost / MLP) dengan target *leave-one-segment-out* (LOO) dari teacher `Emotion2Vec+ Large` frozen. | Target LOO dihitung secara *offline* hanya pada *train split*. Biaya komputasi teacher/ablation dicatat terpisah sebagai biaya training, bukan biaya inferensi deployment. |
| **Inference & Benchmark CPU** | Preprocessing -> candidate chunks -> fitur akustik ringan -> selector -> hard top-K -> `Emotion2Vec+ Large` frozen (subset terpilih saja) -> agregasi/classifier. | Dijalankan pada lingkungan CPU terbatas terkontrol (target awal: 2 vCPU / 4 GB RAM, `PROPOSED`). Seluruh tahap diukur waktunya secara terpisah agar *overhead* selector transparan. |

## 3. Audit Backbone `Emotion2Vec+ Large` (`PENDING`)

Sebelum mengunci protokol classifier, agregasi, dan preprocessing, dokumentasi resmi checkpoint `Emotion2Vec+ Large` wajib diaudit dan dicatat untuk item berikut:

- Nama checkpoint eksak, sumber rilis resmi, versi library/framework, dan lisensi penggunaan riset.
- Jumlah parameter aktual dan kebutuhan memori pada inferensi CPU (jangan mengarang angka sebelum diverifikasi dari sumber resmi).
- Persyaratan input audio: *sample rate*, jumlah kanal, panjang minimum/maksimum utterance yang didukung tanpa OOM, serta kebutuhan padding/resampling.
- Jenis keluaran model: apakah menyediakan *utterance/frame embedding*, *logits/probabilities* kelas emosi langsung, atau keduanya.
- Pemetaan label checkpoint ke himpunan label dataset eksperimen: jika diperlukan *classifier head* atau modul agregasi tambahan, classifier wajib dilatih hanya pada *train split* dengan protokol yang adil dan identik antar kondisi baseline.
- Dukungan CPU (`dtype`, pengaturan *threading* PyTorch/ONNX/FunASR, dukungan *batching* vs pemrosesan berurutan).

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
