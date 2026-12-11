# Phase 6D Quality, Selection Diagnostics, & Gate P3/P4 Report (Development-Only)

- **Cakupan Eksperimen**: **9 run kualitas *development-only*** (`D1` utama + `D2` terbatas):
  - **CREMA-D** (`n = 4,491`, `55` penutur dev, 3 outer folds; holdout fold 3–4 terkunci keras): `w_c = 1.0 s, ov = 0%`, `r ∈ {0.25, 0.50, 0.75, 1.00}` (`d1_cremad_w1_r0.5`, `d2_cremad_w1_r0.25`, `d2_cremad_w1_r0.75`, `d2_cremad_w1_r1`).
  - **Emo-DB** (`n = 429`, `8` penutur dev LOSO; 2 penutur holdout terkunci keras): `w_c = 1.0 s, ov = 0%`, `r ∈ {0.25, 0.50, 0.75, 1.00}` (`d1_emodb_w1_r0.5`, `d2_emodb_w1_r0.25`, `d2_emodb_w1_r0.75`, `d2_emodb_w1_r1`) + ablasi jendela `w_c = 1.5 s, ov = 0%, r = 0.50` (`d2_emodb_w1.5_r0.5`).
  - **Ditunda (`NOT_RUN`, tercatat eksplisit di `run-manifest.json`)**: `d2_cremad_w1.5_r0.5`, `d2_cremad_w2_r0.5`, `d2_emodb_w2_r0.5` (disiapkan di `notebooks/colab_mil_pilot.ipynb`).
- **Verifikasi Stage D0 (`d0-sanity.json`)**: **`PASS`** (`cache vs fresh sequential max_abs_diff = 1.29e-5`, `B0 cache vs fresh = 9.30e-6`, same-length batch `K = 5` parity `1.79e-6`, `N = 1` vs `B0 = 0.0`, `1-sample tail` dipad ke `400` sampel dan finite, training MIL deterministik lintas seed identik).
- **Keterbatasan Klaim**: seluruh angka adalah **development OOF** (pooled confusion matrix per seed lalu dirata-ratakan lintas `3` seed selector `17, 42, 73` atau `5` seed random `B2`: `11, 23, 37, 53, 71`). Interval kepercayaan 95% menggunakan *speaker-clustered paired bootstrap* (`B = 1,000`, `G = 55` penutur CREMA-D; `G = 8` penutur Emo-DB, dilengkapi *exact sign-flip* eksploratif pada akurasi tingkat penutur untuk Emo-DB). Tidak ada hasil konfirmatori.

---

## 1. Hasil Utama Stage D1 (`w_c = 1.0 s`, `ov = 0%`, `r = 0.50`)

### 1.1 Metrik Kualitas Pooled Development OOF (`seed_mean_pooled_oof`)

