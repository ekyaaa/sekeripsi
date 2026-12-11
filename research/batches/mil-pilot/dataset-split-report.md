# Phase 6A Dataset & Locked Split Report (Development-Only)

- **Split Seed (Terkunci, identik Phase 5B `workload_builder.py`)**: `20261211`
- **Manifest SHA-256 (`split-lock.json` canonical rows)**: `c07435ddc81bc7e0b3c54bf80c5e178dc031444f406094552d44afdd3ce0bec3`
- **Split Manifest CSV SHA-256 (`split-manifest.csv`)**: `283bf1c5ec80f754e82aadaa98a712b66813d9f79f2f19d53f512c354d23070e`
- **Exclusion Manifest SHA-256 (`crema-d-exclusion-manifest.csv`)**: `7a0f844e0988433a4dcb29974fcbd18949915fe183a11212f4c62c3268e8f5dc`

---

## 1. Ringkasan Korpus, Split Dev/Holdout, dan Bukti Disjointness

| Korpus | Total File | Excluded | Dev Utterances | Holdout Utterances (Terkunci) | Dev Speakers | Holdout Speakers (Terkunci) | Speaker Intersection | Kelas Native |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **CREMA-D** | `7,442` | `7` | **`4,491`** | `2,944` | **`55`** (folds 0,1,2) | `36` (folds 3,4) | **`0`** | `6` (`ANG, DIS, FEA, HAP, NEU, SAD`) |
| **Emo-DB** | `535` | `0` | **`429`** | `106` | **`8`** | `2` | **`0`** | `7` (`ANG, BOR, DIS, FEA, HAP, NEU, SAD`) |

- **Mekanisme Kunci Holdout**: `dataio.index_cremad` dan `dataio.index_emodb` hanya melakukan `stat()` (ukuran byte) pada berkas holdout dan **tidak pernah membuka isi WAV holdout**. Pemanggilan `dataio.load_audio()` pada record `holdout` atau `excluded` melempar `HoldoutAccessError` (diuji otomatis pada `tests/test_split_guard.py` dengan menaruh byte rusak di folder holdout sintetis).
- **Verifikasi Paritas Split Phase 5B**: `tests/test_split_guard.py::test_equivalence_with_phase5b_workload_builder` membuktikan penugasan penutur dev/holdout dan nomor fold identik dengan `workload_builder.build_real_dev_workload`.
- **Audit Duplikat Internal Dev**: `0` grup duplikat SHA-256 internal di dev CREMA-D (`4,491` file) dan `0` di dev Emo-DB (`429` file). Pada CREMA-D, 7 berkas yang dikecualikan adalah 1 berkas silent all-zero (`1076_MTI_SAD_XX.wav`) dan 3 pasangan duplikat lintas-label pada penutur yang sama (`1006`, `1013`, `1017`). Tidak ada duplikat lintas split dev/holdout menurut manifest audit fisik Phase 5A.
- **Catatan Upstream Potential Overlap**: Holdout terkunci **tidak** disebut test independen mutlak terhadap backbone pre-trained karena status `POTENTIAL_OVERLAP` EmoBox/Emo-262 tetap berlaku meskipun head baru dan split penutur disjoint digunakan.

---

## 2. Provenance & Audit Label CREMA-D

### 2.1 Audit Mirror HF vs Distribusi Resmi GitHub (`CheyneyComputerScience/CREMA-D`)

- Jumlah berkas WAV: `7,442` pada mirror HF `myleslinder/crema-d` vs `7,442` Git LFS pointer pada `CheyneyComputerScience/CREMA-D/AudioWAV`.
- **Exact SHA-256 match pada seluruh berkas dev**: **`4,491 / 4,491` (`100%`)** cocok bit-identik dengan LFS OID resmi.
- **Exact file size match pada seluruh korpus**: **`7,442 / 7,442` (`100%`)**.
- **Satu alias nama berkas**: mirror menamai `1040_ITH_SAD_X.wav` (termasuk holdout fold 3), sedangkan repo resmi menamai `1040_ITH_SAD_XX.wav` (ukuran identik `87,598` byte; isi holdout tidak dibuka).
- Status provenance: **`OFFICIAL_EQUIVALENT_ON_DEV_BY_SHA256_AND_ALL_BY_SIZE`**.

### 2.2 Audit Label Intended vs Perceived (CREMA-D Dev, `n = 4,491`)

