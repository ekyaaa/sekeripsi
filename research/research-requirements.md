# Research Requirements

Dokumen ini adalah satu-satunya otoritas kanonis untuk judul kerja, identitas peneliti, keputusan pengguna yang mengikat, ruang lingkup, rumusan masalah, tujuan, variabel, unit pengamatan, keluaran yang diharapkan, dan batas klaim penelitian. Seluruh dokumen lain di `research/` wajib merujuk otoritas ini tanpa membuat definisi tandingan.

## 1. Judul Penelitian (`DECIDED` oleh pengguna; persetujuan pembimbing `PENDING`)

**Judul Bahasa Indonesia (kanonis saat ini):**

> Analisis Kontribusi Informasi Kontekstual terhadap Kualitas Pesan Penawaran B2B Menggunakan Context Ablation pada Large Language Model

**Judul Bahasa Inggris (padanan kerja):**

> Analyzing the Contribution of Contextual Information to B2B Sales Outreach Message Quality through Context Ablation in Large Language Models

> Catatan status: Judul ini dipertahankan sebagai arah kerja aktif (`DECIDED` oleh pengguna), bukan klaim bahwa judul, ukuran sampel, atau rancangan telah memperoleh persetujuan administratif final dari dosen pembimbing atau penguji (`PENDING`).

## 2. Identitas Peneliti dan Institusi

- Nama: Ekya Muhammad Hasfi Fadlilurrahman
- NIM: 2341720111
- Program Studi: Sarjana Terapan Teknik Informatika
- Jurusan: Teknologi Informasi
- Institusi: Politeknik Negeri Malang
- Tahun Rencana: 2026
- Pembimbing Utama: Candra Bella Vista, S.Kom., MT. (NIP. 199412172019032020)
- Ketua Jurusan Teknologi Informasi: Mungki Astiningrum, S.T., M.Kom. (NIP. 197710302005012001)
- Ketua Program Studi Teknik Informatika: Dr. Ely Setyo Astuti, ST., MT. (NIP. 197605152009122001)

Data Pembahas I, Pembahas II, tanggal seminar proposal, dan persetujuan formal mitra belum ditetapkan (`PENDING`) dan tidak boleh diasumsikan.

## 3. Keputusan Pengguna yang Mengikat Rancangan Kerja (`2026-12-03`)

Tabel berikut merangkum ketetapan terbaru pengguna untuk menjaga penelitian tetap **berskala kecil, proporsional, dan *feasible* bagi skripsi D4** (menggantikan rancangan awal 20-30 perusahaan dan eksperimen konfirmatori skala besar):

