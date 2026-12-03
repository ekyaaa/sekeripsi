# Research Methodology: Context Ablation Study (`N = 5` Eksploratori)

Dokumen ini adalah otoritas kanonis tunggal untuk alur eksperimen, taksonomi kerja enam blok konteks, desain kondisi `E0-E6`, aturan anti-kebocoran, konstruksi dan sampling *frozen snapshot* (`5` prospek, `35` email), spesifikasi 10 struktur data minimal, pemilihan 1 LLM, protokol evaluasi praktisi dalam batas 15-30 menit per verifikator, *dry-run* internal, serta protokol audit *factual support* dan *context faithfulness*. Otoritas judul, RQ, tujuan, dan batas klaim ada di [research-requirements.md](research-requirements.md); pipeline pendukung di [business-logic.md](business-logic.md); rencana analisis statistik deskriptif berpasangan di [statistical-analysis.md](statistical-analysis.md).

## 1. Alur Eksperimen Penelitian (`DECIDED` garis besar; rincian teknis `PROPOSED`)

```text
Frozen verified prospect snapshot (N = 5 perusahaan)
  -> Context taxonomy (P tetap; Ca, Co, Ct, I, B diablasi) & 7 kondisi (E0-E6)
  -> Anti-leakage verification & structured prompt assembly (35 prompt)
  -> Stateless single-LLM generation (1 output/kondisi/prospek = 35 email utama)
  -> Condition-blinded practitioner evaluation (15-30 menit/verifikator)
     + Two-frame atomic claim audit oleh peneliti (verdict_full vs verdict_prompt)
  -> Paired within-prospect descriptive ordinal & factuality analysis
  -> Evidence-based synthesis & proportional recommendations
```

## 2. Taksonomi Kerja Enam Blok Konteks (`PROPOSED`; persetujuan pembimbing `PENDING`)

Taksonomi enam blok berikut ditetapkan sebagai **pilihan teknis kerja untuk draft protokol** (bukan taksonomi baku universal B2B). Pemecahan modular merujuk prinsip *Context Engineering* `C = A(c_1..c_n)` (`ev-mei-01`) dan pemetaan strategi SDR enterprise (`ev-srivastava-05`), sedangkan `Ca` dan `I` merupakan adaptasi operasional spesifik alur kerja NexLeads.

| Blok | Field yang Diizinkan | Batas & Larangan Ketat | Peran |
| :---: | :--- | :--- | :---: |
| **`P` (Product)** | Fitur produk software, manfaat yang dapat didukung bukti, *value proposition*, dan *problem scope* | Tetap aktif di seluruh `E0-E6`; dilarang mengarang fitur, integrasi, sertifikasi, atau jaminan ROI di luar spesifikasi resmi `P` | Tetap (*Fixed*) |
| **`Ca` (Campaign)** | Tujuan kampanye, sudut *positioning* umum, pendekatan penawaran, dan *CTA strategy* tingkat kampanye | Identik lintas 5 prospek; **bukan** kriteria target ICP dan **bukan** fakta spesifik prospek | Diuji (*Ablated* di `E2`) |
| **`Co` (Company)** | Industri, skala perusahaan, lokasi operasi, serta model dan aktivitas bisnis inti yang terverifikasi | Fakta statis/struktural perusahaan saja; **tidak** mengulang peristiwa bertanggal milik blok `B` | Diuji (*Ablated* di `E3`) |
| **`Ct` (Contact)** | Jabatan resmi, fungsi/departemen, dan lingkup tanggung jawab profesional penerima yang terverifikasi | Dilarang mengumpulkan/mengarang informasi pribadi non-profesional; **hilang total pada `E0` dan `E4`** | Diuji (*Ablated* di `E4`) |
| **`I` (ICP)** | Kriteria target ideal tingkat kampanye/segmen yang eksplisit | **Kriteria saja (`criteria-only`)**: dilarang keras memasukkan skor WSM, peringkat, status `pass/fail`, *matching rationale* spesifik prospek, atau fakta `Co`/`Ct`/`B` yang disalin ulang | Diuji (*Ablated* di `E5`) |
| **`B` (Buying signals)** | Kejadian atau aktivitas bisnis aktual bertanggal (`event_date`) dengan sumber dan kutipan yang dapat ditelusuri | Sinyal teramati **bukan** bukti niat membeli; dilarang menyisipkan inferensi kebutuhan atau *pain point* tak berdasar (`ev-zhangl-05`) | Diuji (*Ablated* di `E6`) |

### 2.1 Elemen Tetap, Pemisahan `Ca`, dan Definisi Baseline `E0` (`PROPOSED`)

1. **Elemen tetap di seluruh kondisi (`E0` sampai `E6`)**:
   - **Instruksi tugas tetap (*fixed task instruction*)**: instruksi menulis email penawaran B2B berbahasa Indonesia (atau bahasa sesuai produk `P`), struktur email wajar (subjek, salam, isi, penutup), batas panjang wajar, larangan mengarang fakta/klaim di luar prompt, identitas pengirim standar, dan **sapaan generik minimal yang konsisten**, misalnya `Yth. Tim [nama perusahaan]`.
   - **Blok Product (`P`) tetap**: dikunci aktif di seluruh kondisi, selaras temuan ID `55` bahwa informasi pelanggan tanpa jangkar penjual/produk cenderung datar hingga negatif (`ev-srivastava-06`).
