# Business Logic: NexLeads Supporting System

Dokumen ini adalah otoritas kanonis untuk alur operasional produk NexLeads sebagai **sistem pendukung penelitian**. Peran NexLeads dalam skripsi dibatasi secara tegas pada penyediaan data prospek terverifikasi (*frozen snapshot*), penyusunan konteks, dan generasi draf pesan untuk eksperimen *Context Ablation*; penelitian ini **bukan** evaluasi sistem produksi *end-to-end* dan **tidak** menguji efektivitas komersial pengiriman pesan (lihat [research-requirements.md](research-requirements.md)).

> **Status Bukti & Validasi (`PROPOSED` / `PENDING`)**: Alur produk 11 tahap ditetapkan sebagai konteks sistem pendukung (`DECIDED`), namun spesifikasi metode pendukung (IR/query expansion, ekstraksi informasi, *entity resolution*, *evidence verification*, aturan ICP, dan WSM) berstatus `PROPOSED` serta belum divalidasi secara empiris pada data mitra. Seluruh bobot, ambang batas (*threshold*), dan sumber data operasional wajib dikunci bersama mitra sebelum pembekuan dataset eksperimen.

## 1. Alur Operasional Sales Pipeline (11 Tahap) dan Batas Eksperimen

```text
1. Product configuration
  -> 2. Campaign configuration (terkait 1 produk)
  -> 3. Lead discovery (multi-source legal/diizinkan)
  -> 4. Multi-source data enrichment
  -> 5. Deduplication / entity resolution
  -> 6. Evidence verification
  -> 7. Mandatory ICP filtering (pass / fail / unknown)
  -> 8. ICP scoring & ranking (WSM; dijalankan 1x pra-eksperimen)
       ==== [FREEZE BOUNDARY: Verified Prospect Dataset Snapshot] ====
  -> 9. Context construction (pembentukan blok P, Ca, Co, Ct, I, B & kondisi E0-E6)
  -> 10. Outreach drafting (generasi draf LLM; eksperimen: kanal email)
  -> 11. Human review (operasional mitra: tinjau/edit/kirim; TERPISAH dari evaluasi riset blinded)
```

### 1.1 Audit Stage-by-Stage Seluruh 11 Tahap Pipeline Pendukung

Tabel berikut memetakan secara transparan desain operasional setiap tahap, status dukungan literatur lokal saat ini (**bukti langsung**, **transfer lintas domain**, atau **belum ada bukti lokal**), serta hubungannya dengan eksperimen inti *Context Ablation*.

