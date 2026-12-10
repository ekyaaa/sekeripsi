# Batch C Critical Findings: Kontra-Bukti, Risiko, & Usulan Keputusan

Dokumen ini merangkum temuan kritis, kontra-bukti terhadap asumsi awal skripsi, pertanyaan yang belum terjawab, serta pemisahan antara risiko **yang dapat diperbaiki/dimitigasi** versus **blocker struktural** berdasarkan bukti terverifikasi dari ID `02, 07, 08, 09, 10, 42` dan audit teknis checkpoint resmi.

---

## 1. Kontra-Bukti & Tantangan terhadap Asumsi Awal Skripsi

1. **Kontra-bukti terhadap klaim efisiensi "input-centric saja": Efisiensi *model-centric* sudah terbukti kuat secara teoritis (`09`, `42`)**
   - `Vesper` (ID `42`, `ev-chen-42-01`, `ev-chen-42-07`) memangkas `WavLM Large` 24 lapisan menjadi 12 lapisan (`Vesper-12`, `-48.1%` parameter, `-41.9%` FLOPs) dan 4 lapisan (`Vesper-4`, `-32.9%` parameter, `-22.1%` FLOPs vs WavLM Base) sambil menyamai/melampaui performa WavLM.
   - Wagner et al. (ID `09`, `ev-wagner-09-07`) membuktikan separuh lapisan teratas `w2v2-L-robust` (24 -> 12 lapisan) dapat dihapus tanpa degradasi CCC.
   - **Implikasi kritis:** Skripsi tidak boleh memposisikan seleksi segmen sebagai satu-satunya cara membuat SSL SER efisien. Skripsi harus memposisikan MIL segment selection sebagai pendekatan **input-centric tanpa pelatihan ulang/modifikasi bobot backbone**, yang ortogonal terhadap kompresi arsitektur (`Vesper`/layer pruning) dan secara khusus diuji pada **end-to-end CPU latency, RTF, dan peak RAM** (metrik yang **tidak pernah diukur** oleh `02, 08, 09, 10, 42`).
2. **Kontra-bukti terhadap asumsi "backbone *frozen* selalu cukup optimal" (`09`, `10`, `42`)**
   - Wagner et al. (`ev-wagner-09-04`, `ev-wagner-09-08`) membuktikan bahwa membekukan lapisan Transformer SSL umum menurunkan valence CCC hingga `-0.235` dan menghilangkan sensitivitas linguistik implisit.
   - Pepino et al. (`ev-pepino-10-05`) dan Chen et al. (`ev-chen-42-08`) membuktikan bahwa menggunakan **lapisan terakhir saja** dari SSL umum (`wav2vec 2.0`, `WavLM`) menurunkan performa tajam (hingga `-10.2%` WA pada WavLM Base IEMOCAP; bahkan `wav2vec 2.0 large` last-layer gagal total di EmoBox `ev-ma-08-09`).
   - **Implikasi kritis:** Meski `Emotion2Vec+ Large` sudah di-fine-tune untuk emosi (sehingga lebih dekat dengan Vesper/supervised encoder daripada raw wav2vec 2.0), skripsi tetap harus memverifikasi pada pilot apakah *last-layer utterance embedding* (`extract_embedding=True`) cukup kuat atau apakah *multi-layer weighted sum* diperlukan, serta tidak mengklaim backbone frozen pasti menyamai full fine-tuning pada domain/bahasa baru.
3. **Kontra-bukti terhadap asumsi "energi tinggi = segmen emosional" (`42`)**
   - Chen et al. (`ev-chen-42-02`, `ev-chen-42-03`) menegaskan bahwa emosi tertekan seperti *sadness* justru berada pada zona energi rendah `(0.2, 0.5]`, bukan energi tinggi `(0.5, 1]`. Hal ini langsung memperingatkan potensi kegagalan parah baseline heuristik `B3` (*energy top-K*) pada kelas *sadness/neutral* dan memperkuat keharusan pelaporan **UAR**, **Macro F1**, dan **per-class F1** (bukan hanya WA).
