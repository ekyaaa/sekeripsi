# Research Requirements

Dokumen ini adalah satu-satunya otoritas kanonis untuk judul kerja, identitas peneliti, ruang lingkup, rumusan masalah, tujuan, hipotesis tingkat tinggi, dan expected outputs penelitian.

## 1. Judul Penelitian (`DECIDED` sebagai arah kerja saat ini)

**Judul Bahasa Indonesia (kanonis saat ini):**

> Analisis Kontribusi Informasi Kontekstual terhadap Kualitas Pesan Penawaran B2B Menggunakan Context Ablation pada Large Language Model

**Judul Bahasa Inggris (padanan kerja):**

> Analyzing the Contribution of Contextual Information to B2B Sales Outreach Message Quality through Context Ablation in Large Language Models

> Catatan status: Judul ini merupakan pilihan arah penelitian aktif saat ini (`DECIDED`), bukan klaim bahwa judul telah memperoleh persetujuan administratif final dari dosen pembimbing atau penguji (`PENDING`).

## 2. Identitas Peneliti dan Institusi

- Nama: Ekya Muhammad Hasfi Fadlilurrahman
- NIM: 2341720111
- Program Studi: Sarjana Terapan Teknik Informatika
- Jurusan: Teknologi Informasi
- Institusi: Politeknik Negeri Malang
- Tahun Rencana: 2026

Data dosen pembimbing, penguji, tanggal ujian, dan mitra industri belum ditetapkan (`PENDING`) dan tidak boleh diasumsikan.

## 3. Jenis, Objek, Metode, dan Peran Sistem (`DECIDED`)

- **Jenis penelitian**: analisis eksperimen kuantitatif komparatif dengan desain repeated-measures / within-prospect.
- **Objek penelitian**: pesan penawaran (*sales outreach message*) B2B utuh yang dihasilkan oleh Large Language Model (LLM).
- **Metode eksperimen utama**: Context Ablation Study dengan teknik Leave-One-Context-Out.
- **Fokus utama**: mengestimasi kontribusi marginal masing-masing blok informasi kontekstual terhadap kualitas pesan dan dukungan faktual (*factual support* serta *faithfulness*).
- **Peran NexLeads**: sistem pendukung untuk penyiapan data prospek, konstruksi konteks terstruktur, dan generasi pesan; NexLeads bukan objek evaluasi sistem end-to-end. Rincian operasional ada di [business-logic.md](business-logic.md).
- **Peran mitra**: validator konteks bisnis dan evaluator kualitas pesan; mitra tidak diwajibkan mengadopsi aplikasi produksi ataupun menjalankan kampanye pengiriman aktual.

## 4. Batasan Ruang Lingkup (`DECIDED`)

Hal-hal berikut berada di luar outcome utama skripsi ini dan tidak boleh dijadikan klaim tujuan penelitian:

- Kualitas prospek (*lead quality*), *reply rate*, *delivery rate*, *conversion rate*, dan efisiensi akuisisi pelanggan aktual bukan outcome utama penelitian. Fitur terkait dapat diposisikan sebagai konteks pengembangan produk NexLeads di masa depan, bukan klaim hasil skripsi.
- Eksperimen tidak mengevaluasi efektivitas penjualan lapangan aktual dan tidak menyamakan kualitas pesan yang dipersepsikan evaluator dengan keberhasilan penjualan aktual.
- Kanal WhatsApp dipertahankan sebagai fitur produk pendukung, bukan variabel eksperimen kecuali arah riset direvisi secara eksplisit.
- Minimum Effective Context (MEC) bersifat kontribusi opsional, bukan janji utama; klaim MEC memerlukan pengujian kombinasi konteks tambahan serta desain equivalence atau non-inferiority dengan margin yang ditetapkan sebelumnya.

## 5. Rumusan Masalah (`PROPOSED`)

1. **RQ1**: Bagaimana pengaruh konfigurasi informasi kontekstual terhadap kualitas pesan penawaran B2B yang dihasilkan LLM?
2. **RQ2**: Bagaimana kontribusi marginal masing-masing blok informasi kontekstual terhadap kualitas pesan penawaran B2B?
3. **RQ3**: Bagaimana penghilangan blok informasi kontekstual memengaruhi dukungan faktual (*factual support*) dan kesetiaan terhadap konteks (*faithfulness*) pada pesan penawaran B2B?

## 6. Tujuan Penelitian (`PROPOSED`)

Setiap tujuan berpasangan langsung dengan rumusan masalah:

1. **T1 (menjawab RQ1)**: Menguji perbedaan kualitas pesan penawaran B2B lintas konfigurasi informasi kontekstual (E0 sampai E6) secara terkontrol.
2. **T2 (menjawab RQ2)**: Mengestimasi kontribusi marginal setiap blok konteks (Campaign, Company, Contact, ICP, dan Buying Signals) beserta ukuran ketidakpastiannya (confidence interval).
3. **T3 (menjawab RQ3)**: Menganalisis pengaruh penghilangan blok konteks terhadap dukungan faktual dan faithfulness klaim pada pesan untuk menyusun rekomendasi pemanfaatan konteks berbasis bukti.

> Catatan: Rekomendasi pemanfaatan konteks merupakan hasil sintesis empiris dari temuan, bukan keharusan membuktikan bahwa konfigurasi tertentu (seperti full context) selalu unggul.

## 7. Hipotesis dan Hierarki Pengujian (`PROPOSED`)

Spesifikasi formal model statistik, aturan gatekeeping, family koreksi ganda, dan fallback ditetapkan pada [statistical-analysis.md](statistical-analysis.md). Seluruh struktur pengujian di bawah berstatus `PROPOSED` dan aturan rincinya wajib dikunci sebelum eksperimen utama dimulai, bukan berdasarkan p-value hasil eksperimen.

1. **Primary omnibus test (outcome utama `Relevance`)**:
   - Menguji pengaruh konfigurasi informasi kontekstual (`E0` sampai `E6`) terhadap distribusi rating ordinal `Relevance` melalui Cumulative Link Mixed Model (CLMM) dan Likelihood Ratio Test (LRT), apabila model memenuhi persyaratan pemodelan.
   - `H0`: Tidak terdapat pengaruh konfigurasi informasi kontekstual (`E0` sampai `E6`) terhadap distribusi rating ordinal `Relevance` dalam model.
   - `H1`: Setidaknya satu konfigurasi informasi kontekstual menghasilkan distribusi rating ordinal `Relevance` yang berbeda secara sistematis.
2. **Primary planned contrasts (outcome utama `Relevance`)**:
   - Keenam kontras terencana pada outcome utama `Relevance` dengan koreksi Holm pada family pengujian yang ditetapkan sebelumnya:
     - `E1 vs E0`: full context vs baseline
     - `E1 vs E2`: kontribusi marginal Campaign Context
     - `E1 vs E3`: kontribusi marginal Company Context
     - `E1 vs E4`: kontribusi marginal Contact Context
     - `E1 vs E5`: kontribusi marginal ICP Context
     - `E1 vs E6`: kontribusi marginal Buying Signal Context
3. **Secondary analyses**:
   - Pengujian dan estimasi efek untuk outcome sekunder: `Personalization`, `Product-customer alignment`, `General message quality`, `Factual support`, dan `Faithfulness`.

> Catatan keputusan terbuka (`PENDING`): aturan gatekeeping antara uji omnibus dan planned contrasts, rincian family pengujian sekunder, serta kriteria pemicu metode fallback belum dikunci dan wajib ditetapkan sebelum pengumpulan data utama (lihat [statistical-analysis.md](statistical-analysis.md) dan [research-status.md](research-status.md)).

## 8. Expected Outputs dan Batas Klaim (`PROPOSED`)

Keluaran yang ditargetkan dari penelitian ini:

1. Dataset snapshot konteks prospek B2B terverifikasi beserta sumber bukti (*evidence*).
2. Korpus pesan penawaran hasil generasi LLM untuk seluruh kondisi E0 sampai E6 beserta log generasi.
3. Dataset penilaian evaluator praktisi (blinded, randomized) beserta estimasi reliabilitas/agreement.
4. Dataset hasil audit klaim faktual (*factual support* dan *faithfulness*).
5. Estimasi efek antar kondisi, kontribusi marginal per blok konteks, dan confidence interval.
6. Rekomendasi pemanfaatan informasi kontekstual berdasarkan bukti eksperimen.

Batasan integritas keluaran:

- Tidak ada angka hasil, statistik, atau temuan yang boleh direkayasa sebelum eksperimen dijalankan.
- Konfigurasi full context (E1) tidak diasumsikan wajib menang.
- Hasil yang tidak signifikan secara statistik tidak boleh ditafsirkan sebagai bukti kesetaraan antar kondisi.
- Tidak boleh menjanjikan penghematan biaya tanpa pengukuran biaya yang sesuai dan terverifikasi.

## 9. Tautan Kanonis Terkait

- Alur sistem pendukung NexLeads: [business-logic.md](business-logic.md)
- Desain eksperimen, taksonomi, dan protokol evaluasi: [methodology.md](methodology.md)
- Rencana analisis statistik dan power analysis: [statistical-analysis.md](statistical-analysis.md)
- Kandidat research gap dan perbandingan studi terdekat: [synthesis/research-gap.md](synthesis/research-gap.md)
- Daftar ketidakpastian dan item terbuka: [research-status.md](research-status.md)