| No | Tahap | Input | Proses / Metode (`PROPOSED`) | Output | Kebutuhan Data | Alternatif | Asumsi Utama | Risiko Utama | Status Bukti Lokal | Hubungan ke Eksperimen |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Product configuration** | Dokumen produk mitra | Kurasi terstruktur `P` (deskripsi, fitur, manfaat, *value proposition*, masalah bisnis) | Profil produk baku `P` | Spesifikasi produk resmi & batas klaim mitra | Ekstraksi otomatis brosur tanpa kurasi | Spesifikasi produk stabil & disetujui mitra | Klaim fitur ambigu/berlebih memicu halusinasi pada `E0-E6` | *Transfer lintas domain* (dasar input produk tetap; `ev-srivastava-02`) | **Kontrol konstan (`P` tetap aktif di seluruh `E0-E6`)** |
| 2 | **Campaign configuration** | `P` + strategi target mitra | Penetapan target industri, wilayah, peran kontak, kanal, kriteria *mandatory* & berbobot | Konfigurasi kampanye `Ca` & skema ICP | Preferensi pasar & definisi ICP mitra | Segmentasi berbasis klaster CRM historis | Target pasar & peran pengambil keputusan terdefinisi | Parameter `Ca` terlalu spesifik menyalin atribut `Co`/`Ct` (bocor blok) | *Transfer lintas domain* (praktik B2B `ev-kshirsagar-01`; *context engineering* `ev-mei-01`) | **Masukan blok `Ca` (diablasi pada `E2`)**; sumber aturan *discovery* & ICP |
| 3 | **Lead discovery** | `P`, `Ca`, daftar sumber legal | *Information retrieval* & *query expansion* multi-sumber legal (API/direktori/web publik) | Daftar kandidat perusahaan mentah + `query_id` | Akses API/sumber publik yang diizinkan ToS | Satu direktori tunggal (mis. Google Maps) atau daftar CRM beli jadi | Prospek target memiliki jejak informasi publik | **Bias visibilitas daring** (`ev-shi-04`), cakupan timpang, gagal API/paginasi | **Bukti langsung (parsial)**: fusi multi-sumber B2B unggul (`ev-shi-01`, `ev-shi-02`); *query expansion* **belum ada bukti lokal** (`Carpineto 2012 PENDING`) | **Sistem pendukung** (pembentuk *sampling frame* pra-freeze; **bukan** metode inti yang diuji) |
| 4 | **Multi-source data enrichment** | Daftar kandidat perusahaan | Ekstraksi terstruktur (`information extraction`) profil `Co`, kontak profesional `Ct`, dan sinyal `B` | Catatan atribut mentah + URL/kutipan sumber | Situs resmi, berita bisnis, profil profesional publik | Pengayaan manual 100% atau vendor data pihak ketiga | Sumber publik cukup menggambarkan kondisi bisnis terkini | Galat ekstraksi LLM (*overgeneralization* & *missing evidence*, `ev-zhangl-01`), data usang | *Transfer lintas domain*: risiko ekstraksi nyata (`ev-zhangl-01`, `ev-zhangl-05`) & verifikasi profil (`ev-shi-02`) | **Sistem pendukung** (penghasil kandidat fakta `Co`, `Ct`, `B` sebelum verifikasi) |
| 5 | **Deduplication / entity resolution** | Catatan mentah multi-sumber | Normalisasi entitas & pencocokan deterministik/kemiripan (domain, nama legal, alamat, ID) | Satu entitas kanonis per perusahaan & kontak | Kunci entitas (domain, nama ternormalisasi, lokasi) | Deduplikasi manual murni atau *clustering* ML penuh | Setiap perusahaan target dapat direkonsiliasi ke 1 ID unik | *False merge* (dua entitas beda digabung) atau *false split* (duplikat masuk sampel) | **Belum ada bukti lokal** (`Elmagarmid 2007` & `Christophides 2020 PENDING` di `search-log.md`) | **Sistem pendukung** (menjamin independensi unit `prospect` pada eksperimen) |
| 6 | **Evidence verification** | Catatan atribut hasil *enrichment* | Verifikasi berbasis bukti (*criteria/evidence-grounded*), resolusi konflik sumber, cek tanggal, pisahkan fakta vs inferensi | Fakta berstatus `verified`/`not_yet_verified`/`conflicting` + kutipan & tanggal | Kutipan verbatim sumber, `retrieval_date`, `event_date` | Menerima keluaran ekstraksi LLM tanpa verifikasi | Sumber primer (situs resmi/rilis resmi) lebih otoritatif dari direktori sekunder | Sumber saling bertentangan (`ev-guo-03`), fakta usang (`ev-guo-04`), inferensi dianggap fakta (`ev-zhangl-05`) | **Bukti langsung (parsial)** & *transfer lintas domain* (`ev-shi-03`, `ev-guo-01..04`, `ev-zhangl-05`) | **Sistem pendukung kritis** (membentuk `K_full` terverifikasi bagi *frozen snapshot* & audit klaim) |
| 7 | **Mandatory ICP filtering** | Entitas terverifikasi + aturan *mandatory* | *Rule-based filtering* 3 nilai (`pass` / `fail` / `unknown`) sebelum pemeringkatan | Himpunan prospek layak kualifikasi (`mandatory_pass`) | Aturan wajib eksplisit dari mitra | Penyaringan berbasis skor ambang semata tanpa syarat wajib | Kriteria wajib dapat dievaluasi jelas dari bukti tersedia | Menghukum `unknown` sebagai `fail` secara diam-diam (`ev-kshirsagar-03`) atau meloloskan prospek tak layak | *Transfer lintas domain* (catatan kualitatif praktik B2B `ev-kshirsagar-03`; studi kasus *low-rigor*) | **Sistem pendukung** (filter inklusi sebelum ranking; dicatat pada alur seleksi sampel) |
| 8 | **ICP scoring & ranking (WSM)** | Prospek `mandatory_pass` + rubrik & bobot | *Weighted Sum Model* `S_i = sum w_j r_{ij}` (1x pra-eksperimen) + cek sensitivitas bobot | Skor ICP & peringkat prospek untuk seleksi sampel | Bobot bisnis mitra (`sum w_j = 1`), rubrik `r_{ij}`, aturan *missing* | TOPSIS, AHP, atau *ML predictive lead scoring* (`González-Flores 2025 PENDING`) | Kriteria aditif dan kompensatori memadai sebagai alat bantu prioritas | *False precision*, **bias seleksi *top-ranked***, sensitivitas bobot/data hilang | **Belum ada bukti lokal formal MCDA** (`Fishburn 1967`, `Triantaphyllou 2000 PENDING`); prinsip kehati-hatian kualitatif di `ev-kshirsagar-01..02` | **Sistem pendukung** (dijalankan **1x pra-freeze**; **bukan** metode inti yang diuji; skor WSM tidak dibocorkan ke `I`) |
| 9 | **Context construction** | *Frozen snapshot* + konfigurasi `E0-E6` | Pemetaan fakta ke blok `P, Ca, Co, Ct, I, B` berurutan kanonis, hapus blok non-aktif, cek anti-overlap | 7 paket prompt terkontrol (`E0`..`E6`) per prospek | Skema blok & aturan kepemilikan fakta terkunci | *Add-one-in*, *swap-context*, atau *full factorial* | Blok tersisa identik (*byte-identical*) dan minim kebocoran | Kebocoran fakta lintas blok (terutama via `I` atau `Ca`) dan bias posisi *lost-in-the-middle* (`ev-mei-03`) | **Bukti langsung & adaptasi kuat** (`ev-mei-01..03`, `ev-srivastava-01..05`, `ev-salemi-01..02`, `ev-wallat-03`) | **INTI EKSPERIMEN (variabel independen `context_configuration` `E0-E6`)** |
| 10 | **Outreach drafting** | Prompt kondisi `E0-E6` + parameter model beku | Generasi draf email lewat 1 model LLM terpin versi dalam sesi *stateless* independen | Draf pesan + log token/latensi/prompt | Satu versi model LLM terkunci & templat prompt beku | Multi-model ensemble atau *fine-tuned/steered* model | Parameter decoding & sesi independen terkontrol di seluruh kondisi | Halusinasi personalisasi (`ev-sun-01..02`), *over-selection* konteks (`ev-zhangl-02..03`), *post-rationalization* (`ev-wallat-01`) | **Bukti langsung & kontra-bukti lintas domain** (`ev-sun-01..03`, `ev-zhangl-01..03`, `ev-wallat-01..04`, Batch 1-3) | **INTI EKSPERIMEN (penghasil unit observasi `message` untuk dievaluasi)** |
| 11 | **Human review (operasional)** | Draf pesan + *Audit Trail* ringkas | Peninjauan, penyuntingan, dan keputusan kirim/tolak oleh staf penjualan mitra | Keputusan operasional (di luar eksperimen skripsi) | Panduan review mitra & akses bukti sumber | Pengiriman otomatis penuh tanpa tinjauan manusia (**ditolak**) | Pengawasan manusia wajib sebelum kontak eksternal (`ev-sun-04`, `ev-wallat-04`) | Salah mencampur review operasional dengan penilaian ilmiah *blinded* | *Transfer lintas domain* (`ev-sun-04`, `ev-wallat-04`, `ev-zhangl-04`) | **Fitur produk operasional; TERPISAH tegas dari *Blinded Research Evaluation*** (Bagian 6) |