4. **Kontra-bukti terhadap perbandingan angka lintas studi IEMOCAP (`07`, `02`, `09`)**
   - Antoniou et al. (`ev-antoniou-07-02`, `ev-antoniou-07-08`) menunjukkan perbedaan protokol (SD vs SI, improvised-only, membuang `happy`) memicu selisih 6-10% WA; Ma et al. (`ev-ma-02-05`) sendiri memperlihatkan lompatan `+2.69%` hingga `+4.70%` WA pada IEMOCAP ketika fold validasi disamakan dengan fold test (`*`). Wagner et al. (`ev-wagner-09-03`) menambahkan bahwa dialog *scripted* IEMOCAP berpotensi menimbulkan kebocoran teks pada Transformer.
5. **Kontra-bukti terhadap reliabilitas rata-rata global tanpa analisis penutur (`09`)**
   - Wagner et al. (`ev-wagner-09-06`) membuktikan bahwa model terbaik sekalipun dapat runtuh pada penutur individu tertentu (*individual fairness*). Pengujian skripsi wajib menampilkan sebaran skor per fold/sesi/penutur dan uji berpasangan berklaster.

---

## 2. Risiko & Pemisahan: Dapat Diperbaiki vs Blocker Struktural

### A. Risiko yang Dapat Diperbaiki / Dimitigasi dalam Desain Skripsi

| Kode | Risiko | Bukti Dasar | Tindakan Mitigasi yang Diusulkan (`PROPOSED`) |
| :---: | :--- | :--- | :--- |
| `R-C1` | Salah atribusi `Emotion2Vec+ Large` ke paper ACL 2024 | `ev-ma-02-01`, `ev-ma-02-03`, `ev-ma-02-06` + audit HF `6c303ba9` | Pisahkan sitasi paper `Ma et al. (2024)` (fondasi `emotion2vec` base SSL) dari catatan teknis checkpoint `emotion2vec_plus_large` (pinned SHA + URL + tanggal akses). |
| `R-C2` | Overclaim *zero-shot* / *unseen generalization* akibat paparan hulu `Emo-262` & `EmoBox` | `ev-ma-02-08`, `ev-ma-08-01`, `ev-ma-08-05` + HF README | Kunci klaim utama pada **perbandingan relatif berpasangan (`B0/B1` vs `B2-B6`) dengan backbone identik**; gunakan embedding + linear/MLP head per fold sebagai protokol utama; tambah uji eksternal non-EmoBox bila lolos audit dataset. |
| `R-C3` | Kebocoran penutur / sesi dyadic / pasangan skrip pada IEMOCAP | `ev-antoniou-07-02`, `ev-antoniou-07-03`, `ev-wagner-09-03` | Gunakan **5-fold leave-one-session-out** (mengisolasi kedua penutur dalam sesi dyadic, berbeda dari 10-fold speaker CV), 4 kelas standar `happy+excited` (`N=5,531`), dan pertimbangkan laporan terstratifikasi *scripted* vs *improvised*. |
| `R-C4` | Kebocoran statistik normalisasi saat inferensi (*test-time speaker norm*) | `ev-pepino-10-06` | Wajib gunakan **global normalization** dari *train split* saja untuk fitur akustik selector (`B5`/`B6`) dan classifier head. |
| `R-C5` | Perbedaan efek `F.layer_norm` per chunk (`B1-B6`) vs per utterance utuh (`B0`) + *sequential loop* FunASR | Audit `funasr/models/emotion2vec/model.py` (`a88f2d15`) | Pertahankan **`B1` (all chunks + aggregation)** sebagai kontrol wajib berdampingan dengan `B0` (full utterance) agar efek chunking & per-chunk `layer_norm` terisolasi dari efek seleksi top-K; dokumentasikan mekanisme batching/looping chunk. |
| `R-C6` | Sirkularitas jika memakai test set *cross-corpus* EmoBox | `ev-ma-08-05` | **Larang keras** memakai subset test set *cross-corpus* tersaring EmoBox (`240` sampel/korpus) untuk mengevaluasi `Emotion2Vec+ Large`. |

