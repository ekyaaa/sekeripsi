# Cross-Batch Scientific Conflicts, Editorial Errors & Unresolved Tensions (Post-Recovery Phase 3H)

Dokumen ini mencatat seluruh konflik ilmiah lintas **7 batch (`batch-a` sampai `batch-g`)** ditambah temuan fisik **Phase 5A (`dataset-feasibility`)**, status perbaikan editorial/metadata (`ERR-01`–`ERR-06`), serta pertentangan desain yang sengaja dipertahankan terbuka untuk diputuskan pada **Phase 4**.

---

## 1. Konflik Ilmiah & Metodologis Lintas Batch (`C1`–`C8`)

### C1. Durasi Chunk Default (`3.0 s` `PROPOSED`) vs Bukti Literatur & Audit Fisik Phase 5A (`Batch A`, `Batch B`, `Batch D`, `Batch G`, `Phase 5A`)
- **Literatur**: `05` Lin & Busso (`ev-lin-05-09`, `ev-lin-05-10`) menyarankan $w_c = 1.0\text{ s}$; `30` Stefanowska (`ev-stefanowska-30-01`) menggunakan jendela multi-skala `0.5-2.0 s`; `41` LIGHT-SERNET (`ev-aftab-41-04`) menunjukkan pemotongan buta ke `3 s` menurunkan performa IEMOCAP `3.69-4.78 pp`; `36` Mao (`ev-mao-36-09`) memperingatkan *hop* terlalu rapat menciptakan homogenitas berlebih.
- **Bukti Pengukuran Fisik Phase 5A (`dataset-audit.md`)**: Pada `w_c = 3.0 s (ov = 0%)`, **`65,42%` Emo-DB** (`350/535`) dan **`83,18%` CREMA-D** (`6.190/7.442`) kolaps menjadi bag 1-instance ($N = 1$, nol pruning), memicu bias durasi antar-kelas ekstrem (`fear` Emo-DB `13,04%` vs `sadness` `75,81%`; `happiness` CREMA-D `7,47%` vs `disgust` `31,47%`), serta menghasilkan rasio input ber-padding `1,09x - 1,18x` **lebih besar** daripada `B0`. Selain itu, `ov = 50%` pada `r = 50%` memicu *overlap tax* (`0,99x - 1,03x` `B0`).
- **Status resolusi (Open Decision Phase 4)**: Revisi kandidat grid ke $w_c \in \{1.0, 1.5, 2.0\}\text{ s}$ (`ov = 0%`) + pelaporan stratifikasi panjang utterance (`<= 3 s` vs `> 3 s`), serta pertimbangkan akses sah `IEMOCAP` (rata-rata `4,5 s`, `ev-busso-44-05`). Jangan mengunci `3.0 s` sebagai parameter tunggal.

### C2. Klaim Kebaruan Pra-Backbone vs Pembanding Terdekat (`Batch A`, `Batch B`, `Batch D`)
- **Kontra-bukti terverifikasi (`0` `PENDING` pasca-perbaikan Batch A)**:
  - `01` Zhao et al. (2026, `ev-zhao-01-01`..`13`) sudah melakukan *learned pre-selection* ringan (`MFCC` 60-dim + `0.568M` param) sebelum 4 backbone CNN dengan supervisi utterance (`Loss_cla + Loss_pcc`), tetapi hanya **1 rentang kontigu**, joint-trained CNN kecil, random 5-fold CV non-SI, tanpa metrik `F1` (hanya `WA/UA/ACC`), dan benchmark GPU RTX 5080.
  - `04` Mustaqeem et al. (2020, `ev-mustaqeem-04-01`..`11`) sudah memilih **beberapa segmen non-kontigu** sebelum backbone (`ResNet101` + BiLSTM) via RBF K-means, tetapi *unsupervised*, tanpa kontrol budget $K$ eksplisit, split 80/20 tanpa jaminan SI, dan tanpa kontrol overhead CPU.
  - `33` SEAEI-MIL (`ev-li-33-04`) adalah MIL **pasca-encoder** `WavLM` yang menggandakan FLOPs dan memangkas throughput CPU (`11.95 -> 6.25 samples/s`).
  - `14` MelTrim (`ev-wang-14-04`) adalah pruning data *training* pada GPU, bukan inferensi deployment.
- **Konflik terbuka (`CONDITIONAL` Phase 4)**: Tiga P0 paywalled (`L07` MSMF-MIL, `L43` Zhang 2026, `L28` Gil-Pita 2025) tetap `PENDING_FULLTEXT`. Keputusan Phase 4 wajib membatasi klaim novelty secara bersyarat serta memutuskan kenaikan `B4` (*clustering*) dan penambahan pembanding *learned contiguous pre-selection* budget-matched (`01`).

