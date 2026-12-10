# Checkpoint Lineage, Technical Audit & Upstream Contamination Risk (`Emotion2Vec+ Large`)

Dokumen teknis khusus **Batch C** ini memisahkan secara tegas (1) fakta yang didukung PDF peer-reviewed (`02` Ma et al. 2024 ACL; `08` Ma et al. 2024 Interspeech EmoBox) dari (2) dokumentasi teknis resmi model card, konfigurasi, lisensi, dan kode inferensi (`Hugging Face`, `GitHub`, `FunASR`). **Tidak ada klaim web-only dari dokumen ini yang dimasukkan ke PDF `evidence-candidates.md`.** Tidak ada bobot model (`model.pt`) yang diunduh dan tidak ada eksperimen pilot yang dijalankan pada tahap ini.

---

## 1. Sumber Resmi yang Diaudit (Pinned Revision & Tanggal Akses)

Seluruh sumber teknis berikut diakses dan diverifikasi langsung pada **2026-12-09** (hanya berkas metadata teks/JSON/YAML/Python; tanpa mengunduh bobot biner):

| Artefak Resmi | URL Kanonis | Pinned Commit / Revision SHA | Last Modified / Commit Date | Lisensi Resmi | Peran Audit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HF `emotion2vec_plus_large` | `https://huggingface.co/emotion2vec/emotion2vec_plus_large` | `6c303ba987b86b93193de93e34bb2b077a6bedc4` | `2024-06-24T09:51:20Z` | `FunASR Model Open Source License Agreement v1.1` (diarahkan via `license_link` FunASR) | Target backbone skripsi (`README.md`, `config.yaml`, `configuration.json`, `tokens.txt`) |
| HF `emotion2vec_plus_base` | `https://huggingface.co/emotion2vec/emotion2vec_plus_base` | `b318240bfe67db81a8c572ecb37ce9c3759b81c9` | `2024-06-24T09:49:33Z` | Sama (FunASR Model License v1.1) | Lineage tahap 2 (`4,788h`, `~90M`, `embed_dim: 768`) |
| HF `emotion2vec_plus_seed` | `https://huggingface.co/emotion2vec/emotion2vec_plus_seed` | `7be9a30d52bdc793cc24e6f7d25358d6648927c1` | `2024-06-24T09:47:28Z` | Sama (FunASR Model License v1.1) | Lineage tahap 1 (`201h` EmoBox, `embed_dim: 768`) |
| HF `emotion2vec_base` | `https://huggingface.co/emotion2vec/emotion2vec_base` | `0c9a3152734f9d7a7a05b4ee6bfb3c109d288664` | `2024-05-15T12:42:15Z` | Sama (FunASR Model License v1.1; repo kode asli MIT) | Checkpoint SSL paper ACL 2024 (`emotion2vec_base.pt`, tanpa `tokens.txt`) |
| GitHub `ddlBoJack/emotion2vec` | `https://github.com/ddlBoJack/emotion2vec` | `a0e606c668227ab0c01527e196a4acc42b1efad9` | `2024-12-23T05:07:38Z` | `MIT License` (kode) | Timeline rilis (Nov 2023 -> Jan 2024 -> May 2024 -> Oct 2024), tabel model card & `Data Engineering` |
| GitHub `emo-box/EmoBox` | `https://github.com/emo-box/EmoBox` | `39c306b37302e6696d4622e23da2d32418a30491` | `2026-03-18T04:06:36Z` | `MIT License` (kode toolkit; masing-masing korpus punya lisensi sendiri) | Konfirmasi 32 dataset dan tautan persiapan/partisi |
| GitHub `modelscope/FunASR` | `https://github.com/modelscope/FunASR` (`funasr/models/emotion2vec/model.py`, `MODEL_LICENSE`) | `a88f2d15366327d88924db50326fba7f29e9881a` | `2026-12-08T13:59:04Z` | Kode `MIT License`; bobot model `FunASR Model Open Source License Agreement v1.1` | Verifikasi preprocessing `F.layer_norm`, 16 kHz, `extract_embedding`, `self.proj`, `softmax`, sequential inference loop |

---

## 2. Pemisahan Ketat: Paper ACL 2024 (`02`) vs Seri `emotion2vec+`