## 2. Definisi Konfigurasi Bisnis

### 2.1 Product Configuration (`P`)
Memuat informasi produk atau layanan mitra yang dijaga konstan pada seluruh kondisi eksperimen (`E0-E6`), mencakup:
- Deskripsi produk/layanan
- Manfaat utama (*benefits*) dan fitur konkret (*features*)
- *Value proposition* dan permasalahan bisnis yang dapat ditangani produk
- **Daftar batas klaim (*prohibited claims*)**: klaim yang dilarang dibuat model (mis. jaminan persentase ROI, sertifikasi yang tidak dimiliki, atau integrasi yang tidak ada) untuk menjadi rujukan audit `contradicted` pada [methodology.md](methodology.md) Bagian 8.

### 2.2 Campaign Configuration (`Ca`)
Terkait dengan satu produk tertentu dan memuat:
- Target wilayah (*location*) dan target industri (*industry*)
- Prioritas kanal komunikasi (rekomendasi eksperimen: **email**; WhatsApp tetap fitur produk di luar eksperimen)
- Target peran/jabatan kontak (*contact role*)
- Kriteria wajib (*mandatory ICP criteria*) dan kriteria ICP berbobot (*weighted ICP criteria*)

## 3. Spesifikasi Mendalam: Lead Discovery (`PROPOSED`)

Tahap *Lead Discovery* bertugas membangun daftar kandidat perusahaan dari sumber publik/profesional yang legal dan diizinkan untuk membentuk *sampling frame* awal sebelum pengayaan data.

1. **Prinsip multi-sumber legal (tanpa *platform lock-in*)**:
   - Sistem **tidak** mengunci Google Maps atau satu direktori komersial sebagai sumber tunggal. Bukti benchmark *PeopleSearchBench* pada skenario *B2B sales prospecting* menunjukkan arsitektur fusi multi-sumber mengungguli pencarian domain tunggal karena banyak pengambil keputusan B2B tidak memiliki profil lengkap di satu basis data saja (`ev-shi-01`, `ev-shi-02`).
   - Sumber yang diizinkan mencakup API pencarian/direktori bisnis resmi sesuai *Terms of Service* (ToS), registri perusahaan publik, situs resmi perusahaan, siaran pers/berita bisnis publik, dan data prospek sah yang disediakan langsung oleh mitra. *Scraping* data privat atau pelanggaran kontrol akses **dilarang** (`ev-shi-05`).
