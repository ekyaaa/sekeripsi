# Business Logic: Pipeline Pendukung Minimum NexLeads

Dokumen ini adalah otoritas kanonis untuk alur **pipeline pendukung minimum NexLeads** yang digunakan untuk membangun *frozen prospect snapshot* (`5` perusahaan prospek), merakit paket konteks `E0-E6`, menghasilkan `35` email terkontrol, mengekspor paket rating terbuta (*blinded*), dan menyiapkan artefak audit serta analisis reproduktif.

> **Batas Peran Sistem (`DECIDED`)**: NexLeads berperan murni sebagai **alat bantu eksperimen penelitian**, bukan objek pengujian aplikasi produksi *end-to-end* dan bukan produk SaaS komersial. Pipeline dapat diimplementasikan secara ringan pasca-proposal menggunakan skrip Python/TypeScript, CLI, notebook, atau modul lokal (pilihan bahasa dan penyedia layanan belum perlu dikunci di tahap 6C). Hasil yang dituntut adalah **artefak penelitian yang dapat diperiksa dan direproduksi**, bukan antarmuka komersial siap produksi. Tidak ada implementasi kode maupun pengumpulan prospek aktual pada tahap 6C.

## 1. Alur Pipeline Fungsional Minimum (11 Tahap)

Alur 11 tahap berikut menyatukan seluruh langkah dari konfigurasi hingga paket analisis untuk studi eksploratori `N = 5` (tahap operasional pengiriman pesan dan *human review* komersial ditempatkan di luar ruang lingkup eksperimen):

```text
1. Konfigurasi (product/campaign/ICP -> config terversi)
  -> 2. Discovery (query & perluasan istilah -> kandidat prospek)
  -> 3. Enrichment / IE (sumber publik/legal -> fakta terstruktur Co/Ct/B)
  -> 4. Entity resolution (kandidat lintas sumber -> entitas unik)
  -> 5. Evidence verification (fakta kandidat -> fakta terverifikasi atau unknown)
  -> 6. Mandatory ICP (fakta + kriteria wajib -> pass / fail / unknown)
  -> 7. WSM (kandidat pass -> prioritas & log alasan; 1x pra-freeze)
       ==== [FREEZE BOUNDARY: 5 Prospek Terpilih -> Frozen Snapshot + Datasheet] ====
  -> 8. Context & freeze (5 kasus layak -> dataset snapshot + datasheet)
  -> 9. Ablation & generation (frozen snapshot -> 35 email E0-E6 + log generasi)
  -> 10. Evaluation export (35 email + profil referensi -> paket rating buta + CSV)
  -> 11. Audit & analysis (rating praktisi + anotasi klaim -> tabel & grafik hasil)
```

### 1.1 Spesifikasi Minimum & Status Bukti per Tahap

