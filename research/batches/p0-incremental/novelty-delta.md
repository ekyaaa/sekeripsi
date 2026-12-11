# Novelty Delta & Adversarial Audit (14/14 P0 Complete, Pre-Phase 4)

Dokumen ini mencatat pembaruan posisi kebaruan (*novelty delta*) secara **adversarial dan jujur** setelah seluruh **14/14 kandidat P0** selesai ditelaah full-text (`49/49` PDF lokal `COMPLETE`). Dokumen ini **bukan keputusan Phase 4 final** dan tidak mengubah judul, metode, dataset, maupun baseline kanonis secara sepihak.

---

## 1. Klasifikasi Setiap Kandidat Kontribusi (`B5` PROPOSED)

| # | Kandidat Klaim / Dimensi Kontribusi | Klasifikasi | Bukti Pendukung / Kontra-Bukti Terverifikasi | Implikasi Arah Penelitian (Untuk Dibahas di Phase 4) |
| :---: | :--- | :---: | :--- | :--- |
| 1 | *"Menggunakan fitur akustik ringan sebelum backbone SER untuk memilih segmen"* | **`ALREADY_ESTABLISHED`** | Gugur oleh **`01` Zhao et al. (2026)** (`ev-zhao-01-01`, `ev-zhao-01-03`, `ev-zhao-01-09`: `AdaPre-Selection` `0.568M` pada MFCC 60-dim sebelum CNN). | **Dilarang diklaim sebagai kebaruan.** Wajib diakui sejak BAB I & II. |
| 2 | *"Memilih beberapa segmen non-kontigu sebelum backbone SER"* | **`ALREADY_ESTABLISHED`** | Gugur oleh **`04` Mustaqeem et al. (2020)** (`ev-mustaqeem-04-01`..`04`: RBF K-means memilih key-segments non-kontigu sebelum STFT + `ResNet101`). | **Dilarang diklaim sebagai kebaruan.** `B4` (clustering budget-matched) wajib menjadi pembanding inti. |
| 3 | *"Menerapkan Attention MIL / Gated Attention / Instance Selection untuk menangani ambiguitas temporal SER"* | **`ALREADY_ESTABLISHED`** | Gugur oleh **`03` Ilse (2018)**, **`34-36` Mao (2019-2022)**, **`33` Li (2027)** (`SEAEI-MIL`), **`47` Li (2025)** (`MSMF-MIL`, `ev-li-47-01`..`05`), dan **`49` Zhang (2026)** (`ev-zhang-49-01`..`07`). | **Dilarang diklaim sebagai kebaruan.** Seluruh studi MIL SER terverifikasi beroperasi **pasca-encoder / 100% segmen** tanpa melewati backbone berat. |
| 4 | *"Membagi kalimat ke jumlah jendela tetap dengan stride adaptif untuk efisiensi FLOPs"* | **`ALREADY_ESTABLISHED`** | Gugur oleh **`05` Lin & Busso (2023)** (`ev-lin-05-01`) dan **`48` Gil-Pita et al. (2025)** (`ev-gilpita-48-01`, `ev-gilpita-48-04`, `ev-gilpita-48-09`: *rule-based uniform spacing* pada YAMNet). | Bedakan tegas *deterministic uniform spacing* (memproses 100% / overlapping durasi) vs *learned content-aware hard pruning* (`< 1.0x` durasi `B0`). |
| 5 | *"Selektor MIL weakly supervised ringan -> hard top-K non-kontigu ber-budget eksplisit **sebelum** backbone SSL besar yang dibekukan (`Emotion2Vec+ Large` frozen) untuk memangkas panggilan backbone"* | **`PLAUSIBLY_DISTINCT_WITHIN_REVIEWED_CORPUS`** | Dalam seluruh 49 PDF (termasuk 14/14 P0): `01` hanya 1 rentang kontigu & joint-trained CNN kecil; `04` unsupervised tanpa budget $K$; `47`, `33`, `49`, `34-36`, `05`, `06` semuanya 100% pasca-encoder / 0% skipped compute; `48` rule-based tanpa seleksi konten (`ev-gilpita-48-10`). | Dapat dipertahankan sebagai **fokus sintesis arsitektural** dalam korpus terverifikasi, **TANPA** klaim absolut *"penelitian pertama di dunia"* atau *"superior"*. |
| 6 | *"Evaluasi efisiensi CPU end-to-end 5-tahap terukur (`2 vCPU / 4 GB RAM`, `p50/p95`, RTF, Peak RSS, `input_vs_B0_ratio`, break-even duration & kebijakan batching K)"* | **`PLAUSIBLY_DISTINCT_WITHIN_REVIEWED_CORPUS`** + **`REQUIRES_EMPIRICAL_VALIDATION`** | Nol dari 14 P0 mengukur CPU end-to-end lengkap: `01` GPU RTX 5080 sintetis; `04` GPU GTX 1070 total korpus; `05` GPU RTX 2080 Ti; `33` CPU tanpa WavLM; `47` GPU train & test tanpa spec/CPU; `48` FLOPs teoretis; `49` & `06` & `34-36` nol pengukuran. | Kuat secara metodologis, namun **nilainya sepenuhnya bergantung pada hasil pengukuran nyata Phase 5B** (bila `B5` ternyata lebih lambat daripada `B0` karena overhead per-call atau fitur, hasil negatif tetap sah dan bernilai ilmiah!). |
| 7 | *"Transferability ranking: selektor MIL yang dilatih pada fitur akustik ringan + head lokal menghasilkan ranking segmen yang bermanfaat bagi backbone SSL frozen yang berbeda (`Emotion2Vec+ Large`)"* | **`UNCERTAIN`** / **`REQUIRES_EMPIRICAL_VALIDATION`** | Belum dibuktikan di literatur mana pun; justru mendapat **3 peringatan kontra-risiko** dari korpus: (a) `20` Jain & `21` Liu (*attention != faithfulness*, polaritas `30.9%-45.4%`); (b) `34-35` Mao (fitur manual kalah dari `SegCNN` log-Mel); (c) **`49` Zhang (`ev-zhang-49-13`, Fig. 6): memakai subset pseudo-bag saja (`beta=1.0`) memberi akurasi TERBURUK dibanding menyertakan konteks penuh (`beta=0.3`)!** | **Wajib diuji di pilot Phase 5B**: `B5 top-K` vs `B2 random` vs `B3 energy` vs `B4 clustering` vs **`B5 bottom-K`** (uji kontrol negatif) dan korelasi dengan `B6` LOO! Jika transfer gagal, siapkan opsi desain ulang (distilasi ranking / *budget-aware objective* / *micro-CNN log-Mel selector*). |