| Aspek | Ketetapan Kerja | Status |
| :--- | :--- | :---: |
| **Jenis & orientasi studi** | Eksperimen terkontrol *within-prospect* berorientasi **eksploratori** dengan manipulasi blok konteks `E0-E6` | `DECIDED` (pengguna); persetujuan pembimbing `PENDING` |
| **Jumlah prospek utama** | **Tepat 5 perusahaan prospek independen** (calon pelanggan, bukan 5 mitra dan bukan 35 perusahaan independen) | `DECIDED` (pengguna); persetujuan pembimbing `PENDING` |
| **Skala korpus email** | 7 kondisi (`E0-E6`), 1 generasi valid per kondisi per prospek = **35 email utama** (`5 x 7`) | `DECIDED` (pengguna) |
| **Kanal & bahasa komunikasi** | **Email berbahasa Indonesia**; tidak menguji WhatsApp | `DECIDED` (pengguna) |
| **Produk kasus tetap** | **1 produk software** sebagai kasus tetap (`P`); spesifikasi, pemilik produk, *value proposition*, target pasar, klaim diizinkan/dilarang, dan sumber fakta masih kosong | `DECIDED` (1 produk); spesifikasi produk `PENDING` |
| **Waktu & tempat rencana** | **Januari hingga April 2026** (4 bulan), di **Jurusan Teknologi Informasi Politeknik Negeri Malang** dan **Venturo (Malang)**, dilaksanakan secara daring dan luring | `DECIDED` (rencana kerja); persetujuan pembimbing `PENDING` |
| **Mitra / verifikator** | **Venturo** (software house Malang); calon software house kedua tidak jadi disertakan dan tidak disebutkan pada proposal saat ini | `DECIDED` (pengguna); persetujuan formal `PENDING` |
| **Kandidat evaluator** | Target **1-2 orang** praktisi dari Venturo (Sales dan kemungkinan HR); peran final HR, partisipasi, pengalaman, dan kompetensi per dimensi belum dikonfirmasi (bila hanya 1 evaluator kompeten pada `Relevance`, dilaporkan jujur sebagai penilaian satu praktisi) | `PROPOSED` / `PENDING` |
| **Batas beban waktu mitra** | **Maksimal 15-30 menit per verifikator** (termasuk orientasi, membaca profil, latihan singkat, dan penilaian) tanpa kewajiban sesi tambahan | `DECIDED` (pengguna) |
| **Model LLM utama** | **Tepat 1 LLM** untuk eksperimen utama; kandidat **DeepSeek** atau **Gemini** (belum dipilih; versi aktual, API/akses legal, biaya, kebijakan data, output schema, dan parameter belum diverifikasi) | `DECIDED` (1 LLM); pemilihan & verifikasi `PENDING` |
| **Peran implementasi NexLeads** | Pipeline fungsional minimum untuk menyusun dataset terbekukan dan menghasilkan 35 email terkontrol; **bukan** produk SaaS siap produksi dan **bukan** objek evaluasi aplikasi *end-to-end* | `DECIDED` (pengguna) |
| **Pretest / kalibrasi** | **Tanpa pilot eksternal besar** yang membebani mitra; menggunakan *dry-run* internal (1-2 kasus sintetis/non-utama) dan latihan ringkas dalam batas waktu 15-30 menit | `DECIDED` (pengguna); syarat pembimbing `PENDING` |
| **Pengiriman & metrik bisnis** | **Tidak mengirim pesan sungguhan**; tidak mengukur *open rate*, *reply rate*, *conversion rate*, atau pendapatan | `DECIDED` (pengguna) |

> Pemisahan peran wajib: (1) **Perusahaan prospek (`N = 5`)** adalah objek calon pelanggan yang berbeda dari kedua organisasi penyedia evaluator; (2) **Mitra pemilik produk `P`** dipisahkan secara konseptual dari peran **evaluator/verifikator**; (3) Evaluator lintas organisasi menerima brief produk `P` yang identik dan hanya menilai dimensi sesuai kompetensinya; (4) Konfirmasi *conflict of interest* (COI), izin akses data, dan kerahasiaan wajib diselesaikan sebelum pengumpulan data (`PENDING`).

## 4. Rumusan Masalah (`PROPOSED`, untuk ditinjau pembimbing)

Tiga rumusan masalah (RQ) selaras langsung dengan judul dan cakupan eksploratori `N = 5`:

1. **RQ1**: Bagaimana pola perbedaan kualitas email penawaran B2B pada tujuh konfigurasi informasi kontekstual untuk lima prospek yang diteliti?
2. **RQ2**: Bagaimana perubahan kualitas email ketika masing-masing blok konteks dihilangkan dari konfigurasi penuh pada kasus prospek yang sama?
3. **RQ3**: Bagaimana pola *factual support* dan *context faithfulness* klaim pada email yang dihasilkan di setiap kondisi?

> Rekomendasi pemanfaatan informasi kontekstual merupakan **sintesis empiris dari hasil RQ1-RQ3**, bukan rumusan masalah keempat (`RQ4` dihapus dari tabel analisis aktif).

## 5. Tujuan Penelitian (`PROPOSED`, berpasangan 1-ke-1 dengan RQ)

1. **T1 (menjawab RQ1)**: Menganalisis pola perbedaan kualitas email penawaran B2B lintas tujuh konfigurasi informasi kontekstual (`E0` sampai `E6`) pada lima kasus prospek secara terkontrol.
2. **T2 (menjawab RQ2)**: Menganalisis perubahan kualitas email ketika masing-masing dari lima blok konteks (`Campaign`, `Company`, `Contact`, `ICP`, dan `Buying signals`) dihilangkan satu per satu dari konfigurasi penuh (`E1`) pada prospek yang sama.
3. **T3 (menjawab RQ3)**: Menganalisis pola dukungan faktual (*factual support* terhadap referensi penuh) dan kesetiaan terhadap konteks prompt (*context faithfulness*) pada klaim email yang dihasilkan di setiap kondisi, untuk merumuskan rekomendasi pemanfaatan konteks berbasis bukti secara proporsional.