| Tahap | Input -> Output Minimum | Aturan Operasional Inti (`PROPOSED`) | Bukti Literatur Lokal (`evidence-matrix.md`) | Hubungan ke Eksperimen |
| :---: | :--- | :--- | :--- | :--- |
| **1. Konfigurasi** | Spesifikasi produk `P`, kampanye `Ca`, dan aturan ICP -> `product_config` & `campaign_config` terversi | Tepat 1 produk software dan 1 kampanye kanal email; catat batas klaim yang diizinkan dan dilarang (`prohibited_claims`); saat ini masih placeholder `PENDING` | Transfer lintas domain (`ev-srivastava-02`, `ev-mei-01`, `ev-kshirsagar-01`) | Mengunci kontrol konstan `P` dan masukan blok `Ca` serta kriteria `I` |
| **2. Discovery** | Kueri awal + perluasan istilah dari `P`/`Ca` -> daftar `lead_candidates` + provenance | Adaptasi perluasan kueri linguistik/interaktif transparan (bukan PRF AQE kotak-hitam); simpan `query_id`, istilah perluasan, sumber legal, dan `retrieval_date` | Langsung & transfer (`ev-shi-01..02`, `ev-kaplan-01`, `ev-dhaen-01..02`, `ev-dhaen-04`, `ev-carpineto-01..04`) | Sistem pendukung pembentuk *sampling frame* awal |
| **3. Enrichment / IE** | Daftar kandidat + sumber publik legal -> fakta kandidat terstruktur `Co`, `Ct`, `B` | Skema JSON tervalidasi (*constrained decoding* / validasi skema), wajib simpan `source_url_or_doc`, `retrieval_date`, `event_date`, `quote`; isi `unknown` bila bukti absen | Langsung & lintas domain (`ev-xud-01..04`, `ev-kaplan-02`, `ev-zhangl-01`, `ev-zhangl-05`) | Sistem pendukung penghasil kandidat fakta (belum dianggap fakta sah) |
| **4. Entity resolution** | Kandidat lintas sumber -> entitas perusahaan & kontak unik | *Staged company ER*: normalisasi hati-hati (jangan hapus badan hukum/diakritik secara naif), exact ID (`root_domain`/registri), kandidat *multi-metric fuzzy*, cek silang lokasi/industri, review manual kasus ambigu | Langsung ER perusahaan & HITL (`ev-gschwind-01..04`, `ev-kaufman-01..03`; bukan Elmagarmid/Christophides) | Sistem pendukung penjamin independensi `N = 5` perusahaan |
| **5. Evidence verification** | Fakta kandidat -> fakta `verified` atau `unknown` / `conflicting` / `rejected` | Verifikasi manual oleh peneliti terhadap kutipan sumber; terapkan hierarki konflik Tier 1-3; rumor/negasi (*"rumored acquisition"*) dan inferensi *pain point* bukan fakta positif | Langsung parsial & transfer (`ev-shi-03`, `ev-guo-01..04`, `ev-kaplan-02`, `ev-zhangl-05`) | Sistem pendukung kritis pembentuk `K_full` terverifikasi |
| **6. Mandatory ICP** | Fakta terverifikasi + aturan wajib mitra -> status `pass` / `fail` / `unknown` + log | *Deterministic business rule filtering* 3 nilai (**bukan** *Iterative Closest Point*); `fail` hanya jika syarat wajib terbukti gagal; `unknown` jika belum dapat diputuskan; hanya `pass` masuk ranking | Transfer kualitatif (`ev-kshirsagar-03`, studi kasus OJT *low-rigor*) | Filter inklusi pra-ranking dengan log alasan eksklusi transparan |
| **7. WSM** | Kandidat `pass` + rubrik tetap `[0, 1]` + bobot -> prioritas kandidat & log alasan | Alat bantu prioritas pra-freeze (`sum w_j = 1`, rubrik berjangkar tetap, dijalankan **1x pra-freeze**); bukan probabilitas beli dan bukan kontribusi ilmiah utama | Kritik formal SAW (`ev-tofallis-01..04`; bukan Fishburn/Triantaphyllou) + pembanding ML (`ev-dhaen-01..03`, `ev-kaplan-03..04`) | Seleksi prioritas pra-freeze; skor WSM **dilarang** masuk blok `I` |
| **8. Context & freeze** | 5 kasus lengkap layak -> *frozen snapshot* berversi/hash + *Datasheet* 7 dimensi | Pilih 5 perusahaan sebelum generasi (dilarang memilih berdasar kualitas email); bekukan fakta & hash integritas; susun *Datasheet* reflektif | Adaptasi langsung (`ev-gebru-01..04`, `ev-batzner-01..03`, `ev-srivastava-04`) | Batas beku (*freeze boundary*) antara penyiapan data dan eksperimen |
| **9. Ablation & generation** | *Frozen snapshot* + matriks `E0-E6` -> `35` prompt, `35` email mentah, & `generation_runs` | `E0-E6`, 1 output valid per kondisi per prospek, 1 LLM terpin, panggilan *stateless* independen, cek hash anti-leakage; **tidak mengirim email** | Inti eksperimen (`ev-mei-01..03`, `ev-srivastava-05..06`, `ev-wang-04`, `ev-sun-01..02`, `ev-wallat-03`) | **INTI EKSPERIMEN** (manipulasi blok konteks dan generasi pesan) |
| **10. Evaluation export** | 35 email + brief `P` + kartu profil referensi -> paket rating terbuta & CSV/form lokal | Sembunyikan label `E0-E6`, gunakan `message_id` acak, acak urutan dalam blok prospek, pisahkan kunci *blinding*; antarmuka cukup form lokal atau CSV sederhana | Adaptasi evaluasi praktisi (`ev-su-02..03`, `ev-smith-02..04`, `ev-lim-01..04`) | **INTI EKSPERIMEN** (pengumpulan rating independen 15-30 menit/orang) |
| **11. Audit & analysis** | Rating praktisi + anotasi klaim 2 kerangka peneliti -> tabel, heatmap `5 x 7`, matriks berpasangan | Deskriptif ordinal berpasangan *within-prospect*, kesepakatan kondisional, ringkasan audit klaim *macro/micro* & `ZeroClaimRate`; reproduktif dari CSV | Statistik ordinal & audit klaim (`ev-liddell-01`, `ev-vanbelle-02..03`, `ev-krippendorff-01..03`, `ev-adlakha-01..02`, `ev-min-01..03`, `ev-song-01..03`) | **INTI EKSPERIMEN** (menjawab `RQ1-RQ3` dan sintesis rekomendasi) |