### C3. Fitur Akustik Ringan Manual vs Representasi Spektrogram/CNN vs Overhead CPU (`Batch A`, `Batch B`, `Batch D`, `Batch G`)
- `34` Mao (`ev-mao-34-08`) dan `35` Mao (`ev-mao-35-02`) membuktikan `SegCNN` (log-Mel) mengungguli fitur manual IS09 (`SegMLP`, +2,8 pp UA IEMOCAP), memunculkan risiko *cross-backbone ranking mismatch*.
- `45` Burkhardt (`ev-burkhardt-45-04`) menambahkan peringatan baru bahwa pada Emo-DB, energi sinyal tidak andal karena pergerakan mikrofon dan penyesuaian gain perekaman antara *anger* dan *sadness*.
- Sebaliknya `06` Xia (`ev-xia-06-03`), `16` Someki (`ev-someki-16-06`), dan `19` Lech (`ev-lech-19-04`, `38.3%` CPU) memperingatkan bahwa fitur berat menghapus penghematan backbone; `12` Eyben melarang melabeli `MFCC+RMS+ZCR+F0` sebagai GeMAPS.
- **Status resolusi (`PENDING` Pilot Phase 5B)**: Wajib ablasi terukur `feature_ms + selector_ms` vs `backbone_ms` (vektorisasi cepat MFCC/F0/RMS/ZCR vs `eGeMAPS` vs micro-CNN log-Mel).

### C4. Integritas Backbone `Emotion2Vec+ Large`: Kontaminasi Hulu `EmoBox`, Frozen vs Fine-Tuned, & Ukuran Checkpoint (`Batch C`, `Batch D`, `Phase 5A`)
- `02` Ma (2024) adalah paper `emotion2vec` **base** (~90M), bukan `Emotion2Vec+ Large` (`ev-ma-02-06`). Audit `checkpoint-audit.md` mengklasifikasikan IEMOCAP, CREMA-D, dan Emo-DB sebagai **`POTENTIAL_OVERLAP`** karena training iteratif ~42.526 jam mencakup ekosistem `EmoBox` (`08`). Evaluasi *zero-shot* dilarang; tetap sah untuk perbandingan efisiensi relatif intra-backbone pada Mode A (`extract_embedding=True` + head per fold) dengan pertimbangan `MSP-IMPROV` (`46`) sebagai korpus eksternal non-EmoBox.
- Diskrepansi parameter README (`~300M`) vs `config.yaml` (`depth: 8 + prenet_depth: 4`) dan kelayakan `Peak RSS <= 4 GB RAM` (`15` SpeechPrune: pruning 80% hanya hemat `2.3%` total RAM) masih **`NOT_RUN`** dan wajib diuji di Phase 5B.

### C5. Strategi Efisiensi Input-Centric (`B5`) vs Model-Centric (`09`, `41`, `42`, `43`) (`Batch C`, `Batch D`)
- `Vesper` (`42`), `Wagner` (`09`), `DistilHuBERT` (`43`), dan `LIGHT-SERNET` (`41`) adalah jalur kompresi bobot yang kuat. `B5` diposisikan sebagai strategi **input-centric ortogonal tanpa melatih ulang bobot backbone frozen**, dan keunggulan wall-clock CPU wajib dibuktikan secara empiris termasuk kebijakan pemanggilan `K` (sekuensial vs batched/concatenated).

### C6. Konsentrasi Massa Attention (`37`) vs Faithfulness & Bias Energi Low-Arousal (`20`, `21`, `38`, `42`, `45`) (`Batch C`, `Batch D`, `Batch F`, `Batch G`)
- `37` Leygue (`ev-leygue-37-06`, `15% -> 80%`) adalah massa softmax pasca-encoder tanpa uji ablasi hard pruning atau runtime. `20` Jain & Wallace dan `21` Liu et al. membuktikan softmax single-polarity dapat melanggar konsistensi polaritas (`30.9%-45.4%`). `38`, `42`, dan `45` (gain bias Emo-DB) mempertegas kerentanan baseline energi `B3` pada kelas *low-arousal* (`sadness`).