2. **Strategi perumusan & perluasan kueri (*query formulation & expansion*)**:
   - Kueri awal diturunkan secara sistematis dari konfigurasi `P` dan `Ca` (kombinasi sinonim sektor industri, wilayah geografis, skala perusahaan, serta istilah kebutuhan yang relevan dengan solusi `P`).
   - Variasi kata kunci dan *query expansion* didokumentasikan per `query_id` agar reproduktif (status bukti lokal: **belum ada bukti lokal**; rujukan standar Carpineto & Romano 2012 tercatat sebagai kandidat `PENDING` di [search-log.md](search-log.md)).
3. **Retrieval, paginasi, dan batas cakupan (*coverage*)**:
   - Setiap kueri mencatat parameter pencarian, batas halaman (*pagination depth* / `top-K` per sumber), jumlah hasil mentah, dan jumlah hasil unik baru.
   - Seperti dicatat pada keterbatasan `top-15` di ID `28` (PDF p. 7), pembatasan *top-K* dan perbedaan algoritma pengindeksan tiap sumber memengaruhi cakupan (*coverage*) dan wajib dicatat sebagai bagian dari *sampling frame*.
4. **Deduplikasi lintas sumber (*entity resolution*)**:
   - Kandidat dari beberapa kueri dan sumber disatukan menggunakan kunci normalisasi bertingkat: (a) domain situs resmi ternormalisasi (`root_domain`), (b) nama legal perusahaan ternormalisasi (menghapus variasi `PT`, `Tbk`, tanda baca, spasi), dan (c) pencocokan gabungan nama + kota/wilayah untuk perusahaan tanpa domain jelas. Kasus meragukan masuk antrean verifikasi manual sebelum digabung (status bukti lokal: **belum ada bukti lokal**; rujukan Elmagarmid et al. 2007 dan Christophides et al. 2020 tercatat `PENDING` di [search-log.md](search-log.md)).
5. **Penanganan kegagalan (*failure handling*) dan provenance**:
   - Kegagalan HTTP/API, *rate limit*, halaman tidak tersedia, atau respons kosong dicatat dalam log eksekusi (`failed_fetch`, `timeout`, `empty_result`) tanpa menghentikan seluruh batch dan tanpa mengisi data dengan tebakan.
   - Setiap kandidat menyimpan `discovery_record_id`, `query_id`, `source_name`, `source_url`, dan `retrieval_date`.
6. **Batas klaim kualitas prospek**:
   - Daftar hasil *Lead Discovery* **bukan** sensus seluruh pasar B2B target dan **tidak** mengklaim representasi tanpa bias. Pencarian berbasis web publik secara inheren condong ke perusahaan dan profesional dengan visibilitas daring lebih tinggi (*online visibility bias*, `ev-shi-04`), sehingga batas cakupan ini wajib dilaporkan pada bab metodologi.

## 4. Spesifikasi Mendalam: Multi-Source Data Enrichment & Evidence Verification (`PROPOSED`)

Tahap ini memperkaya tiap entitas unik dari *Lead Discovery* menjadi catatan terstruktur yang siap diverifikasi dan dibekukan untuk eksperimen.

1. **Ekstraksi terstruktur dan risiko galat ekstraksi**:
   - Atribut perusahaan (`Co`), profil kontak profesional (`Ct`), dan sinyal bisnis/kejadian (`B`) diekstrak ke skema bidang eksplisit beserta `source_url_or_doc` dan kutipan teks (*verbatim snippet*).
   - Bukti empiris pada data manusia nyata menunjukkan bahwa ekstraksi atribut oleh LLM tanpa verifikasi sangat rentan terhadap *overgeneralization* (53,9% dari galat) dan *missing evidence* (20,3%) (`ev-zhangl-01`, `ev-zhangl-05`). Oleh karena itu, seluruh hasil ekstraksi otomatis diperlakukan sebagai **kandidat atribut**, bukan fakta sah, sampai melewati tahap *Evidence Verification*.