## 2. Spesifikasi Teknis Tahap Data Pendukung (Tahap 1-5)

1. **Konfigurasi Produk `P` & Kampanye `Ca` (Tahap 1, `PENDING`)**:
   - Memuat tepat satu produk software tetap (`fitur`, `manfaat yang dapat didukung`, `value proposition`, `problem scope`, dan daftar eksplisit `prohibited_claims` agar klaim tak berdasar dapat diaudit sebagai `contradicted`).
   - Karena produk aktual belum dipilih pengguna/mitra, seluruh dokumen dan templat pada tahap 6C menggunakan placeholder terstruktur tanpa mengisi spesifikasi produk nyata secara asumsi.
2. **Lead Discovery Transparan (Tahap 2, `PROPOSED`)**:
   - Menggunakan sumber publik/profesional yang legal dan mematuhi *Terms of Service* (ToS) tanpa bergantung pada satu basis data komersial tunggal yang sarat *missingness* (`ev-shi-02`, `ev-dhaen-01..02`). *Scraping* data privat atau pelanggaran kontrol akses dilarang (`ev-shi-05`).
   - Perluasan kueri menggunakan adaptasi linguistik/interaktif transparan (bukan PRF AQE kotak-hitam yang rentan *query drift* pada ~25% kueri di `ev-carpineto-02..03` dan tanpa melatih crawler RL baru seperti `79`), dengan menyimpan `query_id`, daftar istilah perluasan (`ev-carpineto-04`), batas `top-K`/paginasi, dan log kegagalan HTTP/API.
   - Mencatat secara jujur **bias visibilitas daring** (`ev-shi-04`) dan **bias *crawlability* HTML** (`ev-dhaen-04`: situs berbasis gambar/Flash tersingkir).
3. **Enrichment / Generative IE Ber-Skema (Tahap 3, `PROPOSED`)**:
   - Ekstraksi atribut `Co`, `Ct`, dan `B` menggunakan skema JSON tervalidasi (*constrained decoding* / validasi skema ketat, `ev-xud-02`) yang mewajibkan `source_url_or_doc`, `retrieval_date`, `event_date` (wajib untuk `B` dan pembaruan `Ct`), dan `quote` verbatim; nilai yang tidak ditemukan wajib diisi `unknown`.
   - Mengingat LLM *zero-shot/few-shot* tertinggal dari SFT (`ev-xud-01`), terkendala konteks panjang/format (`ev-xud-03`), tetap membuat galat faktual walau memakai CoT (`ev-xud-04`), rawan *overgeneralization* (`ev-zhangl-01`), dan keliru menafsirkan negasi/rumor seperti *"rumored acquisition"* (`ev-kaplan-02`), seluruh hasil ekstraksi otomatis diperlakukan murni sebagai **kandidat atribut** sampai diverifikasi manual.