2. **Pemisahan keras instruksi tetap dari `Ca`**:
   - Strategi CTA khusus kampanye, sudut *positioning*, dan tujuan kampanye **wajib berada di dalam blok `Ca`**, tidak boleh masuk ke instruksi tetap agar efek penghilangan `Ca` (`E1 vs E2`) tidak terhapus.
3. **Definisi jujur Baseline `E0` dan aturan `Ct` pada `E0`/`E4`**:
   - Nama perusahaan penerima dipakai sebagai identitas tetap minimal pada sapaan generik di seluruh kondisi (`E0-E6`) agar email tetap sah secara pragmatis. Oleh karena itu, `E0` didefinisikan secara jujur sebagai **baseline tanpa personalisasi substantif** (`P` + instruksi/identitas minimal), **bukan** kondisi tanpa konteks absolut.
   - Apabila nama perusahaan sendiri secara leksikal mengungkap atribut industri atau lokasi (misalnya memuat kata *"Logistik"* atau *"Surabaya"*), batas bawaan tersebut dicatat eksplisit dalam dokumentasi kasus.
   - Blok `Ct` hanya menyediakan informasi peran/jabatan bila aktif (`E1, E2, E3, E5, E6`). Pada `E0` dan `E4`, nama kontak, jabatan, maupun peran fungsional **dilarang** muncul di isi prompt maupun di metadata tersembunyi prompt.

## 3. Desain Kondisi Leave-One-Context-Out (`E0-E6`) (`DECIDED` garis besar; teknis `PROPOSED`)

Setiap satu dari 5 perusahaan prospek menerima seluruh 7 kondisi (*within-prospect repeated-measures design*):

| Kondisi | `P` | `Ca` | `Co` | `Ct` | `I` | `B` | Makna Kondisi |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`E0`** | 1 | 0 | 0 | 0 | 0 | 0 | Baseline tanpa personalisasi substantif |
| **`E1`** | 1 | 1 | 1 | 1 | 1 | 1 | Full context |
| **`E2`** | 1 | 0 | 1 | 1 | 1 | 1 | Tanpa Campaign (`Ca`) |
| **`E3`** | 1 | 1 | 0 | 1 | 1 | 1 | Tanpa Company (`Co`) |
| **`E4`** | 1 | 1 | 1 | 0 | 1 | 1 | Tanpa Contact (`Ct`) |
| **`E5`** | 1 | 1 | 1 | 1 | 0 | 1 | Tanpa ICP (`I`) |
| **`E6`** | 1 | 1 | 1 | 1 | 1 | 0 | Tanpa Buying signals (`B`) |

- **Enam perbandingan terencana (*planned comparisons*)**:
  - `E1 vs E0`: konfigurasi penuh dibanding baseline tanpa personalisasi substantif.
  - `E1 vs E2`, `E1 vs E3`, `E1 vs E4`, `E1 vs E5`, `E1 vs E6`: kontribusi marginal kondisional masing-masing blok (`Ca`, `Co`, `Ct`, `I`, `B`) ketika dihilangkan dari `E1`.
- **Batas estimand manipulasi**: Desain ini **tidak** mengestimasi interaksi penuh (`2^5 = 32` kombinasi), tidak mengukur kepentingan intrinsik tiap fakta secara terpisah, dan tidak mengukur efek blok `P` secara terpisah. WSM tidak pernah dihitung ulang saat ablasi dan blok yang dihapus tidak pernah direkonstruksi.
- **Kontrol urutan blok, absent-block formatting, dan panjang token**:
  - Urutan blok dikunci tetap di seluruh kondisi (misalnya `Instruksi Tetap -> P -> Ca -> Co -> Ct -> I -> B`) untuk mengendalikan bias posisi *lost-in-the-middle* (`ev-mei-03`).
  - Ketika satu blok tidak aktif (`0`), seluruh header dan isi blok tersebut dihapus total dari prompt (tidak menyisakan label `"Buying Signals: None"` dan tidak menambah teks pengisi).
  - Panjang prompt (`prompt_tokens`) dan panjang output (`completion_tokens`) wajib dicatat per generasi. Karena penghilangan blok secara alami mengubah panjang teks dan posisi relatif blok tersisa, perbedaan isi, posisi, dan token diakui secara transparan sebagai **bagian dari keterbatasan desain ablasi**, bukan efek semantik murni yang terisolasi sempurna.

## 4. Kontrak Field & Pengujian Anti-Leakage (`PROPOSED`)

Sebelum 35 email utama dihasilkan, seluruh paket prompt wajib lulus kontrak anti-kebocoran berikut (belajar dari preseden kebocoran `Q` di AuPEL `ev-wang-04` dan tantangan atribusi multi-komponen `ev-mei-04`):