2. **Normalisasi entitas dan resolusi konflik antarsumber**:
   - Atribut ternormalisasi mencakup skala karyawan (rentang baku), kategori industri, lokasi kantor pusat/cabang, serta jabatan kontak.
   - Sebagaimana ditegaskan literatur *automated fact-checking*, tidak semua sumber sama kredibelnya dan sumber yang kredibel sekalipun dapat saling bertentangan (`ev-guo-03`). Hierarki resolusi konflik yang diusulkan (`PROPOSED`):
     1. **Tier 1 (Primer perusahaan)**: situs resmi perusahaan, laporan tahunan/rilis pers resmi, halaman karier resmi, atau registri badan usaha resmi.
     2. **Tier 2 (Sekunder terverifikasi)**: media berita bisnis bereputasi atau siaran resmi mitra/asosiasi industri.
     3. **Tier 3 (Agregat/direktori)**: direktori bisnis umum atau ringkasan pihak ketiga.
   - Apabila dua sumber pada tier setara saling bertentangan (mis. jumlah karyawan atau status jabatan berbeda) tanpa bukti pembaruan lebih mutakhir, catatan ditandai `verification_status = conflicting` dan **tidak** dimasukkan ke blok fakta `verified` hingga direkonsiliasi manual.
3. **Pencatatan tanggal kejadian (`event_date`) vs tanggal pengambilan (`retrieval_date`)**:
   - Verifikasi terdahulu dapat menjadi usang (*outdated*) dan menyesatkan seiring waktu (`ev-guo-04`). Setiap catatan wajib menyimpan `retrieval_date`, sedangkan sinyal aktivitas (`B`) dan jabatan kontak (`Ct`) wajib menyimpan `event_date` (tanggal publikasi berita/lowongan/ekspansi/pembaruan profil) agar sinyal kedaluwarsa di luar jendela kampanye tidak dimasukkan sebagai kejadian terkini.
4. **Standar bukti *buying signal* (`B`)**:
   - Sebuah item hanya sah masuk blok `B` apabila memuat: (a) peristiwa atau sinyal aktivitas bisnis yang teramati secara konkret (mis. pembukaan cabang, pendanaan, perekrutan peran terkait, peluncuran proyek/lini baru), (b) `source_url_or_doc` yang dapat diakses, (c) `event_date` dalam jendela waktu kampanye, dan (d) `quote` pendukung. Asumsi kebutuhan umum sektor (mis. *"perusahaan logistik biasanya membutuhkan otomasi"*) **ditolak** sebagai *buying signal*.
5. **Minimalisasi data kontak profesional (`Ct`)**:
   - Hanya mengumpulkan informasi profesional publik yang diperlukan untuk konteks B2B (nama profesional bila relevan, jabatan/peran, unit/departemen, lingkup tanggung jawab yang terlihat secara publik, dan saluran kontak bisnis seperlunya); **dilarang** mengumpulkan data pribadi sensitif, media sosial personal non-profesional, atau atribut demografis yang tidak relevan (`ev-shi-05`).
6. **Status verifikasi dan tingkat keyakinan (*verification status & confidence*)**:
   - Mengikuti semantik berbasis bukti `supported`/`refuted by evidence` alih-alih klaim kebenaran absolut (`ev-guo-02`), validasi *criteria-grounded* (`ev-shi-03`), dan pembedaan ketiadaan bukti dari ketidakcocokan (`ev-kshirsagar-03`), setiap fakta diberi status:
     - `verified`: didukung langsung oleh kutipan sumber eksplisit yang sesuai entitas dan masih dalam jendela waktu berlaku.
     - `partially_verified`: bukti parsial atau sumber Tier 3 saja (tidak dipakai sebagai fakta utama eksperimen tanpa konfirmasi tambahan).
     - `not_yet_verified`: bukti belum ditemukan (bukan bukti negatif).
     - `conflicting`: terdapat kontradiksi antar-sumber yang belum terselesaikan.
     - `rejected`: terbukti keliru, salah entitas, kedaluwarsa, atau berupa inferensi tanpa sumber.
7. **Pemisahan keras: Fakta Terverifikasi vs Inferensi *Pain Points* vs Turunan Skor WSM**:
   - **Fakta terverifikasi (`verified_fact`)**: pernyataan yang memiliki `source_url_or_doc` dan `quote` terverifikasi; hanya tipe ini yang sah mengisi blok `Co`, `Ct`, dan `B`.
   - **Inferensi kebutuhan / *pain points* (`inferred_pain_point`)**: dugaan tantangan internal perusahaan yang dihasilkan dari analisis LLM/analis **dilarang** disimpan sebagai fakta terverifikasi (`ev-zhangl-05`; sejalan pula dengan peringatan kualitatif `ev-kshirsagar-03` dan ID `52` p. 5 agar tidak mengklaim masalah internal yang belum diungkapkan prospek). Pada eksperimen `E0-E6`, inferensi *pain point* tidak disuntikkan ke blok `Co`/`Ct`/`B`.
   - **Turunan skor WSM (`wsm_score_derivative`)**: angka skor total `S_i` dan peringkat WSM hanya digunakan pada tahap pra-freeze untuk memilih sampel prospek dan **dilarang** disuntikkan ke blok `I` saat eksperimen agar tidak membocorkan informasi `Co` dan `B` ke dalam `I` (selaras dengan aturan anti-duplikasi dan kepemilikan tunggal fakta pada [methodology.md](methodology.md) Bagian 2 dan 4.2).