4. **Staged Company Entity Resolution (Tahap 4, `PROPOSED`)**:
   - Mengacu bukti ER perusahaan (`ev-gschwind-01..04`) dan HITL *fuzzy matching* (`ev-kaufman-01..03`), pipeline deduplikasi menerapkan lima langkah bertahap: (1) normalisasi hati-hati **tanpa menghapus bentuk badan hukum (`PT`, `CV`, `Tbk`, `Ltd`) atau diakritik secara naif** guna mencegah *false merge* (`ev-gschwind-02`); (2) pencocokan pengenal eksak (`root_domain`/registri) sambil tetap membedakan kantor pusat vs cabang/anak usaha bila berbagi domain induk; (3) pembangkitan kandidat *multi-metric fuzzy* (gabungan edit distance & token/n-gram karena tidak ada satu metrik string sempurna, `ev-kaufman-01`, serta mewaspadai *true negatives* berstring mirip, `ev-kaufman-02`); (4) verifikasi silang lokasi/industri dengan kewaspadaan ambiguitas teks berita (`ev-gschwind-03..04`); dan (5) tinjauan manual (*human-in-the-loop*) untuk semua pasangan ambigu (`ev-kaufman-03`).
5. **Evidence Verification & Pemisahan Fakta vs Inferensi (Tahap 5, `PROPOSED`)**:
   - Peneliti memeriksa manual setiap fakta kandidat terhadap kutipan sumber menggunakan semantik berbasis bukti (`verified`, `not_yet_verified`/`unknown`, `conflicting`, `rejected`, selaras `ev-guo-02`, `ev-shi-03`).
   - Resolusi konflik antarsumber mengikuti hierarki Tier 1 (situs resmi/rilis pers resmi/registri) -> Tier 2 (media bisnis bereputasi/asosiasi) -> Tier 3 (direktori agregat); konflik tak terselesaikan pada tier setara diberi status `conflicting` dan tidak dipakai (`ev-guo-03`).
   - Setiap fakta mencatat `retrieval_date` dan `event_date` agar fakta kedaluwarsa tidak dipakai (`ev-guo-04`).
   - **Pemisahan keras**: inferensi *pain point* (`inferred_pain_point`, `ev-zhangl-05`) serta skor/alasan WSM (`wsm_score_derivative`) **dilarang** masuk sebagai fakta terverifikasi blok `Co`, `Ct`, `B`, maupun `I`.

## 3. Aturan Mandatory ICP Filtering, WSM Pra-Freeze, Missingness, dan Seleksi 5 Kasus (`PROPOSED`)

### 3.1 Mandatory ICP Filtering (Tahap 6)
- Evaluasi aturan bisnis deterministik 3 nilai (`pass` / `fail` / `unknown`; merujuk *Ideal Customer Profile* B2B, **bukan** *Iterative Closest Point*):
  - `pass`: seluruh syarat wajib mitra terbukti terpenuhi (badan usaha aktif, wilayah layanan, sektor target, bukan klien aktif/kompetitor/daftar *opt-out*).
  - `fail`: minimal satu syarat wajib terbukti tidak terpenuhi.
  - `unknown`: bukti belum memadai untuk memutuskan (`ev-kshirsagar-03` menegaskan ketiadaan bukti bukan bukti negatif).
- Hanya kandidat berstatus `pass` yang masuk tahap pemeringkatan WSM; jumlah dan alasan untuk `fail` serta `unknown` dicatat lengkap pada log seleksi.

### 3.2 WSM sebagai Alat Bantu Prioritas Pra-Freeze (Tahap 7)

$$S_i = \sum_{j=1}^{m} w_j \cdot r_{ij}, \quad \text{dengan } w_j \ge 0 \text{ dan } \sum_{j=1}^{m} w_j = 1$$

