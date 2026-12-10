# Research Gap & Positioning (Sintesis Sementara Phase 3H, Belum Final)

> **Peringatan Status Evidence (Integrasi Phase 3H - 2026-12-10):** Dokumen ini adalah **sintesis gap sementara** yang diturunkan dari **`274` baris bukti `VERIFIED`** (`38` dari `43` PDF fisik lokal pada Batch A sampai Batch F) di [evidence-matrix.md](evidence-matrix.md). Status gap **BELUM FINAL** karena masih terdapat: (1) `3` pembanding P0 ber-paywall tanpa PDF lokal (`L07` MSMF-MIL, `L43` Zhang 2026, `L28` Gil-Pita 2025), (2) `14` baris bukti Batch A (`01` Zhao & `04` Mustaqeem & 1 baris lintas halaman `05`) yang diturunkan ke `PENDING` saat verifikasi independen, (3) `5` PDF lokal belum ditelaah (`11`, `30`, `31`, `32`, `39`, menunggu Batch G), dan (4) `audit/dataset` serta uji pilot CPU `Emotion2Vec+ Large` masih `PENDING`. **Dilarang** mengklaim kebaruan (*novelty*) final atau menyatakan "penelitian pertama" sebelum seluruh blocker tersebut diselesaikan.

---

## 1. Peta Bukti Terverifikasi: Apa yang Sudah Dibuktikan & Apa yang Gugur

Integrasi telaah full-text lintas Batch A sampai Batch F mengoreksi beberapa asumsi awal dan memperjelas batas klaim yang sah:

1. **Asumsi awal yang GUGUR (tidak boleh diklaim sebagai kebaruan)**:
   - **Gugur: "Penggunaan fitur akustik ringan sebelum backbone SER adalah hal baru."** Zhao et al. (2026, `01`, `ev-zhao-01-01`, `ev-zhao-01-03`) sudah menggunakan modul ringan `AdaPre-Selection` (`0.568M` param) pada MFCC sebelum backbone SER dengan supervisi tingkat utterance. Namun `01` hanya memotong **satu rentang temporal kontigu**, melatihnya *end-to-end* bersama CNN kecil (bukan frozen SSL ~300M), memakai random 5-fold CV (*non-speaker-independent*, `ev-zhao-01-07`), dan hanya mengukur latensi pada GPU RTX 5080 (bukan CPU; `6` kutipan rinci `01` masih berstatus `PENDING` ekstraksi ulang verbatim).
   - **Gugur: "Memilih subset non-kontigu beberapa segmen sebelum backbone adalah hal baru."** Mustaqeem et al. (2020, `04`, `ev-mustaqeem-04-06`, `ev-mustaqeem-04-07`) sudah memilih urutan *key-segments* non-kontigu sebelum STFT + `ResNet101` + BiLSTM lewat RBF K-means clustering (*unsupervised*, tanpa label emosi bag, tanpa kontrol budget $K$ eksplisit, dan tanpa benchmark CPU; `7` kutipan `04` masih `PENDING` ekstraksi ulang verbatim).
   - **Gugur: "Chunk 3 detik pasti konfigurasi ideal & seleksi segmen menurunkan Peak RAM secara drastis."** Lin & Busso (2023, `05`, `ev-lin-05-09`, `ev-lin-05-10`) menunjukkan chunk lebih panjang (`1.5-2.0 s`) mencampur transisi emosi dan menyarankan `1.0 s`; Aftab et al. (2022, `41`, `ev-aftab-41-04`) menunjukkan pemotongan buta ke `3 s` menurunkan performa IEMOCAP `3.69-4.78 pp`; dan Lin et al. (2025, `15`, `ev-lin-15-04`) menunjukkan pemangkasan token `80%` hanya menurunkan memori total `2.3%` karena bobot model tetap statis di RAM.
   - **Gugur: "Konsentrasi bobot attention (`15% -> 80%`) membuktikan 85% audio bisa dibuang."** Pada Leygue et al. (2025, `37`, `ev-leygue-37-06`), `15% -> 80%` adalah statistik massa bobot softmax **pasca-encoder** (`W2V-BERT 2.0` 600M + `DeBERTa v3`) tanpa uji ablasi *hard pruning* dan tanpa pengukuran runtime. Jain & Wallace (`20`, `ev-jain-20-01`, `ev-jain-20-05`) dan Liu et al. (`21`, `ev-liu-21-01`, `ev-liu-21-05`) membuktikan bobot softmax *single-polarity* dapat melanggar konsistensi polaritas (`30.9%-45.4%`) dan bukan bukti kausal.

