# Research Gap dan Pemosisian Penelitian

Dokumen ini adalah otoritas kanonis untuk kandidat *research gap* dan pemosisian penelitian terhadap literatur terdekat. Judul kerja, rumusan masalah, dan tujuan ditetapkan di [../research-requirements.md](../research-requirements.md). Pemetaan klaim ke bukti PDF fisik dicatat di [evidence-matrix.md](evidence-matrix.md).

> Status keseluruhan klaim gap pada tahap pasca-migrasi ini adalah `PENDING`. Seluruh klaim komparatif terhadap penelitian terdahulu baru boleh dinaikkan ke status `VERIFIED` setelah berkas PDF fisik di `articles/proposal/` dibaca langsung dan dikutip dengan nomor halaman fisik 1-based.

## 1. Kandidat Research Gap (`PROPOSED` / `PENDING` verifikasi full-text)

Literatur yang teridentifikasi dalam korpus awal mencakup personalisasi LLM, *context engineering* dan *context selection*, evaluasi teks generatif (termasuk evaluasi manusia dan audit faktualitas), serta pemanfaatan LLM pada konteks penjualan dan pemasaran.

Kandidat gap yang perlu diverifikasi secara sistematis terhadap korpus `articles/proposal/`:
- Sejauh mana studi terdahulu secara terkontrol menguji **kontribusi marginal** blok informasi kontekstual spesifik B2B (`Campaign`, `Company profile`, `Contact role`, `ICP`, dan `Buying signals`) terhadap kualitas **pesan penawaran B2B utuh** dengan menggabungkan **practitioner human evaluation** (blinded, repeated-measures) dan **audit faktualitas serta faithfulness** per klaim.

## 2. Pembeda yang Diusulkan (`PROPOSED`)

1. **Granularitas blok konteks B2B**: memisahkan konteks menjadi enam blok kerja terstruktur (`P`, `Ca`, `Co`, `Ct`, `I`, `B`) dengan batas audit overlap dan dependency.
2. **Objek pesan outreach utuh**: mengevaluasi pesan penawaran B2B lengkap, bukan sekadar klasifikasi pendek, rekomendasi profil, atau ringkasan terpisah.
3. **Desain Leave-One-Context-Out terkontrol**: mengestimasi kontribusi marginal setiap blok dari konfigurasi penuh (`E1 vs E2..E6`) dan kontras terhadap baseline (`E1 vs E0`) dalam desain within-prospect.
4. **Evaluasi ganda (kualitas + bukti)**: menggabungkan penilaian kualitas oleh praktisi (relevansi, personalisasi, *product-customer alignment*, kualitas umum) dengan audit dukungan faktual (*factual support*) dan kesetiaan konteks (*faithfulness*).

## 3. Batas Klaim dan Disiplin Akademik

- **Context ablation bukan metode baru**: metode ablation umum dipakai dalam eksperimen NLP dan ML; kontribusi yang diusulkan bersifat desain eksperimen dan temuan empiris domain B2B, bukan klaim penemuan metode ablation baru.
- **Larangan klaim universal**: dilarang menyatakan "belum ada penelitian serupa sama sekali" atau "penelitian pertama secara universal". Gunakan perumusan berbasis bukti yang dibatasi pada korpus terverifikasi setelah telaah full-text selesai.
- **Klaim gap sementara**: seluruh perbandingan di bawah masih berstatus `PENDING` sampai PDF fisik masing-masing artikel diperiksa langsung.

## 4. Target Perbandingan Penelitian Terdekat (`PENDING` telaah full-text)

Artikel berikut diprioritaskan untuk pemeriksaan full-text langsung dari `articles/proposal/` guna memvalidasi atau merevisi kandidat gap:

| Kelompok Pembanding | ID Korpus | Kandidat Fokus Perbandingan | Catatan Verifikasi | Status |
| :--- | :---: | :--- | :--- | :---: |
| Benchmark personalisasi LLM | `04`, `11` | LongLaMP (`04`), LaMP (`11`): jenis tugas, profil pengguna, dan metrik personalisasi | Bandingkan objek pesan B2B dan struktur konteks | `PENDING` |
| Survey konteks & personalisasi | `10`, `17` | Context Engineering Survey (`10`), Personalization Survey (`17`): taksonomi konteks dan celah evaluasi | Cek definisi konteks dan posisi ablation | `PENDING` |
| Studi evaluasi personalisasi & sales terdekat | `55`, `78` | Kandidat SDR-Arena / SDR-Bench dan AuPEL (`78`, Wang 2023) | **Perhatian atribusi**: periksa langsung PDF ID `55` (Srivastava, 2026) dan ID `78` (Wang, 2023) untuk memastikan judul, nama benchmark, penulis, dan cakupan agar tidak terjadi kesalahan atribusi antar paper | `PENDING` |
| Domain sales, marketing, & human eval | `21`, `22`, `29`, `30`, `32` | Personalized Marketing (`21`), Source Disclosure (`22`), Human Evaluation (`29`), Selling Skill / SalesLLM (`30`), AI-Salesman (`32`) | Bandingkan objek, kanal, protokol evaluasi praktisi, dan keberadaan ablation blok konteks | `PENDING` |
| Audit faktualitas, faithfulness, & atribusi | `33`, `35`, `43`, `44`, `47`, `54` | Correctness/Faithfulness (`33`), FactBench (`35`), FActScore (`43`), VeriScore (`44`), Claim Decomposition (`47`), Attribution (`54`) | Cek syarat adaptasi protokol dekomposisi dan label klaim | `PENDING` |
| Pemodelan ordinal, CLMM, power, & agreement | `62`, `64`, `66`, `68`, `76`, `77` | Tutorial ordinal (`62`, `64`), bahaya model metrik (`66`, `68`), CLMM (`76`), agreement multi-observer (`77`) | Verifikasi dasar pemilihan CLMM, simulasi power, dan metrik agreement | `PENDING` |
