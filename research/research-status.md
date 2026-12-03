# Research Status dan Daftar Keputusan Terbuka

Terakhir diperbarui: `2026-12-03`

## 1. Status Umum Repositori

| Komponen | Status | Keterangan |
| :--- | :---: | :--- |
| Konteks penelitian Markdown (`research/`) | `DECIDED` / `PROPOSED` | Migrasi konteks selesai; satu arah penelitian aktif (Context Ablation Study pesan penawaran B2B berbasis LLM) |
| Korpus PDF literatur (`articles/proposal/`) | `VERIFIED` (keberadaan file) | 78 target artikel di `article-list.md`: 70 PDF valid tersedia di disk (23/23 Utama, 47/55 Pendukung), 8 artikel Pendukung belum tersedia |
| Telaah full-text per artikel (`research/papers/`) | `PENDING` | 0 dari 70 PDF selesai ditelaah dan diekstrak kutipan verbatim halaman 1-based pada konteks baru |
| Evidence matrix (`research/synthesis/evidence-matrix.md`) | `PENDING` | 23 referensi prioritas sudah dipetakan ke nama file PDF eksak; verifikasi halaman dan kutipan verbatim belum dijalankan |
| Naskah proposal (`latex/proposal/`) | `INACTIVE` (scaffold kosong) | Konten lama dihapus; scaffold format Polinema dipertahankan tanpa bab substantif, BibTeX kosong, evidence map `{}` |
| Web preview (`web/`) | `READY` (empty state) | Referensi lama dihapus; `web/src/generated/index.json` kosong dan menampilkan empty state yang valid |

## 2. Ringkasan Ketersediaan Korpus `articles/proposal/`

Verifikasi terhadap working tree per `2026-12-03`:
- Total target dalam [../articles/proposal/article-list.md](../articles/proposal/article-list.md): **78 artikel unik** (ID `01` sampai `78`).
- Tersedia fisik di `articles/proposal/`: **70 PDF** (23/23 artikel **Utama**, 47/55 artikel **Pendukung**).
- Belum tersedia fisik (8 artikel **Pendukung**, tidak boleh disitasi sebagai bukti lokal):
  - Perlu unduh manual via browser/repositori OA: ID `60` (Baayen, 2008), `61` (Brauer & Curtin, 2018), `70` (Pujol-Rigol, 2025).
  - Paywall penerbit (perlu akses langganan kampus): ID `27` (Saxena, 2026), `31` (Wang, 2026), `69` (Lin, 2015), `71` (Qiu, 2026), `73` (Schober, 2021).

> Keberadaan berkas PDF di disk **bukan** bukti bahwa artikel sudah dibaca atau tervalidasi secara ilmiah.

## 3. Daftar Keputusan `PROPOSED` / `PENDING` dan Ketidakpastian Metodologis

Seluruh item di bawah wajib diselesaikan sebelum eksperimen utama atau penulisan klaim final pada proposal:

| No | Area Ketidakpastian | Status | Rincian yang Perlu Ditetapkan |
| :---: | :--- | :---: | :--- |
| 1 | Persetujuan administratif judul & identitas penguji | `PENDING` | Persetujuan judul oleh dosen pembimbing; penetapan nama/NIP Pembimbing Utama, Pembahas I, Pembahas II, dan tanggal ujian |
| 2 | Mitra industri dan produk target | `PENDING` | Identitas mitra, satu produk target, deskripsi/value proposition produk, serta konfigurasi campaign & kriteria ICP aktual |
| 3 | Kanal utama eksperimen | `PROPOSED` | Rekomendasi awal adalah satu kanal (email); perlu konfirmasi final (WhatsApp tetap fitur produk di luar eksperimen kecuali direvisi) |
| 4 | Model LLM, versi, dan parameter generasi | `PENDING` | Penetapan satu model/versi spesifik, template prompt, batas panjang, serta parameter decoding (`temperature`, `top_p`, `seed` jika ada) |
| 5 | Batas taksonomi konteks, overlap, dan dependency | `PROPOSED` / `PENDING` | Audit overlap antar blok (`P`, `Ca`, `Co`, `Ct`, `I`, `B`), pemisahan raw vs derived context, aturan identitas penerima pada `E0`, dan keputusan apakah skor numerik ICP dimasukkan ke prompt atau hanya rationale terkontrol |
| 6 | Data prospek, missing data, dan sampling | `PENDING` | Sumber data legal/diizinkan, aturan WSM (skala, threshold, missing data), aturan inklusi untuk prospek dengan blok kosong, dan pelaporan bias seleksi |
| 7 | Rubrik evaluasi manusia 1-5 | `PENDING` | Penyusunan rubrik berjangkar per dimensi (`Relevance`, `Personalization`, `Product-customer alignment`, `General message quality`), tinjauan praktisi, dan kalibrasi pilot |
| 8 | Evaluator praktisi & skema penugasan | `PROPOSED` / `PENDING` | Kualifikasi evaluator, jumlah final (target awal 3 praktisi jika feasible), serta skema overlap penugasan untuk estimasi agreement |
| 9 | Studi pilot & power analysis | `PENDING` | Pelaksanaan pilot pada 5 sampai 10 perusahaan dan simulasi power berbasis efek minimum bermakna untuk mengunci jumlah sampel utama dan jumlah run (angka 30 hanya ilustrasi) |
| 10 | Struktur final model statistik (CLMM & fallback) | `PROPOSED` / `PENDING` | Penetapan struktur random effects (`prospect`, `evaluator` sebagai random/fixed, `message`, `run`), aturan gatekeeping omnibus/kontras, definisi family koreksi Holm untuk outcome primer dan sekunder, serta protokol fallback sebelum eksperimen utama |
| 11 | Protokol audit faktualitas/faithfulness | `PROPOSED` / `PENDING` | Aturan klasifikasi eksplisit untuk hipotesis kebutuhan berkualifikasi, janji produk, dan CTA; serta validasi manusia untuk dekomposisi klaim dan verdict |
| 12 | Etika, privasi, dan kepatuhan data | `PENDING` | Protokol minimalisasi data kontak profesional, anonimisasi untuk laporan akademik bila diperlukan, dan verifikasi legalitas sumber data |
| 13 | Verifikasi full-text literatur & atribusi | `PENDING` | Pembacaan langsung PDF prioritas (23 artikel Utama di [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md)), verifikasi klaim gap di [synthesis/research-gap.md](synthesis/research-gap.md), serta pengecekan khusus atribusi SDR-Arena/SDR-Bench (cek ID `55`) dan AuPEL (ID `78`) |

## 4. Langkah Berikutnya yang Disarankan

1. Membaca full-text seluruh 23 artikel berprioritas `Utama` di `articles/proposal/` (dimulai dari pembanding terdekat ID `55` dan `78`, dilanjutkan ID `04`, `10`, `11`, `17`, `21`, `22`, `29`, `30`, `32`, `33`, `35`, `43`, `44`, `47`, `54`, `62`, `64`, `66`, `68`, `76`, `77`), membuat catatan di `research/papers/<ID>-<slug>/`, dan memutakhirkan [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) serta [synthesis/research-gap.md](synthesis/research-gap.md).
2. Mengonfirmasi mitra, produk, kanal, model LLM, dan persetujuan judul dengan dosen pembimbing.
3. Mengaktifkan kembali `latex/proposal/document.json` hanya ketika penulisan naskah proposal resmi dimulai dengan sitasi PDF terverifikasi.
