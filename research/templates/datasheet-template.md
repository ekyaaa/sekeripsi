# Dataset Datasheet Template: Frozen Prospect Snapshot (`[PLACEHOLDER: snapshot_version]`)

> **Status Templat**: Kosong (belum ada data prospek aktual). Diadaptasi secara tidak preskriptif dari *Datasheets for Datasets* (Gebru et al., 2021, arXiv v8, ID `86`; `ev-gebru-01..04`). Wajib diisi secara reflektif oleh peneliti (**tidak** diotomatisasi penuh) setiap kali satu versi *frozen snapshot* dikunci. Penyusunan datasheet ini **tidak** membuktikan representativitas sampel maupun kepatuhan hukum formal.

## 1. Motivation
- **Tujuan penyusunan dataset**: Eksperimen eksploratori *Context Ablation* (`E0-E6`) pada `N = 5` perusahaan prospek B2B untuk menjawab `RQ1-RQ3` ([../research-requirements.md](../research-requirements.md)).
- **Pembuat & konteks akademik**: `[PLACEHOLDER: nama peneliti, NIM, program studi, pembimbing]`.
- **Pendanaan / sponsor / konflik kepentingan**: `[PLACEHOLDER: catat status kemitraan Venturo dan [SOFTWARE_HOUSE_MITRA_2 (nama badan usaha belum ditetapkan)] serta konfirmasi COI]`.

## 2. Composition
- **Jumlah entitas & struktur**: `5` perusahaan prospek unik (`P1-P5`), masing-masing tepat `1` kontak profesional target (`Ct`), menghasilkan `35` email utama (`5 x 7`).
- **Ringkasan sektor, skala, dan wilayah**: `[PLACEHOLDER: isi setelah freeze; tanpa identitas asli bila publikasi anonim]`.
- **Kelengkapan blok & data hilang**: `[PLACEHOLDER: laporkan jumlah kandidat ditemukan -> lolos ER -> mandatory ICP pass/fail/unknown -> punya B terverifikasi vs B kosong -> 5 kasus terpilih]`.
- **Anonimisasi & identifikasi**: Seluruh ekspor menggunakan `prospect_id` pseudonim; tabel pemetaan identitas asli disimpan terpisah di luar repositori Git.

## 3. Collection Process
- **Produk & kampanye acuan**: `[PLACEHOLDER: product_id, version, campaign_id]`.
- **Daftar sumber publik/legal & catatan ToS**: `[PLACEHOLDER: daftar sumber, metode akses legal, dan pemeriksaan ToS faktual (bukan putusan hukum)]`.
- **Jendela waktu pengumpulan**: `[PLACEHOLDER: snapshot_window_start sampai snapshot_window_end]`.
- **Kueri & istilah perluasan**: `[PLACEHOLDER: rujuk log query_id dan daftar istilah perluasan transparan]`.
- **Bias seleksi yang diketahui**: *Online visibility bias* (`ev-shi-04`), *HTML crawlability bias* (`ev-dhaen-04`), *top-ranked WSM bias*, *complete-case bias* (wajib memiliki `Co/Ct/B`), dan sempitnya cakupan 1 target pasar.

## 4. Preprocessing, Cleaning, Entity Resolution, & Verification
- **Ekstraksi terstruktur**: `[PLACEHOLDER: skema JSON / tool ekstraksi + catatan seluruh hasil diperlakukan sebagai kandidat]`.
- **Staged company ER**: `[PLACEHOLDER: jumlah duplikat tergabung & pasangan ambigu yang ditinjau manual]`.
- **Verifikasi manual & resolusi konflik**: `[PLACEHOLDER: ringkasan Tier 1-3, fakta verified vs conflicting/rejected, pengecekan event_date, serta verifikasi nol inferensi pain point dan nol skor WSM di blok eksperimen]`.

## 5. Uses
- **Penggunaan yang diizinkan**: Eksperimen *offline* `E0-E6`, evaluasi praktisi *condition-blinded*, dan audit klaim atomik dua kerangka untuk skripsi.
- **Penggunaan yang dilarang**: Pengiriman email/pesan komersial ke prospek nyata, klaim efektivitas konversi/penjualan, pelatihan ulang model komersial tanpa izin, dan generalisasi populasi pasar B2B.

## 6. Distribution, Access, & Retention
- **Kontrol akses**: Hanya peneliti, dosen pembimbing, dan evaluator ber-NDA pada paket anonim; **tidak** dipublikasikan mentah ke publik.
- **Persetujuan & kerahasiaan**: `[PLACEHOLDER: status surat izin mitra, informed consent evaluator, dan NDA]`.
- **Jadwal retensi & penghapusan**: `[PLACEHOLDER: disepakati bersama pembimbing dan mitra pasca-sidang]`.

## 7. Maintenance & Versioning
- **Versi & hash integritas**: `[PLACEHOLDER: snapshot_version, freeze_timestamp, snapshot_sha256]`.
- **Immutabilitas**: Tidak ada perubahan data setelah `freeze_timestamp`; setiap revisi wajib membuat versi snapshot dan datasheet baru.