### C7. Protokol Inferensi Statistik: Batas 5 Sesi IEMOCAP vs 91 Penutur CREMA-D & Non-Inferiority (`Batch A`, `Batch F`, `Batch G`)
- Pada **IEMOCAP** ($G = 5$ sesi), *exact cluster sign-flip* dua sisi mustahil mencapai $p < 0.05$ ($p_{\min} = 0.0625$); Batch F mengusulkan *per-fold paired bootstrap* + $K_{\text{Bonferroni}}$ (`ev-dror-22-08`), dengan catatan jujur bahwa *per-fold bootstrap* tidak otomatis membuktikan generalisasi antar-penutur.
- Sebaliknya **CREMA-D** (`39`, `ev-cao-39-01`, diaudit fisik `91` penutur / `7.442` WAV) sangat memadai untuk *speaker-clustered paired bootstrap*!
- Penentuan H1 (apakah memakai $\Delta$ + 95% CI + kurva Pareto atau uji *non-inferiority* formal dengan margin pra-test & PDF TOST primer) tetap ditunda ke Phase 4.

### C8. Kelayakan Korpus Indonesia & Kebersihan Data Fisik CREMA-D (`Batch G`, `Phase 5A`)
- **Batch G (`31`, `32`)**: `E-SERAVD` (`31`, tanpa speaker ID, 6 film komersial berisiko hak cipta, formula Recall/F1 rusak) dan `IndoWaveSentiment` (`32`, 300 rekaman 1 kalimat, kebocoran augmentasi sebelum split, taksonomi sentimen) **ditolak sebagai benchmark utama**.
- **Phase 5A (`CREMA-D`)**: Ditemukan `1` berkas all-zero (`1076_MTI_SAD_XX.wav`, `rms = 0.0`) dan `3` pasang duplikat SHA-256 lintas label berbeda -> wajib dikarantina/diaudit secara transparan dalam protokol preprocessing Phase 4.

---

## 2. Status Resolusi Kesalahan Data, Paritas, & Editorial (`ERR-01`–`ERR-06`)

| Kode | Lokasi / Sumber | Jenis Masalah | Status (`2026-12-10`) | Tindak Lanjut Aktual |
| :---: | :--- | :--- | :---: | :--- |
| `ERR-01` | `batch-a-closest-work` (`01`, `04`, `05`) | 14 baris gagal verifikasi verbatim / lintas halaman | **`RESOLVED`** | Seluruh 14 baris diperbaiki dari PDF fisik (`12` re-ekstraksi verbatim + `2` penyempitan klaim `ev-zhao-01-08` tanpa `F1` & `ev-mustaqeem-04-05` tanpa `5531`); lulus dual-engine `53/53` ([batch-a-repair-log.md](../recovery/batch-a-repair-log.md)). |
| `ERR-02` | `01/analysis.md` & `04/analysis.md` vs `batch-a` | Ketidakcocokan paritas (`2` artikel) + SHA-256 salah di `completion-report.md` | **`RESOLVED`** | Paritas 1-ke-1 diselaraskan (`+4` baris: `ev-zhao-01-12/13`, `ev-mustaqeem-04-10/11`), `0` selisih paritas lintas 46 artikel; 5 SHA-256 di `batch-a/completion-report.md` dikoreksi ke hash disk aktual. |
| `ERR-03` | `batch-e-theory/critical-findings.md` baris 19 | Salah nomor ID artikel pada rujukan silang | **`RESOLVED`** | Dikoreksi di `batch-e-theory/critical-findings.md` (`MSMF-MIL` = `L07`, `Zhang 2026` = `L43`, `Mao` = `34/35/36`, bukan `22/15/05/06/17`). |
| `ERR-04` | Katalog & metadata ID `17` | Penulis ketiga (*Avinash Kumar Sharma*) tertinggal | **`RESOLVED`** | Disinkronkan pada `articles/proposal/article-list.md`, `research/literature-leads.md`, `research/pdf-acquisition-report.md`, dan `17-shinde-2024-adaptive-quantization/metadata.md` tanpa rename PDF permanen. |
| `ERR-05` | PDF sumber `25` (Dar & Delhibabu 2024) | Kesalahan taksonomi dataset di paper sumber (`SEVERE`) | **`DOCUMENTED_GUARD`** | Paper sumber tidak diubah; batasan sitasi ditegakkan di `25/analysis.md` dan `research-gap.md` (dilarang menyitasi `25` untuk taksonomi korpus; gunakan paper primer `39, 44, 45, 46`). |
| `ERR-06` | PDF sumber `28`, `29`, `31`, `32`, `36`, `37` | Artefak/inkonsistensi internal paper sumber | **`DOCUMENTED_GUARD`** | Dicatat pada `metadata.md`/`analysis.md` masing-masing (`28` double typo, `29` `"only X%"`, `31` formula Recall/F1 & akurasi 90%/86%/73%, `32` leakage augmentasi, `36` Table V `96.67` vs `95.61`, `37` HAL `+1` & Table 1 vs 2) tanpa mengubah teks asli paper. |