---

## 2. Audit Adversarial: Apakah B5 Sekadar Mengganti Backbone?

Pertanyaan adversarial yang wajib dijawab di Phase 4:
1. **Apakah `B5` sekadar "Zhao (`01`) + Emotion2Vec" atau "Mustaqeem (`04`) + Emotion2Vec"?**
   - **Bukan sekadar ganti nama backbone**, **asalkan** eksperimen benar-benar menguji **dua sumbu pembeda kausal secara terkontrol pada backbone `Emotion2Vec+ Large` frozen dan budget aktual identik**:
     - *Sumbu A (Learned Weakly Supervised vs Unsupervised/Heuristic)*: `B5` (attention MIL terlatih) vs `B2` (random) vs `B3` (energy) vs **`B4` (clustering `04`-style)** vs **`B_uniform` (`48`/`05`-style uniform spacing)**.
     - *Sumbu B (Non-Contiguous Subset vs Single Contiguous Window)*: `B5` (hard top-$K$ non-kontigu) vs **`B7` (*budget-matched learned contiguous window*, adaptasi konsep `01`)**.
   - Jika tanpa Sumbu A dan Sumbu B yang budget-matched pada backbone dan split speaker-independent yang sama, maka klaim perbedaan terhadap `01` dan `04` memang akan tampak lemah ("sekadar ganti backbone").
2. **Bagaimana jika hasil pilot menunjukkan `B5` (soft-trained attention -> hard top-K) kalah atau setara dengan `B2/B4/B7`, atau overhead per-call menghilangkan penghematan CPU?**
   - Berdasarkan temuan `49` Zhang (`beta = 1.0` paling buruk), `20-21` (attention non-faithfulness), dan Phase 5A (overhead per-call & durasi pendek), skenario tersebut **realistis secara ilmiah** dan **tidak** memblokir Phase 4. Opsi fokus alternatif yang siap diputuskan di Phase 4:
     - **Opsi 1 (Tetap B5 + Diagnostik Transfer & Break-Even)**: Jadikan *ranking transfer*, *soft-to-hard gap*, *budget-matched contiguous vs non-contiguous*, dan *CPU break-even analysis* (termasuk *batched vs concatenated vs sequential calls*) sebagai kontribusi empiris utama.
     - **Opsi 2 (Perkuat Objective Selector)**: Tambahkan kandidat *budget-aware training* (mis. Gumbel-Top-K / Straight-Through / LOO-distilled selector `B6` train-only) jika soft-trained attention MIL gagal pada pilot.
     - **Opsi 3 (Perkuat Fitur Selector)**: Ablasi fitur manual ringan vs *micro-CNN* log-Mel ringan (`34` Mao) terhadap budget latensi CPU.

---

## 3. Delta Komposisi Baseline (`B0`–`B7` + Opsi `B_uniform`, Belum Dikunci)

Semua baseline pada Phase 4 wajib memakai **fold speaker-independent identik, skema label identik, checkpoint `Emotion2Vec+ Large` frozen identik, agregasi/head identik, serta pencatatan budget $K$ dan durasi/frame aktual (`input_vs_B0_ratio`) yang setara**:

