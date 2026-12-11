# Batch A Critical Findings: Counter-Evidence, Risks & Open Decisions

Dokumen ini merangkum kontra-bukti terhadap klaim kebaruan awal, risiko metodologis yang terungkap dari telaah full-text **8 P0 lokal (`01`, `04`, `33`, `05`, `06`, plus incremental `47`, `48`, `49`)**, serta pemisahan tegas antara **item yang dapat diperbaiki di desain eksperimen** dan **blocker yang membutuhkan tindakan eksternal/pengguna**.

---

## 1. Kontra-Bukti Utama terhadap Asumsi Awal Penelitian

1. **Klaim "fitur ringan sebelum backbone" sudah ada (`01` Zhao et al., 2026 — `ev-zhao-01-01`, `ev-zhao-01-03`)**:
   - `AdaPre-Selection` sudah menggunakan MFCC 60-dim + modul konvolusi ringan (`0.568 M` param) untuk memilih segmen sebelum backbone SER dengan supervisi utterance-level saja.
   - *Pembeda arsitektural yang terverifikasi*: `01` hanya memotong **1 rentang kontigu**, dilatih *end-to-end* bersama CNN kecil (`0.89-13.29 M` param, bukan frozen SSL ~300 M), memakai random 5-fold CV (*non-speaker-independent*), dan hanya mengevaluasi latensi pada tensor MFCC sintetis di GPU RTX 5080 tanpa membandingkan latensi tanpa selector (`ev-zhao-01-07`, `ev-zhao-01-09`).
2. **Klaim "subset non-kontigu sebelum backbone" sudah ada (`04` Mustaqeem et al., 2020 — `ev-mustaqeem-04-02`, `ev-mustaqeem-04-04`)**:
   - RBF K-means clustering memilih beberapa *key-segments* non-kontigu sebelum STFT + `ResNet101` + BiLSTM.
   - *Pembeda arsitektural yang terverifikasi*: `04` bersifat **unsupervised** (tidak memanfaatkan label emosi bag), tidak memiliki kontrol budget fixed-$K$ maupun laporan rasio reduksi segmen, dan hanya melaporkan total waktu training+testing seluruh korpus di GTX 1070 GPU melawan model lain (tanpa ablasi *w/o clustering* dan tanpa benchmark CPU) (`ev-mustaqeem-04-07`, `ev-mustaqeem-04-09`).
3. **Asumsi default chunk `3 detik` ditantang bukti empiris (`05` Lin & Busso, 2023 — `ev-lin-05-09`, `ev-lin-05-10`)**:
   - Lin & Busso menunjukkan bahwa memperbesar jendela chunk $w_c$ ke `1.5-2.0 s` menurunkan akurasi valence karena mencampur transisi emosi dalam satu chunk dan mengurangi jumlah kandidat bagi agregator; mereka menyarankan $w_c = 1.0\text{ s}$. Ditambah lagi, pada korpus SER standar (Emo-DB/CREMA-D/banyak utterance IEMOCAP), chunk `3 s` berisiko menghasilkan terlalu banyak bag dengan hanya `1` chunk (tidak bisa diseleksi).
4. **Chunking tanpa hard pruning dapat memperlambat inferensi CNN/CPU (`05` Lin & Busso Table 4 & `33` SEAEI-MIL Table 3 — `ev-li-33-04`)**:
   - Pada `05`, `CNN GatedVec` justru lebih lambat dari `CNN entire` (`3.0` vs `1.9 ms/uttr` di GPU). Pada `33`, `SEAEI-MIL` pasca-`WavLM` menggandakan FLOPs dan memotong throughput CPU dari `11.95` ke `6.25 samples/s`. Ini membuktikan secara empiris bahwa **hanya hard top-K pra-backbone dengan overhead ekstraksi fitur sangat ringan** yang berpotensi menghasilkan penghematan CPU nyata.
5. **Fitur fungsional berat merusak efisiensi CPU (`06` Xia et al., 2020 — `ev-xia-06-03`)**:
   - Ekstraksi `6.902` fungsional openSMILE per segmen terlalu berat untuk pra-seleksi di `2 vCPU / 4 GB RAM`, memperkuat keharusan membatasi fitur selector `B5` ke fitur akustik ringan yang terukur `feature_ms`-nya.
6. **Peringatan hilangnya konteks global saat hanya memakai subset terpilih (`49` Zhang et al., 2026 — `ev-zhang-49-13`)**:
   - Meskipun `49` beroperasi 100% pasca-encoder (`0%` skipped compute), ablasi `beta` (Fig. 6 p. 11) membuktikan bahwa memakai pseudo-bag 3-embedding saja (`beta = 1.0`, membuang konteks `y_ins` seluruh segmen) menghasilkan akurasi **terburuk** dibanding menggabungkan 70% skor seluruh segmen (`beta = 0.3`). Ini memperingatkan risiko penurunan akurasi jika *hard top-K* pada `B5` memakai budget $r$ terlalu kecil.
7. **Klaim sekunder yang terbantahkan / perlu dikualifikasi ketat (`47` & `48`)**:
   - Klaim "top-K 30%" pada `47` (`MSMF-MIL`) adalah **`NOT_SUPPORTED_BY_REVIEWED_FULLTEXT`** (`ev-li-47-03`, `ev-li-47-12`); `47` adalah ensemble 3 cabang penuh (`14.0M` param, paling lambat di Table V, `ev-li-47-11`).
   - Klaim "`~29%` lebih hemat" pada `48` (`Gil-Pita 2025`) adalah estimasi **FLOPs teoretis** (`ev-gilpita-48-06`, `ev-gilpita-48-08`, `ev-gilpita-48-09`) melawan baseline redundan `85%`-overlap `STS` (`13.19` jendela), bukan benchmark CPU dan tetap memproses `~2.76x` durasi `B0`.