## 6. Ekspektasi Eksploratori / Hipotesis Kerja (`PROPOSED`; syarat format kampus `PENDING` pembimbing)

Karena penelitian ini berorientasi **eksploratori dengan `N = 5` kasus independen**, penelitian ini **tidak** menjanjikan pengujian hipotesis konfirmatori berskala populasi maupun kesimpulan signifikansi statistik. Apabila format proposal kampus mewajibkan pencantuman hipotesis kerja (`PENDING` konfirmasi pembimbing), rumusan yang digunakan adalah **ekspektasi eksploratori dua arah** yang tidak mengasumsikan konfigurasi penuh (`E1`) selalu unggul:

- **Ekspektasi 1 (terkait RQ1)**: Konfigurasi informasi kontekstual (`E0-E6`) berpotensi menghasilkan pola distribusi rating kualitas email yang berbeda lintas kondisi, namun penambahan konteks tidak diasumsikan otomatis meningkatkan seluruh dimensi kualitas (mengacu kontra-bukti distraksi/kekakuan bahasa di [synthesis/research-gap.md](synthesis/research-gap.md)).
- **Ekspektasi 2 (terkait RQ2)**: Penghilangan masing-masing blok konteks (`Ca`, `Co`, `Ct`, `I`, `B`) dari konfigurasi penuh (`E1`) dapat menimbulkan perubahan arah kualitas (*win/tie/loss* berpasangan *within-prospect*) yang berbeda antar blok maupun antar prospek, baik berupa penurunan, tidak berubah, maupun peningkatan pada dimensi tertentu.
- **Ekspektasi 3 (terkait RQ3)**: Penghilangan blok konteks tertentu dapat mengubah pola *factual support* terhadap referensi penuh, *context faithfulness* terhadap prompt aktual, *zero-claim rate*, serta kemunculan *extrinsic factual match* dari pengetahuan parametrik LLM.

## 7. Variabel, Unit Pengamatan, dan Kontrol Eksperimen (`PROPOSED`)

- **Variabel bebas**: `context_configuration`, satu faktor kategorikal dengan tujuh tingkat (`E0` sampai `E6`) yang mengablasi lima blok konteks (`Ca, Co, Ct, I, B`) satu per satu dari konfigurasi penuh (`E1`) dengan `P` tetap; **bukan** desain *full factorial* (`2^5 = 32`).
- **Outcome utama**: `Relevance` pada skala ordinal 1-5 (`PROPOSED`, dinilai evaluator praktisi yang kompeten).
- **Outcome sekunder kualitas pesan (ringan/opsional sesuai kompetensi dan hasil *dry-run* dalam batas 15-30 menit)**: `Personalization`, `Product-customer alignment`, dan `General message quality` (skala ordinal 1-5). Tidak ada dimensi yang dihapus tanpa pencatatan perubahan konstruk; penentuan dimensi sekunder yang benar-benar ditanyakan dikunci sebelum rating utama berdasarkan *dry-run* (lihat [methodology.md](methodology.md) Bagian 7).
- **Outcome sekunder audit klaim (dijalankan terpisah oleh peneliti, tidak dibebankan ke mitra)**: `Factual support` (`verdict_full`) dan `Context faithfulness` (`verdict_prompt`) per klaim atomik beserta `ZeroClaimRate` dan *extrinsic factual match* (lihat [methodology.md](methodology.md) Bagian 8).
- **Hierarki unit pengamatan (anti-pseudoreplikasi)**:
  1. **Unit kasus independen**: perusahaan prospek (`N = 5`).
  2. **Unit output**: email penawaran utuh (`35` email utama).
  3. **Unit observasi**: rating ordinal evaluator atau unit klaim atomik verifiabel.
  - Pengukuran berulang *within-prospect* (`7` kondisi), penilaian beberapa evaluator atas email yang sama, maupun banyak klaim dalam satu email **tidak** menambah jumlah sampel perusahaan independen (`N` tetap `5`).
