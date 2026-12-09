# Research Gap & Positioning (Hipotesis Awal, Belum Terverifikasi)

> **Peringatan Status Evidence**: Dokumen ini berisi **hipotesis gap awal** hasil reset konteks menuju *Speech Emotion Recognition* (SER). Korpus PDF lokal saat ini berjumlah **0 artikel**. Tidak ada klaim kebaruan (*novelty*) atau klaim "belum pernah diteliti" yang boleh disajikan sebagai fakta sebelum telaah full-text terhadap pembanding terdekat selesai dan dicatat di [evidence-matrix.md](evidence-matrix.md).

## 1. Arah Masalah dan Kandidat Gap (`PROPOSED`, `PENDING` Verifikasi)

Pemrosesan seluruh segmen audio menggunakan backbone SSL berukuran besar seperti `Emotion2Vec+ Large` berpotensi menimbulkan beban komputasi dan memori tinggi pada lingkungan CPU terbatas. Sebagian besar pendekatan yang teridentifikasi pada *leads* awal terbagi ke dalam beberapa arus terpisah:

1. **Backbone representasi emosi SSL** (mis. kandidat lead `emotion2vec`, 2024): berfokus pada kualitas representasi emosi ucapan skala besar, bukan optimasi *pre-selection* segmen sebelum inferensi pada CPU terbatas.
2. **Segmentasi/chunking dan MIL untuk SER** (mis. kandidat lead Mao et al., 2019; Mao et al., 2020; Lin & Busso, 2021; Li et al., 2025): memodelkan heterogenitas emosi tingkat segmen atau *weak supervision* utterance-level, namun perlu diperiksa apakah bobot attention hanya dipakai secara *soft* (tetap memproses seluruh segmen) atau benar-benar melakukan *hard pre-selection* sebelum backbone besar untuk menghemat komputasi CPU.
3. **Seleksi segmen berbasis klasterisasi atau pre-selection adaptif** (mis. kandidat lead Mustaqeem et al., 2020; Zhao et al., 2026): berpotensi sangat dekat dengan topik penelitian ini, khususnya Zhao et al. (2026) mengenai *adaptive pre-selection*, sehingga wajib diaudit penuh untuk memeriksa tumpang tindih metode, backbone, fitur ringan, dan evaluasi efisiensi CPU.
4. **Teori ablasi dan interpretasi kontribusi fitur/segmen** (mis. kandidat lead Li & Janson, 2024): relevan untuk membatasi klaim interpretasi target *leave-one-segment-out* (LOO) pada pembanding `B6`.

### Hipotesis Gap Kandidat (`PROPOSED`, belum terbukti)
Integrasi selector segmen ringan berbasis *weak supervision* (MIL dari fitur akustik ringan) yang melakukan *hard top-K pre-selection* **sebelum** pemanggilan backbone `Emotion2Vec+ Large` frozen, dievaluasi secara terkontrol pada *trade-off* kualitas SER (`Macro F1`, `UAR`), *overhead* selector per tahap, serta efisiensi CPU terbatas (`latency p50/p95`, `RTF`, `peak RAM`, pengurangan input backbone).

## 2. Pembanding Terdekat dan Kontra-Bukti yang Wajib Dicari

Sebelum memfinalisasi rumusan gap di proposal, pencarian literatur dan telaah full-text wajib secara aktif memeriksa:

1. **Tumpang tindih langsung (*direct overlap*)**:
   - Studi *adaptive pre-selection* atau *key-segment selection* sebelum backbone SSL audio (khususnya audit penuh Zhao et al., 2026 dan pencarian di luar Consensus).
   - Studi *token/frame/chunk pruning*, *early-exit*, atau *budget-aware MIL* untuk SER atau *speech foundation models* (HuBERT, WavLM, Wav2Vec 2.0, Emotion2Vec).
2. **Kontra-bukti (*counter-evidence*)**:
   - Bukti bahwa pemotongan/seleksi *hard top-K* justru merusak konteks temporal prosodi dan menurunkan performa pada emosi ber-arousal rendah (*sadness*, *neutral*).
   - Bukti bahwa metode *distillation*, *quantization* (INT8/ONNX), atau *model pruning* pada backbone jauh lebih efisien dibanding seleksi segmen di CPU.
   - Bukti bahwa bobot attention MIL tidak berkorelasi baik dengan kontribusi marginal segmen atau tidak stabil lintas penutur/dataset.

## 3. Batas Klaim Penelitian

- Dilarang menulis pernyataan "penelitian pertama" atau "belum pernah diteliti" berdasarkan matriks pencarian atau ringkasan Consensus saja.
- Setiap pernyataan perbandingan terhadap studi terdahulu di naskah aktif nantinya wajib merujuk entri `VERIFIED` di [evidence-matrix.md](evidence-matrix.md) dengan berkas PDF lokal di `articles/proposal/`, nomor halaman fisik 1-based, dan kutipan verbatim.

## 4. Langkah Verifikasi Berikutnya (`PENDING`)

1. Lakukan penelusuran dan unduhan legal PDF full-text untuk seluruh 10 kandidat di [../literature-leads.md](../literature-leads.md) serta pencarian tambahan di luar Consensus (IEEE Xplore, ACL Anthology, ISCA Archive / Interspeech, arXiv, ScienceDirect, Springer).
2. Prioritaskan telaah full-text pada pembanding terdekat: `Zhao et al. (2026)`, `Li et al. (2025)`, `emotion2vec (2024)`, `Mao et al. (2019, 2020)`, `Lin & Busso (2021)`, dan `Mustaqeem et al. (2020)`.
3. Catat hasil telaah terverifikasi di `research/papers/<ID>-<slug>/` dan isi [evidence-matrix.md](evidence-matrix.md) hanya dari PDF lokal yang dibaca langsung.
4. Revisi dokumen ini untuk memisahkan gap yang benar-benar didukung bukti dari asumsi yang gugur.
