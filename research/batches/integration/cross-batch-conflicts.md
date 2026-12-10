# Cross-Batch Scientific Conflicts, Editorial Errors & Unresolved Tensions (Phase 3H)

Dokumen ini mencatat seluruh konflik ilmiah lintas batch (`batch-a` sampai `batch-f`), ketidaksesuaian metadata/fakta yang ditemukan pada audit independen, serta pertentangan desain yang **belum** diselesaikan dan wajib diputuskan pada Phase 4 (setelah Batch G, `audit/dataset`, dan perbaikan 14 baris `PENDING` Batch A selesai).

---

## 1. Konflik Ilmiah & Metodologis Lintas Batch

### C1. Durasi Chunk Default (`3.0 s` `PROPOSED`) vs Bukti Empiris SER (`Batch A`, `Batch B`, `Batch D`)
- **Batch A (`05` Lin & Busso 2023, `ev-lin-05-09`, `ev-lin-05-10`)**: Memperbesar jendela chunk $w_c$ ke `1.5-2.0 s` menurunkan performa valence karena mencampur transisi emosi dalam satu chunk dan menyusutkan jumlah kandidat; penulis menyarankan $w_c = 1.0\text{ s}$.
- **Batch D (`41` LIGHT-SERNET, `ev-aftab-41-04`)**: Pemotongan buta audio IEMOCAP ke `3 s` menurunkan UA/WA/F1 sebesar `3.69-4.78 pp` dibanding `7 s`.
- **Batch B (`34`–`36` Mao, `ev-mao-34-07`, `ev-mao-36-09`)**: Memakai mikro-segmen `335 ms`, tetapi `36` membuktikan *hop* terlalu rapat (`10 ms`) menciptakan homogenitas ekstrem antar-segmen yang merugikan generalisasi pada korpus kecil.
- **Status resolusi (`PENDING` `audit/dataset`)**: Durasi chunk (`1.0 s / 1.5 s / 2.0 s / 3.0 s`) dan *overlap* (`0%` vs `50%`) **tidak boleh dikunci** sebelum `audit/dataset` mengukur distribusi durasi aktual serta persentase bag satu-instance ($N = 1$) pada IEMOCAP, CREMA-D, dan Emo-DB.

### C2. Klaim Kebaruan Pra-Backbone vs Pembanding Terdekat (`Batch A`, `Batch B`, `Batch D`)
- **Kontra-bukti langsung**:
  - `01` Zhao et al. (2026, Batch A, `ev-zhao-01-01`, `ev-zhao-01-03`) sudah melakukan *learned pre-selection* ringan (`MFCC` + conv `0.568M`) sebelum backbone SER dengan supervisi utterance (tetapi hanya **1 rentang kontigu**, joint-trained CNN kecil, random 5-fold CV non-SI, dan benchmark GPU RTX 5080).
  - `04` Mustaqeem et al. (2020, Batch A, `ev-mustaqeem-04-06`, `ev-mustaqeem-04-07`) sudah memilih **beberapa segmen non-kontigu** sebelum backbone (`ResNet101` + BiLSTM) via RBF K-means (tetapi *unsupervised*, tanpa budget $K$ terkontrol, tanpa benchmark CPU).
  - `33` SEAEI-MIL (Batch A, `ev-li-33-04`) adalah MIL **pasca-encoder** `WavLM` yang justru menggandakan FLOPs dan memangkas throughput CPU (`11.95 -> 6.25 samples/s`).
  - `14` MelTrim (Batch D, `ev-wang-14-04`) adalah pruning data *training* pada GPU, bukan seleksi segmen inferensi.
- **Konflik terbuka (`BLOCKED` parsial)**: Tiga P0 ber-paywall (`L07` MSMF-MIL, `L43` Zhang 2026, `L28` Gil-Pita 2025) belum diaudit full-text, dan `13` baris bukti kunci pada `01` dan `04` diturunkan ke `PENDING` karena parafrase Batch A. Selain itu, Batch A menyarankan menaikkan `B4` (*clustering*) ke pembanding inti dan menambahkan pembanding *learned contiguous pre-selection* budget-matched (keputusan ditunda ke Phase 4).

### C3. Fitur Akustik Ringan Manual vs Representasi Spektrogram/CNN vs Overhead CPU (`Batch A`, `Batch B`, `Batch D`)
- **Batch B (`34` Mao 2019 `ev-mao-34-08`, `35` Mao 2020 `ev-mao-35-02`)**: `SegCNN` (log-Mel) konsisten mengungguli fitur manual IS09 (`SegMLP`, +2,8 pp UA IEMOCAP), menimbulkan risiko bahwa fitur manual terlalu lemah untuk menghasilkan ranking yang baik bagi `Emotion2Vec+ Large` (*cross-backbone ranking mismatch*).
- **Batch A & D (`06` Xia `ev-xia-06-03`, `12` Eyben, `16` Someki `ev-someki-16-06`, `19` Lech `ev-lech-19-04`)**: Fitur berat (6.902 fungsional openSMILE; ekstraktor konteks pretrained ECAPA/BEATs; STFT+RGB = 38,3% CPU) dapat **menghapus seluruh penghematan waktu backbone**! Di sisi lain `12` Eyben melarang melabeli `MFCC+RMS+ZCR+F0` sebagai GeMAPS.
- **Status resolusi (`PENDING` Pilot)**: Wajib lakukan ablasi pilot terukur `feature_ms + selector_ms` vs `backbone_ms` untuk membandingkan vektorisasi cepat `MFCC/F0/RMS/ZCR` vs `eGeMAPS (88)` vs micro-CNN log-Mel ringan.