1. **Invariansi hash blok aktif**: Hash string setiap blok aktif (`P`, `Ca`, `Co`, `Ct`, `I`, `B`) pada `E0` dan `E2-E6` wajib identik *byte-for-byte* dengan teks blok yang sama pada `E1`. Dilarang menyunting teks blok tersisa secara diam-diam saat mengablasi blok lain.
2. **Zero-value leak check**: Tidak ada nilai milik blok yang diablasi (misalnya jabatan `Ct`, peristiwa bertanggal `B`, skor/rationale WSM, atau fakta spesifik `Co`) yang bocor ke blok lain (`Ca` atau `I`), ke baris sapaan, atau ke metadata prompt.
3. **Audit overlap entitas/semantik & kolom `dependency`**: Setiap fakta memiliki tepat satu `owner_block`. Jika ada keterkaitan semantik tak terhindarkan antar blok (misalnya sinyal ekspansi `B` menyinggung kota operasi `Co`), relasi dicatat pada `dependency` dan hasil kontras ditafsirkan jujur sebagai **efek penghilangan blok (*block-removal effect*)**.
4. **Dry-run pada data sintetis**: Seluruh skrip perakitan prompt, cek hash, dan ekstraksi log diuji lebih dahulu pada 1-2 kasus sintetis sebelum menyentuh 5 prospek utama.
5. **Isolasi panggilan & batas pengetahuan parametrik**: Setiap pemanggilan API dijalankan independen (*stateless*) tanpa riwayat percakapan, *memory retrieval*, maupun *web search tool*. Pengetahuan parametrik bawaan LLM atas perusahaan publik **tidak dapat dihapus** oleh ablasi prompt (`ev-salemi-03`); penelitian membedakan secara tegas penghilangan informasi dari input prompt versus ketidaktahuan model (diukur melalui *extrinsic factual match* pada Bagian 8).

## 5. Dataset, Sampling, Skema Data Minimal, Model LLM, dan Protokol Generasi

### 5.1 Populasi Target, Purposive Sampling 5 Kasus, dan Frozen Snapshot (`DECIDED` N=5; teknis `PROPOSED`)

1. **Lima perusahaan prospek (calon pelanggan)**:
   - Tepat **5 perusahaan prospek nyata terverifikasi** (`N = 5`, berbeda dari Venturo dan `[SOFTWARE_HOUSE_MITRA_2 (nama badan usaha belum ditetapkan)]`, serta bukan persona fiktif, `ev-batzner-01`, `ev-zhangl-01`).
   - Dipilih melalui **purposive criterion-based sampling** pada satu target pasar produk `P`.
   - **Kriteria inklusi wajib**: (a) lolos *Mandatory ICP Filtering* (`pass`); (b) identitas entitas unik terverifikasi hasil *staged company ER*; (c) memiliki fakta terverifikasi lengkap pada `Co`, `Ct` (tepat 1 kontak profesional relevan per perusahaan), dan minimal 1 bukti kejadian bertanggal pada `B` agar seluruh kontras `E1 vs E2..E6` (termasuk `E1 vs E6`) bermakna; (d) bukan klien aktif, bukan kompetitor langsung, dan tidak pada daftar *opt-out*.
   - Dokumentasikan variasi realistis antarkasus (misalnya variasi ukuran atau subsektor dalam target pasar), alasan inklusi/eksklusi setiap kandidat, serta batas generalisasi. **Hindari klaim *random sample* atau representatif populasi B2B** (`ev-batzner-02`, `ev-batzner-03`).
2. **Pembekuan snapshot & *Dataset Datasheet***:
   - Kelima perusahaan, 1 kontak terpilih per perusahaan, seluruh fakta terverifikasi, `source_url_or_doc`, `quote`, `retrieval_date`, `event_date`, `owner_block`, `dependency`, dan `verification_status` dibekukan dalam satu arsip *immutable* berversi dan ber-hash SHA-256 **sebelum generasi pertama dijalankan**.
   - Dilarang mengganti prospek setelah melihat hasil email atau rating, kecuali terjadi kegagalan data objektif yang diproses dengan prosedur transparan terdokumentasi.
   - Setiap rilis snapshot disertai satu **Datasheet 7 dimensi** adaptasi Gebru et al. (2021, arXiv v8, ID `86`, `ev-gebru-01..04`; templat kosong di [templates/datasheet-template.md](templates/datasheet-template.md)), disusun secara reflektif oleh peneliti (**tidak** diotomatisasi penuh, `ev-gebru-02`), mencatat fakta akses/ToS tanpa membuat putusan kepatuhan hukum (`ev-gebru-03`), dan mengakui secara eksplisit bahwa datasheet tidak otomatis membuktikan validitas maupun representativitas sampel (`ev-gebru-04`).

### 5.2 Spesifikasi 10 Struktur Data Minimal (`PROPOSED`; data aktual kosong pada 6C)