Kesalahan umum dalam literatur adalah menyamakan paper ACL 2024 (`02`) dengan checkpoint `Emotion2Vec+ Large`. Tabel berikut memisahkan apa yang benar-benar didukung PDF vs apa yang hanya berasal dari dokumentasi teknis resmi:

| Dimensi Teknis | `emotion2vec` Paper ACL 2024 (ID `02`, **Peer-Reviewed PDF**) | `emotion2vec_base` (HF `0c9a3152`) | `emotion2vec_plus_seed` (HF `7be9a30d`) | `emotion2vec_plus_base` (HF `b318240b`) | `emotion2vec_plus_large` (HF `6c303ba9`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Status Peer-Review** | Peer-reviewed (Findings of ACL 2024) | Checkpoint dari paper ACL 2024 | **Belum ada paper peer-reviewed terpisah** (model card/GitHub saja) | **Belum ada paper peer-reviewed terpisah** | **Belum ada paper peer-reviewed terpisah** |
| **Peran / Jenis Model** | SSL universal emotion representation (tanpa head klasifikasi tetap) | SSL representation (`feats` saja) | Supervised SER foundation model (9 kelas + embedding) | Supervised/pseudo-labeled SER (9 kelas + embedding) | Supervised/pseudo-labeled SER (9 kelas + embedding) |
| **Data Pra-latih / Fine-tuning** | SSL tidak berlabel: `LS-960` init (`data2vec 2.0`) + **`262.0h` `Emo-262`** (IEMOCAP, MELD, MOSEI, MEAD, MSP-Podcast) | Sama dengan ID `02` | Fine-tuning **`201h`** data emosi akademik dari **EmoBox** | Fine-tuning **`4,788h`** data pseudo-label terfilter | Fine-tuning **`42,526h`** (~40k dari 160k jam) data pseudo-label terfilter |
| **Klaim Ukuran Parameter** | `93.79M` upstream (tercatat di Table 2 PDF p. 6) | ~`90M` (`base`) | Tidak ditulis eksplisit (berbasis arsitektur base `768d`) | `~90M` (README) | `~300M` (README) - **lihat catatan diskrepansi config di bawah** |
| **Konfigurasi `config.yaml`** | Paper Appendix A: 12L Transformer, `768d`, 12 heads, 7-layer CNN `320x` | `depth: 8`, `prenet_depth: 4`, `embed_dim: 768`, `num_heads: 12`, ALiBi | `depth: 8`, `prenet_depth: 4`, `embed_dim: 768`, `num_heads: 12`, ALiBi | `depth: 8`, `prenet_depth: 4`, `embed_dim: 768`, `num_heads: 12`, ALiBi | `depth: 8`, `prenet_depth: 4`, `embed_dim: 1024`, `num_heads: 16`, `average_top_k_layers: 16`, ALiBi (`data2vec_multi`) |
| **Sample Rate & Frame Rate** | `16,000 Hz` mono -> `50 Hz` (`320x` downsampling, `ev-ma-02-03`, `ev-ma-02-04`) | `16 kHz` -> `50 Hz` | `16 kHz` -> `50 Hz` | `16 kHz` -> `50 Hz` | `16 kHz` -> `50 Hz` (`feature_encoder_spec`: `[(512,10,5)] + [(512,3,2)]*4 + [(512,2,2)]*2` = `320x`) |
| **Preprocessing Waveform** | Konversi mono `16k Hz` (normalisasi waveform detail tidak ditulis di PDF) | `normalize: true` -> `F.layer_norm(source, source.shape)` di FunASR `model.py` | `normalize: true` -> `F.layer_norm` per utterance | `normalize: true` -> `F.layer_norm` per utterance | `normalize: true` -> `F.layer_norm(source, source.shape)` per input audio di FunASR `model.py` |
| **Output (`labels`, `logits/scores`, `embedding`)** | Frame embedding (`T x 768`) / mean utterance (`768`); tidak ada 9-class head | `feats` saja (`self.proj is None`) | `labels` (9), `scores` (softmax 9), optional `feats` (`768d` atau `T x 768`) | `labels` (9), `scores` (softmax 9), optional `feats` (`768d` atau `T x 768`) | `labels` (9 dari `tokens.txt`), `scores` (softmax `self.proj(x.mean(dim=1))`), optional `feats` (`1024d` utterance / `T x 1024` frame bila `extract_embedding=True`) |
| **Daftar 9 Label (`tokens.txt`)** | Tidak berlaku | Tidak ada `tokens.txt` | `0: angry, 1: disgusted, 2: fearful, 3: happy, 4: neutral, 5: other, 6: sad, 7: surprised, 8: <unk>` | Sama (9 kelas biling. ZH/EN di `tokens.txt`) | `生气/angry`, `厌恶/disgusted`, `恐惧/fearful`, `开心/happy`, `中立/neutral`, `其他/other`, `难过/sad`, `吃惊/surprised`, `<unk>` |

### Catatan Teknis Kritis dari Audit Kode & Config Resmi (Wajib Diverifikasi pada Pilot)

1. **Diskrepansi arsitektur vs klaim `~300M` pada `emotion2vec_plus_large`:**
   - `README.md` HF menyatakan `emotion2vec_plus_large` berukuran `~300M` dan `config.yaml` mencantumkan `average_top_k_layers: 16`, **tetapi** `config.yaml` yang sama menetapkan `depth: 8`, `prenet_depth: 4` (total 12 blok Transformer di `funasr/models/emotion2vec/model.py`, bukan 24 blok!), `embed_dim: 1024`, `num_heads: 16`, `mlp_ratio: 4.0`.
   - Karena `model.pt` tidak diunduh pada batch ini, **jumlah parameter aktual dan apakah `model.pt` menyimpan 12 atau 24 blok (atau bobot EMA/decoder)** berstatus **`UNKNOWN / PENDING` inspeksi `state_dict` saat pilot**. Dilarang menuliskan `300M` sebagai fakta terukur sebelum dihitung langsung dari checkpoint yang dimuat.
2. **Perilaku `extract_embedding`, logits vs softmax scores, dan `frozen inference` di FunASR (`model.py`):**
   - `model.py` baris 286-298: saat `self.proj` ada (`emotion2vec+`), FunASR selalu melakukan `x = x.mean(dim=1) -> self.proj(x) -> torch.softmax(x, dim=-1)`. Jadi keluaran standar `scores` adalah **probabilitas pasca-softmax**, bukan *raw logits* (untuk *raw logits* atau *frame-level representations* sebelum `mean`, perlu akses modul internal `extract_features` + `proj` atau wrapper PyTorch sendiri).
   - `extract_embedding=True` mengembalikan `feats` (lapisan akhir `feats["x"]`, dirata-rata sepanjang waktu bila `granularity="utterance"`, atau `T x D` bila `granularity="frame"`).
   - **Perhatian *sequential inference loop*:** `Emotion2vec.inference()` di FunASR melakukan iterasi **satu per satu** (`for i, wav in enumerate(audio_sample_list): source = source.view(1, -1)`), tanpa *true mini-batching*. Jika pipeline skripsi memproses `K` chunk terpilih via `model.generate()`, panggilan berulang per chunk dapat menimbulkan overhead berulang kecuali dibuatkan *forward pass* batch terkontrol (tetap dicatat dalam profil waktu per tahap!).
   - **Perhatian `F.layer_norm` per input:** Karena `normalize: true`, FunASR menormalisasi tiap audio yang masuk ke zero-mean/unit-variance (`F.layer_norm(source, source.shape)`). Pada mode chunk (`B1-B6`), normalisasi terjadi **per chunk**, bukan per full utterance (`B0`), yang dapat sedikit mengubah skala amplitudo relatif antar chunk dibandingkan `B0`. Hal ini memperkuat keharusan membandingkan `B2-B6` tidak hanya terhadap `B0` (full utterance), tetapi terutama terhadap **`B1` (all chunks + aggregation)**!
3. **Peringatan keras terhadap klaim RAM/CPU dari Widget Hugging Face:**
   - Frontmatter `README.md` HF mencantumkan `inferencespec: { cpu: 8, gpu: 0, gpu_memory: 0, memory: 4096 }` untuk demo widget satu berkas kecil (`max_size: 10M`).
   - **Klaim yang DILARANG:** Mengklaim bahwa `Emotion2Vec+ Large` "terbukti berjalan lancar pada `2 vCPU / 4 GB RAM`" hanya berdasarkan spesifikasi widget HF (`8 vCPU / 4096 MB`). Widget HF tidak memublikasikan *peak RSS*, *latency*, *RTF*, panjang audio uji, versi PyTorch/thread, maupun perilaku OOM pada 2 vCPU. Kelayakan `2 vCPU / 4 GB RAM` tetap **`PENDING` uji pilot aktual**.
4. **Catatan bug metadata minor di HF:** `configuration.json` milik `emotion2vec_plus_large` masih menuliskan `"ms": "iic/emotion2vec_base"` pada field `model_name_in_hub`, meskipun `README.md` dan `model.pt` adalah `emotion2vec_plus_large` (pastikan loading di skrip eksperimen mem-pin revisi HF/ModelScope secara eksplisit, tidak bergantung pada fallback nama hub).
5. **Catatan lisensi (`FunASR Model Open Source License Agreement v1.1`):** Mengizinkan penggunaan, penyalinan, modifikasi, dan distribusi dengan syarat atribusi sumber/penulis dan retensi nama model, disertai klausul tata tertib komunitas (Bagian 4.2: pencabutan lisensi jika ada pencemaran nama baik tanpa dasar). Aman untuk riset akademik skripsi dengan atribusi yang benar; jangan mendistribusikan ulang bobot `model.pt` di repositori Git skripsi.

---

## 3. Diagram Provenance & Lineage (`data2vec 2.0 -> emotion2vec -> EmoBox -> emotion2vec+`)

```mermaid
flowchart TD
    LS["LibriSpeech 960h (Unlabeled ASR speech)"] --> D2V2["data2vec 2.0 base (SSL pre-trained)"]
    EMO262["Emo-262 (262.0h unlabeled English, PDF ID 02 Table 1): IEMOCAP (7.0h), MELD (12.2h), CMU-MOSEI (91.9h), MEAD (37.3h), MSP-Podcast v1.8 (113.5h)"] --> E2V["emotion2vec base (PDF ID 02, ACL 2024; 93.79M, 768d, SSL frozen representation)"]
    D2V2 --> E2V

    E2V -. "Jan 2024 iterative fine-tuning (>10k h, PDF ID 08 Sec 2.3)" .-> E2VFT["emotion2vec_base_finetuned (Jan 2024; dipakai menyaring test set cross-corpus EmoBox)"]

    EMOBOX["EmoBox Ecosystem (PDF ID 08, Interspeech 2024; 32 datasets, 14 langs, 294.4h, 262,020 utts; memuat IEMOCAP, CREMA-D, EmoDB, MSP-Podcast, MELD, RAVDESS, dll.)"] -->|"Fine-tuning 201h (subset/split eksak TIDAK dipublikasikan)"| SEED["emotion2vec+ seed (HF 7be9a30d; 768d, 9 classes)"]
    E2V -. "Arsitektur & inisialisasi base (diduga; tidak dirinci tertulis)" .-> SEED

    RAW160K["Unlabeled / Large-Scale Speech Pool (160,000h; daftar sumber TIDAK dipublikasikan)"] -->|"Pseudo-labeling + filtering oleh pendahulu"| BASE["emotion2vec+ base (HF b318240b; ~90M, 768d, 4,788h fine-tuning)"]
    SEED -->|"Generates / filters pseudo-labels"| BASE
    BASE -->|"Generates / filters pseudo-labels"| LARGE["emotion2vec+ large (HF 6c303ba9; ~300M klaim README, 1024d, 42,526h / ~40k dari 160k h)"]
    RAW160K -->|"Filtered ~40k / 42,526h"| LARGE
```

### Fakta Lineage yang Terverifikasi vs Tidak Terverifikasi (*Unknown*)

- **Terverifikasi dari PDF `02` (`ev-ma-02-01`, `ev-ma-02-08`):** `emotion2vec` (ACL 2024) dipra-latih SSL pada 262 jam audio tidak berlabel yang mencakup seluruh `IEMOCAP` (5.531 utt), `MELD`, `CMU-MOSEI`, `MEAD`, dan `MSP-Podcast V1.8`.
- **Terverifikasi dari PDF `08` (`ev-ma-08-01`, `ev-ma-08-05` & Table 1):** `EmoBox` memuat 32 dataset (14 bahasa, 294,4 jam) termasuk `IEMOCAP`, `CREMA-D`, `EmoDB`, `MSP-Podcast`, `MELD`, `RAVDESS`, `SAVEE`. Test set *cross-corpus* EmoBox disaring memakai `emotion2vec` fine-tuned (>10.000 jam).
- **Terverifikasi dari model card HF/GitHub (catatan teknis, bukan PDF):** `emotion2vec+` memiliki 3 tahap berurutan (*"each derived from the data of its predecessor"*): `seed` (fine-tuned `201h` dari data akademik EmoBox) -> `base` (`4,788h` pseudo-labeled) -> `large` (`42,526h` / ~40k dari 160k jam pseudo-labeled). Detail *data engineering* berstatus *"will be announced later"* (belum dipublikasikan hingga akses 2026-12-09).
- **UNKNOWN / TIDAK DAPAT DIVERIFIKASI dari sumber publik:**
  1. Subset korpus dan partisi train/test mana dari 294,4 jam EmoBox yang membentuk tepat **201 jam** data latih `emotion2vec+ seed` (apakah hanya *train splits* EmoBox, atau seluruh korpus tertentu, atau kombinasi keduanya).
  2. Apakah sampel dari EmoBox/IEMOCAP/CREMA-D/EmoDB juga ikut masuk ke dalam *pool* 160.000 jam atau 42.526 jam data latih `emotion2vec+ large` secara langsung, atau hanya berpengaruh secara tidak langsung melalui guru pseudo-label `seed -> base`.
  3. Korpus apa saja yang menyusun 160.000 jam audio mentah tersebut (termasuk bahasa, sumber publik/YouTube/podcast/korpus akademik non-EmoBox).

---

## 4. Pemetaan 32 Dataset EmoBox & Aturan Partisinya (dari PDF ID `08`)

Dari PDF ID `08` Table 1 (PDF p. 2) dan Section 2.2 (PDF p. 3):

- **Total EmoBox:** 32 dataset, 14 bahasa (`English` 12, `Mandarin` 3, `French` 2, `German` 2, `Italian` 2, `Amharic/Bangla/Greek/Persian/Polish/Russian/Spanish/Turkish/Urdu` masing-masing 1, serta 2 korpus campuran `ASVP-ESD` & `ESD`), `3,510` penutur, `262,020` utterance, `294.4` jam.
- **Aturan partisi EmoBox (PDF p. 3):**
  - *Rule 2 (Split resmi):* diikuti bila tersedia (mis. `IEMOCAP` 5-fold 2 penutur/fold; `MELD` train/dev/test).
  - *Rule 3 (Speaker-dependent 25% test):* bila penutur `< 4` (mis. `EMNS`, `PAVOQUE`, `TESS`) atau `>= 4` tetapi distribusi emosi antar penutur tidak seimbang (mis. `M3ED`).
  - *Rule 4 (Speaker-independent n-fold):* bila penutur `>= 4` dan seimbang -> `n = jumlah penutur` untuk `{4, 5, 6}` penutur (`CASIA`, `EmoV-DB`, `JL-Corpus`, `SAVEE`, `AESDD`, `Polish`, `EMOVO`, `TurEV-DB`), dan `n = 4` (multi-speaker digabung per fold) bila penutur `> 6` (`CREMA-D`, `EmoDB`, `RAVDESS`, `CaFE`, `SUBESCO`, `ShEMO`, `URDU`, `Emozionalmente`, `eNTERFACE`, `ASED`, `MESD`, `Oreau`, `RESD`, `ASVP-ESD`, `ESD`, `MEAD`, `MSP-Podcast`).

### Ringkasan Keanggotaan Kandidat Dataset Skripsi dalam `Emo-262` (`02`) dan `EmoBox` (`08`)

| Kandidat Dataset Skripsi | Bahasa | Masuk `Emo-262` SSL (`02`)? | Masuk `EmoBox` 32 Korpus (`08`)? | Partisi di EmoBox (`08`) | Risiko Paparan Hulu ke `Emotion2Vec+ Large` |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **IEMOCAP** (`5,531` utt, `7.0h`, 10 spk) | English | **YA** (`Pretrain = ✓`) | **YA** (`5,531` utt, `7.0h`) | 5-fold resmi (2 spk/fold) | **Sangat Tinggi (Multi-jalur):** SSL audio `02` + membership EmoBox -> `seed` -> pseudo-label `base/large`. |
| **CREMA-D** (`7,442` utt, `5.3h`, 91 spk) | English | Tidak | **YA** (`7,442` utt, `5.3h`) | 4-fold multi-speaker (Rule 4) | **Tinggi (Jalur EmoBox):** membership EmoBox -> `seed` -> pseudo-label `base/large`. |
| **EmoDB** (`535` utt, `0.4h`, 10 spk) | German | Tidak | **YA** (`535` utt, `0.4h`) | 4-fold multi-speaker (Rule 4) | **Tinggi (Jalur EmoBox)** + durasi rata-rata sangat pendek (~2.7s). |
| **MSP-Podcast** (`73,042` utt, `113.6h`) | English | **YA** (`V1.8`, `113.5h`) | **YA** (`113.6h`) | Resmi / EmoBox | **Sangat Tinggi (Multi-jalur):** 43% porsi `Emo-262` + 39% porsi `EmoBox`. |
| **MSP-IMPROV** | English | Tidak disebut | **TIDAK** tercantum di Table 1 | - | **Tidak diketahui / Lebih rendah secara terverifikasi** (tidak di `02`/`08`, tetapi 160k jam tidak transparan). |
| **IndoWaveSentiment** | Indonesian | Tidak disebut | **TIDAK** (Indonesia tidak ada di 14 bahasa EmoBox) | - | **Lebih rendah secara terverifikasi** (bahasa di luar EmoBox; tetap tidak dapat diklaim 100% bebas paparan 160k jam). |
| **E-SERAVD** | Indonesian | Tidak disebut | **TIDAK** (Indonesia tidak ada di 14 bahasa EmoBox) | - | **Lebih rendah secara terverifikasi** (bahasa di luar EmoBox; masih butuh audit kualitas/durasi/speaker ID). |

---

## 5. Taksonomi Risiko Kontaminasi (4 Tingkat) & Batas Verifikasi

Untuk menjaga ketepatan ilmiah, analisis kontaminasi **wajib** membedakan empat fenomena yang tidak setara:

| Tingkat Risiko | Definisi | Status Bukti untuk `Emotion2Vec+ Large` pada IEMOCAP / CREMA-D / EmoDB | Implikasi Metodologis |
| :--- | :--- | :--- | :--- |
| **L1. Dataset Membership** | Nama korpus terdaftar sebagai sumber data hulu yang digunakan dalam ekosistem pra-latih/fine-tuning. | **TERKONFIRMASI:** IEMOCAP masuk `Emo-262` (`ev-ma-02-08`) & `EmoBox` (`08` Table 1); CREMA-D & EmoDB masuk `EmoBox` (`08` Table 1); `emotion2vec+ seed` di-fine-tune dari EmoBox (HF README). | Membatalkan klaim *zero-shot* dan *unseen-corpus generalization* pada ketiga dataset tersebut. |
| **L2. Train-Sample Overlap** | Sebagian sampel train korpus ikut melatih model `seed` (201h) atau `large` (42.526h). | **SANGAT MUNGKIN (untuk `seed`), TIDAK TERKONFIRMASI PER SAMPEL:** Total EmoBox `294.4h` dan `seed` memakai `201h` (~68% total, konsisten dengan porsi train split), namun manifest sampel 201h tidak dipublikasikan. | Tidak dapat membuktikan maupun menyangkal bahwa sampel train tertentu dipakai langsung. |
| **L3. Indirect Influence (Teacher -> Pseudo-Label)** | Pengetahuan berlabel dari `seed` (EmoBox) ditransfer secara tidak langsung ke `base` dan `large` melalui prediksi pseudo-label pada 4.788h dan 42.526h audio. | **TERKONFIRMASI SECARA MEKANISME (dari HF README):** *"each derived from the data of its predecessor"* (`seed -> base -> large`). | Bahkan jika file audio IEMOCAP/CREMA-D tidak ada di 42.526h `large`, representasi dan head 9-kelas `large` tetap dipengaruhi distribusi label/akustik EmoBox secara tidak langsung. |
| **L4. Actual Test-Sample Overlap (Data Leakage Langsung)** | Sampel audio atau pasangan (audio, label) yang identik dari *test fold* downstream pernah terlihat saat training `Emotion2Vec+ Large`. | **UNKNOWN (TIDAK TERKONFIRMASI):** Untuk `emotion2vec` dasar (`02`), audio IEMOCAP penuh masuk SSL tanpa label; untuk `emotion2vec+ large`, manifest 201h & 42.526h tidak dirilis sehingga overlap sampel test aktual tidak dapat dibuktikan atau disangkal. | **Dilarang** mengklaim *"terbukti ada test-set data leakage"* dan **dilarang** pula mengklaim *"bebas kontaminasi"*. |

### Dua Prinsip Anti-Salah Tafsir yang Wajib Ditegakkan
1. **Tidak adanya nama dataset dalam daftar EmoBox bukanlah bukti bebas kontaminasi:** Pool 160.000 jam (`42.526h` terfilter) tidak dipublikasikan sumbernya, sehingga korpus publik (terutama dari YouTube, podcast, atau repositori terbuka) tetap memiliki peluang non-nol masuk ke pool tersebut tanpa tercatat.
2. **Speaker/session split downstream tidak menghapus paparan data hulu:** Menerapkan 5-fold *leave-one-session-out* ala Antoniou (`07`) hanya mencegah kebocoran pada tahap pelatihan selector (`B5`/`B6`) dan downstream classifier skripsi; protokol ini **tidak** dapat menghapus informasi yang sudah terserap ke dalam bobot beku `Emotion2Vec+ Large` sebelum eksperimen dimulai.

---

## 6. Batas Klaim: Klaim yang SAH vs TIDAK SAH

| Klaim yang **SAH** (Didukung Bukti & Metodologi) | Klaim yang **TIDAK SAH** (Dilarang Muncul di Proposal/Skripsi) |
| :--- | :--- |
| "Dalam perbandingan berpasangan pada backbone beku `Emotion2Vec+ Large` yang identik, selector MIL (`B5`) mempertahankan/mengurangi degradasi Macro F1/UAR relatif terhadap `B0`/`B1` serta mengungguli `B2`/`B3` pada budget setara." | "Evaluasi pada IEMOCAP/CREMA-D/EmoDB membuktikan performa *zero-shot* atau *unseen-data generalization* dari `Emotion2Vec+ Large`." |
| "Karena `IEMOCAP`, `CREMA-D`, dan `EmoDB` tercantum dalam EmoBox (sumber fine-tuning `emotion2vec+ seed`), performa absolut backbone pada korpus tersebut berisiko dipengaruhi paparan hulu sehingga analisis difokuskan pada efek relatif seleksi segmen." | "Terbukti terjadi *test-set data leakage* langsung pada `Emotion2Vec+ Large`" (tanpa bukti daftar sampel 201h / 42.526h). |
| "Skripsi membedakan paper `emotion2vec` ACL 2024 (Ma et al., 2024, SSL 93.79M) dari checkpoint teknis `emotion2vec_plus_large` (dokumentasi HF/FunASR commit `6c303ba9`)." | "Berdasarkan Ma et al. (2024), `Emotion2Vec+ Large` memiliki 300 juta parameter, 9 kelas emosi, dan dilatih pada 42.526 jam." |
| "Berdasarkan dokumentasi widget HF (`cpu: 8, memory: 4096 MB`), inferensi CPU didukung secara resmi oleh FunASR, namun kelayakan memori dan latensi pada target `2 vCPU / 4 GB RAM` diukur secara empiris pada lingkungan benchmark terkontrol." | "Widget Hugging Face membuktikan bahwa `Emotion2Vec+ Large` dapat berjalan dalam batas 2 vCPU / 4 GB RAM." |
| "Korpus di luar daftar 32 dataset EmoBox (mis. `MSP-IMPROV` atau korpus bahasa Indonesia yang lolos audit) menurunkan risiko paparan langsung dari EmoBox, meski paparan tak langsung dalam pool 160k jam tetap tidak dapat diverifikasi secara tertutup." | "Korpus non-EmoBox dijamin 100% bebas kontaminasi terhadap `Emotion2Vec+ Large`." |

---

## 7. Rekomendasi Protokol Eksperimen & Validasi Eksternal (`PROPOSED`)

1. **Jadikan Perbandingan Relatif Berpasangan pada Backbone Identik sebagai Klaim Utama:**
   - Seluruh kondisi (`B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering, `B5` MIL selector, `B6` ablation regressor) dijalankan pada **checkpoint `Emotion2Vec+ Large` beku yang persis sama** dan partisi speaker/session yang persis sama.
   - Dengan demikian, hipotesis utama (`RQ1-RQ3`) menguji **delta performa ($\Delta \text{Macro F1}$, $\Delta \text{UAR}$) dan delta efisiensi ($\Delta \text{Latency}$, $\Delta \text{RTF}$, $\Delta \text{Peak RAM}$)** akibat seleksi segmen, bukan mengklaim skor absolut SOTA baru milik backbone.
2. **Pisahkan Dua Mode Evaluasi Backbone Frozen (Pilih 1 Utama & 1 Audit Pendukung pada Pilot):**
   - **Mode A (Direkomendasikan sebagai protokol utama `PROPOSED`):** Gunakan `Emotion2Vec+ Large` beku sebagai **ekstraktor embedding (`extract_embedding=True`, `1024`-dim)** untuk tiap chunk terpilih, lakukan agregasi terkontrol (mis. mean/attention-weighted pooling identik untuk `B1-B6`), lalu latih **linear/MLP classifier head** (gaya SUPERB/Pepino/EmoBox) murni pada *train split* tiap fold. Keunggulan: memetakan langsung ke label korpus tanpa mismatch 9-kelas, adil bagi semua baseline, dan tidak langsung memicu 9-class supervised head hasil EmoBox.
   - **Mode B (Opsional / audit tambahan):** Menggunakan 9-class classification head bawaan `Emotion2Vec+ Large` (`scores` / raw logits `self.proj`) yang dipetakan ke 4 kelas dataset. Jika dipakai, wajib dicatat eksplisit sebagai evaluasi *off-the-shelf head* yang lebih rentan terhadap efek fine-tuning hulu EmoBox dan tidak boleh dilabeli *zero-shot*.
3. **Evaluasi Eksternal di Luar Daftar 32 Korpus EmoBox (Sejauh Feasible):**
   - **Kandidat eksternal 1 (`MSP-IMPROV`):** Bahasa Inggris, skenario dyadic mirip IEMOCAP, **tidak** tercantum di Table 1 EmoBox (`08`) maupun `Emo-262` (`02`). Memerlukan EULA akademik UT Dallas (`PENDING` audit akses oleh Dataset agent).
   - **Kandidat eksternal 2 (Korpus Bahasa Indonesia terverifikasi, mis. `IndoWaveSentiment` / `E-SERAVD`):** Bahasa Indonesia tidak termasuk dalam 14 bahasa EmoBox (`08`), menurunkan risiko paparan EmoBox secara signifikan. Hanya dipakai jika lolos audit Dataset agent (label emosi akustik bukan sentimen teks murni, durasi cukup untuk `>= 2` chunk, tersedia speaker ID untuk split SI).
   - **Larangan menggunakan test set *cross-corpus* EmoBox (`240` sampel):** Karena test set tersebut disaring menggunakan model `emotion2vec` fine-tuned (`ev-ma-08-05`), dilarang menggunakannya untuk mengevaluasi `Emotion2Vec+ Large`.
4. **Audit Fisik Checkpoint pada Pilot (Sebelum Mengunci Metodologi):**
   - Inspeksi langsung `model.pt` untuk mencatat jumlah parameter eksak, jumlah lapisan Transformer aktual (`12` vs `24`), `dtype`, dan kebutuhan RAM/latensi pada `2 vCPU / 4 GB RAM` (termasuk membandingkan panggilan sekuensial FunASR vs batching chunk terkontrol).