### C4. Integritas Backbone `Emotion2Vec+ Large`: Kontaminasi Hulu `EmoBox`, Frozen vs Fine-Tuned, & Ukuran Checkpoint (`Batch C`, `Batch D`)
- **Kontaminasi hulu (`Batch C`, `ev-ma-02-08`, `ev-ma-08-01`, `ev-ma-08-05` + audit HF `6c303ba9`)**: `Ma et al. (2024)` (`02`) adalah paper `emotion2vec` **base** (~90M), bukan `Emotion2Vec+ Large`. Model `emotion2vec+` dilatih iteratif memakai data `EmoBox` (mencakup IEMOCAP/Emo-DB/CREMA-D), sehingga evaluasi *zero-shot* pada head 9-kelas bawaan berisiko kontaminasi hulu dan test set *cross-corpus* EmoBox (`240` sampel/korpus) dilarang dipakai.
- **Frozen vs Fine-Tuning (`09` Wagner `ev-wagner-09-04`, `10` Pepino `ev-pepino-10-05`, `42` Chen `ev-chen-42-08`)**: Membekukan lapisan SSL umum atau memakai lapisan terakhir saja dapat menurunkan performa tajam (`-10.2%` WA WavLM Base), sehingga pilot wajib menguji *last-layer* vs *weighted-layer sum* pada `Emotion2Vec+ Large` (Mode A: frozen embedding `1024`-dim + head linear/MLP terlatih per fold) dan mengisolasi efek `F.layer_norm` per-chunk (`B1`) vs full-utterance (`B0`).
- **Diskrepansi parameter & RAM (`Batch C` vs `Batch D`)**: README HF menyebut `~300M` parameter, sedangkan `config.yaml` menyebut `depth: 8 + prenet_depth: 4`; sementara `15` SpeechPrune (`ev-lin-15-04`) membuktikan pruning 80% token hanya memangkas Total RAM `2.3%`. Apakah `Emotion2Vec+ Large` berjalan tanpa OOM di `2 vCPU / 4 GB RAM` belum diverifikasi empiris.

### C5. Strategi Efisiensi Input-Centric (`B5`) vs Model-Centric (`09`, `41`, `42`, `43`) (`Batch C`, `Batch D`)
- `Vesper` (`42`, `-48.1%` param, `-41.9%` FLOPs), `Wagner` (`09`, pangkas 50% layer), `DistilHuBERT` (`43`, `23.5M`, `1.73x` speedup CPU), dan `LIGHT-SERNET` (`41`, `0.88 MB`) menunjukkan jalur kompresi model yang kuat.
- **Resolusi posisi sementara**: Seleksi segmen pra-backbone harus diposisikan sebagai strategi **input-centric ortogonal tanpa melatih ulang bobot backbone**, bukan diklaim sebagai satu-satunya atau selalu lebih cepat daripada kompresi model (harus dibuktikan pada *wall-clock CPU latency* aktual).

### C6. Konsentrasi Massa Attention (`37`) vs Faithfulness & Bias Energi Low-Arousal (`20`, `21`, `38`, `42`) (`Batch C`, `Batch D`, `Batch F`)
- `37` Leygue (2025) menyimpulkan `15%` frame menangkap `80%` emotion cues dari massa bobot softmax pasca-encoder (`ev-leygue-37-06`) tanpa uji ablasi *hard pruning* dan tanpa measured runtime.
- `20` Jain & Wallace (`ev-jain-20-01`, `ev-jain-20-05`) dan `21` Liu et al. (`ev-liu-21-01`, `ev-liu-21-05`) membuktikan bobot softmax berpolaritas tunggal bisa melanggar konsistensi polaritas (`30.9%-45.4%`, termasuk efek supresi $\Delta C < 0$).
- `42` Chen (`ev-chen-42-02`) dan `38` Lee & Lee (`ev-lee-38-04`) membuktikan kelas *low-arousal* (`sadness`) berpusat di energi rendah `(0.2, 0.5]`, sehingga baseline energi `B3` rawan bias dan `B5` wajib diaudit dengan `UAR`, per-class recall, `Sufficiency`, `Comprehensiveness`, korelasi *signed LOO* (`B6`), serta *Polarity Violation Ratio*.