## 5. Spesifikasi Mendalam: Mandatory ICP Filtering & WSM Ranking (`PROPOSED`)

Tahap kualifikasi memisahkan secara ketat penyaringan syarat mutlak (*mandatory filtering*) dari pemeringkatan prioritas berbobot (*WSM ranking*). **WSM adalah metode pendukung yang dijalankan satu kali pra-eksperimen, bukan metode inti yang diuji pada skripsi ini.**

### 5.1 Mandatory ICP Filtering (`pass` / `fail` / `unknown`)
- Mengevaluasi aturan deterministik wajib dari konfigurasi mitra (mis. badan usaha aktif, beroperasi pada wilayah layanan legal mitra, termasuk industri yang dapat dilayani, bukan kompetitor/klien eksisting, tidak berstatus *opt-out / do-not-contact*).
- Menggunakan evaluasi tiga status (`pass`, `fail`, `unknown` / `"not yet verified"`). Sesuai prinsip kehati-hatian pada `ev-kshirsagar-03`, status `unknown` **tidak** langsung disamakan dengan `fail` (ketidakcocokan), melainkan dipisahkan secara eksplisit: prospek `unknown` masuk daftar pengecekan tambahan pra-freeze atau dicatat terpisah dalam diagram alir eksklusi sampel agar tingkat kelengkapan data tetap transparan.

### 5.2 Formulasi, Normalisasi, Rubrik, Missingness, Tie, dan Sensitivitas WSM (`PROPOSED`)

$$S_i = \sum_{j=1}^{m} w_j \cdot r_{ij}, \quad \text{dengan } w_j \ge 0 \text{ dan } \sum_{j=1}^{m} w_j = 1$$

Ketentuan teknis yang wajib dikunci bersama mitra sebelum eksekusi pada data penelitian (`PENDING`):
1. **Skala dan normalisasi skor kriteria (`r_{ij}`)**:
   - Setiap kriteria dinilai menggunakan rubrik diskret terdefinisi (mis. skala `0, 1, 2, 3, 4` atau `0-100`) lalu dinormalisasi ke rentang seragam `r_{ij} in [0, 1]` agar tidak ada satu kriteria yang mendominasi karena perbedaan rentang angka.
   - **Kriteria *benefit* vs *cost***: untuk kriteria *benefit* (semakin tinggi semakin cocok, mis. kesesuaian industri, kekuatan sinyal beli), normalisasi searah (`r_{ij} = (x_{ij} - x_{min,j}) / (x_{max,j} - x_{min,j})` atau pemetaan rubrik langsung ke `[0, 1]`); jika suatu saat mitra memasukkan kriteria *cost* (mis. jarak geografis atau hambatan regulasi, semakin kecil semakin baik), arah normalisasi dibalik (`r_{ij} = (x_{max,j} - x_{ij}) / (x_{max,j} - x_{min,j})`).
2. **Contoh konfigurasi bobot bisnis (`30/30/15/10/15`, BUKAN optimum ilmiah)**:
   - Contoh bobot berikut murni ilustrasi **preferensi bisnis** yang pernah dirancang untuk NexLeads (`PROPOSED`), **bukan** bobot optimal hasil validasi empiris (`ev-kshirsagar-01`, `ev-kshirsagar-02`). Bobot akhir dan ambang batas (*threshold*) wajib ditetapkan bersama mitra sebelum seleksi sampel.

| Kriteria ICP | Jenis Kriteria | Contoh Bobot Bisnis (`PROPOSED`, bukan optimum ilmiah) | Skala Rubrik Operasional Usulan (sebelum normalisasi ke `[0, 1]`) | Sumber Penilaian |
| :--- | :---: | :---: | :--- | :--- |
| `Industry relevance` | Benefit | 30% (`0,30`) | `0`: di luar target; `0,5`: sektor berdekatan; `1,0`: sektor inti target `Ca` | Profil `Co` terverifikasi |
| `Product fit` | Benefit | 30% (`0,30`) | `0`: tak ada kecocokan operasional; `0,5`: kecocokan umum; `1,0`: kecocokan proses/kebutuhan spesifik terhadap `P` | Pemetaan `Co` + `P` terverifikasi |
| `Company size` | Benefit / Target-band | 15% (`0,15`) | `0`: di luar rentang skala target; `0,5`: batas rentang; `1,0`: tepat di rentang skala ideal mitra | Atribut skala `Co` terverifikasi |
| `Location fit` | Benefit | 10% (`0,10`) | `0`: di luar wilayah layanan; `0,5`: wilayah sekunder; `1,0`: wilayah prioritas utama `Ca` | Lokasi `Co` terverifikasi |
| `Buying signals` | Benefit | 15% (`0,15`) | `0`: tidak ada sinyal; `0,5`: sinyal lemah/lama; `1,0`: sinyal bisnis kuat & mutakhir terverifikasi | Bukti `B` ber-`event_date` |