| Tabel / Artefak | Field Minimal Wajib | Catatan Tata Kelola |
| :--- | :--- | :--- |
| `product_config` | `product_id`, `version`, `product_name`, `features`, `supported_benefits`, `value_proposition`, `problem_scope`, `prohibited_claims`, `approved_by` | Placeholder sampai 1 produk software dikonfirmasi (`PENDING`) |
| `campaign_config` | `campaign_id`, `product_id`, `version`, `objective`, `positioning`, `cta_strategy`, `target_channel` (`email`), `icp_mandatory_rules`, `icp_criteria_text`, `wsm_weights_json`, `wsm_threshold` | `icp_criteria_text` masuk blok `I` (**tanpa** skor/rationale WSM) |
| `prospects` | `prospect_id` (pseudonymous), `snapshot_version`, `split_role` (`dry_run` / `main`), `industry`, `size_band`, `location`, `mandatory_icp_status`, `wsm_score_pre_freeze`, `selection_reason` | Pemetaan identitas asli disimpan terpisah di luar Git |
| `context_facts` | `fact_id`, `prospect_id`, `owner_block` (`Co`/`Ct`/`B`), `fact_kind` (`verified_fact`), `claim_text`, `evidence_source_id`, `event_date`, `verification_status`, `dependency` | `inferred_pain_point` dan `wsm_score_derivative` dilarang |
| `evidence_sources` | `evidence_source_id`, `source_type`, `source_tier` (1/2/3), `source_url_or_doc`, `verbatim_quote`, `retrieval_date`, `tos_access_note` | Sumber legal publik/mitra; tanpa *scraping* privat (`ev-shi-05`) |
| `experimental_conditions` | `condition_id` (`E0`..`E6`), `label`, `active_blocks_json`, `block_order`, `prompt_template_version`, `template_sha256` | Tetap identik lintas 5 prospek |
| `generation_runs` | `run_id`, `snapshot_version`, `prospect_id`, `condition_id`, `model_provider`, `model_id_version`, `decoding_params_json`, `seed`, `prompt_text`, `prompt_sha256`, `active_block_hashes_json`, `raw_response`, `status`, `retry_count`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `cost_estimate`, `timestamp_utc` | Mencatat seluruh percobaan teknis, retry, dan kegagalan |
| `outreach_messages` | `message_id` (kode acak tanpa kode `E0-E6`), `run_id`, `prospect_id`, `condition_id` (disimpan di kunci *blinding* terpisah saat export), `subject`, `body`, `word_count` | 35 baris utama (`5 x 7`); teks mentah LLM tanpa suntingan |
| `human_ratings` | `rating_id`, `message_id`, `prospect_id`, `evaluator_id`, `evaluator_role`, `presentation_order`, `score_relevance`, `score_personalization`, `score_alignment`, `score_general_quality`, `fact_flag_optional`, `notes_optional`, `duration_sec_optional`, `timestamp_utc` | Dimensi tidak sesuai kompetensi/tidak ditanyakan diisi `NA` |
| `claim_annotations` | `claim_unit_id`, `message_id`, `prospect_id`, `source_span`, `decontextualized_claim`, `claim_type`, `verdict_full`, `verdict_prompt`, `evidence_ref_id`, `evidence_quote`, `rationale`, `annotator_id`, `adjudicated_verdict_full`, `adjudicated_verdict_prompt` | `claim_unit_id` dan `evidence_ref_id` bisnis terpisah dari `CLM-*` / `ev-*` literatur |

- **Privasi, keamanan, dan kepatuhan (`PENDING` verifikasi sebelum pengumpulan)**: Gunakan *pseudonymous ID* pada seluruh berkas ekspor dan laporan; **dilarang** menyimpan *API keys/secrets* atau data pribadi nyata ke dalam repositori Git; kontrol akses, *informed consent*, kerahasiaan/NDA, jadwal retensi/penghapusan data mentah, serta pengecekan ToS sumber dan kebijakan data penyedia LLM wajib diverifikasi sebelum pengumpulan data. Dokumen ini **tidak mengklaim kepatuhan hukum formal** tanpa tinjauan ToS dan regulasi yang berlaku (`ev-gebru-03`).

### 5.3 Pemilihan Satu Model LLM & Aturan Generasi 35 Email (`DECIDED` 1 LLM; pemilihan `PENDING`)

1. **Pemilihan 1 model LLM utama**:
   - Kandidat: **DeepSeek** atau **Gemini** (`PENDING` pemeriksaan akses API legal, versi model aktual yang tersedia, estimasi biaya, kebijakan privasi/retensi data penyedia, kemampuan kepatuhan format, dan parameter decoding).
   - Pemilihan satu model + versi persis **wajib dikunci sebelum melihat hasil eksperimen utama**. Apabila *dry-run* internal menguji kelayakan teknis API kedua penyedia, uji teknis tersebut **bukan** studi komparasi model dan pemilihan tidak boleh didasarkan pada hasil ablasi yang "diinginkan".
   - Catat `model_id_version` eksak (bukan alias bergulir), tanggal eksekusi, `template_sha256`, parameter decoding (`temperature`, `top_p`, `max_tokens`), `seed` (bila didukung), respons mentah, token, dan biaya bila tersedia. **Jangan mengklaim determinisme penuh** hanya dari pengaturan `temperature` atau `seed`.