2. **Pola Terverifikasi di Literatur yang Membentuk Kandidat Celah Penelitian**:
   - **MIL untuk SER & Fondasi Attention (`03`, `28`, `29`, `33`, `34`, `35`, `36`)**:
     - Ilse et al. (2018, `03`, `ev-ilse-03-01`, `ev-ilse-03-05`, `ev-ilse-03-06`, `ev-ilse-03-09`) memberikan fondasi matematis *scalar embedding-level (gated) attention MIL*, tetapi terbatas pada MIL **biner** dengan *soft pooling* pada 100% instance tanpa pemangkasan keras.
     - Mao et al. (`34`, `35`, `36`, `ev-mao-34-03`, `ev-mao-34-09`, `ev-mao-35-03`, `ev-mao-35-09`, `ev-mao-36-01`, `ev-mao-36-11`) membuktikan heterogenitas emosi antar-segmen dan bahaya *label noise* dari propagasi label utterance (SIL), namun ketiganya memproses **100% segmen saat inferensi** tanpa seleksi keras dan tanpa pengukuran runtime.
     - Li et al. (`33`, `SEAEI-MIL`, `ev-li-33-04`) menerapkan MIL **pasca-encoder `WavLM`**, yang justru menggandakan FLOPs dan memotong throughput CPU dari `11.95` ke `6.25 samples/s`.
     - Kedua survei MIL (`28`, `29`, `ev-fatima-28-05`, `ev-jalil-29-05`) mengonfirmasi bahwa literatur MIL memperlakukan attention/top-k sebagai agregator pasca-ekstraksi seluruh instance, bukan selector ringan pra-backbone untuk melewati encoder fondasi besar di CPU.
   - **Backbone SSL SER & Risiko Kontaminasi (`02`, `07`, `08`, `09`, `10`, `42`)**:
     - `Ma et al. (2024)` (`02`, `ev-ma-02-01`, `ev-ma-02-03`) mendokumentasikan `emotion2vec` base (~90M), **bukan** checkpoint `Emotion2Vec+ Large` (~300M, audit HF terpisah: *fine-tuned* iteratif dari `EmoBox`, sehingga evaluasi *zero-shot* berisiko kontaminasi hulu).
     - `02`, `08`, `09`, `10`, `42` sama sekali **tidak mengukur** *end-to-end CPU latency*, RTF, atau peak RAM pada lingkungan `2 vCPU / 4 GB RAM`.
     - Efisiensi *model-centric* (`42` Vesper `-48.1%` param / `-41.9%` FLOPs; `09` layer pruning; `43` DistilHuBERT `1.73x` CPU speedup) adalah jalur alternatif yang menuntut pelatihan ulang/distilasi backbone; seleksi segmen pra-backbone bersifat **input-centric dan ortogonal** (tanpa melatih ulang bobot backbone frozen), sekaligus mengatasi fakta bahwa pada `43` DistilHuBERT (`ev-chang-43-03`, `ev-chang-43-04`) CNN 7-lapis tetap memproses 100% durasi audio.
   - **Pruning, Fitur Akustik & Efisiensi (`12`–`19`, `38`, `41`, `43`)**:
     - `14` MelTrim (`ev-wang-14-04`, `ev-wang-14-06`) dan `13` Azeemi (`ev-azeemi-13-03`) berfokus pada pemangkasan data *training*, bukan inferensi deployment.
     - `15` SpeechPrune (`ev-lin-15-02`, `ev-lin-15-05`) memangkas *pasca-encoder* Whisper pada GPU dengan *text query*; `16` Someki (`ev-someki-16-01`, `ev-someki-16-06`) dan `38` Lee & Lee (`ev-lee-38-03`) memangkas *di dalam* encoder non-SER dan membuktikan bahwa *overhead* ekstraktor konteks/fitur (`16`, `19` Lech `38.3%` waktu CPU) dapat menghapus penghematan backbone.
     - `38` Lee & Lee (`ev-lee-38-04`, `ev-lee-38-05`) dan `42` Chen (`ev-chen-42-02`, `ev-chen-42-03`) membuktikan bahwa kelas *low-arousal* (`sadness`) berada pada zona energi rendah `(0.2, 0.5]` sehingga seleksi berbasis energi (`B3`) rentan gagal pada budget ketat.
   - **Validitas Evaluasi, Metrik & Faithfulness (`07`, `20`–`23`, `37`, `40`)**:
     - Banyak studi SER terpengaruh protokol tidak seragam/kebocoran penutur (`07`, `36`, `40`, `ev-antoniou-07-02`, `ev-schuller-40-01`, `ev-mao-36-07`), evaluasi tanpa `UAR` + `Macro F1` (`ev-schuller-40-02`, `ev-schuller-40-06`, `ev-leygue-37-02`), atau uji statistik tidak valid terhadap metrik non-aditif / struktur klaster (`ev-dror-22-01`, `ev-dror-22-02`, `ev-dror-22-07`, `ev-bergkirkpatrick-23-06`).

