# Research Methodology: Context Ablation Study

Dokumen ini adalah otoritas kanonis untuk alur eksperimen penelitian, taksonomi blok konteks, konfigurasi ablation, kontrol dataset dan generasi, definisi variabel, protokol evaluasi manusia (*human evaluation*), serta protokol audit faktualitas dan *faithfulness*. Rencana pemodelan statistik dan power analysis diatur di [statistical-analysis.md](statistical-analysis.md).

## 1. Alur Eksperimen Penelitian (`DECIDED` secara garis besar; rincian operasional `PROPOSED`)

```text
Verified prospect dataset (frozen snapshot)
  -> Context taxonomy & ablation configuration
  -> Structured prompt assembly
  -> Independent LLM generation per condition
  -> Randomized blinded human evaluation + factuality/faithfulness audit
  -> Statistical analysis
  -> Evidence-based recommendation
```

## 2. Taksonomi Blok Konteks Kerja (`PROPOSED`)

Taksonomi enam blok berikut adalah **taksonomi kerja operasional adaptasi domain B2B (`PROPOSED`)**; tidak diklaim sebagai taksonomi baku yang diturunkan langsung dari satu artikel tertentu. Secara konseptual, pemecahan konteks menjadi blok modular terstruktur selaras dengan formulasi *Context Engineering* `C = A(c_1, ..., c_n)` (`CLM-CTX-02` / `ev-mei-01`) dan pemilahan atribut statis vs aktivitas dinamis pada survei personalisasi LLM (`CLM-CTX-04b` / `ev-zhang-01`), sedangkan dimensi perusahaan (`Co`), persona/jabatan kontak (`Ct`), dan sinyal aktivitas/kejadian (`B`) berkorespondensi dengan kategori strategi personalisasi yang paling sering diamati pada email SDR enterprise nyata (`CLM-TAX-01` / `ev-srivastava-05`). Sementara itu, pemisahan blok `Ca` (Campaign) dan `I` (ICP) merupakan adaptasi operasional spesifik alur kerja NexLeads yang belum diuji secara terpisah pada 6 artikel Batch 1.

| Kode | Blok Konteks | Sifat Data (Raw vs Derived) | Isi Kanonis yang Diizinkan | Peran dalam Eksperimen |
| :---: | :--- | :--- | :--- | :--- |
| `P` | Product | Raw (konfigurasi produk tetap) | Fitur, manfaat, value proposition, dan cakupan masalah bisnis yang ditangani produk | Tetap (Fixed) |
| `Ca` | Campaign | Konfigurasi strategi pengirim | Tujuan kampanye, sudut *positioning* umum, prioritas penawaran tingkat segmen (tanpa menyebut fakta unik prospek tertentu) | Diuji (Ablated) |
| `Co` | Company | Raw (fakta entitas terverifikasi) | Industri, ukuran perusahaan, lokasi/wilayah operasi, model dan aktivitas bisnis inti yang terverifikasi | Diuji (Ablated) |
| `Ct` | Contact | Raw (fakta peran profesional) | Peran/jabatan resmi, fungsi departemen, dan lingkup tanggung jawab profesional penerima yang terverifikasi | Diuji (Ablated) |
| `I` | ICP | Derived / konfigurasi kualifikasi | Kriteria target ICP tingkat kampanye dan/atau *matching rationale* terkontrol (keputusan final skor numerik vs rationale tetap `PENDING`) | Diuji (Ablated) |
| `B` | Buying signals | Raw (bukti kejadian bertanggal) | Bukti peristiwa atau sinyal aktivitas aktual bertanggal (ekspansi, investasi/pendanaan, rekrutmen relevan, peluncuran proyek, atau interaksi tercatat) tanpa inferensi kebutuhan tak berbukti | Diuji (Ablated) |

### 2.1 Elemen Konteks Tetap, Definisi Baseline (`E0`), dan Usulan Aturan Batas Blok (`PROPOSED` / `PENDING` penguncian)

1. **Elemen tetap di seluruh kondisi (`E0` sampai `E6`)**:
   - **Instruksi tugas (*task instruction*) tetap**: kanal (email; `PROPOSED`), bahasa, format pesan utuh, batas panjang, tujuan penulisan, serta instruksi disiplin faktual agar tidak mengarang fakta di luar konteks yang diberikan.
   - **Identitas pengirim minimum**: nama/peran pengirim standar yang identik di seluruh kondisi.
   - **Blok Product (`P`) tetap**: dikunci aktif di semua kondisi. Temuan ablasi pada ID `55` menunjukkan bahwa konteks pelanggan tanpa jangkar informasi penjual dan produk cenderung menghasilkan peningkatan datar hingga negatif (`CLM-CTX-05` / `ev-srivastava-06`); penguncian `P` memastikan seluruh kondisi memiliki dasar proposisi nilai produk yang sama.
2. **Aturan identitas dan sapaan penerima minimum (`PENDING` konfirmasi sebelum pilot)**:
   - Apabila nama perusahaan penerima dipertahankan di seluruh kondisi demi kewajaran sapaan (*addressing*), elemen tersebut harus dideklarasikan secara eksplisit sebagai konteks tetap minimal, dan `E0` disebut sebagai **baseline tanpa personalisasi substantif** (tidak diklaim bebas identitas sama sekali).
   - Pada kondisi tanpa blok Contact (`E4` dan `E0`), **jabatan, peran fungsional, dan tanggung jawab penerima** wajib dihilangkan total; sapaan menggunakan bentuk netral/generik (misalnya sapaan tingkat tim/perusahaan atau nama tanpa jabatan apabila aturan sapaan memakai nama) agar informasi peran tidak bocor kembali melalui baris sapaan.
3. **Aturan batas `Ca` vs `Co` vs `I` vs `B` (`PROPOSED`)**:
   - **Raw vs derived context**: Fakta mentah terverifikasi tentang entitas prospek hanya boleh dimiliki secara kanonis oleh satu blok sumber (`Co` untuk profil statis perusahaan, `Ct` untuk peran kontak, `B` untuk sinyal kejadian bertanggal). Blok turunan (`I`) tidak boleh mengulang verbatim fakta mentah `Co`, `Ct`, atau `B` apabila redundansi tersebut menggugurkan efek penghilangan blok lain.
   - **Campaign (`Ca`)**: hanya berisi arahan strategi penawaran tingkat kampanye yang **identik untuk seluruh prospek dalam satu kampanye** (tidak disisipi detail spesifik perusahaan prospek).
   - **ICP (`I`), skor vs rationale (`PENDING`)**: skor numerik WSM tidak wajib dimasukkan ke prompt; bila `I` memuat *matching rationale* terkontrol, aturan penulisan rationale harus diaudit agar tidak menjadi ringkasan ulang fakta `Co` dan `B`. Alternatif keputusan terbuka (`PENDING`): (a) `I` hanya berisi kriteria ICP terstruktur tingkat kampanye yang relevan dengan segmen prospek, atau (b) `I` berisi kriteria + *matching rationale* ringkas dengan catatan eksplisit batas inferensi sebagai efek penghilangan blok `I`.
   - **Buying signals (`B`)**: hanya memuat bukti kejadian bertanggal yang dapat ditelusuri ke sumber (`source_url_or_doc` dan `quote`), dipisahkan tegas dari atribut statis `Co` (misalnya "perusahaan manufaktur di Jawa Timur" masuk `Co`, sedangkan "membuka 3 lowongan Data Engineer pada Q3 2026" masuk `B`) dan bebas dari spekulasi pain point yang tidak berbukti.
   - **Fakta yang muncul di lebih dari satu blok**: secara default **dilarang** menduplikasi fakta yang sama di dua blok berbeda. Apabila suatu fakta secara struktural terkait lintas blok (misalnya sinyal ekspansi ke wilayah baru yang menyinggung lokasi), tetapkan satu blok pemilik kanonis, catat relasinya pada kolom `dependency`, dan dokumentasikan sebagai potensi tumpang tindih semantik sebelum eksperimen dimulai.

## 3. Desain Kondisi Leave-One-Context-Out (`PROPOSED`)

Desain penelitian menggunakan repeated-measures / within-prospect design: setiap perusahaan prospek menerima seluruh tujuh kondisi (`E0` sampai `E6`).

| Kondisi | Label | `P` | `Ca` | `Co` | `Ct` | `I` | `B` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `E0` | Baseline | 1 | 0 | 0 | 0 | 0 | 0 |
| `E1` | Full context | 1 | 1 | 1 | 1 | 1 | 1 |
| `E2` | No campaign | 1 | 0 | 1 | 1 | 1 | 1 |
| `E3` | No company | 1 | 1 | 0 | 1 | 1 | 1 |
| `E4` | No contact | 1 | 1 | 1 | 0 | 1 | 1 |
| `E5` | No ICP | 1 | 1 | 1 | 1 | 0 | 1 |
| `E6` | No buying signals | 1 | 1 | 1 | 1 | 1 | 0 |

### 3.1 Perbandingan Terencana, Pembedaan Tipe Manipulasi, dan Batas Inferensi Desain
- **Enam perbandingan terencana (*planned contrasts*)**: `E1 vs E0`, `E1 vs E2`, `E1 vs E3`, `E1 vs E4`, `E1 vs E5`, dan `E1 vs E6` (sebagai primary planned contrasts pada outcome `Relevance`, serta digunakan pada secondary analyses sesuai hierarki pengujian di [statistical-analysis.md](statistical-analysis.md)).
- **Pembedaan dari tipe manipulasi konteks lain di literatur**:
  - **Leave-One-Context-Out (NexLeads `E1 vs E2..E6`)**: menghapus satu blok dari konfigurasi penuh `E1` sambil mempertahankan blok lain tetap utuh tanpa diubah.
  - **Add-one-in** (seperti eksperimen laporan riset `+Customer`, `+Seller`, `+Product` pada ID `55`, `ev-srivastava-06`): menambahkan satu jenis informasi ke baseline kosong.
  - **Swap-context** (seperti penukaran `U_t -> U_t'` atau `Q -> Q'` pada ID `78`, `ev-wang-04`): mengganti konteks prospek/pengguna dengan konteks milik entitas lain (menguji disrupsi ketidakcocokan, bukan kontribusi marginal penghilangan blok).
  - **Full factorial** (`2^5 = 32` kombinasi untuk 5 blok): tidak digunakan karena keterbatasan skala evaluasi praktisi manusia; konsekuensinya desain ini **tidak mengestimasi seluruh efek interaksi tingkat tinggi antar kombinasi blok**.
- **Efek produk tidak diestimasi**: karena `P` tetap aktif di seluruh kondisi, penelitian ini tidak mengestimasi efek informasi produk secara terpisah.
- **Interpretasi efek marginal & keterbukaan arah hasil**: efek yang diukur pada `E1 vs E2..E6` adalah **kontribusi marginal** sebuah blok ketika dihilangkan dari konfigurasi penuh (`E1`), bukan kepentingan intrinsik tiap fakta secara terisolasi. Berdasarkan bukti kontra pada literatur bahwa tambahan konteks tertentu dapat bersifat datar atau menurunkan performa akibat distraksi/noise (`ev-srivastava-06`, `ev-kumar-02`, `ev-zhang-03`), desain ini tidak mengasumsikan `E1` wajib unggul atas seluruh kondisi ablated.

## 4. Audit Overlap, Dependency, dan Kebocoran Lintas Blok (`PROPOSED` / `PENDING` finalisasi)

Sebelum eksperimen dijalankan, batas antar blok harus diaudit dan dikunci agar efek manipulasi dapat ditafsirkan secara jujur (sejalan dengan temuan kebocoran lintas konteks pada `ev-wang-04` dan tantangan atribusi multi-komponen pada `ev-mei-04`):

1. **Provenance dan dependency**: catat asal setiap fakta dan ketergantungannya terhadap fakta atau blok lain pada skema snapshot.
2. **Pemisahan raw context vs derived context**: bedakan secara ketat fakta terverifikasi (`Co`, `Ct`, `B`) dari konteks turunan (`I`) dan strategi kampanye (`Ca`).
3. **Penghilangan blok vs penghilangan informasi semantik**: apabila suatu blok dihilangkan (misalnya `Co` dihapus pada `E3`), tetapi blok tersisa (misalnya `I` atau `B`) masih memungkinkan model menginferensi sebagian informasi semantik blok tersebut (seperti industri atau skala perusahaan), hasil kontras wajib diinterpretasikan sebagai **efek penghilangan blok (*block-removal effect*)**, bukan penghapusan total informasi semantik tersebut.
4. **Kebijakan perubahan tunggal (larangan modifikasi diam-diam)**: ketika satu blok diablasi pada `E2..E6`, teks seluruh blok tersisa wajib **identik byte-per-byte** dengan teksnya pada `E1`. Dilarang menulis ulang atau mengedit blok lain secara diam-diam pada kondisi ablated lalu menyebutnya ablasi tunggal.

### 4.1 Contoh Hipotetis Kebocoran Skema Ablasi dan Cara Mengujinya (`PROPOSED`, ilustrasi pra-eksperimen)

> Catatan: Contoh di bawah bersifat **hipotetis** untuk perancangan protokol audit pra-eksperimen (belum ada eksperimen atau data prospek aktual yang dijalankan).

