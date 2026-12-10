# Physical Dataset Feasibility & Chunk/Budget Simulation Audit (Phase 5A)

Dokumen ini menyajikan hasil audit fisik aktual atas dua korpus SER legal yang terbuka penuh (**Emo-DB** dan **CREMA-D**) menggunakan skrip reprodusibel [`scripts/audit_dataset.py`](scripts/audit_dataset.py), disertai pemisahan eksplisit terhadap korpus terbatas yang baru diaudit pada level metadata literatur (**IEMOCAP** dan **MSP-IMPROV**). Seluruh rekomendasi durasi chunk dan pemilihan dataset berstatus **`PROPOSED`**.

## 1. Cakupan Audit, Provenance, dan Lingkungan Pengukuran

- **Tanggal audit**: `2026-12-10`
- **Lingkungan**: `/usr/bin/python3` (`wave` stdlib + `numpy 2.4.6`), berjalan pada Linux workspace.
- **Lokasi data sementara (di luar repositori Git)**: `/tmp/ser_dataset_audit/` (tidak ada berkas WAV atau metadata mentah yang di-track ke Git).
- **Perintah reprodusibel**:
  ```bash
  python3 research/batches/dataset-feasibility/scripts/audit_dataset.py \
    --emodb-dir /tmp/ser_dataset_audit/emodb \
    --cremad-dir /tmp/ser_dataset_audit/cremad \
    --out-csv research/batches/dataset-feasibility/chunk-budget-simulation.csv \
    --out-json /tmp/ser_dataset_audit/combined_summary.json
  ```
- **Dataset yang diaudit secara fisik (100% korpus penuh, bukan sampel)**:
  1. **Emo-DB**: `http://emodb.bilderbar.info/download/download.zip` (`535/535` berkas WAV).
  2. **CREMA-D**: `https://huggingface.co/datasets/myleslinder/crema-d/resolve/main/data/crema_d.tar.gz` (ODbL v1.0, `7.442/7.442` berkas WAV) + metadata resmi GitHub `CheyneyComputerScience/CREMA-D` (`README.md`, `VideoDemographics.csv` [91 aktor], `summaryTable.csv` [7.442 baris]).
- **Dataset terbatas (`METADATA_ONLY_RESTRICTED`, belum ada audio lokal)**:
  1. **IEMOCAP**: hanya metadata dari paper primer `44` Busso (2008) (`10.039` turns, rata-rata `4,5 s`, `10` aktor / `5` sesi) dan benchmark `08` EmoBox (`5.531` utt, 4 kelas). Belum ada pengukuran histogram durasi fisik.
  2. **MSP-IMPROV**: hanya metadata dari paper primer `46` Busso (2017) (`8.438` turns, rata-rata `1,9 s` target / `3,0 s` non-target, `12` aktor / `6` sesi). Belum ada pengukuran histogram durasi fisik.

---

## 2. Profil Fisik Audio & Kualitas Data Aktual

| Parameter Fisik (Diukur Langsung) | Emo-DB (`full`) | CREMA-D (`full`) |
| :--- | :---: | :---: |
| Total berkas WAV diperiksa | `535` | `7.442` |
| Valid readable WAV header (`wave.open`) | `535` (`100%`) | `7.442` (`100%`) |
| Berkas header rusak / 0 frame | `0` | `0` |
| Berkas PCM silent/all-zero (`max_abs = 0`, `rms = 0.0`) | `0` | **`1`** (`1076_MTI_SAD_XX.wav`, durasi `2,569 s`, `41.108` sampel; sesuai peringatan README resmi CREMA-D) |
| Grup duplikat SHA-256 bit-identik | `0` | **`3` pasangan lintas label berbeda** (lihat Catatan Anomali di bawah) |
| Sample rate (Hz) | `16.000 Hz` (`535/535`) | `16.000 Hz` (`7.442/7.442`) |
| Channel & bit depth | Mono (`1`), 16-bit PCM (`2` byte) | Mono (`1`), 16-bit PCM (`2` byte) |
| Jumlah penutur unik (ID eksplisit) | `10` (min `35`, median `55,5`, max `71` utt/spk) | **`91`** (48M/43F; min `76`, median `82`, max `82` utt/spk) |
| Total durasi audio | `1.487,09 s` (`0,4131 jam`) | `18.924,14 s` (`5,2567 jam`) |
| Min / p10 / p25 durasi (detik) | `1,226` / `1,683` / `2,027` | `1,268` / `1,935` / `2,202` |
| **Median / Mean / Std durasi (detik)** | **`2,590` / `2,780` / `1,028`** | **`2,503` / `2,543` / `0,506`** |
| p75 / p90 / p95 / Max durasi (detik) | `3,308` / `3,933` / `4,734` / `8,978` | `2,836` / `3,170` / `3,470` / `5,005` |
| Proporsi `<= 1,0 s` / `<= 2,0 s` | `0,00%` / `23,55%` | `0,00%` / `11,78%` |
| **Proporsi `<= 3,0 s`** | **`65,42%`** (`350/535`) | **`83,18%`** (`6.190/7.442`) |
| Proporsi `> 3,0 s` (`long_ge_3s`) | `34,58%` (`185/535`) | `16,82%` (`1.252/7.442`) |
| Proporsi `> 4,0 s` / `<= 5,0 s` | `9,16%` / `95,33%` | `1,13%` / `99,99%` |