### C7. Protokol Inferensi Statistik: Clustered Bootstrap vs Batas 5 Sesi IEMOCAP & Non-Inferiority (`Batch A`, `Batch F`)
- `research/statistical-analysis.md` menyebut *clustered paired bootstrap / permutation*, tetapi Batch F (`22`, `23`, `40`) membuktikan bahwa pada **IEMOCAP 5-fold LOSO** ($G = 5$ klaster sesi), *exact cluster sign-flip* dua sisi mustahil mencapai $p < 0.05$ ($p_{\min} = 2/32 = 0.0625$) dan *session-cluster bootstrap* terlalu diskrit (126 multiset).
- Batch A (`33` SEAEI-MIL) menyinggung Friedman-Nemenyi lintas fold, sedangkan Batch F (`statistical-protocol-proposal.md`) merekomendasikan pemisahan berdasarkan $G$: **per-fold paired bootstrap + $K_{\text{Bonferroni}}$** (`ev-dror-22-08`) untuk IEMOCAP ($G = 5$), dan **speaker-clustered paired bootstrap** untuk CREMA-D ($G = 91$).
- **Gap referensi statistik**: Belum ada PDF lokal untuk teori *non-inferiority* / TOST maupun *clustered bootstrap* formal; penentuan apakah H1 memakai *effect size + 95% CI + kurva Pareto* saja atau *non-inferiority* formal ditunda ke Phase 4 sebelum melihat *test set*.

---

## 2. Konflik Data, Paritas, & Kesalahan Editorial/Metadata yang Ditemukan di Audit 3H

| Kode | Lokasi / Sumber | Jenis Masalah | Rincian Faktual | Tindakan Integrator / Rekomendasi |
| :---: | :--- | :--- | :--- | :--- |
| `ERR-01` | `batch-a-closest-work/evidence-candidates.md` (`01`, `04`, `05`) | **14 baris gagal verifikasi verbatim** | `6` baris pada `01` (`ev-zhao-01-02,04,05,06,08,09`) dan `7` baris pada `04` (`ev-mustaqeem-04-01..05,08,09`) diparafrase atau selisih ejaan (`AdapPre-Selection` di PDF p. 5); `ev-lin-05-07` melintasi PDF p. 8-9. | Diturunkan ke **`PENDING`** di `research/synthesis/evidence-matrix.md` (tidak diubah diam-diam). Wajib diekstrak ulang verbatim dari PDF asli sebelum Phase 4/sitasi. |
| `ERR-02` | `01/analysis.md` & `04/analysis.md` vs `batch-a/evidence-candidates.md` | **Ketidakcocokan paritas (`2` artikel)** | `01/analysis.md` memuat `ev-zhao-01-12` dan `ev-zhao-01-13` yang tidak masuk ke `batch-a/evidence-candidates.md`; `ev-mustaqeem-04-09` ada di `batch-a/evidence-candidates.md` tetapi absen di `04/analysis.md`. | Dicatat sebagai mismatch Batch A; diselaraskan saat revisi Batch A sebelum Phase 4. |
| `ERR-03` | `batch-e-theory/critical-findings.md` baris 19 | **Salah nomor ID artikel pada rujukan silang** | Menulis `Li MSMF-MIL ID 22`, `Zhang ID 15`, dan `Mao 05/06/17`, padahal ID permanen katalog adalah `22` = Dror, `15` = SpeechPrune, `05` = Lin & Busso, `06` = Xia, `17` = Shinde; Mao adalah `34/35/36`, sedangkan `MSMF-MIL` (`L07`) dan `Zhang 2026` (`L43`) adalah P0 paywalled tanpa ID PDF. | Jangan menyalin nomor ID dari catatan naratif `batch-e`; selalu rujuk ID permanen di `articles/proposal/article-list.md`. |
| `ERR-04` | `articles/proposal/article-list.md` entri `17` | **Penulis ketiga tertinggal di katalog** | Tertulis `Shinde & Jain (2024)` padahal PDF fisik mencantumkan 3 penulis: **Shinde, Jain & Sharma (2024)** (*Avinash Kumar Sharma*). | Flagged oleh Batch D; direkomendasikan diperbaiki pada `article-list.md` & `pdf-acquisition-report.md` saat sinkronisasi katalog (Phase 4). |
| `ERR-05` | PDF sumber `25` (Dar & Delhibabu 2024) | **Kesalahan taksonomi dataset di paper sumber (`SEVERE`)** | Salah mengklasifikasikan `IEMOCAP` & `MSP-IMPROV` sebagai "Natural" dan mencampur *LDC Emotional Prosody* dengan *Emo-DB Berlin*. | Batasi sitasi `25` hanya pada definisi umum SER dan kebutuhan model ringan; **dilarang** menyitasi `25` untuk taksonomi/deskripsi korpus. |
| `ERR-06` | PDF sumber `28`, `29`, `36`, `37` | **Artefak/inkonsistensi internal paper sumber** | `28` p. 3: double-layer typo `"marked as positive as positive"`; `29` pp. 25-26: placeholder `"only X%"`; `36` Table V: `96.67` vs `95.61` di Tables II-IV + preprint *Deep Self-Learning* vs TASLP *Iterative Self-Learning*; `37`: Table 1 `0.32` vs Table 2 `0.3293` + HAL cover offset `+1`. | Seluruhnya telah terdokumentasi di `metadata.md`/`analysis.md` masing-masing agar tidak terjadi kesalahan kutip angka/halaman di proposal. |