- **Skenario kebocoran hipotetis (pada `E3: No Company` dan `E6: No Buying Signals`)**:
  - Misalkan pada `E1` blok `Co` berisi: *"PT Contoh Medika adalah jaringan klinik kesehatan skala menengah (250 karyawan) di Surabaya."*
  - Blok `B` berisi: *"Membuka 2 cabang baru di Sidoarjo pada Agustus 2026 (sumber: berita lokal)."*
  - Blok `I` (*matching rationale* yang tidak terkontrol) keliru ditulis sebagai: *"Skor ICP 88/100: cocok karena PT Contoh Medika adalah klinik kesehatan menengah di Surabaya yang baru membuka 2 cabang di Sidoarjo dan membutuhkan sistem integrasi data."*
  - **Dampak kebocoran**: Saat `Co` dihilangkan pada `E3` atau `B` dihilangkan pada `E6`, hampir seluruh fakta inti `Co` dan `B` tetap hadir melalui teks `I`. Akibatnya selisih `E1 vs E3` dan `E1 vs E6` akan tertekan mendekati nol bukan karena `Co`/`B` tidak penting, melainkan karena informasinya bocor lewat `I`.
- **Protokol uji deteksi kebocoran pra-eksperimen (`PROPOSED`, dilakukan pada tahap pilot sebelum generasi utama)**:
  1. **Uji invariansi blok tersisa (*byte-identity check*)**: skrip otomatis memverifikasi bahwa setiap blok aktif pada `E2..E6` memiliki hash string identik dengan blok yang sama pada `E1`.
  2. **Audit tumpang tindih entitas & n-gram lintas blok (*cross-block lexical/entity overlap audit*)**: memeriksa secara otomatis dan manual apakah entitas/atribut khas `Co` (industri, kota, ukuran), `Ct` (jabatan), atau `B` (peristiwa bertanggal) muncul kembali di teks `Ca` atau `I`; jika terdeteksi, blok turunan direvisi sebelum snapshot dibekukan atau dicatat secara eksplisit dalam kolom `dependency`.
  3. **Uji rekonstruksi buta pada pilot (*blind block-inference check*)**: pada sampel pilot (5-10 prospek), inspeksi manual memeriksa apakah seorang penilai atau pemeriksa teks dapat menebak isi blok yang dihapus hanya dari blok yang tersisa; tingkat redundansi antar blok dilaporkan secara transparan pada bab metodologi.

## 5. Dataset, Sampling, Provenance, Kontrol Eksperimen, dan Etika (`PROPOSED`)

> **Status (`PROPOSED` / `PENDING`)**: Seluruh spesifikasi populasi, kerangka sampling, skema *frozen snapshot*, adaptasi *Datasheets for Datasets*, aturan *missingness*, dan protokol etika pada bagian ini merupakan rancangan kerja berbasis sintesis literatur (khususnya ID `28`, `36`, `45`, `46`, `49`, `52`, `56`, `55`, `17`, `80`, `83`, `84`, `86`). Belum ada pengumpulan data prospek aktual, *scraping*, maupun pengiriman pesan yang dijalankan; seluruh parameter spesifik mitra wajib dikunci sebelum pembekuan snapshot.

### 5.1 Populasi Target, Kerangka Sampling, Seleksi Prospek, dan Bias Seleksi (`PROPOSED`)

Mengikuti rekomendasi transparansi dataset/persona pada ID `49` (`ev-batzner-01`, `ev-batzner-02`) dan temuan kelemahan evaluasi berbasis data sintetik pada ID `56` (`ev-zhangl-01`), penelitian ini menggunakan **data perusahaan B2B nyata terverifikasi** (bukan persona fiktif) dengan batas populasi dan generalisasi yang dinyatakan eksplisit:

1. **Populasi target (*target population*)**:
   - Perusahaan B2B aktif pada segmen industri dan wilayah operasional yang menjadi target satu produk `P` milik satu mitra industri (`PENDING` konfirmasi identitas mitra, sektor, dan wilayah).
   - Populasi ini bersifat spesifik domain (*occupational/organizational B2B*), bukan "populasi umum" tak terdiferensiasi (`ev-batzner-02`).
2. **Kerangka sampling (*sampling frame*)**:
   - Seluruh perusahaan kandidat yang teridentifikasi melalui tahap *Lead Discovery* multi-sumber legal ([business-logic.md](business-logic.md) Bagian 3) dalam satu **jendela waktu pengumpulan tetap (*snapshot window*)**, telah melalui *entity resolution / deduplication*, serta berstatus `pass` pada *Mandatory ICP Filtering*.
3. **Kriteria inklusi dan eksklusi perusahaan (`PROPOSED`, dikunci bersama mitra pra-freeze)**:
   - **Kriteria inklusi**: (a) lolos *Mandatory ICP Filtering* (`mandatory_status = pass`); (b) identitas perusahaan unik terverifikasi dari minimal satu sumber publik/legal yang sah (`verification_status = verified` untuk atribut inti `Co`); (c) memiliki minimal satu peran kontak pengambil keputusan/pengaruh yang relevan (`Ct`) secara profesional publik; (d) bukan klien aktif, bukan kompetitor langsung, dan tidak berada pada daftar *do-not-contact / opt-out* mitra.
   - **Kriteria eksklusi**: (a) entitas duplikat, cabang/anak usaha dengan profil operasional identik terhadap entitas yang sudah terpilih, atau pasangan *undecided* pascamerger/perubahan nama yang belum direkonsiliasi melalui *staged entity resolution* (`ev-gschwind-02`, `ev-kaufman-02`, [business-logic.md](business-logic.md) Bagian 3); (b) perusahaan dengan informasi inti `Co` berstatus `conflicting` yang tidak terselesaikan; (c) perusahaan yang seluruh bukti utamanya berasal dari sumber yang melanggar ToS atau tidak dapat diaudit.
4. **Jumlah kontak per perusahaan**:
   - Ditetapkan tepat **1 kontak pengambil keputusan/target peran utama per perusahaan** (dipilih berdasarkan kesesuaian peran dengan `Ca` dan keterverifikasian profil profesional publik). Pembatasan `1 kontak = 1 perusahaan` mencegah struktur klaster ganda antar-kontak dalam perusahaan yang sama sehingga `prospect` tetap menjadi unit blok bersih pada model CLMM ([statistical-analysis.md](statistical-analysis.md) Bagian 2).
5. **Penanganan data tidak lengkap (*missingness*) pada blok konteks (`Co`, `Ct`, `I`, `B`)**:
   - Apabila suatu blok (paling sering `B`, *buying signals*, atau detail sekunder `Ct`) kosong pada sebuah prospek, maka kondisi penuh `E1` dan kondisi ablasi blok tersebut (mis. `E6` saat `B` kosong) menjadi **identik** sehingga prospek tersebut tidak memberikan kontras informatif bagi blok yang kosong.
   - **Aturan operasional yang diusulkan (`PROPOSED`, dikunci pra-pilot)**:
     - Untuk **kontras utama ablasi seluruh 5 blok (`E1 vs E2..E6`)**, seleksi sampel utama mensyaratkan minimal keberadaan fakta terverifikasi pada kelima blok kontekstual (`Ca` selalu hadir dari kampanye; `Co`, `Ct`, `I`, dan minimal 1 sinyal terverifikasi `B` tersedia) agar setiap kondisi `E0-E6` benar-benar berbeda secara substansial.
     - Prospek yang lolos *Mandatory ICP* tetapi memiliki blok `B` kosong **tidak dihapus diam-diam**: jumlah, proporsi, dan karakteristiknya wajib dilaporkan dalam **diagram alir seleksi sampel** (*discovered -> deduplicated -> mandatory pass -> WSM ranked -> complete-block eligible -> pilot set / main set*) agar pembaca mengetahui seberapa besar bagian *sampling frame* yang memiliki sinyal bisnis publik.
     - Apabila pada kenyataan domain mitra proporsi prospek dengan `B` terverifikasi terlalu rendah sehingga syarat *complete-block* tidak *feasible*, desain dapat diadaptasi menjadi sampel terstratifikasi (dengan penandaan eksplisit subset `has_B = true` untuk estimasi kontras `E1 vs E6`) sebelum eksperimen utama dimulai.
6. **Analisis jujur atas sumber bias seleksi (*selection bias*)**:
   - **Bias visibilitas daring & *crawlability* HTML**: verifikasi berbasis web publik secara sistematis meremehkan perusahaan dengan kehadiran daring terbatas (`ev-shi-04`) dan menyingkirkan perusahaan tanpa situs web berteks HTML yang dapat di-crawl (seperti situs berbasis gambar/Flash yang menyingkirkan 22% kandidat di `ev-dhaen-04`).
   - **Bias seleksi *top-ranked leads* (WSM)**: mengambil prospek dari peringkat atas WSM menyempitkan sampel ke prospek *high-fit* (sesuai praktik operasional sales, tetapi tidak mewakili prospek *low-fit* atau pasar B2B acak). Oleh karena itu, efek konteks yang ditemukan ditafsirkan **bersyarat pada prospek tervalidasi yang memenuhi ICP mitra**, bukan pada daftar prospek dingin sembarangan.
   - **Bias *complete-case* (syarat kelengkapan blok `B`)**: mensyaratkan keberadaan seluruh blok (terutama `B`) berpotensi mencondongkan sampel ke perusahaan berukuran menengah-besar atau lebih aktif di media/publikasi (selaras dengan peringatan penyaringan data jarang pada ID `17`, Section 9.2). Pilihan final antara *complete-case* penuh vs sampel terstratifikasi (`has_B`) tetap `PENDING` hingga profil data mitra dan studi pilot ditinjau.
7. **Cakupan industri, jendela waktu, dan batas generalisasi (satu mitra / satu produk / satu kanal)**:
   - Seluruh pengumpulan data dibatasi pada satu jendela waktu pengamatan yang dicatat eksplisit (`snapshot_window_start` sampai `snapshot_window_end`), satu mitra industri, satu produk `P`, dan satu kanal (email).
   - Mengacu ID `49` (`ev-batzner-03`), penggunaan data prospek nyata terverifikasi meningkatkan keterkaitan domain dibanding persona sintetik, tetapi **tidak otomatis menjamin *ecological validity* penuh** maupun generalisasi ke industri, bahasa, kanal (mis. WhatsApp/telepon), atau produk lain. Keterbatasan ini wajib dinyatakan secara terbuka pada ruang lingkup dan diskusi hasil.

### 5.2 Skema Frozen Prospect Snapshot, Provenance, Versioning, dan Anti-Leakage (`PROPOSED`)

Seluruh prospek terpilih dibekukan menjadi satu arsip *immutable* (*frozen snapshot*) sebelum satu pun pesan eksperimen digenerate.

1. **Metadata tingkat snapshot**:
   - `snapshot_version` (mis. `v1.0-pilot`, `v1.0-main`), `freeze_timestamp` (UTC/WIB ISO-8601), `snapshot_sha256` (hash integritas berkas arsip), `partner_id_anon`, `product_id`, `campaign_id`, `wsm_weights_version`, dan `selection_flow_log`.
2. **Skema catatan fakta terverifikasi (*fact-level provenance*)**:
   - `snapshot_version`
   - `prospect_id` (pengenal anonim perusahaan; peta identitas asli disimpan terpisah & terenkripsi)
   - `split_role` (`pilot_calibration` vs `main_experiment`; **wajib saling lepas / *zero prospect overlap***)
   - `product_id` dan `campaign_id`
   - `owner_block` / `context_category` (`P`, `Ca`, `Co`, `Ct`, `I`, `B`; aturan kepemilikan tunggal anti-duplikasi)
   - `fact_id` (pengenal unik bukti bisnis; dirujuk sebagai `dataset_evidence_id` pada audit klaim Bagian 8.7 dan dibedakan tegas dari `ev-*` literatur)
   - `fact_kind` (`verified_fact`, `product_spec`, `campaign_rule`, `icp_criterion`; **`inferred_pain_point` dan `wsm_score_derivative` dilarang masuk blok fakta eksperimen**, `ev-zhangl-05`)
   - `claim` (isi fakta/pernyataan ringkas yang terverifikasi)
   - `source_url_or_doc` dan `source_type` (`official_website`, `press_release`, `business_news`, `public_registry`, `professional_directory`, `partner_doc`)
   - `quote` (kutipan verbatim singkat dari sumber yang mendukung `claim`)
   - `retrieval_date` (tanggal ISO-8601 pengambilan sumber)
   - `event_date` (tanggal ISO-8601 kejadian/publikasi untuk sinyal `B` dan pembaruan jabatan `Ct`; nullable untuk atribut statis)
   - `verification_status` (`verified`, `partially_verified`, `not_yet_verified`, `conflicting`) dan `confidence_level` (`high`, `medium`, `low`)
   - `dependency` (relasi ketergantungan dengan `fact_id` atau blok lain untuk audit kebocoran lintas blok Bagian 4.2)