### Anomali Integritas Data yang Ditemukan pada Audit Fisik CREMA-D

1. **Berkas audio all-zero**: `1076_MTI_SAD_XX.wav` memiliki header WAV 16 kHz valid sepanjang `2,569 s`, namun seluruh `41.108` sampel PCM-nya bernilai `0` (`rms = 0.0`). Sesuai catatan README resmi CREMA-D, berkas ini wajib dikarantina/dieksklusi pada tahap preprocessing.
2. **Tiga pasangan duplikat SHA-256 bit-identik dengan label emosi bertentangan**:
   - `1006_TIE_HAP_XX.wav` == `1006_TIE_NEU_XX.wav` (*happiness* vs *neutral*)
   - `1013_WSI_DIS_XX.wav` == `1013_WSI_SAD_XX.wav` (*disgust* vs *sadness*)
   - `1017_IWW_ANG_XX.wav` == `1017_IWW_FEA_XX.wav` (*anger* vs *fear*)
   Keenam berkas ini (3 pasang) wajib diaudit terhadap `summaryTable.csv` atau dieksklusi secara transparan dalam protokol preprocessing agar sinyal identik dengan label kontradiktif tidak mengotori training/evaluasi.

### Histogram Durasi Utterance

| Bin Durasi (detik) | Emo-DB (`n=535`) | CREMA-D (`n=7.442`) |
| :--- | :---: | :---: |
| `(0, 1.0]` | `0` | `0` |
| `(1.0, 1.5]` | `11` | `15` |
| `(1.5, 2.0]` | `115` | `862` |
| `(2.0, 2.5]` | `124` | `2.825` |
| `(2.5, 3.0]` | `100` | `2.488` |
| `(3.0, 4.0]` | `136` | `1.168` |
| `(4.0, 5.0]` | `24` | `83` |
| `(5.0, 7.0]` | `23` | `1` |
| `(7.0, 10.0]` | `2` | `0` |
| `> 10.0` | `0` | `0` |

---

## 3. Distribusi Durasi Per Kelas & Bias *Chunkability* (`ov = 0%`)

### 3.1 Emo-DB (`535` utt, 7 kelas)