### B. Blocker Struktural / Keterbatasan Eksternal (Tidak Dapat Diselesaikan Hanya dari Telaah Literatur)

| Kode | Blocker / Keterbatasan | Penyebab | Tindakan yang Diperlukan |
| :---: | :--- | :--- | :--- |
| `B-C1` | Ketidaktransparanan sampel 201h (`seed`) & 160k h / 42.526h (`large`) | Pengembang `emotion2vec+` belum merilis detail *data engineering* maupun daftar file/split pelatihan | Terima sebagai batas verifikasi eksplisit di BAB III/V; hindari klaim bebas kontaminasi absolut maupun klaim *confirmed test leakage*. |
| `B-C2` | Diskrepansi ukuran `Emotion2Vec+ Large` (`~300M` README vs `depth:8 + prenet_depth:4` di `config.yaml`) & RAM aktual pada `2 vCPU / 4 GB` | Bobot `model.pt` tidak diunduh dan pilot belum dijalankan di Batch C; widget HF (`8 vCPU / 4 GB`) tidak membuktikan target `2 vCPU / 4 GB` | Jalankan inspeksi `state_dict` + profil *peak RSS*, *p50/p95 latency*, *RTF*, dan OOM pada kontainer/VM `2 vCPU / 4 GB RAM` pada fase pilot. |
| `B-C3` | Hak redistribusi publik PDF `42` (`Vesper`) = `LOCAL_ONLY` | ArXiv default `nonexclusive-distrib/1.0` | Jangan push `42 - Chen (2024) ...pdf` ke GitHub publik / GitHub Pages (gunakan repo privat atau filter deploy sebelum publikasi). |
| `B-C4` | `pypdf` tidak terinstal di lingkungan Python saat ini | Validator `verify_citations.py` membutuhkan `pypdf` untuk cek kutipan saat LaTeX diaktifkan nanti | Laporkan ke integrator/pengguna agar `pypdf` diinstal sebelum fase aktivasi LaTeX `--strict` (saat ini Batch C memverifikasi 100% kutipan memakai `pymupdf` dengan normalisasi identik). |

---

## 3. Pertanyaan Belum Terjawab (Untuk Integrator, Dataset Agent, & Fase Pilot)

1. **Untuk Pilot Teknis Backbone:** Berapa jumlah parameter riil `model.pt` pada `emotion2vec_plus_large` (12 blok atau 24 blok Transformer?), berapa *peak RSS* saat memuat model + inferensi audio 3s/6s/15s pada `2 vCPU / 4 GB RAM` (FP32 vs INT8/ONNX bila diuji), dan berapa overhead aktual `F.layer_norm` + pemanggilan per chunk?
2. **Untuk Penguncian Protokol Classifier (`methodology.md`):** Apakah eksperimen utama akan dikunci pada **Mode A** (`extract_embedding=True`, `1024`-dim + linear/MLP head terlatih per fold) saja, atau turut menyertakan **Mode B** (9-class head bawaan) sebagai audit tambahan?
3. **Untuk Dataset Agent (`audit/dataset`):** Apakah `MSP-IMPROV` (EULA UT Dallas) dan/atau korpus Indonesia (`IndoWaveSentiment`, `E-SERAVD`) memenuhi syarat akses, label emosi akustik, speaker ID, dan distribusi durasi (`>= 2` chunk pada 3s) untuk menjadi evaluasi eksternal di luar 32 dataset EmoBox? Serta berapa persentase bag 1-instance pada `CREMA-D` dan `EmoDB` (mengingat EmoDB hanya `0.4h / 535 utt`, rata-rata ~2.7s)?
4. **Untuk Integrator (`review/integration`):** Apakah `research/parallel-review-assignment.md` akan ditambahkan dan apakah ada paper tambahan selain `02, 07, 08, 09, 10, 42` yang dimaksudkan masuk ke Batch C?