- **Kontrol eksperimen utama**: satu produk `P`, satu kampanye `Ca`, satu kanal (email), satu versi LLM terpin, satu templat prompt berurutan blok tetap, bahasa/struktur/batas panjang/parameter decoding konsisten, tepat satu kontak profesional per perusahaan, dataset prospek dibekukan (*frozen snapshot*), serta setiap panggilan generasi dijalankan independen (*stateless*) tanpa riwayat percakapan maupun *live web retrieval*.

## 8. Batasan Ruang Lingkup & Batas Klaim (`DECIDED` / `PROPOSED`)

Hal-hal berikut berada **di luar ruang lingkup** dan **dilarang** diklaim sebagai hasil penelitian:

1. **Bukan uji konversi lapangan**: Tidak mengirim email sungguhan dan tidak mengukur *open rate*, *reply rate*, jadwal rapat, *conversion rate*, *lead quality* pasar, atau pendapatan. Kualitas yang diukur adalah kualitas yang dipersepsikan evaluator praktisi pada skenario *offline*.
2. **Bukan evaluasi SaaS atau studi komparasi multi-LLM**: NexLeads hanya sistem pendukung pembuatan dataset dan email terkontrol; penelitian tidak menguji kelayakan aplikasi komersial *end-to-end*, akurasi *lead discovery* pada pasar luas, maupun superioritas satu penyedia LLM dibanding LLM lain.
3. **Tidak menguji WhatsApp, banyak produk, atau *full factorial***: Kanal WhatsApp, multi-produk, efek produk `P` secara terpisah, serta interaksi kombinasi penuh (`2^5`) berada di luar desain.
4. **Batas generalisasi spesifik kasus**: Seluruh temuan berlaku spesifik untuk **5 kasus prospek terpilih, 1 produk software dan 1 kampanye, 1 versi LLM, 1 templat prompt, serta panel evaluator yang berpartisipasi**. Penelitian tidak mengklaim generalisasi populasi B2B, efek kausal pada perilaku pembeli nyata, atau novelty universal.
5. **Disiplin penafsiran selisih kecil**: Perbedaan yang kecil, seri (*tie*), atau tidak signifikan **tidak** boleh ditafsirkan sebagai bukti bahwa suatu blok konteks tidak berguna atau bahwa dua konfigurasi setara (*no effect / equivalence / Minimum Effective Context* berada di luar klaim desain ini).

## 9. Keluaran Penelitian yang Ditargetkan (`PROPOSED`)

1. Konfigurasi produk/kampanye/ICP terversi (`product_config`, `campaign_config`) dan daftar kandidat prospek beserta log seleksi.
2. *Frozen prospect snapshot* (`5` prospek terverifikasi dengan bukti sumber) beserta dokumen *Dataset Datasheet* 7 dimensi (adaptasi ID `86`).
3. Korpus `35` prompt, `35` email mentah hasil generasi LLM (`E0-E6`), dan log generasi lengkap (`generation_runs`).
4. Dataset rating *condition-blinded* dari praktisi (`human_ratings`) beserta ringkasan kesepakatan deskriptif pada subset tumpang tindih.
5. Dataset audit klaim atomik dua kerangka (`claim_annotations`) beserta ringkasan *factual support*, *context faithfulness*, `ZeroClaimRate`, dan *extrinsic factual match*.
6. Tabel, heatmap `5 x 7`, matriks arah berpasangan, dan rekomendasi pemanfaatan informasi kontekstual berbasis bukti eksploratori yang dapat direproduksi dari data CSV.

## 10. Tautan Kanonis Terkait

- Pipeline pendukung minimum NexLeads: [business-logic.md](business-logic.md)
- Taksonomi, desain `E0-E6`, sampling, protokol evaluasi 15-30 menit, dan audit klaim: [methodology.md](methodology.md)
- Rencana analisis statistik deskriptif berpasangan `N = 5` & opsi kondisional: [statistical-analysis.md](statistical-analysis.md)
- Sintesis 44 artikel & *research gap*: [synthesis/research-gap.md](synthesis/research-gap.md)
- Matriks bukti verbatim 202 kutipan: [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md)
- Status progres, item `DECIDED`/`PROPOSED`/`PENDING`, dan kesiapan: [research-status.md](research-status.md)