| Kelas | `n` | Mean (s) | Median (s) | p90 (s) | Max (s) | `% <= 3,0 s` | `% N>=2` (`1,5 s`) | `% N>=2` (`2,0 s`) | `% N>=2` (`3,0 s`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `anger` | `127` | `2,641` | `2,610` | `3,714` | `5,214` | `72,44%` | `98,43%` | `77,95%` | `27,56%` |
| `boredom` | `81` | `2,779` | `2,691` | `3,891` | `4,526` | `59,26%` | `100,00%` | `81,48%` | `40,74%` |
| `disgust` | `46` | `3,353` | `3,117` | `5,058` | `5,964` | `45,65%` | `100,00%` | `93,48%` | `54,35%` |
| `fear` | `69` | `2,233` | `2,081` | `3,085` | `4,101` | **`86,96%`** | `91,30%` | `57,97%` | **`13,04%`** |
| `happiness` | `71` | `2,544` | `2,464` | `3,544` | `3,931` | `71,83%` | `98,59%` | `73,24%` | `28,17%` |
| `neutral` | `79` | `2,359` | `2,236` | `3,211` | `3,899` | `79,75%` | `97,47%` | `64,56%` | `20,25%` |
| `sadness` | `62` | **`4,053`** | `3,863` | `5,969` | `8,978` | **`24,19%`** | `100,00%` | `93,55%` | **`75,81%`** |

### 3.2 CREMA-D (`7.442` utt, 6 kelas *intended*)

| Kelas | `n` | Mean (s) | Median (s) | p90 (s) | Max (s) | `% <= 3,0 s` | `% N>=2` (`1,5 s`) | `% N>=2` (`2,0 s`) | `% N>=2` (`3,0 s`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `anger` | `1.271` | `2,584` | `2,569` | `3,203` | `4,972` | `80,88%` | `100,00%` | `90,56%` | `19,12%` |
| `disgust` | `1.271` | **`2,778`** | `2,736` | `3,537` | `4,872` | `68,53%` | `99,69%` | `93,63%` | **`31,47%`** |
| `fear` | `1.271` | `2,512` | `2,469` | `3,103` | `4,538` | `86,00%` | `99,84%` | `88,36%` | `14,00%` |
| `happiness` | `1.271` | `2,342` | `2,302` | `2,903` | `4,204` | **`92,53%`** | `99,69%` | `78,52%` | **`7,47%`** |
| `neutral` | `1.087` | `2,431` | `2,402` | `2,950` | `4,771` | `90,71%` | `99,72%` | `86,66%` | `9,29%` |
| `sadness` | `1.271` | `2,593` | `2,536` | `3,270` | `5,005` | `81,51%` | `99,84%` | `91,35%` | `18,49%` |

---

## 4. Ringkasan Simulasi Chunk & Budget (`chunk-budget-simulation.csv`)

Tabel lengkap `160` baris tersedia pada [`chunk-budget-simulation.csv`](chunk-budget-simulation.csv) dengan formula seragam:
- Jumlah instance bag valid: $N(L, w_c, h) = 1$ jika $L \le w_c$; selain itu $N = \lceil (L - w_c) / h \rceil + 1$ dengan $h = w_c \cdot (1 - \text{ov})$ (seluruh tail sisa dicakup sebagai chunk terakhir; nol audio terbuang diam-diam).
- Budget seleksi top-K: $K = \min(N, \max(1, \lceil r \cdot N \rceil))$ untuk $r \in \{0.25, 0.50, 0.75, 1.00\}$.
- Rasio durasi input backbone terhadap `B0` (*full raw utterance*): `padded` ($K \cdot w_c / L$, jika tiap chunk dipad ke panjang penuh $w_c$) vs `unpadded` (durasi audio aktual chunk terpilih tanpa zero-padding / $L$).

### 4.1 Full Corpus (`r = 0.50` dan `r = 0.25`)

| Dataset | `w_c` (s) | `ov` | `r` | `mean N` | `mean K` | `% N=1` | `% N>=2` | `% N>=4` | `% K<N` | Global Chunk Red. | `input / B0` (padded) | `input / B0` (unpadded) | Seq. Calls (`B0`=`535`/`7442`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Emo-DB | `3.0` | `0.0` | `0.50` | `1,36` | `1,01` | **`65,42%`** | `34,58%` | `0,00%` | `34,58%` | `25,52%` | **`1,0894`** | `0,9006` | `540` |
| Emo-DB | `2.0` | `0.0` | `0.50` | `1,87` | `1,09` | `23,55%` | `76,45%` | `0,93%` | `76,45%` | `41,44%` | `0,7868` | `0,7631` | `585` |
| Emo-DB | `1.5` | `0.0` | `0.50` | `2,39` | `1,36` | `2,06%` | `97,94%` | `5,61%` | `97,94%` | `43,40%` | `0,7313` | `0,7308` | `725` |
| Emo-DB | `1.5` | `0.5` | `0.50` | `3,23` | `1,83` | `2,06%` | `97,94%` | `34,58%` | `97,94%` | `43,22%` | **`0,9885`** | `0,9880` | `980` |
| Emo-DB | `1.0` | `0.0` | `0.50` | `3,26` | `1,87` | **`0,00%`** | **`100,00%`** | `34,58%` | **`100,00%`** | `42,78%` | **`0,6718`** | **`0,6718`** | `999` |
| Emo-DB | `1.0` | `0.5` | `0.50` | `5,07` | `2,80` | `0,00%` | `100,00%` | `76,45%` | `100,00%` | `44,69%` | **`1,0080`** | `1,0080` | `1.499` |
| Emo-DB | `1.0` | `0.0` | `0.25` | `3,26` | `1,09` | `0,00%` | `100,00%` | `34,58%` | `100,00%` | `66,49%` | **`0,3934`** | **`0,3934`** | `585` |
| CREMA-D | `3.0` | `0.0` | `0.50` | `1,17` | `1,00` | **`83,18%`** | `16,82%` | `0,00%` | `16,82%` | `14,40%` | **`1,1798`** | `0,9756` | `7.442` |
| CREMA-D | `2.0` | `0.0` | `0.50` | `1,89` | `1,01` | `11,78%` | `88,22%` | `0,00%` | `88,22%` | `46,59%` | `0,7954` | `0,7870` | `7.526` |
| CREMA-D | `1.5` | `0.0` | `0.50` | `2,17` | `1,17` | `0,20%` | **`99,80%`** | `0,27%` | **`99,80%`** | `46,14%` | **`0,6891`** | **`0,6890`** | `8.694` |
| CREMA-D | `1.5` | `0.5` | `0.50` | `2,91` | `1,74` | `0,20%` | `99,80%` | `16,82%` | `99,80%` | `40,15%` | **`1,0277`** | `1,0276` | `12.965` |
| CREMA-D | `1.0` | `0.0` | `0.50` | `3,06` | `1,89` | **`0,00%`** | **`100,00%`** | `16,82%` | **`100,00%`** | `38,16%` | `0,7446` | `0,7446` | `14.091` |
| CREMA-D | `1.0` | `0.5` | `0.50` | `4,61` | `2,55` | `0,00%` | `100,00%` | `88,22%` | `100,00%` | `44,70%` | **`1,0032`** | `1,0032` | `18.984` |
| CREMA-D | `1.0` | `0.0` | `0.25` | `3,06` | `1,01` | `0,00%` | `100,00%` | `16,82%` | `100,00%` | `66,97%` | **`0,3977`** | **`0,3977`** | `7.526` |

### 4.2 Stratified Long Subset (`long_ge_3s`: `n=185` Emo-DB; `n=1.252` CREMA-D)

Pada subset utterance `> 3,0 s`, seluruh bag memiliki $N \ge 2$ (`0,0% N=1`) dan $K < N$ (`100%`) untuk seluruh $w_c \in \{1.0, 1.5, 2.0, 3.0\}$ pada $r \in \{0.25, 0.50\}$:
- Pada `w_c = 1.0 s, ov = 0.0, r = 0.50`: `input / B0` turun ke **`0,5921`** (Emo-DB) dan **`0,6135`** (CREMA-D), dan pada `r = 0.25` turun ke **`0,3274`** (Emo-DB) dan **`0,3167`** (CREMA-D).
- Pada `w_c = 3.0 s, ov = 0.0, r = 0.50`: `input / B0` bernilai **`0,7941`** (Emo-DB) dan **`0,8904`** (CREMA-D), karena rata-rata $N \approx 2.00 - 2.03$ sehingga $K=1$ hanya membuang 1 chunk tail pendek.

---

## 5. Interpretasi Kritis & Implikasi Desain (`PROPOSED`)

1. **Angka reduksi chunk TIDAK sama dengan penghematan latensi CPU**: Simulasi di atas membuktikan bahwa `global_chunk_reduction_pct = 44,7%` (pada `w_c = 1.0 s, ov = 0.5, r = 0.50`) tetap menghasilkan **`input_vs_B0_ratio > 1,00`** karena pajak duplikasi overlap! Selain itu, jumlah pemanggilan sekuensial (`total_K_calls_seq`) meningkat `1,6x - 1,9x` dibandingkan `B0` bila chunk dijalankan satu per satu tanpa batching/concatenation.
2. **Durasi `3,0 s` tidak layak sebagai parameter tunggal pada korpus pendek**: Pada Emo-DB dan CREMA-D, `65,4% - 83,2%` utterance kolaps ke $N=1$, disertai bias kelas-durasi ekstrem (`happiness` CREMA-D hanya `7,5%` $N \ge 2$ vs `disgust` `31,5%`; `fear` Emo-DB hanya `13,0%` vs `sadness` `75,8%`).
3. **Kandidat revisi eksperimen (`PROPOSED`, menunggu persetujuan Phase 4)**:
   - Evaluasi **sweeping durasi chunk pendek** ($w_c \in \{1.0, 1.5, 2.0\}\text{ s}$, utamakan `ov = 0%` sebagai baseline hemat-input terhadap `B0`) pada **CREMA-D** (`91` penutur, sangat kuat untuk *speaker-clustered bootstrap*) dan **Emo-DB** (komplementer 7 kelas, dengan kendali bias energi `45` Burkhardt).
   - **Wajib upayakan akses sah IEMOCAP** (rata-rata `4,5 s`, sesuai paper `44` Busso) dan/atau **MSP-IMPROV** (`12` aktor, korpus eksternal non-EmoBox) agar pengujian pada utterance berdurasi menengah-panjang (`> 3 s`) dan perbandingan lintas literatur menjadi representatif.
   - Laporkan hasil **full corpus** berdampingan dengan **stratifikasi panjang utterance** (mis. `<= 3 s` vs `> 3 s`), tanpa membuang utterance pendek secara diam-diam.