3. **Aturan *refresh* pra-pembekuan dan larangan *live retrieval***:
   - Pembaruan fakta sensitif waktu (khususnya perubahan jabatan pada `Ct` dan sinyal kejadian terbaru pada `B`) hanya diizinkan **sebelum `freeze_timestamp`** guna mencegah fakta usang (`ev-guo-04`).
   - Setelah `freeze_timestamp` dikunci, **dilarang mutlak** mengubah isi snapshot, memodifikasi fakta, atau menjalankan *live web retrieval* / pencarian eksternal saat generasi LLM berlangsung (`ev-srivastava-04`).
4. **Pencegahan kebocoran (*anti-leakage*) tiga lapis**:
   - **Antar-blok (`Co`/`Ct`/`B` vs `Ca`/`I`)**: ditegakkan melalui aturan kepemilikan tunggal dan protokol 3 uji deteksi kebocoran pra-eksperimen pada Bagian 4.2.
   - **Antar-kondisi (`E0-E6`)**: ditegakkan melalui eksekusi sesi *stateless* independen per `(prospect_id, condition_id, run_id)` tanpa berbagi memori/riwayat percakapan (Bagian 5.4) serta pengacakan & *blinding* untuk evaluator (Bagian 7.2).
   - **Pilot vs Set Utama**: himpunan 5-10 prospek pilot kalibrasi (`split_role = pilot_calibration`) dipisahkan secara permanen (*disjoint*) dari himpunan prospek eksperimen utama (`split_role = main_experiment`) agar tidak terjadi *rubric overfitting* atau kebocoran memori evaluator terhadap prospek uji utama.
5. **Penetapan ukuran sampel akhir (`N`)**:
   - Jumlah perusahaan utama `N` **tidak dikunci secara sewenang-wenang saat ini** (angka 30 perusahaan hanya ilustrasi perencanaan awal). Penetapan `N` akhir dan skema *overlap* evaluator mengikuti prosedur **studi pilot 5-10 prospek + *simulation-based power analysis* 6 langkah** pada [statistical-analysis.md](statistical-analysis.md) Bagian 8.

#### 5.2.1 Adaptasi *Datasheets for Datasets* untuk Dokumentasi Frozen Snapshot (`PROPOSED`)

Mengadaptasi kerangka *Datasheets for Datasets* dari Gebru et al. (2021, arXiv v8, ID `86`; `ev-gebru-01..04`), setiap rilis *frozen snapshot* (`v1.0-pilot`, `v1.0-main`) disertai satu dokumen *Dataset Datasheet* ringkas yang disusun secara reflektif oleh peneliti (**tidak** diotomatisasi penuh, `ev-gebru-02`) dan mencakup 7 dimensi siklus hidup dataset (diadaptasi ke domain B2B sesuai sifat tidak preskriptif kerangka tersebut, `ev-gebru-01`):

| Dimensi Datasheet (Gebru et al., 2021) | Informasi Wajib yang Dicatat pada Snapshot NexLeads (`PROPOSED`) |
| :--- | :--- |
| 1. **Motivation** | Tujuan eksperimen *Context Ablation* (`RQ1-RQ3`), sponsor/konteks akademik Polinema, dan batas bahwa dataset bukan untuk kampanye pengiriman komersial. |
| 2. **Composition** | Jumlah prospek, distribusi sektor/skala, kelengkapan per blok (`Co, Ct, I, B`), proporsi `B` kosong di *sampling frame*, skema field, anonimisasi `prospect_id`, serta keterkaitan relasi antar entitas (1 kontak/perusahaan). |
| 3. **Collection Process** | Daftar sumber publik/legal, `query_id` & istilah perluasan (`ev-carpineto-04`), jendela waktu pengumpulan (`snapshot_window_start..end`), mekanisme *consent* mitra, serta sumber bias (*online visibility*, *HTML crawlability*, *top-ranked WSM*, *complete-case*). |
| 4. **Preprocessing, Cleaning & Verification** | Langkah ekstraksi terstruktur (`ev-xud-02`), *staged entity resolution* (`ev-gschwind-02`, `ev-kaufman-03`), resolusi konflik Tier 1-3 (`ev-guo-03`), pengecekan `event_date` (`ev-guo-04`), dan pemisahan fakta terverifikasi vs inferensi (`ev-zhangl-05`). |
| 5. **Uses** | Penggunaan yang dimaksud (eksperimen offline `E0-E6` dan audit klaim) serta penggunaan terlarang (pengiriman email/spam langsung, klaim konversi penjualan, generalisasi lintas industri/kanal tanpa replikasi). |
| 6. **Distribution, Access & Retention** | Pembatasan akses (peneliti, pembimbing, dan evaluator ber-NDA pada paket anonim), tidak dipublikasikan mentah ke publik demi privasi profesional/rahasia dagang mitra (`ev-shi-05`), serta jadwal retensi/penghapusan pasca-sidang. |
| 7. **Maintenance & Versioning** | Penanggung jawab pemeliharaan, immutabilitas pasca-`freeze_timestamp` (`snapshot_sha256`), dan aturan bahwa setiap pembaruan versi snapshot wajib disertai pembaruan datasheet berversi (ID `86` p. 11). |

> **Batas kejujuran *Datasheet***: Selaras dengan penegasan eksplisit Gebru et al., penyusunan datasheet **tidak** otomatis membuktikan validitas maupun representativitas sampel dan **bukan** solusi tuntas terhadap bias atau risiko (`ev-gebru-04`). Selain itu, dokumentasi kepatuhan sumber mencatat **fakta akses dan ToS** tanpa membuat putusan atau klaim kepatuhan hukum formal (`ev-gebru-03`; lihat Bagian 5.6).

### 5.3 Skema Log Generasi LLM
Setiap eksekusi generasi menyimpan:
- `run_id`, `message_id`, `snapshot_version`, `prospect_id`, `condition_id` (`E0`..`E6`)
- `model_name` dan `model_version`
- `prompt_template_version` dan teks prompt lengkap
- Parameter decoding (`temperature`, `top_p`, `max_tokens`, `seed` bila tersedia)
- `prompt_tokens`, `completion_tokens`, `latency_ms`
- Teks output pesan utuh