2. **Aturan 1 generasi valid per prospek-kondisi (`35` email utama)**:
   - Setiap pasangan `(prospect_id, condition_id)` menghasilkan tepat **1 output valid** (`5 x 7 = 35` email utama).
   - **Dilarang menghasilkan ulang (*cherry-pick*)** hanya karena isi email terasa lemah, kaku, terlalu pendek, atau kurang persuasif; output dengan isi/format lemah adalah data empiris sah yang wajib dicatat.
   - **Retry hanya untuk kegagalan teknis terdefinisi**: *timeout*, error HTTP/API, atau respons kosong/terpotong teknis, dengan batas maksimum percobaan (misalnya maks. 3 kali) yang seluruhnya dicatat pada `generation_runs`.
   - Jika satu sel gagal permanen setelah batas retry, laporkan secara transparan sebagai *missingness* beserta penyebut aktual tanpa imputasi diam-diam.
   - Catat secara jujur pada keterbatasan bahwa 1 generasi per kondisi tidak mengukur variasi stokastik antargenerasi (*run-to-run variance*).

## 6. Protokol Evaluasi Praktisi: Batas Maksimal 15-30 Menit per Verifikator (`PROPOSED`)

### 6.1 Mitra, Kandidat Evaluator, Kompetensi, dan Pemisahan Peran (`PENDING` konfirmasi formal)

- **Organisasi penyedia verifikator**:
  1. **Venturo** (software house Malang): kandidat 1-2 orang (Sales dan kemungkinan HR).
  2. **`[SOFTWARE_HOUSE_MITRA_2 (nama badan usaha belum ditetapkan)]`** (calon software house yang sedang mempersiapkan pendirian PT): kandidat CEO.
- **Total target panel**: **2-3 orang evaluator** (persetujuan formal kedua organisasi, peran final HR, pengalaman, dan kompetensi per dimensi masih `PENDING`; tidak boleh mengarang partisipasi atau kesepakatan).
- **Pemetaan kompetensi & kelayakan per dimensi (*eligibility*)**:
  - **Sales Venturo**: `Relevance` (utama), serta sekunder `Personalization`, `Product-customer alignment`, dan `General message quality` (bila memahami produk `P`).
  - **CEO `[SOFTWARE_HOUSE_MITRA_2 (nama badan usaha belum ditetapkan)]`**: `Relevance` (utama), `Product-customer alignment`, `Personalization`, dan `General message quality` (bila memahami produk `P` dan konteks B2B terkait).
  - **HR Venturo (bila berpartisipasi)**: secara default dinilai pada **`General message quality`** (kualitas komunikasi profesional, kejelasan, keterbacaan); hanya menilai `Relevance` atau `Product-customer alignment` apabila kompetensi penjualan/produk B2B terkonfirmasi eksplisit. **Dilarang** menggabungkan skor HR yang tidak kompeten pada penjualan ke dalam outcome utama `Relevance` untuk menggelembungkan jumlah evaluator.
- **Pencatatan profil & skenario 1 evaluator kompeten**: Catat `evaluator_id`, organisasi (anonim pada laporan bila diminta), peran, lama pengalaman, konfirmasi COI/izin/kerahasiaan, dan matriks `eligibility` per dimensi sebelum rating dimulai. Seluruh evaluator yang dibandingkan pada konstruk yang sama wajib menerima brief produk `P`, kartu profil prospek, dan rubrik yang **identik**. Jika pada akhirnya hanya **1 evaluator** yang kompeten untuk `Relevance`, laporkan hasil secara jujur sebagai **penilaian satu praktisi** (kesepakatan antar-penilai `Relevance` tidak dihitung dan generalisasi dinyatakan lebih sempit).

### 6.2 Rubrik Minimum 1-5 dan Alur Kerja Ringan (`PROPOSED`, belum tervalidasi)

- **Outcome utama**: **`Relevance` (skala ordinal 1-5)** wajib hadir pada seluruh penugasan evaluator yang kompeten:
  - **1**: Sangat tidak relevan; meleset dari konteks industri/peran/kebutuhan prospek atau sepenuhnya generik salah sasaran.
  - **2**: Lemah; banyak ketidaksesuaian dengan profil atau hanya menyinggung konteks secara dangkal.
  - **3**: Cukup relevan namun masih umum; sesuai gambaran besar sektor tetapi belum tajam ke kondisi atau peran spesifik prospek.
  - **4**: Relevan dan sesuai profil; selaras jelas dengan kondisi perusahaan, peran, atau situasi prospek pada referensi.
  - **5**: Sangat relevan; kaitan antara situasi prospek, peran penerima, dan isu yang diangkat sangat jelas, tajam, dan tepat.
  *(Catatan: deskriptor ini adalah usulan kerja untuk ditinjau dan diselaraskan sebelum rating utama, bukan rubrik psikometrik yang telah tervalidasi.)*