---

## 2. Rumusan Kandidat Gap Sementara (`PROPOSED`, Menunggu Penutupan Blocker)

Berdasarkan bukti `VERIFIED` sejauh ini (dan secara jujur masih terbuka terhadap kontra-bukti dari 3 P0 paywalled), kandidat celah penelitian yang **tersisa dan dapat dipertahankan secara ilmiah** bukanlah sekadar "fitur ringan sebelum backbone" atau "subset non-kontigu", melainkan **kombinasi terkontrol dari empat syarat sekaligus**:

1. **Weakly supervised *learned ranking* pra-backbone dengan budget eksplisit ($K$ / $\rho$)**: Menggunakan *masked scalar attention MIL* ringan pada fitur akustik murah (melampaui *unsupervised clustering* `04` tanpa kontrol budget dan melampaui pemotongan 1 rentang kontigu `01` dengan tetap mengujinya terhadap pembanding *learned contiguous* budget-matched).
2. **Hard top-$K$ sebelum backbone SSL besar yang dibekukan (`Emotion2Vec+ Large` frozen)**: Berbeda dari MIL pasca-encoder (`33`, `35`, `37`) dan *all-segments* (`34`, `36`), serta ortogonal terhadap kompresi bobot model-centric (`42`, `43`).
3. **Evaluasi efisiensi CPU *end-to-end* terukur pada lingkungan terbatas (`2 vCPU / 4 GB RAM`)**: Memisahkan `preprocess_ms`, `feature_ms`, `selector_ms`, `backbone_ms`, dan `aggregation_ms` untuk memverifikasi *break-even duration* aktual dan mengakui batas statis `Peak RSS`.
4. **Protokol evaluasi anti-leakage & audit *ranking transfer* / *faithfulness***: Evaluasi *speaker/session-independent*, metrik `Macro F1` + `UAR` + per-class recall (*sadness/neutral*), perbandingan berpasangan berklaster/replikabilitas fold (`22`, `23`), serta uji diagnostik `Sufficiency`, `Comprehensiveness`, korelasi LOO (`B6`), dan *Polarity Violation* (`20`, `21`) tanpa mengklaim kausalitas attention.

---

## 3. Kontradiksi & Pertanyaan Terbuka Sebelum Gap Dapat Dinyatakan Final

Lihat rincian lengkap pada [../batches/integration/cross-batch-conflicts.md](../batches/integration/cross-batch-conflicts.md). Ringkasan blocker utama sebelum Phase 4:

1. **Blocker Novelty (3 P0 Paywalled)**: `L07` Li et al. (2025, *MSMF-MIL*), `L43` Zhang et al. (2026, *Two-stage MIL Hybrid*), dan `L28` Gil-Pita et al. (2025, *Adaptive Timeframe Segmentation*) belum memiliki PDF fisik lokal.
2. **Blocker Verbatim Batch A (`14` baris `PENDING`)**: `6` baris pada `01` (Zhao 2026), `7` baris pada `04` (Mustaqeem 2020), dan `1` baris lintas halaman pada `05` (Lin & Busso 2023) harus diekstrak ulang secara verbatim sebelum disitasi.
3. **Blocker Cakupan Korpus (`5` PDF belum ditelaah + `audit/dataset` absen)**: `11`, `30`, `31`, `32`, `39` (Batch G) belum ditelaah, dan distribusi durasi serta persentase bag $N = 1$ pada IEMOCAP/CREMA-D/Emo-DB (untuk menguji apakah chunk `1.0 s / 1.5 s / 2.0 s / 3.0 s` layak) belum diaudit secara empiris.
4. **Blocker Pilot Empiris (`Emotion2Vec+ Large` pada `2 vCPU / 4 GB RAM`)**: Jumlah parameter riil `model.pt` (`config.yaml` vs README ~300M), kelayakan memori `4 GB RAM` tanpa OOM, rasio `feature_ms + selector_ms` vs `backbone_ms`, serta bukti *cross-backbone ranking transfer* (`B5 top-K` vs `B2` vs `B3` vs `B5 bottom-K`) belum diukur secara empiris.