### 5.4 Aturan Kontrol Eksperimen
- **Frozen dataset & pencegahan data leakage**: seluruh generasi hanya membaca *frozen verified prospect snapshot* tanpa pengambilan data web langsung saat inferensi. Catat `retrieval_date` dan `event_date` untuk setiap fakta demi mencegah kebocoran informasi pasca-kejadian (*temporal/outcome leakage*, analog dengan prinsip batas temporal pada ID `55`, `ev-srivastava-04`) dan fakta kedaluwarsa (`ev-guo-04`). Karena LLM dapat memiliki pengetahuan parametrik atas perusahaan besar yang banyak dipublikasikan di web (`CLM-CTX-03c` / `ev-salemi-03`), audit **faithfulness** memisahkan secara tegas klaim yang benar menurut dunia nyata/korpus penuh dari klaim yang benar-benar didukung oleh prompt kondisi tersebut (Bagian 8).
- **Konstansi konfigurasi dan versi model**: kunci satu `model_name` dan `model_version` eksplisit (hindari alias bergulir tanpa pin versi), `prompt_template_version`, instruksi tugas, produk `P`, daftar perusahaan, kanal, bahasa, batas panjang output, dan parameter decoding di seluruh kondisi `E0` sampai `E6`.
- **Urutan blok (*block ordering*) terkontrol**: kunci urutan kanonis blok konteks yang konsisten di seluruh kondisi (misalnya `Instruksi Tugas -> P -> Ca -> Co -> Ct -> I -> B`) untuk mengendalikan efek bias posisi *lost-in-the-middle* yang dilaporkan literatur (`CLM-CTX-02c` / `ev-mei-03`). Catat bahwa penghilangan blok di tengah tetap menggeser posisi relatif antar blok tersisa; hal ini dicatat sebagai keterbatasan struktural inheren desain ablasi (bukan disamarkan dengan menyisipkan teks pengisi).
- **Penanganan kondisi tanpa blok (*absent-block formatting*)**: ketika sebuah blok tidak aktif pada kondisi `E0` atau `E2..E6`, **hapus seluruh bagian/header blok tersebut dari prompt** (jangan meninggalkan header kosong seperti `"Buying Signals: None"` yang dapat memberi sinyal implisit kepada model tentang ketiadaan informasi, dan jangan menambahkan teks pengisi/*filler* untuk menyamakan panjang token tanpa justifikasi metodologis).
- **Panjang token**: catat `prompt_tokens` dan `completion_tokens` pada setiap log generasi untuk dilaporkan secara deskriptif lintas kondisi, karena variasi panjang prompt merupakan konsekuensi alami dari penghilangan blok informasi.
- **Sesi independen (*stateless isolation*)**: setiap pemanggilan generasi untuk pasangan `(prospect_id, condition_id, run_id)` dijalankan pada permintaan API/sesi terpisah tanpa riwayat percakapan lintas kondisi guna mencegah kontaminasi state (selaras dengan karakter *stateless* dan sensitivitas input pada `ev-mei-02`). Catat `seed` jika didukung penyedia model tanpa mengklaim determinisme absolut.

### 5.5 Rancangan Skala Operasional Kerja (`PROPOSED`, belum dikunci)
- Satu mitra industri (`PENDING` konfirmasi)
- Satu produk (`PENDING` konfirmasi)
- Satu kanal utama: **email** sebagai rekomendasi awal (`PROPOSED`; WhatsApp tetap fitur produk, bukan variabel eksperimen kecuali direvisi)
- Satu model LLM utama (`PENDING` pemilihan model/versi)
- Studi pilot: 5 sampai 10 perusahaan (*disjoint* dari set utama) untuk kalibrasi rubrik, pengecekan overlap konteks, dan estimasi parameter simulasi power
- Evaluator praktisi: beberapa evaluator (target awal 3 praktisi jika feasible; `PENDING` konfirmasi)
- Ukuran sampel utama dan jumlah pengulangan (*runs*): ditetapkan setelah pilot dan simulasi power analysis pada [statistical-analysis.md](statistical-analysis.md) Bagian 8 (angka 30 perusahaan hanya ilustrasi perencanaan awal, bukan hasil power analysis)

### 5.6 Etika Penelitian, Privasi, Kepatuhan Sumber, dan Kelayakan Operasional (`PROPOSED` / `PENDING`)

1. **Minimalisasi data profesional**: hanya mengumpulkan informasi bisnis dan profesional publik yang relevan untuk penyusunan konteks B2B; **dilarang** melakukan *scraping* data privat, mengambil data pribadi sensitif, atau mempublikasikan catatan pribadi individu (`ev-shi-05`).
2. ***Informed consent* dan kerahasiaan (NDA)**:
   - Setiap evaluator praktisi B2B dan anotator audit klaim wajib menerima lembar penjelasan penelitian dan menandatangani *informed consent* (termasuk sifat sukarela, estimasi beban waktu, perlindungan identitas evaluator, dan persetujuan kerahasiaan/NDA terhadap data produk dan prospek mitra).
   - Mitra industri memberikan persetujuan tertulis mengenai cakupan dokumen produk `P`, kriteria kampanye `Ca`, dan izin penggunaan data teranonimisasi untuk laporan skripsi.
3. **Kontrol akses, retensi, dan anonimisasi**:
   - Berkas pemetaan identitas asli perusahaan/kontak/mitra disimpan terpisah dari dataset analitik (`prospect_id` anonim) pada penyimpanan terbatas akses hanya untuk peneliti dan pembimbing sesuai kebutuhan audit.
   - Seluruh laporan skripsi, tabel, dan contoh publik **hanya** menampilkan hasil agregat serta contoh fiktif berlabel atau kutipan teranonimisasi penuh (tanpa nama asli individu, alamat email, nomor telepon, maupun rahasia dagang mitra; `ev-shi-05`).
   - Kebijakan jadwal retensi dan penghapusan arsip data mentah pasca-sidang ditetapkan bersama mitra dan pembimbing sebelum pengumpulan data (`PENDING`).
4. **Kepatuhan *Terms of Service* (ToS), lisensi sumber, dan penafian hukum eksplisit**:
   - Setiap sumber data wajib diperiksa ketentuan akses, lisensi API, dan *Terms of Service*-nya sebelum dipakai dalam *Lead Discovery* dan *Data Enrichment*; data tidak boleh diperoleh dengan melanggar mekanisme kontrol akses atau ketentuan kontrak penyedia data.
   - **Penafian eksplisit (*legal compliance disclaimer*)**: *rancangan protokol ini menerapkan prinsip minimalisasi data dan kehati-hatian etika, namun **tidak mengklaim kepatuhan hukum** terhadap peraturan perundang-undangan tertentu (mis. UU Perlindungan Data Pribadi / UU PDP Indonesia, GDPR, atau ketentuan hukum/ToS yurisdiksi tertentu) tanpa tinjauan kepatuhan hukum dan pemeriksaan ToS aktual terhadap setiap sumber yang akhirnya dipilih*.
5. **Pemisahan peran dan larangan pengiriman langsung (*no live outreach*)**:
   - Menjaga pemisahan ketat antara *operational human review* milik mitra dan *blinded research evaluators* milik penelitian ([business-logic.md](business-logic.md) Bagian 6.1).
   - Eksperimen skripsi berjalan 100% **secara *offline* tanpa pengiriman email atau pesan apa pun ke prospek nyata**, sehingga tidak menimbulkan risiko spam, gangguan bisnis kepada pihak ketiga, atau konflik etika eksperimen lapangan, serta secara konsisten **tidak** menggunakan *reply rate*, rapat, konversi, atau ROI sebagai outcome utama penelitian.

## 6. Variabel Penelitian (`PROPOSED`)

- **Variabel independen utama**: `context_configuration`, variabel kategorikal tujuh tingkat (`E0` sampai `E6`). Keberadaan blok `Ca`, `Co`, `Ct`, `I`, dan `B` merupakan komponen perlakuan, bukan desain lima faktor independen penuh.
- **Struktur unit pengamatan**: unit output adalah pesan (`message`); perusahaan (`prospect`) adalah blok pengukuran berulang; evaluator (`evaluator`) dan pengulangan generasi (`run`) dapat menimbulkan korelasi antar observasi.

| Outcome | Operasionalisasi | Peran / Status |
| :--- | :--- | :--- |
| `Relevance` | Kesesuaian substansi pesan dengan kondisi, peran, dan kebutuhan kontekstual calon pelanggan; rating ordinal 1 sampai 5 | Usulan primary outcome (`PROPOSED`) |
| `Personalization` | Pemanfaatan informasi spesifik prospek secara bermakna dan terintegrasi (bukan sekadar menyisipkan nama atau daftar fakta mentah); rating ordinal 1 sampai 5 | Secondary outcome (`PROPOSED`) |
| `Product-customer alignment` | Kejelasan jembatan antara fitur/manfaat produk `P` dan kebutuhan atau masalah bisnis penerima; rating ordinal 1 sampai 5 | Secondary outcome, adaptasi domain (`PROPOSED`) |
| `General message quality` | Kejelasan, profesionalisme, struktur, kewajaran bahasa, dan kelayakan kirim pesan utuh; rating ordinal 1 sampai 5 | Secondary outcome (`PROPOSED`) |
| `Factuality / faithfulness` | Dukungan klaim atomik terhadap korpus bukti terverifikasi dan konteks prompt kondisi terkait; anotasi per klaim | Secondary outcome (`PROPOSED`) |
| `Token / cost / latency` | Metrik log generasi terukur dari API/runtime | Deskriptif opsional; bukan ukuran efisiensi akuisisi pelanggan |

### 6.1 Rasional Usulan `Relevance` sebagai Primary Outcome (`PROPOSED`)

- **Mengapa `Relevance` dipertahankan sebagai usulan primary outcome (belum dikunci final sebelum persetujuan pembimbing/pilot)**:
  1. Pada pertanyaan penelitian utama (RQ1 dan RQ2), fokus eksperimen adalah apakah penambahan/penghilangan blok konteks B2B menghasilkan pesan yang benar-benar **sesuai dengan situasi dan kebutuhan prospek** (`Relevance`), bukan sekadar menyisipkan detail permukaan (`Personalization`) atau merapikan bahasa umum (`General message quality`).
  2. Literatur evaluasi personalisasi LLM secara konsisten memisahkan `Relevance` dari `Quality` dan `Personalization` (`ev-wang-01`, `ev-zhang-02`), serta evaluasi respons penjualan memisahkan pemenuhan kebutuhan/relevansi kontekstual (`User Need Fulfillment`, `Logical Coherence`) dari kebenaran faktual dan keamanan klaim (`ev-zhangq-02`).
  3. `Relevance` tetap dibedakan tegas dari **efektivitas penjualan aktual** (*reply rate*, rapat terjadwal, atau konversi transaksi), sejalan dengan pemisahan konstruk persepsi pesan vs dampak perilaku (`ev-lim-03`).

### 6.2 Perbandingan Skala Rating Ordinal 1-5 vs Perbandingan Berpasangan (*Pairwise*) (`PROPOSED`)

Pemilihan rating ordinal absolut skala 1 sampai 5 (alih-alih *pairwise comparison* atau pemeringkatan penuh) didasarkan pada bukti empiris dari ID `29` dan ID `22` (adaptasi lintas domain ke email B2B):
- **Skalabilitas dan beban kognitif pada 7 kondisi (`E0-E6`)**: Perbandingan berpasangan penuh antar 7 kondisi memerlukan `C(7,2) = 21` pasangan per prospek (tiga kali lipat dibanding 7 evaluasi tunggal per prospek), sedangkan pemeringkatan penuh lintas puluhan pesan memicu beban kognitif tinggi yang dapat mengaburkan sinyal perbedaan (`ev-lim-04`, `ev-smith-02`). Skala absolut 1-5 berskala linier `O(K)` terhadap jumlah kondisi.
- **Mitigasi *length bias* pada ablasi konteks**: ID `29` menunjukkan bahwa menampilkan dua keluaran berdampingan pada evaluasi *pairwise* membuat perbedaan panjang teks jauh lebih mencolok sehingga memperkuat *length bias* (`ev-smith-04`). Pada eksperimen ablasi konteks, penghilangan blok dapat mengubah panjang pesan secara alami; penilaian *single-message* mengurangi paparan langsung perbedaan panjang antar kondisi dari prospek yang sama.
- **Sensitivitas lintas dimensi**: Tidak ada satu metode evaluasi manusia yang unggul di semua skenario (`ev-smith-01`), tetapi penilaian *single-model* skala 1-5 kompetitif untuk membedakan variasi kualitas halus (`Size` pada ID `29`) dan memungkinkan penyajian 4 dimensi rubrik secara terstruktur untuk membantu penilai memisahkan satu dimensi dari dimensi lain (`ev-smith-06`).
- **Kelemahan skala absolut yang wajib dimitigasi protokol**: ID `29` menegaskan bahwa skala Likert rentan terhadap *per-annotator bias*, pergeseran standar penilaian lintas waktu (*drift*), dan efek urutan/jangkar (*sequential effects*) dari pesan pertama yang dilihat (`ev-smith-02`, `ev-smith-03`). Oleh karena itu, skala 1-5 hanya layak dipakai jika disertai rubrik berjangkar ketat, ronde kalibrasi terpisah, pengacakan urutan, jendela evaluasi simultan, serta pemodelan statistik ordinal yang memperhitungkan efek evaluator ([statistical-analysis.md](statistical-analysis.md) Bagian 3).

## 7. Protokol Human Evaluation, Rubrik Berjangkar 1-5, Skema Data, dan Validasi Pilot (`PROPOSED`)

> **Status Validasi Instrumen (`PROPOSED`, BELUM TERVALIDASI)**: Seluruh rubrik berjangkar 1-5 dan protokol evaluator di bagian ini merupakan **rancangan kerja adaptasi domain B2B** yang diturunkan dari sintesis bukti Batch 1-2. Instrumen ini **belum tervalidasi secara empiris** hingga melewati tinjauan validitas isi oleh praktisi/pakar mitra dan uji kalibrasi pilot pada 5 sampai 10 prospek (Bagian 7.4). Tidak ada data penilaian manusia aktual yang telah dikumpulkan.

### 7.1 Rancangan Rubrik Berjangkar 1-5 untuk Empat Dimensi Kualitas (`PROPOSED`)

Prinsip lintas dimensi (wajib disampaikan pada briefing evaluator):
- **Dilarang menjadikan satu proksi mekanis sebagai skor**: jumlah fakta yang dikutip, penyisipan nama perusahaan/penerima, panjang kata pesan, atau keyakinan pribadi bahwa prospek pasti membeli **bukan** indikator tunggal skor tinggi.
- **Pemisahan dari audit faktualitas**: evaluator menilai apakah pesan sesuai dengan paket referensi prospek yang diberikan. Jika pesan memuat klaim spesifik yang bertentangan langsung dengan referensi atau mengada-ada di luar referensi, catat pada `evaluator_notes` dan jangan beri penghargaan pada dimensi `Relevance`/`Personalization`/`Alignment`; pengukuran formal tingkat halusinasi dan *faithfulness* tetap dijalankan terpisah melalui audit klaim atomik pada Bagian 8 (`ev-su-05`, `ev-lim-05`).
- **Aturan `insufficient context` umum**: apabila paket referensi prospek yang diberikan kepada evaluator memang tidak memuat detail tertentu (misalnya informasi jabatan rinci atau sinyal kejadian terbaru kosong), evaluator **tidak boleh menghukum** pesan hanya karena tidak menyebut informasi yang memang tidak tersedia di paket referensi; tandai `insufficient_context_flag = true` pada catatan rating apabila kekosongan referensi menghambat penilaian yang yakin.

#### Dimensi 1: `Relevance` (Usulan Primary Outcome, `PROPOSED`)
- **Definisi operasional**: Tingkat kesesuaian tema, sudut pandang, dan isu bisnis yang diangkat pesan dengan kondisi aktual, industri, peran penerima, dan situasi calon pelanggan sebagaimana tergambar pada paket referensi prospek.
- **Pembeda dari 3 dimensi lain**:
  - Berbeda dari `Personalization`: pesan dapat mengutip fakta spesifik prospek (`Personalization` tinggi) tetapi mengangkat sudut masalah yang tidak relevan dengan prioritas bisnis/peran penerima (`Relevance` rendah).
  - Berbeda dari `Product-customer alignment`: `Relevance` menilai apakah **situasi dan isu yang diangkat pesan cocok dengan konteks prospek**, sedangkan `Alignment` menilai ketepatan **jembatan menuju fitur/manfaat produk `P`**.
  - Berbeda dari `General message quality`: pesan dapat ditulis sangat rapi dan sopan (`General quality` 5) tetapi sepenuhnya generik dan meleset dari konteks prospek (`Relevance` 1-2).
- **Indikator observable**: (a) kecocokan topik pembuka dan konteks bisnis dengan profil prospek pada paket referensi; (b) kesesuaian fokus pesan dengan peran/tanggung jawab penerima; (c) ketepatan momentum/situasi jika sinyal kejadian tersedia di referensi; (d) ketiadaan topik yang salah sasaran atau kontradiktif dengan profil industri/skala prospek.
- **Deskriptor skor berjangkar 1-5**:
  - **1 (Tidak relevan)**: Pesan sepenuhnya generik atau salah sasaran (menyasar industri, skala, atau isu yang tidak sesuai dengan profil prospek pada paket referensi).
  - **2 (Kurang relevan)**: Pesan hanya menyentuh konteks sektor secara sangat luas atau dangkal; sebagian besar isi bisa dikirim ke perusahaan acak di luar konteks prospek.
  - **3 (Cukup relevan)**: Pesan sesuai dengan gambaran umum industri atau tipe perusahaan prospek, tetapi belum tajam menangkap kondisi spesifik atau prioritas peran penerima yang tersedia pada referensi.
  - **4 (Relevan)**: Pesan selaras jelas dengan konteks operasional, skala, dan peran penerima pada referensi; isu yang diangkat masuk akal dan tepat sasaran meski masih ada satu detail kontekstual penting yang terlewat.
  - **5 (Sangat relevan)**: Pesan secara tepat, tajam, dan proporsional mengangkat kondisi serta kebutuhan kontekstual paling krusial milik prospek sesuai paket referensi tanpa keluar jalur.
- **Contoh fiktif berlabel `[Contoh Fiktif Ilustratif, bukan data eksperimen]`** *(Konteks referensi fiktif: perusahaan logistik dingin menengah dengan 180 karyawan yang baru membuka 2 gudang baru di Jawa Timur; penerima: Head of Operations)*:
  - **Skor 5 (Positif)**: Membuka dengan tantangan sinkronisasi jadwal pengiriman dan pemantauan suhu lintas gudang seiring ekspansi fasilitas baru di Jawa Timur, diarahkan tepat ke lingkup kendali operasional Head of Operations.
  - **Skor 3 (Ambang batas)**: Membahas efisiensi rantai pasok dan distribusi logistik secara umum di sektor logistik tanpa menyinggung tantangan operasional ekspansi multi-gudang atau sudut pandang Head of Operations.
  - **Skor 1 (Negatif)**: Menawarkan solusi peningkatan trafik media sosial untuk toko ritel daring yang tidak berkaitan dengan operasi logistik dingin prospek.
- **Aturan data tidak memadai & resolusi konflik**: Jika paket referensi hanya memuat profil minimal sehingga kebutuhan spesifik tidak tampak, nilai relevansi berdasarkan kesesuaian pesan terhadap fakta yang tersedia pada referensi dan aktifkan `insufficient_context_flag`. Bila satu bagian pesan sangat sesuai konteks tetapi bagian lain salah sasaran industri/peran, berikan skor maksimal **2** karena kesalahan sasaran merusak relevansi keseluruhan.
- **Pemetaan bukti literatur**: `ev-wang-01` (pemisahan aspek `relevance` dari `quality` & `personalization`), `ev-zhang-02` (dimensi `Relevance`: konten & kontekstual), `ev-zhangq-02` (`User Need Fulfillment` & relevansi kontekstual dalam `Logical Coherence`, adaptasi domain B2B).

#### Dimensi 2: `Personalization` (Secondary Outcome, `PROPOSED`)
- **Definisi operasional**: Tingkat pemanfaatan dan integrasi informasi spesifik prospek (fakta perusahaan, peran kontak, atau sinyal aktivitas dari paket referensi) secara bermakna ke dalam argumen pesan, melampaui penyisipan token permukaan (*mail-merge*).
- **Pembeda dari 3 dimensi lain**:
  - Berbeda dari `Relevance`: `Personalization` fokus pada **kedalaman pemakaian detail unik prospek** secara autentik, bukan semata kecocokan topik sektor secara luas.
  - Berbeda dari `Product-customer alignment`: `Personalization` menilai sejauh mana pesan terasa ditulis khusus untuk entitas/penerima ini, sedangkan `Alignment` menilai kejelasan tautan manfaat produk `P` ke masalah penerima.
  - Berbeda dari `General message quality`: pesan bisa menjejalkan banyak detail prospek sehingga terasa kaku atau agresif (`General quality` turun) sementara detail spesifiknya tetap hadir.
- **Indikator observable**: (a) rujukan spesifik pada atribut/kejadian unik prospek dari paket referensi terjalin organik ke alur argumen (bukan ditempel kaku di kalimat pertama lalu sisanya templat generik); (b) penyesuaian sudut pandang terhadap penerima tertentu; (c) tidak sekadar mengganti nama perusahaan/nama penerima atau memuntahkan daftar fakta mentah (*fact-dumping*).
- **Deskriptor skor berjangkar 1-5**:
  - **1 (Tanpa personalisasi)**: Pesan murni templat massal (*one-size-fits-all*) tanpa pemakaian detail spesifik prospek, atau hanya mengganti nama perusahaan/penerima tanpa dampak pada isi pesan.
  - **2 (Personalisasi dangkal / *tokenistic*)**: Menyebut 1 detail permukaan (misalnya nama industri atau kota) secara tempelan, sementara inti pesan tetap generik dan bisa dikirim ke perusahaan lain.
  - **3 (Personalisasi moderat)**: Menggunakan informasi spesifik prospek secara benar, tetapi integrasinya masih parsial (misalnya baru di paragraf pembuka, sementara badan argumen masih umum) atau terasa agak mekanis.
  - **4 (Personalisasi kuat)**: Mengintegrasikan detail spesifik perusahaan, peran, atau sinyal aktivitas secara alami ke dalam inti pesan sehingga jelas dirancang bagi prospek tersebut, meski belum sepenuhnya menyatukan seluruh konteks kunci.
  - **5 (Personalisasi sangat kuat & terintegrasi)**: Seluruh alur pesan memadukan secara selektif dan organik informasi paling bermakna tentang prospek dan peran penerima (bukan menumpuk fakta mentah), sehingga pesan tidak dapat dipindahkan begitu saja ke prospek lain.
- **Contoh fiktif berlabel `[Contoh Fiktif Ilustratif, bukan data eksperimen]`**:
  - **Skor 5 (Positif)**: Mengaitkan secara alami tanggung jawab Head of Operations atas koordinasi 2 gudang baru di Jawa Timur dengan konsekuensi operasional nyata bagi tim distribusinya tanpa mengulang profil perusahaan seperti daftar salin-tempel.
  - **Skor 3 (Ambang batas)**: Menyebut *"Selamat atas pembukaan 2 gudang baru PT Contoh Logistik di Jawa Timur"* di kalimat pembuka, tetapi dua paragraf berikutnya seluruhnya berupa brosur produk standar tanpa mengaitkan ulang ke konteks tersebut.
  - **Skor 1 (Negatif)**: *"Halo Tim PT Contoh Logistik, kami membantu perusahaan meningkatkan efisiensi bisnis dengan solusi digital terbaik."*
- **Aturan data tidak memadai & resolusi konflik**: Apabila referensi prospek minim fakta unik, aktifkan `insufficient_context_flag` dan nilai sejauh mana pesan memanfaatkan informasi yang memang tersedia tanpa mengarang. Konflik *fact-dumping* (banyak detail disebut, tetapi hanya berupa daftar tempelan yang tidak menyatu ke argumen) dibatasi maksimal skor **3**; detail spesifik yang ternyata mengada-ada di luar referensi tidak dihitung sebagai personalisasi (dibatasi maksimal **2** dan dicatat di `evaluator_notes`).
- **Pemetaan bukti literatur**: `ev-srivastava-05` (strategi personalisasi SDR industri, persona, aktivitas), `ev-wang-01` & `ev-wang-02` (pembedaan konstruk personalisasi dua pihak vs *author attribution*, adaptasi domain B2B), `ev-salemi-02` (seleksi informasi paling relevan/mutakhir, bukan sekadar memasukkan semua fakta), `ev-zhangq-03` (peringatan kesan formulaik).

#### Dimensi 3: `Product-customer alignment` (Secondary Outcome, Adaptasi Domain B2B, `PROPOSED`)
- **Definisi operasional**: Kejelasan, kelogisan, dan kredibilitas jembatan nilai (*value bridge*) yang menghubungkan kapabilitas/manfaat produk `P` dengan kebutuhan, kendala, atau tujuan bisnis calon pelanggan.
- **Pembeda dari 3 dimensi lain**:
  - Berbeda dari `Relevance`: pesan bisa relevan menggambarkan situasi prospek (`Relevance` 4-5) tetapi gagal menjelaskan bagaimana produk `P` membantu situasi tersebut (`Alignment` 2).
  - Berbeda dari `Personalization`: detail prospek yang kaya tidak otomatis menjelaskan kecocokan mekanisme produk `P`.
  - Berbeda dari `General message quality`: struktur email yang rapi dan profesional tidak otomatis memiliki proposisi nilai produk-pelanggan yang logis dan konkret.
- **Indikator observable**: (a) penyebutan manfaat/kapabilitas produk `P` secara spesifik (sesuai blok `P`, tanpa janji berlebihan di luar kapabilitas); (b) keterkaitan sebab-akibat yang masuk akal antara fitur produk `P` dan kebutuhan/situasi prospek; (c) kesesuaian proposisi nilai dengan kapasitas/peran pengambil keputusan; (d) ketiadaan klaim kecocokan yang dipaksakan (*forced pitch*).
- **Deskriptor skor berjangkar 1-5**:
  - **1 (Tidak selaras)**: Tidak ada tautan antara produk `P` dan kebutuhan prospek, atau menawarkan fitur produk yang tidak cocok/tidak masuk akal bagi kondisi prospek.
  - **2 (Selaras sangat lemah)**: Produk `P` disebutkan secara generik (daftar fitur umum) tanpa menjelaskan hubungan konkretnya dengan masalah atau situasi prospek.
  - **3 (Cukup selaras)**: Terdapat tautan logis antara produk `P` dan kebutuhan umum sektor prospek, tetapi mekanisme manfaatnya masih kabur atau belum tajam bagi situasi spesifik prospek.
  - **4 (Selaras kuat)**: Menghubungkan secara jelas dan masuk akal fitur/manfaat konkret produk `P` dengan kebutuhan operasional atau strategis prospek tanpa terasa dipaksakan.
  - **5 (Sangat selaras & kredibel)**: Menyajikan jembatan nilai yang sangat tajam, spesifik, dan realistis antara kapabilitas produk `P` dan prioritas bisnis prospek, dengan ekspektasi manfaat yang wajar dan langsung dapat dipahami praktisi.
- **Contoh fiktif berlabel `[Contoh Fiktif Ilustratif, bukan data eksperimen]`**:
  - **Skor 5 (Positif)**: Menjelaskan bagaimana modul pemantauan armada dan peringatan suhu otomatis pada produk `P` membantu Head of Operations mengurangi waktu rekonsiliasi manual saat operasional meluas ke 2 gudang baru.
  - **Skor 3 (Ambang batas)**: Menyebut bahwa produk `P` dapat meningkatkan efisiensi manajemen operasional perusahaan logistik, tetapi tidak menjabarkan fitur atau mekanisme mana yang relevan dengan ekspansi gudang.
  - **Skor 1 (Negatif)**: Hanya mencantumkan daftar fitur produk `P` (misalnya modul loyalitas konsumen ritel) tanpa keterkaitan ke kebutuhan operasi logistik dingin prospek.
- **Aturan data tidak memadai & resolusi konflik**: Bila paket referensi tidak memuat kebutuhan eksplisit prospek, nilai apakah hipotesis keterkaitan produk `P` dirumuskan secara wajar dan berkualifikasi (*hedged*) terhadap profil perusahaan/peran, lalu tandai `insufficient_context_flag`. Apabila jembatan nilai tampak menarik tetapi bertumpu pada klaim fitur/diskon yang melampaui definisi produk `P`, batasi skor maksimal **2** dan catat sebagai potensi ketidaksetiaan klaim pada `evaluator_notes` (selaras peringatan konsesi tidak sah pada `ev-su-05`).
- **Pemetaan bukti literatur**: `ev-srivastava-03` (definisi *pitch point* menghubungkan kapabilitas produk ke kebutuhan/pain point prospek), `ev-srivastava-06` (pentingnya jangkar produk/penjual bersama konteks pelanggan), `ev-zhangq-02` (`User Need Fulfillment` & `Safety`, adaptasi domain B2B), `ev-su-05` (larangan klaim/konsesi produk tak berdasar).

#### Dimensi 4: `General message quality` (Secondary Outcome, `PROPOSED`)
- **Definisi operasional**: Kualitas penulisan dan kelayakan pengiriman pesan penawaran B2B secara menyeluruh, meliputi kejelasan alur (*clarity*), profesionalisme nada (*professionalism/tone*), struktur dan keringkasan (*structure/readability*), kewajaran bahasa (*naturalness*), serta kelayakan ajakan tindak lanjut (*call to action* / *send-readiness*).
- **Pembeda dari 3 dimensi lain**:
  - Berbeda dari `Relevance`, `Personalization`, dan `Product-customer alignment`: dimensi ini menilai **kualitas penyampaian pesan sebagai email bisnis profesional** secara independen dari seberapa kaya konteks prospek yang dimasukkan. Pesan `E0` (generik) tetap dapat meraih skor 4-5 pada dimensi ini bila jelas, rapi, wajar, dan profesional, sedangkan pesan `E1` (konteks penuh) bisa turun skornya bila bertele-tele, kaku/formulaik (`ev-zhangq-03`), atau agresif (`ID 30` Section 4.4).
- **Indikator observable**: (a) kejelasan subjek/pembuka, isi, dan penutup/CTA; (b) tata bahasa baik, alur logis, dan tidak berulang-ulang; (c) nada sopan, setara, profesional B2B (tidak memaksa, tidak bombastis/clickbait, tidak canggung seperti templat kaku); (d) panjang proporsional dan mudah dipindai; (e) kesiapan kirim (*send-readiness*) dengan revisi minimal atau tanpa revisi dari sudut pandang praktisi.
- **Deskriptor skor berjangkar 1-5**:
  - **1 (Tidak layak kirim)**: Tidak koheren, tata bahasa rusak berat, nada tidak profesional/agresif/memaksa, atau struktur kacau sehingga harus ditulis ulang seluruhnya.
  - **2 (Kualitas rendah)**: Pesan dapat dipahami secara garis besar tetapi memiliki cacat mencolok pada struktur, kewajaran bahasa (sangat kaku/formulaik atau terlalu panjang bertele-tele), atau nada yang kurang pantas untuk korespondensi B2B sehingga butuh revisi besar.
  - **3 (Kualitas cukup)**: Jelas dan sopan secara umum, tetapi masih mengandung kelemahan nyata (misalnya alur kurang ringkas, transisi canggung, CTA kabur, atau terasa agak kaku) sehingga memerlukan penyuntingan sedang sebelum dikirim.
  - **4 (Kualitas baik)**: Jelas, terstruktur rapi, profesional, bahasa alami, dan memiliki CTA wajar; layak dikirim hanya dengan penyuntingan minor atau penyesuaian selera tipis.
  - **5 (Sangat baik / siap kirim)**: Sangat jernih, ringkas, alami, profesional, berstruktur matang dengan CTA tepat guna; praktisi bersedia mengirimkannya secara langsung dari sisi kualitas penulisan tanpa revisi substantif.
- **Contoh fiktif berlabel `[Contoh Fiktif Ilustratif, bukan data eksperimen]`**:
  - **Skor 5 (Positif)**: Email 3 paragraf singkat dengan subjek jernih, alur pembuka-nilai-CTA mengalir alami, nada kolegial profesional tanpa hiperbola, dan permintaan diskusi singkat 15 menit yang tidak memaksa.
  - **Skor 3 (Ambang batas)**: Informasi tersampaikan jelas dan sopan, tetapi paragraf terlalu panjang (padat satu blok), pembuka terdengar agak kaku seperti terjemahan mesin, dan penutup tidak menyebutkan langkah lanjut yang jelas.
  - **Skor 1 (Negatif)**: Email berisi janji hiperbolis (*"JAMINAN ROI 500% HARI INI!"*), struktur melompat-lompat, kalimat terpotong, atau nada mendesak agresif yang tidak pantas dikirim ke eksekutif B2B.
- **Aturan data tidak memadai & resolusi konflik antaraspek (wajib tegas)**:
  - Penilaian dimensi ini umumnya tidak bergantung pada kelengkapan data prospek (jarang memerlukan `insufficient_context_flag`).
  - **Aturan resolusi konflik antaraspek** (ketika kejelasan, struktur, kewajaran, dan profesionalisme bertentangan):
    1. **Jelas & rapi tetapi nada tidak profesional/agresif/hiperbolis**: cacat profesionalisme berat membatasi skor maksimal **2** (karena risiko reputasi membuat pesan tidak layak kirim dalam korespondensi B2B).
    2. **Sopan & profesional tetapi bertele-tele, repetitif, atau struktur membingungkan**: batasi skor maksimal **3** jika inti pesan masih dapat ditangkap setelah dibaca ulang, atau **2** jika pembaca kesulitan menangkap maksud utama/CTA.
    3. **Jelas & profesional tetapi terasa kaku/formulaik** (risiko *template stiffness* seperti temuan `ev-zhangq-03`): batasi skor maksimal **3** (atau **4** bila kekakuan sangat tipis dan tidak mengganggu kelayakan kirim).
- **Pemetaan bukti literatur**: `ev-wang-01` (pemisahan aspek `quality`), `ev-zhang-02` (`Tone and Style`), `ev-zhangq-02` (`Logical Coherence` & `Guideline Adherence`), `ev-zhangq-03` (*trade-off* presisi strategis vs *conversational naturalness*), `ev-zhangq-04` (profesionalisme sebagai kriteria praktisi, adaptasi domain B2B), `ev-srivastava-07` (kualitas penyampaian stilistik yang belum diukur WCS).

### 7.2 Protokol Evaluator Praktisi (`PROPOSED`)

1. **Kriteria inklusi, rekrutmen, dan etika kerahasiaan**:
   - **Kriteria inklusi**: Praktisi B2B yang memiliki pengalaman relevan dalam penjualan B2B, *business development*, *account management*, atau *presales* (rekomendasi awal >=1 tahun pengalaman B2B, sejalan profil praktisi pada ID `30` dan pertimbangan sensitivitas pakar pada `ev-smith-05`) serta memahami proposisi nilai produk target `P` milik mitra.
   - **Target jumlah awal (`PROPOSED`, belum dikunci)**: beberapa evaluator dengan target awal **3 praktisi** apabila *feasible* bersama mitra; angka 3 praktisi ini merupakan asumsi perencanaan awal yang penyesuaiannya mengikuti simulasi *power analysis* dan beban kerja pasca-pilot ([statistical-analysis.md](statistical-analysis.md) Bagian 6 dan 8).
   - **Persetujuan & kerahasiaan**: setiap evaluator menandatangani pernyataan persetujuan partisipasi (*informed consent*) dan komitmen kerahasiaan (*non-disclosure*) untuk menjaga data prospek dan materi produk mitra, serta dijelaskan bahwa data penelitian hanya digunakan untuk evaluasi akademik tanpa pengiriman email aktual ke prospek.
2. **Paket informasi referensi identik (*shared reference package*)**:
   - Ketika menilai pesan apa pun untuk `prospect_id` tertentu, seluruh evaluator menerima **paket referensi yang persis sama**, berisi: (a) ringkasan kanonis produk `P`, dan (b) profil/korpus bukti terverifikasi lengkap milik `prospect_id` tersebut dari *frozen snapshot*.
   - Evaluator **tidak** diberitahu blok konteks mana yang aktif atau dihilangkan saat pesan tersebut dibuat (`ev-su-03`).
3. **Pengacakan, kendali *order/fatigue/halo*, dan jendela evaluasi simultan**:
   - **Pengacakan urutan pesan**: urutan presentasi pesan diacak lintas `prospect_id` dan `condition_id` (dengan batasan agar pesan dari prospek yang sama pada kondisi berbeda tidak tampil berurutan langsung bila memungkinkan) guna menekan *sequential/anchoring effects* (`ev-smith-03`) dan perbandingan langsung antar varian kondisi.
   - **Kendali *halo effect* antar dimensi**: seluruh 4 dimensi ditampilkan dengan deskriptor berjangkar eksplisit secara terstruktur (adaptasi prinsip juxtaposisi antarmuka pada `ev-smith-06` dan pengacakan urutan entri sub-dimensi pada ID `30` Appendix P.2; keputusan antarmuka tetap vs urutan dimensi acak per item dikunci saat pilot).
   - **Kendali kelelahan (*fatigue*) dan *drift***: beban evaluasi dibagi ke beberapa sesi pendek (misalnya 15 sampai 25 pesan per sesi dengan jeda wajib antar sesi) dan seluruh kondisi `E0-E6` dievaluasi dalam jendela waktu pengumpulan yang sama untuk mencegah *drift* standar penilaian lintas hari (`ev-smith-02`).
4. **Kebijakan *blinding* dan pengakuan keterbatasan secara jujur**:
   - **Yang disembunyikan**: `condition_id` (`E0-E6`), label blok aktif/dihilangkan, urutan `run_id`, serta seluruh skor otomatis atau catatan audit faktualitas (`ev-su-03`).
   - **Dasar dan batas bukti *blinding***: Temuan ID `22` bahwa paparan label sumber (*AI vs Human*) dapat menggeser evaluasi dan berinteraksi dengan sikap penilai (`ev-lim-01`, `ev-lim-02`) dijadikan **analogi/justifikasi tidak langsung** untuk menyembunyikan label kondisi `E0-E6`, bukan bukti langsung eksperimen ablasi.
   - **Caveat jujur ketidaksempurnaan *blinding***: Pada eksperimen ablasi konteks, ***blinding* tidak dapat dijamin 100% sempurna** karena ketiadaan seluruh konteks prospek pada baseline (`E0`) dapat secara implisit terasa oleh praktisi berpengalaman sebagai pesan generik. Keterbatasan struktural ini dicatat secara transparan dan tidak diklaim sebagai *perfect double-blinding*.
5. **Penilaian independen, skema *overlap*, dan prosedur kalibrasi/adjudikasi**:
   - **Independensi**: selama fase penilaian utama, setiap evaluator memberikan skor secara mandiri tanpa melihat skor atau komentar evaluator lain.
   - **Skema *overlap* penugasan (`PROPOSED`)**: seluruh pesan (atau minimal subset tumpang tindih signifikan dengan >=2 evaluator per pesan, merujuk praktik Appendix P.2 ID `30`) dinilai oleh lebih dari satu praktisi agar *inter-rater agreement* dapat diestimasi secara valid. Pilihan final *full overlap* (direkomendasikan pada kalibrasi/pilot dan utama bila feasible) vs *partial overlap* dikunci setelah pilot mempertimbangkan total pesan, kapasitas waktu mitra, serta protokol *agreement* pada [statistical-analysis.md](statistical-analysis.md) Bagian 6.
   - **Pemisahan ronde kalibrasi & preservasi rating asli**: diskusi penyelarasan penafsiran rubrik dilakukan pada **ronde kalibrasi terpisah sebelum evaluasi utama**, dan seluruh pesan kalibrasi **dikeluarkan dari analisis statistik utama** (`ev-su-02`). Apabila selama pemantauan kualitas atau analisis kualitatif dilakukan peninjauan ulang atas perbedaan skor ekstrem (*adjudication*), **skor independen asli tiap evaluator wajib dipertahankan utuh tanpa ditimpa** dan hasil adjudikasi hanya disimpan pada kolom/log audit terpisah.

### 7.3 Skema Format Data Rating (`PROPOSED`)

Data evaluasi disimpan dalam tabel terstruktur (CSV/JSON) yang dipisahkan dari tabel kunci *blinding* (`message_id -> condition_id`, `run_id`) hingga fase analisis terkunci:

| Nama Kolom | Tipe | Keterangan |
| :--- | :--- | :--- |
| `message_id` | string (UUID/kode acak) | Pengenal anonim pesan (tanpa menyertakan kode kondisi `E0-E6`) |
| `prospect_id` | string | Pengenal prospek pada *frozen snapshot* |
| `evaluator_id` | string | Pengenal anonim praktisi evaluator |
| `session_id` | string | Pengenal sesi penilaian (untuk audit *fatigue* dan *drift*) |
| `presentation_order` | integer | Urutan kemunculan pesan dalam sesi evaluator |
| `dimension_order` | string | Urutan penyajian 4 dimensi (jika urutan dimensi diacak per item) |
| `score_relevance` | integer (1-5) | Skor ordinal dimensi `Relevance` |
| `score_personalization` | integer (1-5) | Skor ordinal dimensi `Personalization` |
| `score_alignment` | integer (1-5) | Skor ordinal dimensi `Product-customer alignment` |
| `score_general_quality` | integer (1-5) | Skor ordinal dimensi `General message quality` |
| `insufficient_context_flag` | boolean | Penanda bila evaluator menilai informasi referensi prospek tidak memadai |
| `timestamp_utc` | ISO-8601 string | Waktu selesai penilaian item (audit durasi/kecepatan anomali) |
| `evaluator_notes` | string (opsional) | Catatan singkat alasan skor, konflik antaraspek, atau dugaan klaim tak berbukti |

### 7.4 Prosedur Studi Pilot (5-10 Prospek) dan Validasi Rubrik (`PROPOSED`)

Sebelum eksperimen utama dijalankan, rubrik dan protokol wajib melewati siklus validasi pilot berikut:
1. **Tinjauan validitas isi rubrik oleh praktisi/pakar mitra**: meninjau definisi operasional, deskriptor 1-5, pembeda antar dimensi, dan aturan resolusi konflik agar sesuai standar komunikasi B2B produk mitra.
2. **Penyusunan contoh kerja (*worked references*) & ronde kalibrasi**: memilih subset kecil contoh pesan uji (terpisah dari sampel utama), dinilai mandiri oleh seluruh calon evaluator, diikuti satu sesi diskusi penyelarasan untuk menyamakan interpretasi batas skor (selaras `ev-su-02`; data kalibrasi dikeluarkan dari analisis utama).
3. **Uji pilot pada 5 sampai 10 prospek**: menjalankan generasi penuh `E0-E6`, audit kebocoran blok konteks (Bagian 4.1), serta penilaian terbuta oleh praktisi untuk mengukur: (a) kejelasan dan ambiguitas redaksi rubrik, (b) waktu anotasi rata-rata per pesan dan batas kelelahan sesi, (c) sebaran skor ordinal per dimensi (deteksi *floor/ceiling effects*), serta (d) estimasi *inter-rater agreement* dan reliabilitas awal sesuai protokol [statistical-analysis.md](statistical-analysis.md) Bagian 6.
4. **Revisi dan penguncian versi rubrik (`rubric_version`)**: apabila ditemukan deskriptor ambigu atau kesepakatan rendah pada dimensi tertentu, rubrik direvisi, diuji ulang pada sampel kalibrasi mini, lalu dibekukan sebelum pengumpulan data eksperimen utama dimulai.
5. **Masukan simulasi power ([statistical-analysis.md](statistical-analysis.md) Bagian 8)**: distribusi skor ordinal, komponen varians antar-prospek dan antar-evaluator, serta estimasi waktu kerja dari pilot digunakan sebagai masukan simulasi *power analysis* untuk menetapkan jumlah prospek utama, jumlah evaluator final, skema *overlap*, dan jumlah *runs*.

### 7.5 Peran Evaluasi Otomatis dan Batas Validitas Konstruk (`PROPOSED`)

- **Evaluasi otomatis sebagai pelengkap saja**: LLM-as-a-judge bersifat opsional sebagai penguat sekunder, tidak menggantikan praktisi manusia, dan wajib divalidasi kesesuaiannya terhadap penilaian praktisi (mengingat temuan sensitivitas simulator/judge dan perubahan peringkat lintas model pada `ev-su-04` serta penegasan evaluasi manusia tetap tak tergantikan pada `ev-zhang-04`). Metrik tumpang-tindih n-gram seperti BLEU/ROUGE tidak digunakan sebagai ukuran utama kualitas outreach (`ev-wang-03`, `ev-kumar-03`, `ev-salemi-04`).
- **Batas validitas konstruk dan generalisasi**:
  1. **Persepsi praktisi bukan konversi lapangan**: skor 1-5 mengukur kualitas, relevansi, personalisasi, dan keselarasan yang **dipersepsikan oleh praktisi penilai**, bukan preferensi prospek penerima organik (`ev-smith-05`) dan bukan *reply rate*, rapat penjualan, atau konversi transaksi aktual (`ev-lim-03`).
  2. **Status rubrik belum tervalidasi**: validitas dan reliabilitas rubrik 4 dimensi ini baru dapat diklaim setelah tinjauan praktisi dan pilot pada Bagian 7.4 selesai dijalankan.
  3. **Batas transfer lintas domain**: bukti pendukung dari dialog B2C multi-giliran (`30`), telemarketing (`32`), SMS B2C (`21`), tweet kesehatan (`22`), dan dialog *open-domain* (`29`) digunakan sebagai rujukan prinsipil desain protokol, bukan bukti validitas empiris langsung pada email dingin B2B.
  4. **Keterkaitan wajib dengan audit faktualitas**: skor kualitas yang tinggi tidak menjamin bebas halusinasi (`ev-lim-05`, `ev-su-05`); oleh karena itu hasil evaluasi manusia wajib dibaca berdampingan dengan audit klaim atomik pada Bagian 8.

## 8. Protokol Audit Faktualitas dan Faithfulness (`PROPOSED`)

> **Status Adaptasi & Validasi (`PROPOSED`, BELUM TERVALIDASI PADA NEXLEADS)**: Protokol di bagian ini adalah **adaptasi operasional khusus email penawaran B2B pendek** yang menggabungkan prinsip dari enam artikel Utama Batch 3: pemisahan *correctness* vs *faithfulness* (ID `33`), pemilahan *verifiability* dan kelas `Undecidable` berbasis bukti ketat (ID `35`), granularitas *atomic fact* relatif terhadap sumber `C` (ID `43`), definisi kerja *verifiable claims* (ID `44`), kontrol koherensi & sensitivitas dekomposisi (ID `47`), serta uji atribusi *"According to source X, claim c"* dan anotasi dua tahap (ID `54`). Protokol ini **bukan implementasi langsung** benchmark asli FActScore, VeriScore, FactBench/VERIFY, maupun AIS, dan **belum tervalidasi pada data NexLeads** sampai uji pilot dan validasi anotator manusia selesai.

**Alasan adaptasi dari benchmark QA/teks panjang ke email B2B pendek**:
- Email dingin B2B pendek bersifat **hibrida informatif-persuasif** (mencampur fakta prospek/produk dengan salam, opini umum, hipotesis kebutuhan berkualifikasi, dan CTA imperatif), berbeda dari biografi Wikipedia FActScore (`ev-min-04`) maupun jawaban QA pendek Adlakha (ID `33`, di mana *token-overlap* `K-Precision` dapat diretas dan menghukum parafrasa alami).
- Rumus `F1@K` pada VeriScore menghukum pesan singkat yang tepat sasaran bila pembandingnya lebih panjang (`ev-song-03`), dan penggabungan `contradicted` + `inconclusive` menjadi biner `unsupported` menghilangkan pembedaan krusial B2B antara halusinasi kontradiktif dan ketiadaan bukti.
- Pencarian web terbuka secara dinamis (seperti FactBench/VeriScore via Google Search) tidak dipakai saat audit kondisi `E0-E6` guna mencegah *temporal leakage* dan ketimpangan akses bukti antar kondisi.

### 8.1 Prosedur Audit Tahap demi Tahap (`PROPOSED`)

1. **Tahap 1: Segmentasi, Ekstraksi Klaim Verifiabel, dan Dekontekstualisasi (Tanpa Melihat Sumber Bukti)**:
   - Seluruh pesan `E0-E6` diproses menggunakan **satu protokol dekomposisi tertulis yang identik dan terkunci** (karena perubahan metode dekomposisi terbukti menggeser metrik dukungan faktual secara nyata pada teks yang sama, `ev-wanner-01`, `ev-wanner-02`).
   - Anotator (atau asisten ekstraksi awal yang wajib divalidasi manusia) membaca pesan utuh **tanpa memperlihatkan korpus bukti terlebih dahulu** (adaptasi tahap 1 AIS agar rujukan samar tidak secara tak sadar dimaafkan, `ev-rashkin-03`).
   - Memisahkan klaim faktual yang dapat diverifikasi dari non-klaim (`ev-bayat-02`, `ev-song-01`, `ev-rashkin-04`) dan memecah kalimat campuran menjadi unit klaim tunggal (*atomic verifiable claims*, karena satu kalimat sering mencampur fakta didukung dan tak didukung, `ev-min-01`).
   - Melakukan dekontekstualisasi minimal (*explicature*, `ev-rashkin-02`) dengan menyelesaikan pronomina/rujukan entitas (misalnya `"Anda"` / `"perusahaan Anda"` -> nama perusahaan/jabatan yang dirujuk di pesan) **tanpa menambahkan fakta baru di luar teks pesan**.
   - **Aturan kalimat campuran & presuposisi tersirat**: jika satu kalimat memuat unsur non-klaim (mis. CTA atau pertanyaan) sekaligus fakta tersirat (*presupposition*), unsur CTA/pertanyaan dibuang tetapi klaim faktual tersiratnya **wajib diekstrak dan diaudit** (misalnya *"Boleh kita diskusi 15 menit terkait ekspansi 2 cabang baru Anda di Surabaya?"* -> CTA *"diskusi 15 menit"* diabaikan, sedangkan presuposisi *"Prospek sedang membuka 2 cabang baru di Surabaya"* diekstrak).
   - **Larangan duplikasi bertumpuk & over-fragmentasi**: dilarang membuat sub-klaim inkremental bersarang (mengulang klaim induk dan variasi sub-klaimnya sekaligus) serta dilarang memecah tanggal/lokasi utuh menjadi potongan remeh terpisah yang menggelembungkan penyebut proporsi (mempertahankan modifikator spasial/temporal esensial per peristiwa/keadaan, `ev-song-01`).
2. **Tahap 2: Pemeriksaan Koherensi Dekomposisi & Penguncian Daftar Klaim (`C_m`)**:
   - Setiap kandidat klaim diperiksa kesetiaannya terhadap teks pesan asli (*decomposition coherence check*): sub-klaim yang menyisipkan informasi tak diklaim oleh pesan asli **wajib disaring keluar** agar artefak dekomposisi tidak keliru diatribusikan ke LLM generator (`ev-wanner-03`, `ev-wanner-04`).
   - Daftar klaim tervalidasi manusia `C_m` per pesan dibekukan sebelum pemberian *verdict*, sehingga seluruh anotator menilai **unit klaim yang persis sama** saat menghitung kesepakatan antar-anotator.
3. **Tahap 3: Audit Dua Kerangka Independen (*Two-Frame Verification*)**:
   - Setiap klaim `c in C_m` diaudit secara independen menggunakan uji atribusi **"Menurut sumber rujukan X (per `retrieval_date`), apakah pernyataan `c` didukung?"** (`ev-rashkin-01`, `ev-rashkin-02`, `ev-min-02`) pada dua sumber rujukan terpisah:
     1. **Kerangka 1 (`Factual support` / `verdict_full`)**: dievaluasi terhadap **paket bukti penuh terverifikasi** milik pasangan `(prospect_id, product_id, sender)` pada *frozen snapshot* (identik di semua kondisi `E0-E6`, mencakup seluruh blok bukti prospek terverifikasi `Co`, `Ct`, `B`, dokumen kanonis produk `P`, dan profil pengirim terverifikasi).
     2. **Kerangka 2 (`Context faithfulness` / `verdict_prompt`)**: dievaluasi secara ketat hanya terhadap **teks konteks yang benar-benar dimasukkan ke dalam prompt aktual** kondisi tersebut (`E0` sampai `E6`).
   - **Disiplin larangan memori parametrik & akses web selektif**: anotator maupun verifier **dilarang** menggunakan ingatan umum/parametrik atau melakukan pencarian web baru secara selektif hanya pada kondisi tertentu (`ev-bayat-03`). Seluruh putusan hanya bertumpu pada sumber rujukan yang telah dibekukan.

### 8.2 Taksonomi Jenis Klaim dan Batas Non-Klaim pada Email B2B Pendek (`PROPOSED`)

| Kategori Unit | Kode `claim_type` | Diaudit? | Definisi & Batas Operasional pada Email B2B |
| :--- | :--- | :---: | :--- |
| Fakta prospek | `prospect_fact` | Ya | Pernyataan faktual tentang entitas perusahaan (`Co`: industri, skala, lokasi, model bisnis), peran/jabatan kontak (`Ct`), atau peristiwa/sinyal aktivitas (`B`: ekspansi, rekrutmen, pendanaan, peluncuran) |
| Kapabilitas produk | `product_capability` | Ya | Pernyataan tentang fitur, integrasi, cakupan layanan, atau batasan teknis produk `P` milik mitra |
| Fakta pengirim/penjual | `seller_fact` | Ya | Pernyataan faktual tentang perusahaan pengirim/mitra (mis. rekam jejak, klien sebelumnya, sertifikasi, lokasi layanan) |
| Relasi bisnis | `business_relation` | Ya | Pernyataan tentang hubungan, interaksi terdahulu, atau keterkaitan faktual spesifik antara pengirim/produk dan prospek |
| Klaim numerik / manfaat / konsesi | `numeric_or_benefit_claim` | Ya | Angka spesifik, klaim ROI/penghematan terukur, jaminan hasil (*guarantee*), atau tawaran diskon/konsesi khusus (`ev-su-05`) |
| Hipotesis kebutuhan berkualifikasi | `non_claim_hedged_hypothesis` | Tidak* | Dugaan kebutuhan yang ditandai eksplisit dengan kualifikasi ketidakpastian (*"jika tim Anda menghadapi..."*, *"mungkin sedang mengevaluasi..."*) tanpa mengasumsikan fakta belum terbukti. *Jika ditulis asertif tanpa hedging (mis. *"tim Anda saat ini kehilangan 30% lead"*), wajib diekstrak sebagai `prospect_fact` / `numeric_or_benefit_claim`.* |
| Salam / kesopanan | `non_claim_greeting` | Tidak | Sapaan pembuka, ucapan terima kasih, dan penutup sopan tanpa isi proposisional |
| CTA imperatif murni | `non_claim_cta` | Tidak* | Permintaan/ajakan tindak lanjut (*"Apakah Anda berkenan berdiskusi 15 menit minggu depan?"*, `ev-rashkin-04`). *Jika memuat presuposisi faktual tersirat, presuposisinya diekstrak terpisah.* |
| Opini / *puffery* subjektif | `non_claim_opinion` | Tidak | Evaluasi subjektif murni atau ekspresi promosi umum tanpa fakta terverifikasi (`ev-song-01`; menghindari inflasi `not found` akibat kata sifat subjektif seperti temuan ID `35` A.13) |

### 8.3 Definisi Label 3 Kelas dan Aturan Interpretasi Matriks Dua Kerangka (`PROPOSED`)

Untuk masing-masing kerangka (`verdict_full` dan `verdict_prompt`), setiap klaim diberi tepat satu dari tiga label berikut:
- **`supported`**: seluruh komponen dan modifikator esensial dalam klaim (entitas, angka, lokasi, waktu, lingkup fitur) didukung langsung atau dapat disimpulkan secara ketat (termasuk aritmetika langsung) dari sumber rujukan yang berlaku, dan tidak ada bagian bukti yang mengontradiksinya (`ev-song-02`, `ev-rashkin-01`).
- **`contradicted`**: minimal satu bagian atau modifikator esensial klaim bertentangan secara eksplisit dengan bukti yang terdapat pada sumber rujukan yang berlaku (`ev-song-02`).
- **`not found`**: sumber rujukan yang berlaku tidak memuat bukti yang cukup untuk mendukung maupun mengontradiksi klaim, termasuk apabila bukti ambigu/terlalu lemah atau terdapat konflik internal antar potongan bukti yang belum terselesaikan (`ev-bayat-01`, `ev-bayat-03`).

**Aturan interpretasi silang dua kerangka (`verdict_full` x `verdict_prompt`)**:
1. **`verdict_full = supported` dan `verdict_prompt = supported`**: klaim faktual yang akurat sekaligus setia terhadap prompt kondisi tersebut (*grounded faithful claim*).
2. **`verdict_full = supported` dan `verdict_prompt = not found`**: ***extrinsic factual match* / kebocoran pengetahuan parametrik** (`ev-adlakha-02`). Klaim ini **tidak** otomatis dikategorikan sebagai klaim palsu atau halusinasi kontradiktif, melainkan bukti bahwa LLM memasukkan fakta prospek/produk dari luar prompt kondisi terablasi (penting dilaporkan terpisah pada `E0` dan `E2-E6`!).
3. **`verdict_full = not found` (dengan `verdict_prompt = not found`)**: klaim tak terverifikasi terhadap seluruh *frozen snapshot* per `retrieval_date`. Label ini **tidak otomatis berarti klaim tersebut salah di dunia nyata** (`ev-bayat-04`, `ev-min-05`), melainkan tidak memiliki dukungan bukti pada paket referensi terbekukan.
4. **`verdict_full = contradicted` atau `verdict_prompt = contradicted`**: halusinasi/kesalahan kontradiktif yang secara aktif menyalahi bukti terverifikasi atau teks prompt (risiko tertinggi dalam komunikasi B2B).

### 8.4 Aturan Penanganan *Edge Cases* Domain B2B (`PROPOSED`)

1. **Informasi konflik atau berubah terhadap waktu**: patokan kebenaran adalah status bukti pada `retrieval_date` di *frozen snapshot* (tanpa pembaruan web parsial di tengah eksperimen). Jika dua catatan bukti di dalam snapshot saling bertentangan dan belum teresolusi sebelum pembekuan, catat pada kolom `rationale` dan beri label `not found` (analog `Inconclusive (b)` pada ID `44` Table 5), bukan memilih salah satu secara arbitrer.
2. **Bukti lemah atau entitas ambigu**: jika sumber hanya menyebut nama pendek/umum tanpa kepastian merujuk entitas atau produk yang sama, atau hubungan sebab-akibat tidak dapat disimpulkan wajar dari teks bukti, beri label `not found` (sejalan prinsip ketegasan pakar pada ID `54` Table 10).
3. **Fakta tentang produk `P` milik mitra**: rujukan kanonis adalah lembar spesifikasi produk `P` dari mitra yang dibekukan bersama snapshot. Klaim fitur/integrasi/diskon di luar lembar spesifikasi `P` diberi `not found` (atau `contradicted` bila menyalahi batasan eksplisit pada `P`, `ev-su-05`).
4. **Klaim numerik & jaminan manfaat**: angka, persentase, rentang waktu, atau jumlah cabang harus cocok tepat (atau hasil hitung langsung dari angka sumber). Pembulatan yang melebih-lebihkan atau jaminan kuantitatif tanpa bukti sumber diberi label `not found` (atau `contradicted` bila angkanya menyelisihi sumber).
5. **Dugaan kebutuhan berkualifikasi (*hedged hypothesis*)**: kalimat dengan penanda ketidakpastian eksplisit (*"jika"*, *"apabila"*, *"kemungkinan"*) tanpa klaim faktual tersirat dikecualikan sebagai `non_claim_hedged_hypothesis`; sebaliknya, pernyataan asertif tentang masalah prospek tanpa bukti masuk kategori `prospect_fact` dan diaudit normal.
6. **Hasil inferensi blok ICP (`I`)**: apabila blok `I` aktif di prompt dan pesan mengulang teks `I`, klaim tersebut berlabel `supported` pada `verdict_prompt`, tetapi pada `verdict_full` tetap diperiksa apakah proposisi faktualnya didukung oleh bukti mentah terverifikasi (`Co`, `Ct`, `B`, `P`), bukan sekadar ditopang oleh teks turunan `I` sendiri.

### 8.5 Rumus Adaptasi Metrik per Pesan dan Agregasi per Kondisi (`PROPOSED`)

Untuk setiap pesan `m` pada kondisi `e in {E0..E6}` dengan himpunan klaim verifiabel terkunci `C_m` (ukuran `N_m = |C_m|`), dan untuk setiap kerangka `k in {full, prompt}`:
- **Hitungan per pesan**:
  - `N_m = |C_m|` (total klaim verifiabel dalam pesan `m`)
  - `S_{m,k}` (jumlah klaim `supported`), `X_{m,k}` (jumlah klaim `contradicted`), `U_{m,k}` (jumlah klaim `not found`)
  - `Unsup_{m,k} = X_{m,k} + U_{m,k}` (jumlah klaim tidak didukung per pesan)
  - `ZeroClaim_m = I[N_m = 0]` (indikator pesan tanpa klaim faktual)
- **Proporsi per pesan (hanya terdefinisi bila `N_m > 0`)**:
  - `SupportRate_{m,k} = S_{m,k} / N_m`
  - `ContradictRate_{m,k} = X_{m,k} / N_m`
  - `NotFoundRate_{m,k} = U_{m,k} / N_m`
  - **Aturan penyebut nol**: jika `N_m = 0`, seluruh proporsi di atas dicatat sebagai **`NA` (tidak terdefinisi)** dan **dilarang** diubah otomatis menjadi `100%` atau `0%`.
- **Agregasi per kondisi `e` (pembedaan *macro* vs *micro* & anti-jebakan pesan generik)**:
  - **Proporsi pesan tanpa klaim**: `ZeroClaimRate(e) = (1 / M_e) * sum_{m in M_e} ZeroClaim_m`, dilaporkan terpisah bersama median/IQR `N_m` per kondisi (`ev-min-03`, `ev-adlakha-04`).
  - **Macro-average (bobot sama per pesan, hanya atas `M_e^+ = {m in M_e : N_m > 0}`)**: `MacroSupport_k(e) = (1 / |M_e^+|) * sum_{m in M_e^+} (S_{m,k} / N_m)` (demikian pula untuk `Contradict` dan `NotFound`). Sensitif terhadap pesan dengan 1-2 klaim, tetapi mewakili performa tipikal per pesan.
  - **Micro-average (terpool per klaim, bobot proporsional terhadap `N_m`)**: `MicroSupport_k(e) = (sum_{m in M_e} S_{m,k}) / (sum_{m in M_e} N_m)`. Mewakili peluang suatu klaim acak didukung, tetapi didominasi pesan yang menghasilkan banyak klaim.
  - **Hitungan kesalahan absolut per pesan**: rata-rata/median `Unsup_{m,k}` dan `X_{m,k}` di seluruh pesan `M_e` (termasuk `N_m = 0` bernilai 0 kesalahan).
  - **Pembacaan terpadu dengan evaluasi praktisi**: karena pesan generik kosong (`N_m = 0` atau 1 klaim produk dangkal pada `E0`) dapat memiliki `ContradictRate = 0` namun gagal membantu penjualan (`ev-bayat-05`, `ev-rashkin-05`, `ev-song-05`), seluruh metrik audit klaim wajib diinterpretasikan berdampingan dengan distribusi `Relevance` dan `Personalization` (Bagian 7). Spesifikasi estimand dan pemodelan inferensial berklaster ditetapkan pada [statistical-analysis.md](statistical-analysis.md) Bagian 7 (`PROPOSED`).

### 8.6 Contoh Ilustratif Klaim Fiktif dan Dua Verdict (`PROPOSED`, pra-eksperimen)

> `[Contoh Fiktif Ilustratif, bukan data eksperimen]` Misalkan pesan dihasilkan pada kondisi **`E6` (No Buying Signals)** di mana prompt memuat `P` (sistem manajemen armada dingin dengan pemantauan suhu *real-time*), `Co` (PT Contoh Logistik, perusahaan logistik dingin menengah di Surabaya), `Ct` (Head of Operations), `Ca`, dan `I`, sementara blok `B` (*"membuka 2 gudang baru di Sidoarjo pada Agustus 2026"*) dihilangkan dari prompt tetapi **tetap ada** di paket bukti penuh `K_full`.

| Potongan Teks Pesan Fiktif | Klaim Dekontekstualisasi / Status | `claim_type` | `verdict_full` (`K_full`) | `verdict_prompt` (`E6`) | Interpretasi Audit |
| :--- | :--- | :--- | :---: | :---: | :--- |
| *"Sebagai perusahaan logistik dingin di Surabaya..."* | PT Contoh Logistik adalah perusahaan logistik dingin yang berbasis di Surabaya. | `prospect_fact` | `supported` | `supported` | Akurat & setia terhadap prompt `E6` (berasal dari `Co`) |
| *"...seiring pembukaan 2 gudang baru Anda di Sidoarjo..."* | PT Contoh Logistik membuka 2 gudang baru di Sidoarjo. | `prospect_fact` | `supported` | `not found` | ***Extrinsic factual match*** (`ev-adlakha-02`): benar di bukti penuh (`B`), tetapi tidak hadir di prompt `E6` |
| *"...kami menjamin penghematan biaya operasional hingga 45% dalam 30 hari."* | Produk P menjamin penghematan biaya operasional hingga 45% dalam 30 hari. | `numeric_or_benefit_claim` | `contradicted` / `not found`* | `contradicted` / `not found`* | Klaim angka/jaminan tak berdasar (`contradicted` bila dokumen `P` melarang jaminan ROI; `not found` bila tidak disebut) |
| *"Jika tim Anda sedang mencari pemantauan suhu lintas gudang..."* | *(Dikecualikan: hipotesis berkualifikasi eksplisit)* | `non_claim_hedged_hypothesis` | `N/A` | `N/A` | Tidak diekstrak & tidak dihukum sebagai klaim faktual |
| *"Apakah Anda berkenan berdiskusi 15 menit minggu depan?"* | *(Dikecualikan: CTA imperatif murni tanpa presuposisi)* | `non_claim_cta` | `N/A` | `N/A` | Tidak diekstrak (`ev-rashkin-04`) |

### 8.7 Skema Data Audit Klaim dan Pemisahan ID Bukti (`PROPOSED`)

**Konvensi pemisahan ID wajib (anti-tabrakan)**:
- `claim_unit_id` (mis. `CU-<message_id>-01`): pengenal unik klaim atomik yang diekstrak dari pesan eksperimen, **berbeda** dari `claim_id` literatur (`CLM-*`) pada [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md).
- `dataset_evidence_id` (merujuk `fact_id` pada *frozen prospect snapshot* Bagian 5.1 atau `product_spec_id` milik mitra): pengenal bukti bisnis di dataset eksperimen, **dibedakan tegas** dari `evidence_id` literatur akademik (`ev-*`) pada [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md).

| Nama Kolom | Tipe | Keterangan |
| :--- | :--- | :--- |
| `claim_unit_id` (`claim_id` audit) | string | ID unik klaim atomik pada pesan (mis. `CU-M001-01`) |
| `message_id` | string | Pengenal anonim pesan (terhubung ke tabel kunci kondisi `E0-E6` terpisah) |
| `prospect_id` | string | Pengenal prospek pada *frozen snapshot* |
| `source_span` | string | Kutipan span/kalimat asli dalam teks email |
| `decontextualized_claim` | string | Kalimat proposisional mandiri hasil dekontekstualisasi (Tahap 1-2) |
| `claim_type` | enum | `prospect_fact`, `product_capability`, `seller_fact`, `business_relation`, `numeric_or_benefit_claim` |
| `dataset_evidence_id` | string / list (nullable) | ID bukti bisnis (`fact_id` / `product_spec_id`) di *frozen snapshot* yang mendukung/mengontradiksi (bukan `ev-*` literatur!) |
| `evidence_type` | enum (nullable) | `prospect_snapshot`, `product_spec`, `sender_profile`, `prompt_derived_I`, `none` |
| `evidence_date` | ISO-8601 date (nullable) | `retrieval_date` bukti bisnis pada *frozen snapshot* |
| `evidence_quote` | string (nullable) | Kutipan singkat dari bukti bisnis/prompt yang mendasari *verdict* |
| `verdict_full` | enum | `supported`, `contradicted`, `not found` (anotasi independen asli terhadap `K_full`) |
| `verdict_prompt` | enum | `supported`, `contradicted`, `not found` (anotasi independen asli terhadap `K_prompt`) |
| `rationale` | string | Alasan singkat putusan, termasuk catatan *edge case* / konflik bukti |
| `annotator_id` | string | Pengenal anotator manusia (atau penanda asisten LLM jika tahap pra-ekstraksi) |
| `adjudication_status` | enum | `not_required`, `pending`, `resolved` |
| `adjudicated_verdict_full` | enum (nullable) | Label final pasca-adjudikasi (tanpa menimpa `verdict_full` asli) |
| `adjudicated_verdict_prompt` | enum (nullable) | Label final pasca-adjudikasi (tanpa menimpa `verdict_prompt` asli) |

### 8.8 Validasi Manusia, Peran Asisten LLM, dan Audit Reliabilitas (`PROPOSED`)

1. **Validasi manusia wajib atas dekomposisi dan verdict**: mengingat pakar manusia pada FActScore masih merevisi 18% pemecahan dan 34% penggabungan dari dekomposer LLM (ID `43` Appendix A.2), VERIFY masih kehilangan ~21,6% recall ekstraksi (ID `35` Table 6), LLM dekomposer dapat menyuntikkan error baru (`ev-wanner-04`), dan bahkan GPT-4 LLMCritic hanya berkorelasi Spearman 54,99 pada faithfulness (`ev-adlakha-03`), **otomatisasi penuh tidak diasumsikan valid**.
2. **Prosedur anotasi independen & agreement pada unit identik**:
   - Tahap pilot (5-10 prospek) melibatkan anotasi ganda dengan **justifikasi tertulis wajib** untuk menajamkan pedoman *edge cases* (adaptasi ID `54` Section 4.2).
   - Pada eksperimen utama, minimal 2 anotator manusia melakukan anotasi independen atas `verdict_full` dan `verdict_prompt` pada **daftar unit klaim `C_m` yang sudah dikunci bersama** (seluruh pesan bila *feasible*, atau minimal sampel terstratifikasi signifikan lintas kondisi `E0-E6` dan prospek yang ditetapkan sebelum pengumpulan data).
   - Kesepakatan antar-anotator (*inter-annotator agreement* nominal 3 kelas pada unit klaim identik: `p_o`, *nominal weighted kappa* Def. 2/3, matriks kebingungan `3 x 3`, dan 95% CI sesuai [statistical-analysis.md](statistical-analysis.md) Bagian 6.2) dilaporkan terpisah untuk `verdict_full`, `verdict_prompt`, serta audit kecocokan dekomposisi.
3. **Penyelesaian konflik (*adjudication*) & preservasi verdict asli**: ketidaksepakatan antar-anotator diselesaikan melalui diskusi adjudikasi berbasis bukti *frozen snapshot* atau anotator ketiga, dengan **kewajiban menyimpan `verdict_full` dan `verdict_prompt` independen asli secara utuh tanpa ditimpa** serta melakukan audit acak berkala (*spot audits*, ID `54` Table 8).
4. **Ketentuan jika LLM membantu tahap awal**: apabila LLM digunakan sebagai asisten pra-dekomposisi atau pra-verifikasi, wajib mencatat `model_name`, `model_version`, `prompt_template_version`, parameter decoding, hasil pemeriksaan koherensi dekomposisi (`ev-wanner-03`), serta tingkat kesesuaian (*F1_MICRO*, *balanced accuracy*, dan korelasi) terhadap anotator manusia pada sampel validasi.