3. **Ambang batas (*threshold*)**:
   - Ambang kelayakan (mis. `S_i >= tau`, `tau` dikunci bersama mitra sebelum seleksi) memisahkan kandidat prioritas tinggi dari prioritas rendah. Nilai `S_i` diperlakukan sebagai **alat bantu prioritas** (*decision aid*), bukan prediksi probabilitas pembelian (`ev-kshirsagar-01`).
4. **Penanganan data hilang (*missingness*) pada WSM**:
   - Untuk mencegah *false precision* dan penalti diam-diam terhadap data `not_yet_verified` (`ev-kshirsagar-03`), setiap entitas menyimpan `completeness_ratio` (proporsi bobot kriteria yang memiliki bukti terverifikasi).
   - Dua opsi penanganan kriteria hilang untuk dikunci pra-eksperimen (`PENDING`):
     - **Opsi M1 (Re-normalisasi bobot parsial dengan ambang kelengkapan minimum)**: jika kriteria `j` berstatus `not_yet_verified`, hitung `S_i` atas himpunan kriteria terverifikasi `J_obs` dengan bobot ternormalisasi ulang `w'_j = w_j / sum_{k in J_obs} w_k`, hanya bila `sum_{k in J_obs} w_k >= 0,70`; prospek di bawah ambang kelengkapan dicatat tidak memenuhi syarat ranking.
     - **Opsi M2 (Skor netral/nol eksplisit untuk kriteria non-wajib tertentu, mis. `Buying signals = 0` saat memang tidak ditemukan sinyal publik)**: hanya berlaku bila ketiadaan kejadian memang bermakna tidak adanya sinyal teramati, tetap disertai pelaporan eksplisit rasio prospek dengan `B` kosong (lihat dampak terhadap `E6` pada [methodology.md](methodology.md) Bagian 5.1).
5. **Penanganan seri (*tie handling*)**:
   - Apabila dua prospek memiliki `S_i` identik pada batas pemotongan sampel, *tie-breaking* dilakukan secara deterministik berdasarkan: (1) `completeness_ratio` lebih tinggi, (2) skor kriteria berbobot tertinggi (`Industry relevance` lalu `Product fit`), dan (3) urutan acak ter-seed tetap (`fixed random seed`) bila masih seri, sehingga tidak ada pemilihan subjektif (*cherry-picking*).
6. **Uji sensitivitas bobot (*weight sensitivity check*)**:
   - Mengadaptasi praktik ablasi skema bobot pada ID `28` (Tables 7-11), sebelum membekukan daftar prospek terpilih, peneliti melakukan pengecekan stabilitas peringkat (*rank correlation* / irisan *top-N*) terhadap skema bobot alternatif (mis. bobot setara `20%` per kriteria dan perturbasi `+/- 5-10%` pada bobot mitra) untuk melaporkan seberapa sensitif komposisi sampel terhadap pilihan bobot WSM.
7. **Perbandingan singkat terhadap metode pemeringkatan alternatif**:
   - **TOPSIS / AHP** *(status bukti lokal: belum ada PDF lokal; Triantaphyllou 2000 tercatat `PENDING` di `search-log.md`)*: AHP memerlukan matriks perbandingan berpasangan dari pemangku kepentingan untuk setiap perubahan kriteria dan rentan inkonsistensi rasio, sedangkan TOPSIS bergantung pada jarak ke solusi ideal positif/negatif yang dapat memicu *rank reversal* saat kandidat ditambah/dihapus. WSM dipilih sebagai metode pendukung karena transparan, mudah diaudit praktisi bisnis, dan cukup untuk prioritisasi sekali jalan pra-eksperimen.
   - **ML Predictive Lead Scoring** *(kandidat eksternal González-Flores et al., 2025 tercatat `PENDING` di `search-log.md`)*: model pembelajaran mesin terawasi (mis. *gradient boosting* / *random forest*) unggul bila organisasi memiliki ratusan hingga ribuan riwayat transaksi berlabel (`won`/`lost`) yang bersih. Pada kondisi *cold-start* kemitraan awal tanpa dataset historis konversi yang seragam, WSM berbasis kriteria eksplisit lebih layak secara operasional dan bebas dari kebocoran label historis.