| Kode | Baseline | Status Delta Pasca-Audit 14/14 P0 | Catatan Keadilan & Label |
| :---: | :--- | :--- | :--- |
| `B0` | Full utterance (tanpa chunking, 1 call) | Tetap inti | Referensi utama kualitas & latensi `1.0x` (wajib cek perbedaan performa vs `B1` akibat padding/chunking). |
| `B1` | All chunks ($r = 100\%$, semua $N$ chunk) | Tetap inti | Memisahkan efek fragmentasi chunking dari efek seleksi; batas atas durasi chunking. |
| `B2` | Random top-$K$ (multi-seed) | Tetap inti | Kontrol dasar apakah seleksi lebih baik daripada acak pada $K$ identik. |
| `B3` | Energy / RMS top-$K$ | Tetap inti | Kontrol heuristik; wajib laporkan recall *low-arousal* (`sadness`, `38`/`42`/`45` gain bias Emo-DB). |
| `B4` | Clustering-based top-$K$ (adaptasi konsep `04`) | **Direkomendasikan naik ke inti (Phase 4)** | Wajib menguji apakah *learned MIL* (`B5`) mengungguli seleksi non-kontigu *unsupervised* (`04`) pada $K$ identik. Label: **budget-matched adaptation**, bukan reproduksi `04` (tanpa kode resmi & $k$ asli tidak dilaporkan). |
| `B5` | Lightweight Attention MIL -> hard top-$K$ | Kandidat usulan (`PROPOSED`) | Ditambah kontrol negatif **`B5-bottom-K`** untuk menguji *faithfulness* / *ranking transfer*! |
| `B6` | Ablation-guided LOO regressor (train-only) | Tetap opsional / diagnostik | Oracle/distilasi ranking langsung dari `Emotion2Vec+ Large` pada split train untuk mengukur *ranking transfer gap* `B5`. |
| `B7` | Learned contiguous window pre-selection (adaptasi konsep `01`) | **Kandidat kuat Phase 4 (belum dikunci)** | Menguji hipotesis **non-kontigu (`B5`) vs 1 rentang kontigu (`01`)** pada budget durasi $K \cdot w_c$ identik. Label: **adaptation** (bukan reproduksi `01` karena tanpa kode & `01` memakai joint-trained CNN MFCC). |
| `B_uniform` | Deterministic evenly-spaced $K$ chunks (adaptasi konsep `48`/`05`) | **Kandidat tambahan opsional Phase 4** | Menguji apakah seleksi berbasis konten (`B5`) mengungguli cakupan temporal seragam deterministik (`48` ATS / `05`) pada budget $K$ identik tanpa learning. Label: **adaptation**, bukan reproduksi `48` YAMNet. |

---

## 4. Preservasi Temuan Fisik Phase 5A & Koreksi Catatan Simulasi

Temuan fisik Phase 5A (**Emo-DB `535` WAV** & **CREMA-D `7,442` WAV**) tetap berlaku penuh dan wajib dipertahankan di Phase 4:
1. **Kolaps `w_c = 3.0 s` (`ov = 0%`)**: **`65,42%` Emo-DB** (`350/535`) dan **`83,18%` CREMA-D** (`6.190/7.442`) kolaps ke $N = 1$ (nol pruning) dengan bias kelas-durasi ekstrem dan *padded input* `1,09x-1,18x` lebih besar daripada `B0`. (Temuan ini sekaligus menjadi catatan kritik atas `49` Zhang yang memotong MELD/IEMOCAP dengan `3 s` + zero-padding!)
2. **Grid Kandidat Baru & Overlap Tax**: Kandidat `w_c in {1.0, 1.5, 2.0} s` non-overlap (`ov = 0%`) menghindari *overlap tax* (`ov = 50%` pada `r = 50%` menghasilkan `0,99x-1,03x` durasi `B0`, selaras juga dengan `48` ATS `W = 8` yang memproses `~2,76x` durasi asli Emo-DB!).
3. **Koreksi Catatan `unpadded` Simulasi Phase 5A (Flag untuk Pilot Phase 5B)**: Pada simulasi awal `chunk-budget-simulation.csv`, estimasi durasi *unpadded* mengasumsikan pemilihan seragam/ekor tidak selalu terpilih; itu merupakan **estimasi / batas atas penghematan berbasis asumsi**, **bukan** durasi aktual pilihan selektor MIL (jika MIL lebih sering memilih chunk penuh dibanding tail pendek, durasi input aktual lebih tinggi daripada perkiraan unpadded rata-rata; komentar *lower bound* lama yang kurang presisi ditandai untuk diperbaiki dengan pengukuran durasi terpilih aktual saat pilot).
4. **Status Korpus & Lineage**: **CREMA-D** (`91` penutur, ODbL v1.0, dengan karantina 1 berkas silent & 3 pasang duplikat SHA-256 lintas label) sementara utama dan **Emo-DB** (`10` penutur) pendukung; **IEMOCAP** & **MSP-IMPROV** masih `METADATA_ONLY_RESTRICTED`. Head baru per fold **tidak** menghapus risiko *upstream overlap* `EmoBox` (`POTENTIAL_OVERLAP`) pada `Emotion2Vec+ Large` -> **dilarang mengklaim *zero-shot* atau *unseen-to-backbone***. Target **CPU `2 vCPU / 4 GB RAM`** masih **`NOT_RUN`** (pilot menunggu persetujuan desain Phase 4).