Kebijakan default **`PROPOSED`**: menggunakan label **intended** (kode nama berkas, 6 kelas native) tanpa mencampur label persepsi kerumunan dari `processedResults/summaryTable.csv`. Sebagai audit transparansi terhadap data dev:
- Kesepakatan `intended` vs `VoiceVote` (audio-only crowd majority): **`2,038 / 4,491` (`45.4%`)**.
- Kesepakatan `intended` vs `FaceVote` (visual-only): `3,086 / 4,491` (`68.7%`).
- Kesepakatan `intended` vs `MultiModalVote` (audio-visual): `3,365 / 4,491` (`74.9%`).
- Implikasi: akurasi/Macro-F1 audio-only pada label *intended* CREMA-D secara alami dibatasi oleh ambiguitas akustik kalimat yang diperankan; jika eksperimen label *perceived* diinginkan di Phase 7, harus didefinisikan sebagai evaluasi terpisah sebelum run.

---

## 3. Distribusi Kelas & Support Outer/Inner Fold (Development Only)

### 3.1 CREMA-D Development (`n = 4,491`, 3 Outer Speaker Folds)

| Outer Fold | Test Speakers | Test Utts | Outer Train Utts | Inner Val Speakers / Utts | ANG | DIS | FEA | HAP | NEU | SAD | Missing Classes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cremad_f0` | `19` | `1,550` | `2,941` | `7` / `574` | `265` | `264` | `265` | `265` | `227` | `264` | `0` |
| `cremad_f1` | `18` | `1,474` | `3,017` | `7` / `573` | `252` | `252` | `252` | `251` | `215` | `252` | `0` |
| `cremad_f2` | `18` | `1,467` | `3,024` | `7` / `570` | `250` | `251` | `250` | `251` | `214` | `251` | `0` |
| **Total Dev** | **`55`** | **`4,491`** | — | — | **`767`** | **`767`** | **`767`** | **`767`** | **`656`** | **`767`** | **`0`** |

*(Catatan: penugasan fold mempertahankan urutan deterministik `index % 5` Phase 5B tanpa re-stratifikasi gender diam-diam; ukuran fold seimbang 19/18/18 penutur.)*

### 3.2 Emo-DB Development (`n = 429`, LOSO pada 8 Dev Speakers)

| Outer Fold (Speaker) | Test Utts | Outer Train Utts | Inner Val Spk / Utts | ANG | BOR | DIS | FEA | HAP | NEU | SAD | Missing Classes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `emodb_loso_03` | `49` | `380` | `2` / `130` | `14` | `5` | `1` | `4` | `7` | `11` | `7` | `0` |
| `emodb_loso_08` | `58` | `371` | `2` / `105` | `12` | `10` | **`0`** | `6` | `11` | `10` | `9` | **`DIS`** |
| `emodb_loso_09` | `43` | `386` | `2` / `105` | `13` | `4` | `8` | `1` | `4` | `9` | `4` | `0` |
| `emodb_loso_10` | `38` | `391` | `2` / `98` | `10` | `8` | `1` | `8` | `4` | `4` | `3` | `0` |
| `emodb_loso_11` | `55` | `374` | `2` / `107` | `11` | `8` | `2` | `10` | `8` | `9` | `7` | `0` |
| `emodb_loso_13` | `61` | `368` | `2` / `81` | `12` | `10` | `8` | `7` | `10` | `9` | `5` | `0` |
| `emodb_loso_14` | `69` | `360` | `2` / `101` | `16` | `8` | `8` | `12` | `8` | `7` | `10` | `0` |
| `emodb_loso_15` | `56` | `373` | `2` / `81` | `13` | `9` | `5` | `8` | `6` | `11` | `4` | `0` |
| **Total Dev** | **`429`** | — | — | **`101`** | **`62`** | **`33`** | **`56`** | **`58`** | **`70`** | **`49`** | **`0` (pooled)** |

- **Penanganan Kelas Tanpa Support**: Fold `emodb_loso_08` memiliki `0` sampel `DIS` (`DIS` juga bersupport `1` pada `03` dan `10`). Untuk metrik per-fold, Macro-F1/UAR hanya merata-ratakan kelas bersupport `> 0`; agregat utama korpus dihitung dari **pooled development OOF confusion matrix** di mana ketujuh kelas memiliki support `33..101`.

---

## 4. Catatan Akses Paralel IEMOCAP & MSP-IMPROV (Untuk Pengguna)

Pilot tidak menunggu korpus berlisensi terbatas. Namun untuk menguji stratum durasi panjang (`> 3 s`, rata-rata IEMOCAP `~4.5 s`), pengguna dapat mengajukan akses akademik secara mandiri:
1. **IEMOCAP** (`sail.usc.edu/iemocap/iemocap_release.htm`): ajukan formulir lisensi akademik USC SAIL memakai email institusi Polinema (`5` sesi / `10` aktor -> leave-one-session-out).
2. **MSP-IMPROV** (`ecs.utdallas.edu/research/researchlabs/msp-lab/MSP-Improv.html`): ajukan EULA akademik UT Dallas MSP Lab (`6` sesi / `12` aktor -> leave-one-session-out).
*(Agent tidak mengajukan formulir akademik otomatis atas nama pengguna.)*