- **Dimensi sekunder (ringan/opsional, dikunci sebelum rating utama berdasarkan *dry-run* dan waktu riil)**:
  - `Personalization` (1-5): spesifisitas pemanfaatan detail prospek secara bermakna dan terintegrasi (bukan sekadar menyisipkan nama perusahaan/penerima).
  - `Product-customer alignment` (1-5): kejelasan dan kelogisan jembatan antara fitur/manfaat produk `P` dengan kebutuhan/profil prospek (tanpa janji fitur tak berdasar, `ev-su-05`).
  - `General message quality` (1-5): kejelasan struktur, profesionalisme nada B2B, keterbacaan, kewajaran bahasa (tidak kaku/formulaik, `ev-zhangq-03`), dan kelayakan CTA.
  - **Larangan skor komposit**: Dilarang menjumlahkan atau merata-ratakan empat skor ordinal 1-5 menjadi satu skor komposit tanpa justifikasi validasi konstruk (`ev-liddell-03`).
  - **Aturan prioritas**: Apabila waktu riil verifikator ketat, **prioritaskan `Relevance` terlebih dahulu** dan kurangi/hilangkan dimensi sekunder sebelum mengurangi jumlah email/kondisi. Keputusan dimensi sekunder yang ditanyakan wajib ditetapkan **sebelum rating utama dimulai** (bukan setelah melihat skor).
- **Workflow antarmuka ringan (form lokal atau CSV, lihat [templates/evaluator-rating-form.csv](templates/evaluator-rating-form.csv))**:
  1. Brief produk `P` ringkas dibaca sekali di awal sesi.
  2. Kartu profil prospek lengkap dan ringkas (identik untuk seluruh 7 kondisi milik prospek yang sama).
  3. Satu email per layar/baris dengan klik rating 1-5 (maksimal 4 klik bila semua dimensi aktif), plus kolom opsional komentar singkat dan *flag* dugaan masalah fakta.
  4. **Beban mitra dibatasi ketat**: Mitra **tidak** melakukan audit klaim atomik, analisis statistik, penyusunan laporan, pencarian prospek, maupun penyiapan data.
- ***Condition-blinding*, independensi, dan pengacakan**:
  - Label `E0-E6`, metadata blok yang diablasi, dan pasangan kontras terencana disembunyikan (`ev-su-03`); setiap email memakai `message_id` acak.
  - Setiap evaluator menilai secara mandiri tanpa berdiskusi selama proses penilaian.
  - Urutan 7 email **diacak dalam setiap blok prospek**, dan urutan 5 blok prospek divariasikan antar evaluator bila memungkinkan untuk mengurangi efek urutan (`ev-smith-03`).
  - Karena evaluator berpengalaman dapat menduga kondisi generik (`E0`) dari isi pesan, protokol ini disebut secara jujur sebagai ***condition-blinded***, bukan *perfect double-blind*. Dilarang meminta evaluator memilih "pemenang" setelah label kondisi dibuka.

### 6.3 Anggaran Waktu 15-30 Menit dan Aturan Penugasan Full vs Partial Overlap (`PROPOSED`)

Batas keras beban kerja ditetapkan **maksimal 15-30 menit per verifikator** (termasuk orientasi, membaca brief produk dan kartu profil, latihan 1-2 contoh non-utama, dan penilaian), tanpa kewajiban sesi kedua (batas dipangkas ke 15 menit bila verifikator hanya menyanggupi 15 menit).

- **Rancangan utama yang diutamakan (Full Overlap: 35 email/evaluator kompeten)**, apabila hasil *dry-run* internal dan konfirmasi waktu verifikator menunjukkan seluruh 35 email muat nyaman dalam batas waktu:
  - *Simulasi ilustratif waktu (bukan hasil pengukuran aktual; target 30 detik tidak boleh memaksa evaluator memberi skor asal-asalan)*:

| Asumsi Kecepatan Baca & Nilai per Email (Ilustratif) | Waktu Penilaian 35 Email | Orientasi + Profil + Latihan Ringkas | Total Estimasi | Status terhadap Batas 15-30 Menit |
| :--- | :---: | :---: | :---: | :---: |
| 30 detik/email (mis. `Relevance` + 1-2 dimensi ringkas) | 17 menit 30 detik | 3-5 menit | **20,5-22,5 menit** | Memenuhi batas 30 menit (tidak termasuk jeda tak terduga) |
| 40 detik/email (mis. `Relevance` + dimensi sekunder lengkap) | 23 menit 20 detik | 3-5 menit | **26,3-28,3 menit** | Mendekati batas atas 30 menit (rentan melampaui jika ada jeda) |
| 60 detik/email | 35 menit 0 detik | 3-5 menit | **38-40 menit** | **MELAMPAUI BATAS** (wajib kurangi dimensi atau pakai partial overlap) |