- **Peran terbatas**: WSM dipertahankan semata-mata sebagai alat bantu prioritas kandidat yang transparan dan dijalankan **satu kali sebelum pembekuan snapshot** (`bukan` kontribusi ilmiah utama, `bukan` prediksi probabilitas pembelian `ev-kshirsagar-01`, dan **tidak wajib** membandingkan TOPSIS, AHP, atau model ML).
- **Mitigasi kritik formal SAW/WSM (Tofallis, 2014, ID `85`)**: Untuk mencegah *normalization rank reversal* (`ev-tofallis-01`) dan *shortlist rank reversal* (`ev-tofallis-02`), setiap kriteria dipetakan memakai **rubrik berjangkar tetap ke `[0, 1]`** (bukan normalisasi *min-max*, *divide-by-max*, atau *z-score* yang berubah mengikuti *shortlist*). Keterbatasan *linearity trap* (`ev-tofallis-03`) dicatat secara jujur, sedangkan WPM/multiplikatif tidak dipaksakan karena mensyaratkan skala rasio dan menerapkan veto nol mutlak pada kriteria lunak (`ev-tofallis-04`); ML *supervised lead scoring* (`ev-dhaen-01..03`, `ev-kaplan-03..04`) tidak dipakai karena kondisi *cold-start* tanpa riwayat konversi berlabel.
- **Bobot dan ambang aktual masih `PENDING` mitra**: Skema `30/30/15/10/15` berikut adalah **contoh ilustratif saja**, bukan preferensi final mitra maupun optimum ilmiah (`ev-kshirsagar-02`):

| Kriteria ICP (Contoh) | Contoh Bobot (`PROPOSED`, belum disetujui mitra) | Rubrik Berjangkar Tetap Usulan (`r_{ij} in [0, 1]`) |
| :--- | :---: | :--- |
| `Industry relevance` | `[PLACEHOLDER: mis. 0,30]` | `0`: luar target; `0,5`: berdekatan; `1,0`: sektor inti target |
| `Product fit` | `[PLACEHOLDER: mis. 0,30]` | `0`: tidak cocok; `0,5`: kecocokan umum; `1,0`: kecocokan operasional spesifik terhadap `P` |
| `Company size` | `[PLACEHOLDER: mis. 0,15]` | `0`: luar rentang; `0,5`: batas rentang; `1,0`: dalam rentang ideal |
| `Location fit` | `[PLACEHOLDER: mis. 0,10]` | `0`: luar wilayah layanan; `0,5`: sekunder; `1,0`: prioritas utama |
| `Buying signals` | `[PLACEHOLDER: mis. 0,15]` | `0`: tidak ditemukan setelah pencarian terdokumentasi; `0,5`: sinyal lemah/lama; `1,0`: sinyal mutakhir terverifikasi |

*(Catatan teknis: bobot aktual, ambang `tau`, dan daftar kriteria final dikunci bersama mitra/pemilik produk melalui prosedur persetujuan tertulis sebelum seleksi kandidat.)*

### 3.3 Aturan Minimum Missingness & Seleksi 5 Kasus Lengkap (Tahap 7-8)

Khusus untuk rancangan `N = 5` kasus prospek, berlaku aturan ketat berikut:
1. **Penyelesaian bukti sebelum *freeze***: Bukti yang belum lengkap pada kriteria wajib maupun kriteria lunak yang diperlukan harus diselesaikan melalui pencarian terdokumentasi sebelum pembekuan snapshot.
2. **Larangan peringkat diam-diam atas kandidat tidak lengkap**: Kandidat dengan bukti *unresolved* (`unknown`) **tidak** diranking seolah lengkap dan **tidak** diberi skor nol secara diam-diam (`ev-kshirsagar-03`); kandidat tersebut dieksklusi dari himpunan akhir dengan alasan tercatat pada log seleksi.
3. **Pembedaan status *Buying signals* (`B`) & syarat kelengkapan eksperimen**:
   - Bedakan secara tegas antara `not_found_after_search` (tidak ditemukan sinyal publik setelah pencarian terdokumentasi) dan `not_yet_searched` (`unknown`).
   - **Larangan memasukkan prospek dengan `B` kosong pada 5 kasus utama**: jika `B` kosong, kondisi penuh `E1` dan kondisi ablasi `E6` (No Buying Signals) menjadi identik sehingga manipulasi `E1 vs E6` menjadi kosong. Cari kandidat pengganti yang memiliki `Co`, `Ct`, dan minimal satu bukti `B` terverifikasi **sebelum *freeze*** (tanpa menambah `N` di atas 5 dan tanpa mengarang sinyal).
   - **Protokol blocker**: jika dari *sampling frame* sah tidak dapat ditemukan 5 prospek lengkap dengan `Co`, `Ct`, dan `B` terverifikasi, **laporkan sebagai blocker** kepada pembimbing dan pengguna; dilarang mengubah desain atau melonggarkan verifikasi secara diam-diam.