| Kondisi | Deskripsi Singkat | CREMA-D Macro-F1 (SD) | CREMA-D UAR | CREMA-D Acc | Emo-DB Macro-F1 (SD) | Emo-DB UAR | Emo-DB Acc |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B0`** | Full utterance + `head0` (upper bound non-chunked) | **`0.8648`** | `0.8652` | `0.8637` | **`0.9703`** | `0.9705` | `0.9697` |
| **`B1`** | Semua chunk (`r = 1.0`) + uniform pool + `head1` | **`0.7138`** | `0.7150` | `0.7134` | **`0.8969`** | `0.8965` | `0.8951` |
| **`B3`** | Top-K energi RMS (tanpa pelatihan) + `head1` | **`0.6770`** | **`0.6850`** | **`0.6814`** | **`0.8589`** | **`0.8586`** | **`0.8648`** |
| **`B5`** | **Usulan Opsi A: MIL hard top-K (`3` seed) + `head1`** | **`0.6776`** (`0.0019`) | `0.6843` | `0.6813` | `0.8376` (`0.0194`) | `0.8340` | `0.8454` |
| **`B7`** | Same-scorer MIL contiguous top-K (`3` seed) + `head1` | `0.6760` (`0.0009`) | `0.6829` | `0.6797` | `0.8229` (`0.0085`) | `0.8157` | `0.8322` |
| **`B4`** | K-means clustering adaptation (34-dim) + `head1` | `0.6381` | `0.6411` | `0.6388` | `0.8047` | `0.8048` | `0.8112` |
| **`B2`** | Random top-K (`5` seed) + `head1` | `0.6037` (`0.0065`) | `0.6032` | `0.6020` | `0.7855` (`0.0103`) | `0.7877` | `0.7925` |
| **`B_uniform`** | Uniformly spaced indices (deterministik) + `head1` | `0.5712` | `0.5728` | `0.5711` | `0.7386` | `0.7421` | `0.7506` |
| **`B5_bottom`** | Kontrol negatif: MIL bottom-K (`3` seed) + `head1` | `0.5330` (`0.0018`) | `0.5283` | `0.5291` | `0.7548` (`0.0114`) | `0.7622` | `0.7661` |
| *`MIL_soft`* | *Evaluasi internal classifier MIL (soft attention, 34-dim)* | *`0.4860` (`0.0054`)* | *`0.4941`* | *`0.4941`* | *`0.4853` (`0.0263`)* | *`0.4903`* | *`0.5408`* |
| *`MIL_hard`* | *Evaluasi internal classifier MIL (hard top-K, 34-dim)* | *`0.4674` (`0.0053`)* | *`0.4818`* | *`0.4787`* | *`0.4668` (`0.0279`)* | *`0.4690`* | *`0.5214`* |

### 1.2 Kontras Berpasangan Terklaster (`B5 - Baseline`, Macro-F1, `w_c = 1.0 s, r = 0.50`)

| Kontras | CREMA-D `ALL` (`n = 4,491`, `G = 55`) | CREMA-D `eligible` (`n = 3,926`) | Emo-DB `ALL` (`n = 429`, `G = 8`) | Emo-DB `eligible` (`n = 318`) |
| :--- | :---: | :---: | :---: | :---: |
| **`B5 - B0`** | **`-0.1871`** `[-0.2059, -0.1692]` | `-0.1901` `[-0.2093, -0.1699]` | **`-0.1326`** `[-0.1644, -0.1094]` (`p=0.0078`) | `-0.1349` `[-0.1674, -0.1107]` (`p=0.0078`) |
| **`B5 - B1`** | **`-0.0362`** `[-0.0486, -0.0225]` | `-0.0325` `[-0.0467, -0.0172]` | **`-0.0592`** `[-0.0860, -0.0375]` (`p=0.0156`) | `-0.0486` `[-0.0758, -0.0217]` (`p=0.0391`) |
| **`B5 - B5_bottom`** | **`+0.1447`** `[+0.1265, +0.1645]` | `+0.1418` `[+0.1216, +0.1651]` | **`+0.0828`** `[+0.0447, +0.1206]` (`p=0.0078`) | `+0.0585` `[+0.0306, +0.0927]` (`p=0.0312`) |
| **`B5 - B2`** | **`+0.0740`** `[+0.0645, +0.0837]` | `+0.0722` `[+0.0607, +0.0836]` | **`+0.0521`** `[+0.0298, +0.0782]` (`p=0.0078`) | `+0.0403` `[+0.0216, +0.0635]` (`p=0.0156`) |
| **`B5 - B_uniform`** | **`+0.1065`** `[+0.0902, +0.1248]` | `+0.0980` `[+0.0792, +0.1195]` | **`+0.0990`** `[+0.0442, +0.1567]` (`p=0.0156`) | `+0.0765` `[+0.0366, +0.1238]` (`p=0.0156`) |
| **`B5 - B4`** | **`+0.0396`** `[+0.0264, +0.0513]` | `+0.0468` `[+0.0325, +0.0599]` | `+0.0329` `[-0.0026, +0.0716]` (`p=0.2500`) | `+0.0499` `[+0.0086, +0.1001]` (`p=0.1953`) |
| **`B5 - B3` (RMS)** | **`+0.0006`** `[-0.0044, +0.0059]` | **`+0.0009`** `[-0.0037, +0.0059]` | **`-0.0213`** `[-0.0399, +0.0029]` (`p=0.1016`) | **`-0.0248`** `[-0.0493, +0.0080]` (`p=0.1406`) |
| **`B5 - B7`** | `+0.0017` `[-0.0007, +0.0041]` | `+0.0019` `[-0.0008, +0.0046]` | `+0.0148` `[+0.0008, +0.0279]` (`p=0.1016`) | `+0.0180` `[-0.0001, +0.0350]` (`p=0.1094`) |

*(Catatan sensitivitas `exact_valid_samples_matched` — membandingkan hanya utterance di mana jumlah sampel valid terpilih identik antara kedua metode): pada CREMA-D, `B5 - B5_bottom` tetap **`+0.1245` `[+0.0177, +0.2379]`** (`n = 191`), membuktikan ranking melampaui bias panjang tail semata; namun `B5 - B3 = +0.0021 [-0.0019, +0.0060]` (`n = 3,855`) dan `B5 - B4 = -0.0029 [-0.0135, +0.0086]` (`n = 1,608`). Pada Emo-DB, `B5 - B3 = -0.0182 [-0.0438, +0.0086]` (`n = 251`), `B5 - B4 = +0.0090 [-0.0197, +0.0290]` (`n = 117`), dan `B5 - B_uniform = -0.0460 [-0.0626, 0.0000]` (`n = 49`).*

---

## 2. Dekomposisi Kegagalan & Mekanisme Diagnostik (Gate P3 & P4)

### 2.1 Dekomposisi *Context-Loss* (`B0 -> B1`) vs *Hard Selection Loss* (`B1 -> B5`) (Gate P4)

1. ***Chunking context-loss* (`B0 -> B1`) adalah sumber degradasi dominan**, bahkan ketika `100%` chunk diproses (`r = 1.00`):
   - **CREMA-D (`w_c = 1.0 s`)**: `B0 - B1 = -0.1509` (`-15.1` pp Macro-F1). Dari total penurunan `B5 - B0 = -0.1871`, sebesar **`80.7%`** (`-0.1509`) berasal dari pemotongan utterance menjadi chunk `1.0 s` + rata-rata embedding uniform (`B0 -> B1`), sementara hanya **`19.3%`** (`-0.0362`) berasal dari seleksi top-K (`B1 -> B5`).
   - **Emo-DB (`w_c = 1.0 s`)**: `B0 - B1 = -0.0734` (`-7.3` pp Macro-F1). Dari total `B5 - B0 = -0.1326`, sebesar **`55.3%`** (`-0.0734`) berasal dari *chunking context-loss* dan **`44.7%`** (`-0.0592`) dari seleksi (`B1 -> B5`).
2. **Dampak pelebaran jendela (`w_c = 1.0 s -> 1.5 s`, Emo-DB `d2_emodb_w1.5_r0.5`)**:
   - Memperlebar chunk ke `1.5 s` **memotong `B0 -> B1` context-loss hampir separuhnya**: dari `-7.34` pp (`0.8969`) menjadi **`-3.93` pp (`0.9310`)**, dan menaikkan `B5` sebesar **`+5.0` pp** (`0.8376 -> 0.8876`, SD lintas seed menyusut dari `0.0194` ke `0.0053`; pada `eligible_1_lt_K_lt_N` `n = 140`, `B5 - B0 = -0.0338`, `CI [-0.1030, +0.0433]`).
   - Namun pada korpus pendek (`Emo-DB`), `w_c = 1.5 s` menyusutkan proporsi `eligible_1_lt_K_lt_N` dari `74.1%` (`318/429`) menjadi **`32.6%` (`140/429`)** (`282` masuk `K1_lt_N`, `7` masuk `N1`), dan `B3` (`0.9036`) **tetap mengungguli `B5` (`0.8876`)** (`B5 - B3 = -0.0160 [-0.0434, +0.0068]`).
3. **Internal Soft-to-Hard Gap (`MIL_soft -> MIL_hard`)**:
   - Relatif kecil pada `r = 0.50`: **`-0.0186`** pada CREMA-D (`0.4860 -> 0.4674`) dan **`-0.0185`** pada Emo-DB (`0.4853 -> 0.4668`); melebar pada `r = 0.25` di CREMA-D (`-0.0588`, `0.4860 -> 0.4272`).
   - Namun akurasi internal MIL 34-dim sendiri hanya `~0.485–0.497` Macro-F1 (jauh di bawah daya representasi `Emotion2Vec+ Large` `0.714–0.970`), sehingga sinyal pengawasan *utterance-level CE* pada fitur 34-dim menghasilkan *ranking proxy* yang lemah terhadap kebutuhan representasi backbone.

### 2.2 Mengapa `B5` Tidak Mengungguli `B3` (RMS Energy)? (Gate P3)

Audit diagnostik seleksi membuktikan mekanisme yang sangat spesifik:
1. **Konvergensi `B5` ke proksi energi (`B3`) pada CREMA-D**:
   - Lintas 3 seed (`17, 42, 73`), `B5` memilih **himpunan chunk yang persis sama dengan `B3` (`exact_set_match`) pada `84.9%–86.9%` utterance** (`3,811–3,901 / 4,491`), dengan rata-rata Jaccard **`0.889–0.903`** dan rasio RMS terpilih `1.31x–1.32x` rata-rata RMS bag!
   - Pada Emo-DB (`w_c = 1.0 s, r = 0.50`), overlap `B5` vs `B3` lebih rendah (Jaccard `0.686–0.745`, exact match `55.5%–64.3%`) — dan **di sanalah `B5` justru tertinggal dari `B3`** (`-2.1` pp pada `r = 0.50`; **`-5.7` pp** pada `r = 0.25`, `CI [-0.0812, -0.0275]`; `-0.9` pp pada `r = 0.75`, `CI [-0.0147, -0.0017]`).
2. **Confounder *Tail-Avoidance* & Rasio Audio Valid Aktual**:
   - Pada `w_c = 1.0 s, r = 0.50`, tail chunk berdurasi `< 1.0 s` dan sering berakhir pada keheningan. `B5` menghindari tail (`p_tail = 12.1%–13.0%` CREMA-D; `21.9%–31.0%` Emo-DB), mirip `B3` (`7.0%` CREMA-D; `16.1%` Emo-DB), sedangkan `B_uniform` selalu mengambil tail (`100.0%`) dan `B5_bottom` memilih tail pada `94.4%–95.0%` (CREMA-D) / `78.8%–84.4%` (Emo-DB).
   - Akibatnya, pengurangan *jumlah chunk* `B5` (`1 - K/N = 38.2%` CREMA-D; `42.6%` Emo-DB) **lebih besar daripada pengurangan audio valid aktual terhadap `B0`**: `B5` masih mempertahankan **`73.7%–73.9%`** sampel valid `B0` pada CREMA-D (`~26.2%` reduksi audio) dan **`64.0%–66.2%`** pada Emo-DB (`~35%` reduksi audio).
3. **Kerugian *Recall* pada Kelas Energi Rendah / Emosi Halus**:
   - Pada **CREMA-D (`w_c = 1.0 s, r = 0.50`)**, *recall* kelas `SAD` jatuh dari `0.816` (`B0`) dan `0.725` (`B1`) menjadi **`0.526`** (`B5`) dan **`0.528`** (`B3`), sedangkan kontrol negatif **`B5_bottom` justru meraih recall `SAD = 0.717`**! Pola serupa terjadi pada `DIS` (`B0 = 0.858 -> B1 = 0.632 -> B5 = 0.569, B3 = 0.535`).
   - Pada **Emo-DB**, *recall* `NEU` (`B0 = 0.957 -> B5 = 0.733`, lebih rendah dari `B5_bottom = 0.814`), `BOR` (`0.952 -> 0.774`), dan `DIS` (`1.000 -> 0.778`) merosot jauh lebih tajam dibanding `ANG` (`0.990 -> 0.957`).
4. **Kontiguitas (`B5` vs `B7`) dan Invarian Mask**:
   - `score_tie_rate_at_K_boundary = 0.000` dan `max_pad_mask_leak = 0.000` pada seluruh run (tidak ada kebocoran padding pada softmax bertopeng).
   - Pada CREMA-D `eligible_1_lt_K_lt_N`, `B5` sudah memilih blok kontigu pada **`96.8%–98.0%`** utterance (`B5 == B7`), sehingga perbedaan `B5 - B7 = +0.0019 [-0.0008, +0.0046]` tidak bermakna. Pada Emo-DB `eligible_1_lt_K_lt_N`, `B5 == B7` sebesar `67.9%–76.1%` dengan `B5 - B7 = +0.0180 [-0.0001, +0.0350]`, tetapi keduanya tetap di bawah `B3`.

---

## 3. Budget Sweep (`r ∈ {0.25, 0.50, 0.75, 1.00}`, `w_c = 1.0 s`) & Ablasi Jendela (`w_c = 1.5 s`)

| Korpus & Geometri | `r` | `B0` | `B1` | `B2` | `B3` (RMS) | `B4` | **`B5` (MIL)** | `B5_bottom` | `B7` | `B5 - B3` `[95% CI]` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CREMA-D** `w=1.0 s` | `0.25` | `0.8648` | `0.7138` | `0.4762` | **`0.5807`** | `0.5609` | `0.5754` | `0.2571` | `0.5750` | `-0.0053 [-0.0141, +0.0039]` |
| **CREMA-D** `w=1.0 s` | **`0.50`** | `0.8648` | `0.7138` | `0.6037` | `0.6770` | `0.6381` | **`0.6776`** | `0.5330` | `0.6760` | `+0.0006 [-0.0044, +0.0059]` |
| **CREMA-D** `w=1.0 s` | `0.75` | `0.8648` | `0.7138` | `0.7030` | `0.7120` | `0.7031` | `0.7120` | `0.6998` | **`0.7128`** | `-0.0000 [-0.0017, +0.0016]` |
| **CREMA-D** `w=1.0 s` | `1.00` | `0.8648` | `0.7138` | `0.7138` | `0.7138` | `0.7138` | `0.7138` | `0.7138` | `0.7138` | `0.0000` *(exact control)* |
| **Emo-DB** `w=1.0 s` | `0.25` | `0.9703` | `0.8969` | `0.6648` | **`0.8087`** | `0.7368` | `0.7519` | `0.5273` | `0.7479` | **`-0.0568 [-0.0812, -0.0275]`** |
| **Emo-DB** `w=1.0 s` | **`0.50`** | `0.9703` | `0.8969` | `0.7855` | **`0.8589`** | `0.8047` | `0.8376` | `0.7548` | `0.8229` | `-0.0213 [-0.0399, +0.0029]` |
| **Emo-DB** `w=1.0 s` | `0.75` | `0.9703` | `0.8969` | `0.8848` | **`0.8907`** | `0.8896` | `0.8818` | `0.8831` | `0.8812` | **`-0.0088 [-0.0147, -0.0017]`** |
| **Emo-DB** `w=1.0 s` | `1.00` | `0.9703` | `0.8969` | `0.8969` | `0.8969` | `0.8969` | `0.8969` | `0.8969` | `0.8969` | `0.0000` *(exact control)* |
| **Emo-DB** `w=1.5 s` | `0.50` | `0.9703` | `0.9310` | `0.7760` | **`0.9036`** | `0.8980` | `0.8876` | `0.6615` | `0.8872` | `-0.0160 [-0.0434, +0.0068]` |

- **Kontrol `r = 1.00` terverifikasi exact (`0.0000` selisih lintas seluruh `B1..B7, B_uniform`)** pada kedua korpus, membuktikan kesetaraan head `head1` dan bebas bug implementasi.
- **Degenerasi `r = 0.75` terkonfirmasi**: karena `ceil(0.75 * N) = N` untuk `N <= 3`, `B5` mendekati `B1` (`-0.0018` CREMA-D; `-0.0150` Emo-DB) namun hanya membuang chunk pada utterance `N >= 4`.
- **Stratum durasi panjang (`dur >= 3.0 s`, `w_c = 1.0 s, r = 0.50`)**: pada CREMA-D (`n = 783`), `B0 = 0.8620`, `B1 = 0.6525`, `B3 = 0.5790`, `B5 = 0.5759`; pada Emo-DB (`n = 140`), `B0 = 0.9314`, `B1 = 0.8296`, `B3 = 0.8289`, `B5 = 0.7497` (di bawah `B5_bottom = 0.7591`). Jadi bahkan pada utterance lebih panjang, MIL Opsi A tidak melampaui `B3` dan `B1` justru mengalami *context-loss* lebih berat pada `w_c = 1.0 s`.