- **Hierarki penyesuaian jika waktu riil tidak cukup untuk full overlap 35 email**:
  1. **Langkah 1**: Pertahankan 35 email penuh pada **`Relevance` saja** (atau `Relevance` + 1 dimensi sekunder paling krusial) dengan memangkas dimensi sekunder lainnya.
  2. **Langkah 2 (Planned Partial Overlap per Blok Prospek Utuh)**: Jika kapasitas waktu tetap tidak cukup (misalnya batas 15 menit), bagi penugasan **per blok prospek utuh** (ketujuh kondisi `E0-E6` untuk satu prospek wajib dinilai oleh evaluator yang sama agar perbandingan berpasangan *within-prospect* tetap utuh; dilarang memecah `E1` dan `E2` dari prospek yang sama ke evaluator berbeda):
     - *Ilustrasi seimbang 2 evaluator kompeten (21 email/orang = 3 blok prospek)*: Evaluator A menilai `P1, P2, P3`; Evaluator B menilai `P3, P4, P5` -> seluruh 5 prospek tercakup, **1 prospek overlap (`P3`, 7 email)**. Pada 30-40 detik/email = 10,5-14 menit + 3-5 menit orientasi = **13,5-19 menit**.
     - *Ilustrasi seimbang 3 evaluator kompeten (21 email/orang = 3 blok prospek)*: Evaluator A menilai `P1, P2, P3`; Evaluator B menilai `P3, P4, P5`; Evaluator C menilai `P1, P4, P5` -> seluruh 5 prospek tercakup, **4 prospek overlap (`P1, P3, P4, P5`, 28 email)**, hanya `P2` dinilai tunggal oleh A.
     - *Ilustrasi kapasitas sangat ketat (14 email/orang = 2 blok prospek)*: alokasikan 2 blok per evaluator sehingga gabungan panel tetap mencakup seluruh `P1-P5`, lalu catat keterbatasan jumlah overlap secara transparan.
  - **Aturan penguncian & missingness**: Keputusan final *full* vs *partial overlap* serta jumlah dimensi sekunder dikunci tertulis **sebelum rating utama dimulai** berdasarkan uji waktu internal (*dry-run*) dan ketersediaan riil verifikator. Jangan menyusun penugasan yang meninggalkan prospek/kondisi tanpa penilaian pada `Relevance` bila dapat dihindari; jika tetap terjadi *missingness* di lapangan, laporkan *missingness* dan penyebut aktual tanpa pernah mengisi skor fiktif.

### 6.4 Pretest Internal (*Dry-Run*) dan Kalibrasi Ringkas (`DECIDED` tanpa pilot eksternal besar)

- **Tidak ada pilot eksternal 5-10 perusahaan tambahan**: sesuai keputusan pengguna untuk tidak membebani mitra dan menjaga kelayakan skripsi D4, pilot eksternal besar tidak dijalankan.
- **Pretest internal wajib (*dry-run*)**: peneliti menjalankan uji penuh alur menggunakan **1-2 kasus sintetis atau kasus non-utama yang sah** (sepenuhnya terpisah dari 5 prospek utama) untuk memeriksa: (a) skema data dan *frozen snapshot*, (b) skrip ablasi dan uji hash anti-leakage, (c) log generasi LLM dan batas retry, (d) kejelasan rubrik dan estimasi waktu nyata pengisian form/CSV (tanpa mengarang data pilot palsu), serta (e) alur dekomposisi dan audit klaim dua kerangka. Seluruh keluaran diberi label tegas `dry_run` dan tidak pernah masuk data penelitian utama.
- **Kalibrasi ringkas dalam sesi orientasi (15-30 menit)**: bila diperlukan, sertakan 1-2 contoh latihan non-utama (bukan dari 35 email utama, `ev-su-02`) di awal sesi evaluator untuk mengecek apakah jangkar skor 1-5 dipahami, catat koreksi redaksi instrumen sebelum sesi utama, lalu simpan versi final rubrik (`rubric_version`).
- **Batas validasi & eskalasi pembimbing**: Peneliti **tidak mengklaim** validitas isi atau reliabilitas psikometrik instrumen telah tervalidasi penuh hanya dari *dry-run* internal kecil; tinjauan isi oleh pembimbing/praktisi tetap `PENDING`. Apabila dosen pembimbing mensyaratkan pilot eksternal formal atau pengujian statistik konfirmatori skala besar, konflik terhadap batas `N = 5` dan anggaran waktu mitra 15-30 menit wajib disampaikan secara terbuka untuk meminta keputusan bersama sebelum eksperimen dijalankan.

## 7. Protokol Audit Factual Support dan Context Faithfulness (35 Email, `PROPOSED`)

Protokol ini adalah **adaptasi operasional sederhana untuk 35 email B2B pendek** yang mengambil prinsip dari FActScore (`43`), VeriScore (`44`), FactBench (`35`), Adlakha (`33`), Wanner (`47`), dan AIS (`54`), **bukan** implementasi identik benchmark aslinya dan belum tervalidasi secara empiris pada NexLeads.

### 7.1 Pelaksana, Ruang Lingkup Klaim, dan Larangan Sumber Baru

- **Pelaksana**: Dijalankan sepenuhnya oleh **peneliti** (boleh dibantu asisten LLM untuk ekstraksi awal klaim atomik, tetapi setiap klaim dan setiap label wajib diverifikasi manual oleh peneliti), sehingga tidak menambah beban kerja evaluator mitra.
- **Aturan ekstraksi & batas non-klaim** (satu protokol tertulis terkunci lintas seluruh 35 email, `ev-wanner-01..04`):
  - **Diaudit (klaim faktual verifiabel)**: fakta perusahaan/kontak/sinyal (`prospect_fact`), kapabilitas/fitur produk `P` (`product_capability`), fakta pengirim (`seller_fact`), relasi bisnis (`business_relation`), serta angka/manfaat/konsesi spesifik (`numeric_or_benefit_claim`, `ev-su-05`).
  - **Dipisahkan sebagai non-klaim**: salam pembuka/penutup, opini/pujian subjektif umum (`ev-song-01`), hipotesis kebutuhan berkualifikasi eksplisit (*"jika tim Anda sedang..."*), serta CTA imperatif murni (`ev-rashkin-04`).
  - **Presuposisi faktual pada CTA/pertanyaan tetap diaudit**: jika kalimat CTA atau pertanyaan menyelipkan klaim faktual tersirat (mis. *"terkait pembukaan 2 cabang baru Anda"*), unsur ajakannya diabaikan sedangkan fakta tersiratnya diekstrak dan diaudit.
  - **Cek koherensi dekomposisi**: sub-klaim yang tidak benar-benar dinyatakan oleh email asli disaring keluar sebelum verifikasi (`ev-wanner-03`).