8. **Eksekusi satu kali pra-eksperimen**:
   - Pemeringkatan WSM dijalankan **satu kali** untuk membantu seleksi himpunan prospek sebelum *frozen snapshot* dikunci, dan **tidak** dihitung ulang di setiap kondisi ablasi `E0-E6`.

## 6. Pemisahan Human Review Operasional vs Evaluasi Riset Blinded, Koneksi Frozen Dataset, dan Batas Audit Trail

### 6.1 Pemisahan Operational Human Review vs Blinded Research Evaluation

| Aspek | Tahap 11: Operational Human Review (Produk NexLeads) | Blinded Research Evaluation (Eksperimen Skripsi) |
| :--- | :--- | :--- |
| **Tujuan** | Memastikan kepatutan bisnis, koreksi manual, dan keputusan kirim/tolak pesan aktual oleh mitra (`ev-sun-04`, `ev-wallat-04`) | Mengukur secara objektif & tak bias kualitas pesan mentah LLM lintas kondisi `E0-E6` (`methodology.md` Bagian 7) |
| **Pelaku** | Tim penjualan / operasional mitra dalam alur kerja bisnis | Panel evaluator praktisi B2B yang direkrut dengan protokol briefing, kalibrasi, & NDA (`methodology.md` Bagian 7.2) |
| **Teks yang dinilai** | Draf yang boleh disunting manusia sebelum dikirim | **Draf mentah keluaran LLM apa adanya** (tanpa penyuntingan manusia) |
| **Visibilitas kondisi** | Mengetahui seluruh riwayat kampanye dan skor ICP prospek | ***Blinded*** terhadap label `E0-E6`, konfigurasi blok, dan urutan generasi (`methodology.md` Bagian 7.2) |
| **Tindakan eksternal** | Dapat berlanjut ke pengiriman email/WhatsApp (fitur produk di luar skripsi) | **Tidak ada pengiriman** ke prospek nyata; hanya pencatatan rating ordinal 1-5 dan audit klaim *offline* |

### 6.2 Koneksi ke Frozen Dataset & Batas Klaim Audit Trail

- **Handoff ke Frozen Dataset**: Pada batas antara Tahap 8 dan Tahap 9, seluruh prospek terpilih beserta fakta `verified`, `source_url_or_doc`, `retrieval_date`, `event_date`, dan `quote` dibekukan menjadi satu arsip *immutable* berversi (`snapshot_version`) sebagaimana diatur pada [methodology.md](methodology.md) Bagian 5.2. Setelah pembekuan, eksperimen *Context Ablation* (Tahap 9-10) hanya membaca arsip beku tersebut.
- **Output operasional NexLeads**: (1) daftar kandidat prospek hasil *discovery*, (2) profil perusahaan & kontak profesional ternormalisasi, (3) bukti sumber (`source_url_or_doc`, tanggal, kutipan), (4) status *mandatory ICP* (`pass/fail/unknown`), (5) skor & peringkat WSM pra-eksperimen beserta `completeness_ratio`, dan (6) draf pesan penawaran beserta *Audit Trail*.
- **Definisi dan batas jujur *Audit Trail***:
  - *Audit Trail* mencatat seluruh artefak dapat-diaudit: `snapshot_version`, daftar `fact_id` dan sumber bukti yang dimasukkan ke prompt, konfigurasi produk/kampanye, alasan kualifikasi ringkas, prompt lengkap yang dikirim ke LLM, versi model & parameter decoding, teks output pesan, serta hasil pemeriksaan *post-hoc* dukungan bukti klaim.
  - Merujuk bukti langsung ID `46` (`ev-wallat-01`, `ev-wallat-02`, `ev-wallat-04`), atribusi *post-hoc* secara desain **tidak** mencerminkan proses penalaran internal model dan hingga 57% sitasi RAG dapat berupa *post-rationalization*. Oleh karena itu, *Audit Trail* NexLeads **tidak pernah diklaim** sebagai bukti *causal internal faithfulness* atau akses terhadap penalaran privat (*private internal reasoning*) milik LLM; pengujian ketergantungan keluaran pada blok konteks dilakukan melalui eksperimen kontrafaktual *Context Ablation* (`ev-wallat-03`).
- **Batasan fitur produk vs eksperimen**: Pengiriman email/WhatsApp langsung, pelacakan *open/reply rate*, penjadwalan rapat, konversi penjualan, dan ROI komersial berada sepenuhnya di luar ruang lingkup eksperimen skripsi.