---

## 2. Pemisahan Risiko: Dapat Diperbaiki vs Blocker

### A. Item yang Dapat Diperbaiki dalam Desain Eksperimen (`Fixable` — Usulan ke Integrator, Status `PROPOSED`)

| No | Risiko / Temuan | Dasar Evidence | Usulan Perbaikan (`PROPOSED`) |
| :---: | :--- | :--- | :--- |
| 1 | **Pembanding *contiguous learned pre-selection* belum ada di `B0-B6`** | `ev-zhao-01-01`, `ev-zhao-01-03` | Tambahkan pembanding adil **budget-matched *learned contiguous selection*** (mis. jendela kontigu skor tertinggi dari selector fitur ringan yang sama) alih-alih mengklaim replikasi eksak `AdaPre-Selection` (kode tidak tersedia, Eq. 5-6 vs Alg. 1 tidak sinkron, butuh CNN joint-training). |
| 2 | **Baseline clustering (`B4`) saat ini masih berstatus opsional** | `ev-mustaqeem-04-02`, `ev-mustaqeem-04-03` | Naikkan prioritas `B4` (*unsupervised clustering*, budget-matched) menjadi pembanding inti yang sangat disarankan agar pembeda *learned MIL* (`B5`) vs *unsupervised non-contiguous clustering* (`B4`) teruji langsung pada budget setara. |
| 3 | **Durasi chunk `3 detik` berpotensi terlalu panjang** | `ev-lin-05-09`, `ev-lin-05-10`, `ev-zhao-01-10` | Perluas grid RQ3 agar mencakup durasi `< 3 s` (mis. `1.0 s`, `1.5 s`, `2.0 s`, `3.0 s`) dan hindari *dynamic chunking* yang memaksa $C$ tetap pada audio pendek. |
| 4 | **Risiko degradasi kelas *low-arousal* (`sadness`, `neutral`)** | `ev-li-33-06`, `ev-li-33-07`, `ev-xia-06-09` | Kunci pelaporan wajib `UAR`, `Macro F1`, *per-class recall/F1*, dan *confusion matrix* untuk setiap kondisi budget, serta lakukan uji stratifikasi durasi (`short/medium/long` seperti `05` Section 5.4). |
| 5 | **Kebocoran data & statistik tidak berklaster di literatur** | `ev-zhao-01-07`, `ev-xia-06-06`, `ev-li-33-05` | Pertahankan *speaker/session-independent split* sebelum chunking, *train-fold-only z-normalization* (seperti `06`), dan uji nonparametrik berklaster / Friedman-Nemenyi lintas fold (seperti `33`) daripada random 5-fold CV (`01`) atau 15-subset t-test (`05`). |

### B. Blocker Eksplisit (`BLOCKED` — Tidak Dapat Diselesaikan Worker Batch A)

| No | Blocker | Dampak | Tindakan yang Diperlukan |
| :---: | :--- | :--- | :--- |
| `BLK-1` | **3 P0 Paywalled (`L07` MSMF-MIL, `L43` Zhang 2026, `L28` Gil-Pita 2025)** | **`RESOLVED` (`2026-12-10`)**: Ketiga PDF VoR lokal telah di-intake (`47`, `48`, `49`, `LOCAL_ONLY`) dan ditelaah full-text lengkap (`36/36` bukti `VERIFIED`). | Tidak lagi menjadi blocker akses literatur; lihat `research/batches/p0-incremental/novelty-delta.md`. |
| `BLK-2` | **Manifest 02B (`research/parallel-review-assignment.md`)** | **`RESOLVED` (`2026-12-10`)**: Manifest assignment direkonsiliasi lengkap untuk seluruh `49/49` PDF lokal (`1` owner/ID). | Selesai. |
| `BLK-3` | **Status lisensi `LOCAL_ONLY` pada artikel `33`, `47`, `48`, `49`** (Elsevier/IEEE) | PDF `33`, `47`, `48`, `49` sah ditelaah secara lokal tetapi **dilarang** di-push ke repositori GitHub publik atau di-deploy ke GitHub Pages (`47` & `48` sudah sempat ter-push pada `origin/main` `f2fd134`). | Remediasi manual pengguna (backup, untrack/ignore, pembersihan riwayat Git/Pages, dan aktivasi `--public-mode` di CI publik) sebelum publikasi. |

---

## 3. Pertanyaan Terbuka untuk Integrator & Batch Berikutnya

1. **Sinkronisasi Batch B (`03` Ilse, `34-36` Mao) & Batch Efisiensi (`14` MelTrim, `15` SpeechPrune, `16` Someki)**: Apakah `14` MelTrim (2026, mengutip `emotion2vec`) melakukan pemangkasan segmen/data saat *training* saja atau juga saat *inference* pra-backbone? Ini krusial untuk melengkapi stress-test kebaruan.
2. **Keputusan *upstream contamination* `Emotion2Vec+ Large` (dari audit Phase 2)**: Karena `01`, `04`, `33`, `05`, `06` semuanya mengevaluasi pada IEMOCAP/Emo-DB/MSP-IMPROV, bagaimana protokol *classifier head* di atas *frozen embedding* `Emotion2Vec+ Large` (1024-dim) dikunci agar terpisah dari head 9-kelas bawaan yang pernah di-fine-tune pada EmoBox?
3. **Konfirmasi kelayakan durasi IEMOCAP/Emo-DB/CREMA-D (`audit/dataset`)**: Berapa persentase utterance yang memiliki $\ge 2$ chunk pada $w_c \in \{1.0, 1.5, 2.0, 3.0\}\text{ s}$?