4. **Penanganan seri (*tie-breaking*)**: Bila ada skor WSM seri pada batas seleksi, tentukan secara deterministik melalui: (a) variasi industri/ukuran yang realistis sesuai kriteria *purposive sampling*, (b) skor kriteria berbobot tertinggi, lalu (c) aturan deterministik terdokumentasi sebelum melihat output generasi apa pun.
5. **Dokumentasi bias seleksi**: Laporkan secara eksplisit pada *Datasheet* dan bab metodologi adanya **complete-case bias** (karena mewajibkan `Co/Ct/B` terverifikasi), **online visibility bias** (`ev-shi-04`), **HTML crawlability bias** (`ev-dhaen-04`), **top-ranked WSM bias**, dan sempitnya populasi target.

## 4. Artefak Penelitian & Non-Goals Aplikasi (Out of Scope)

### 4.1 Daftar Artefak Penelitian yang Akan Dihasilkan (Pasca-Proposal)
1. `product_config` & `campaign_config` terversi (JSON/YAML).
2. `lead_candidates` + log *discovery*, *entity resolution*, *mandatory ICP*, dan prioritas WSM.
3. *Frozen prospect snapshot* (`5` prospek, `context_facts`, `evidence_sources`, SHA-256) + dokumen *Dataset Datasheet* (lihat templat kosong [templates/datasheet-template.md](templates/datasheet-template.md)).
4. `35` prompt, `35` email mentah (`outreach_messages`), `generation_runs`, dan log uji anti-kebocoran blok.
5. Paket evaluasi terbuta & CSV/form rating (`human_ratings`, lihat templat kosong [templates/evaluator-rating-form.csv](templates/evaluator-rating-form.csv)).
6. Lembar audit klaim atomik dua kerangka (`claim_annotations`, lihat templat kosong [templates/claim-audit-sheet.csv](templates/claim-audit-sheet.csv)).
7. Skrip analisis reproduktif (CSV -> tabel deskriptif, heatmap `5 x 7`, matriks berpasangan, ringkasan audit klaim).

### 4.2 Batasan Ketat *Audit Trail* & *Non-Goals* Aplikasi

- **Batas *Audit Trail***: Log generasi dan pemetaan bukti mencatat prompt aktual, fakta input, dan hasil pemeriksaan klaim *post-hoc*, tetapi **tidak pernah diklaim** sebagai bukti *causal internal faithfulness* atau akses terhadap penalaran internal LLM (`ev-wallat-01`, `ev-wallat-02`, `ev-wallat-04`); ketergantungan keluaran pada blok konteks diuji melalui manipulasi kontrafaktual *Context Ablation* (`ev-wallat-03`).
- **Di luar ruang lingkup (*Non-Goals*)**: autentikasi *multi-tenant*, *billing*, dashboard CRM lengkap, integrasi seluruh vendor eksternal, otomatisasi pengiriman email/WhatsApp, uji *email deliverability*, antarmuka *production-grade*, *deployment* komersial, pelatihan/fine-tuning model LLM, maupun benchmark banyak LLM. Antarmuka evaluasi cukup berupa form lokal ringan atau CSV terstruktur.
- **Pengujian internal pasca-proposal**: Setelah proposal disetujui, pipeline wajib dapat diuji *end-to-end* secara internal menggunakan data sintetis (`dry-run`), tanpa mengklaim status *production-ready*.