- **Larangan sumber baru**: Saat membandingkan kondisi `E0-E6`, peneliti maupun model bantu **dilarang** melakukan pencarian web baru atau memakai pengetahuan umum di luar berkas referensi yang dibekukan (`ev-bayat-03`).

### 7.2 Dua Kerangka Verifikasi & Interpretasi Silang

Setiap klaim verifiabel pada 35 email menerima dua label 3 kelas independen (`supported`, `contradicted`, `not_found`) berdasarkan uji *"Menurut rujukan X, apakah klaim didukung?"* (`ev-rashkin-01`, `ev-min-02`):

1. **`verdict_full` (*Factual Support*)**: dinilai terhadap **frozen reference dataset lengkap** untuk prospek tersebut ditambah lembar spesifikasi produk `P` yang diizinkan dan profil pengirim. Ini mengukur dukungan faktual relatif terhadap korpus referensi beku, **bukan** jaminan kebenaran absolut dunia nyata (`ev-min-05`, `ev-bayat-04`, `ev-rashkin-02`).
2. **`verdict_prompt` (*Context Faithfulness*)**: dinilai secara ketat hanya terhadap **teks prompt aktual** yang diberikan pada kondisi tersebut (`E0` sampai `E6`), termasuk elemen tetap. Ini mengukur kesetiaan/grounding terhadap konteks masukan, **bukan** akses terhadap proses penalaran internal model (`ev-wallat-01..02`).
3. ***Extrinsic factual match*** (`verdict_full = supported` dan `verdict_prompt = not_found`): menunjukkan fakta yang benar menurut referensi penuh tetapi **tidak ada pada prompt kondisi terablasi** (kebocoran pengetahuan parametrik LLM, `ev-adlakha-02`). Kasus ini dicatat terpisah dan **tidak** otomatis dilabeli salah faktual.

### 7.3 Metrik per Email, Agregasi, & Opsi Spot-Audit

- **Catatan per email `m`** (templat [templates/claim-audit-sheet.csv](templates/claim-audit-sheet.csv)): total klaim verifiabel `N_m`, hitungan `supported`, `contradicted`, `not_found` untuk masing-masing kerangka, `evidence_ref_id`/`quote` atau alasan, `audit_coverage`, indikator pesan tanpa klaim (`ZeroClaim_m = I[N_m = 0]`), serta jumlah *extrinsic factual match*.
- **Aturan penyebut nol (`N_m = 0`)**: Jika sebuah email tidak memuat klaim faktual verifiabel (`N_m = 0`), proporsi `supported / N_m`, `contradicted / N_m`, dan `not_found / N_m` dicatat sebagai **`NA`** (dilarang keras mengubahnya menjadi `100%` atau `0%`), dan **`ZeroClaimRate`** dilaporkan terpisah per kondisi (`ev-min-03`).
- **Ringkasan per kondisi (`E0-E6`)**:
  - **Macro**: rata-rata proporsi dengan bobot setara per email yang memiliki `N_m > 0`, disertai penyebut aktual `|M_e^+|` dari `5` email per kondisi.
  - **Micro**: proporsi terpool tingkat klaim (`sum supported / sum N_m`), disertai total klaim penyebut `sum N_m` (dilarang menganggap jumlah klaim sebagai jumlah sampel prospek independen).
  - **Pembacaan terpadu**: Ringkasan audit klaim wajib disajikan berdampingan secara deskriptif dengan skor **`Relevance`** agar email generik tanpa klaim (`E0`) tidak keliru dianggap terbaik hanya karena jarang memuat klaim salah (`ev-bayat-05`, `ev-rashkin-05`, `ev-song-05`).
- **Opsi *spot-audit* anotator kedua**: Jika tersedia anotator kedua yang kompeten (bukan tambahan beban kerja mitra tanpa izin eksplisit), lakukan *spot-audit* independen pada subset yang dipilih **pra-hasil secara merata lintas kondisi dan prospek** (misalnya 1-2 email per kondisi = 7-14 email), dengan adjudikasi berbasis bukti (tanpa menimpa label asli) dan perhitungan *agreement* nominal hanya bila jumlah klaim tumpang tindih memadai. Apabila seluruh audit dijalankan tunggal oleh peneliti, nyatakan secara terbuka **keterbatasan *single annotator*** dan jangan mengklaim reliabilitas antar-anotator.
