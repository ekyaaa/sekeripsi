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

Taksonomi berikut adalah taksonomi kerja penelitian (`PROPOSED`); tidak diklaim berasal secara persis dari satu artikel tertentu.

| Kode | Blok Konteks | Isi | Peran dalam Eksperimen |
| :---: | :--- | :--- | :--- |
| `P` | Product | Fitur, manfaat, value proposition | Tetap (Fixed) |
| `Ca` | Campaign | Tujuan, positioning, strategi penawaran | Diuji (Ablated) |
| `Co` | Company | Industri, ukuran, lokasi, aktivitas bisnis | Diuji (Ablated) |
| `Ct` | Contact | Peran, jabatan, tanggung jawab profesional | Diuji (Ablated) |
| `I` | ICP | Kriteria target dan matching rationale terkontrol | Diuji (Ablated) |
| `B` | Buying signals | Bukti aktivitas seperti ekspansi, investasi, rekrutmen, atau proyek baru | Diuji (Ablated) |

### 2.1 Elemen Konteks Tetap dan Definisi Baseline (E0)
- **Elemen tetap di seluruh kondisi**: instruksi tugas (*task instruction*: kanal, bahasa, format, batas panjang, tujuan penulisan, dan larangan membuat klaim tanpa dukungan bukti), identitas pengirim minimum, dan blok Product (`P`).
- **Aturan identitas perusahaan penerima**: apabila nama/identitas perusahaan penerima tetap dipertahankan di seluruh kondisi untuk keperluan sapaan (*addressing*), elemen tersebut harus dideklarasikan secara eksplisit sebagai konteks tetap, dan `E0` disebut sebagai **baseline tanpa personalisasi substantif** (tidak mengklaim `E0` bebas identitas sama sekali).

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

### 3.1 Perbandingan Terencana dan Batas Inferensi Desain
- **Enam perbandingan terencana (*planned contrasts*)**: `E1 vs E0`, `E1 vs E2`, `E1 vs E3`, `E1 vs E4`, `E1 vs E5`, dan `E1 vs E6` (sebagai primary planned contrasts pada outcome `Relevance`, serta digunakan pada secondary analyses sesuai hierarki pengujian di [statistical-analysis.md](statistical-analysis.md)).
- **Efek produk tidak diestimasi**: karena `P` tetap aktif di seluruh kondisi, penelitian ini tidak mengestimasi efek informasi produk.
- **Bukan full factorial**: desain ini tidak mengestimasi seluruh interaksi antar kombinasi blok.
- **Interpretasi efek**: efek yang diukur adalah **kontribusi marginal** sebuah blok ketika dihilangkan dari konfigurasi penuh (`E1`), bukan kepentingan intrinsik tiap fakta secara terisolasi.

## 4. Audit Overlap dan Dependency Antar Blok (`PROPOSED` / `PENDING` finalisasi)

Sebelum eksperimen dijalankan, batas antar blok harus diaudit dan dikunci:

1. **Provenance dan dependency**: catat asal setiap fakta dan ketergantungannya terhadap fakta atau blok lain.
2. **Pemisahan raw context vs derived context**: bedakan konteks mentah (profil perusahaan, peran kontak, bukti kejadian) dari konteks turunan (matching rationale, skor ICP, inferensi kebutuhan).
3. **Batas ICP dan Buying Signals**: kriteria ICP merupakan konfigurasi pengguna, sedangkan *buying signals* dapat memuat fakta mentah maupun inferensi yang wajib dipisahkan secara eksplisit.
4. **Pencegahan kebocoran lintas blok**: cegah fakta yang sama muncul kembali melalui ringkasan blok lain. Jika penghilangan suatu blok masih memungkinkan model menginferensi informasi yang redundan dari blok tersisa, catat dan interpretasikan hasil sebagai **efek penghilangan blok**, bukan penghapusan semantik total.
5. **Kebijakan perubahan tunggal**: tetapkan kebijakan batas blok sebelum eksperimen; jangan diam-diam mengubah beberapa blok sekaligus lalu menyebutnya ablation tunggal.
6. **Skor ICP vs rationale dalam prompt**: skor numerik ICP tidak wajib diberikan kepada LLM; keputusan final penggunaan skor vs rationale terkontrol berstatus `PENDING`.

## 5. Dataset Snapshot dan Kontrol Eksperimen (`PROPOSED`)

### 5.1 Skema Frozen Prospect Snapshot
Dataset prospek disusun dari sumber terverifikasi dan dibekukan (*frozen snapshot*) sebelum generasi pesan dimulai. Setiap catatan fakta menyimpan:
- `prospect_id`
- `product_id` dan `campaign_id`
- `context_category` (`P`, `Ca`, `Co`, `Ct`, `I`, `B`)
- `fact_id`
- `claim` (isi fakta/pernyataan)
- `source_url_or_doc` dan `quote` (kutipan sumber)
- `retrieval_date`
- `verification_status`
- `dependency` (relasi ketergantungan dengan fakta/blok lain)

### 5.2 Skema Log Generasi LLM
Setiap eksekusi generasi menyimpan:
- `run_id`, `message_id`, `prospect_id`, `condition_id` (`E0`..`E6`)
- `model_name` dan `model_version`
- `prompt_template_version` dan teks prompt lengkap
- Parameter decoding (`temperature`, `top_p`, `max_tokens`, `seed` bila tersedia)
- `prompt_tokens`, `completion_tokens`, `latency_ms`
- Teks output pesan utuh

### 5.3 Aturan Kontrol Eksperimen
- **Tidak ada pengambilan data web baru saat generasi**: seluruh generasi hanya membaca snapshot yang sudah dibekukan.
- **Konstansi konfigurasi**: gunakan model/versi, template prompt, instruksi tugas, urutan blok, produk, daftar perusahaan, kanal, bahasa, batas panjang, dan parameter decoding yang konsisten di seluruh kondisi.
- **Sesi independen**: setiap generasi dijalankan pada sesi/request terpisah tanpa riwayat percakapan lintas kondisi. Catat `seed` jika didukung penyedia model tanpa mengklaim determinisme absolut.
- **Panjang prompt**: catat jumlah token prompt per kondisi; jangan menambahkan teks pengisi (*filler*) untuk menyamakan panjang prompt tanpa justifikasi metodologis.
- **Missing data dan aturan inklusi**: tetapkan aturan penanganan blok kosong sebelum eksperimen. Apabila sebuah blok kosong pada suatu prospek, kondisi penuh (`E1`) dan kondisi ablation untuk blok tersebut dapat menjadi identik sehingga tidak informatif. Apabila seleksi sampel hanya mengambil prospek dengan seluruh blok lengkap, potensi bias seleksi wajib dilaporkan secara eksplisit.

### 5.4 Rancangan Skala Operasional Kerja (`PROPOSED`, belum dikunci)
- Satu mitra industri (`PENDING` konfirmasi)
- Satu produk (`PENDING` konfirmasi)
- Satu kanal utama: **email** sebagai rekomendasi awal (`PROPOSED`; WhatsApp tetap fitur produk, bukan variabel eksperimen kecuali direvisi)
- Satu model LLM utama (`PENDING` pemilihan model/versi)
- Studi pilot: 5 sampai 10 perusahaan untuk kalibrasi rubrik, pengecekan overlap konteks, dan estimasi parameter simulasi power
- Evaluator praktisi: beberapa evaluator (target awal 3 praktisi jika feasible; `PENDING` konfirmasi)
- Ukuran sampel utama dan jumlah pengulangan (*runs*): ditetapkan setelah pilot dan simulasi power analysis (angka 30 perusahaan hanya ilustrasi perencanaan awal, bukan hasil power analysis)

## 6. Variabel Penelitian (`PROPOSED`)

- **Variabel independen utama**: `context_configuration`, variabel kategorikal tujuh tingkat (`E0` sampai `E6`). Keberadaan blok `Ca`, `Co`, `Ct`, `I`, dan `B` merupakan komponen perlakuan, bukan desain lima faktor independen penuh.
- **Struktur unit pengamatan**: unit output adalah pesan (`message`); perusahaan (`prospect`) adalah blok pengukuran berulang; evaluator (`evaluator`) dan pengulangan generasi (`run`) dapat menimbulkan korelasi antar observasi.

| Outcome | Operasionalisasi | Peran / Status |
| :--- | :--- | :--- |
| `Relevance` | Kesesuaian isi pesan dengan kondisi dan kebutuhan calon pelanggan; rating ordinal 1 sampai 5 | Usulan primary outcome (`PROPOSED`) |
| `Personalization` | Pemanfaatan informasi spesifik prospek secara bermakna (bukan sekadar menyisipkan nama); rating ordinal 1 sampai 5 | Secondary outcome (`PROPOSED`) |
| `Product-customer alignment` | Kejelasan hubungan manfaat produk dengan kebutuhan penerima; rating ordinal 1 sampai 5 | Secondary outcome, adaptasi domain (`PROPOSED`) |
| `General message quality` | Kejelasan, profesionalisme, struktur, dan kelayakan pengiriman pesan; rating ordinal 1 sampai 5 | Secondary outcome (`PROPOSED`) |
| `Factuality / faithfulness` | Dukungan klaim atomik terhadap bukti terverifikasi dan konteks prompt; anotasi per klaim | Secondary outcome (`PROPOSED`) |
| `Token / cost / latency` | Metrik log generasi terukur dari API/runtime | Deskriptif opsional; bukan ukuran efisiensi akuisisi pelanggan |

## 7. Protokol Human Evaluation (`PROPOSED`)

- **Rubrik berjangkar (*anchored rubric*)**: skala ordinal 1 sampai 5 dengan deskriptor perilaku/kriteria eksplisit per dimensi, ditinjau oleh praktisi, lalu diuji dan dikalibrasi pada tahap pilot.
- **Pengacakan dan blinding**: urutan pesan diacak, label kondisi (`E0`..`E6`) disembunyikan dari evaluator, dan seluruh evaluator menerima paket informasi referensi prospek yang sama ketika menilai pesan untuk prospek yang sama.
- **Penugasan evaluator**: kualifikasi, jumlah evaluator, dan skema penugasan (overlap antar penilai) dirancang agar inter-rater agreement dapat diestimasi secara valid.
- **Evaluasi otomatis sebagai pelengkap saja**: LLM-as-a-judge hanya opsional dan wajib divalidasi kesesuaiannya terhadap penilaian manusia. Metrik berbasis tumpang-tindih n-gram seperti BLEU/ROUGE tidak digunakan sebagai ukuran utama kualitas outreach karena tidak tersedia satu referensi pesan tunggal yang valid.
- **Batas validitas konstruk**: kualitas atau daya persuasi yang dipersepsikan evaluator (*perceived persuasiveness*) tidak disamakan dengan efektivitas penjualan lapangan aktual.

## 8. Protokol Audit Faktualitas dan Faithfulness (`PROPOSED`)

Protokol ini mengadaptasi prinsip dekomposisi dan verifikasi klaim atomik dari FActScore dan VeriScore, bukan memakai benchmark aslinya tanpa modifikasi (status verifikasi literatur: `PENDING` di [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md)).

1. **Dekomposisi klaim**: pecah isi pesan menjadi klaim faktual atomik dan pisahkan secara tegas dari non-klaim (sapaan, pertanyaan retoris, ekspresi kesopanan).
2. **Kategori klasifikasi klaim**:
   - `supported`: didukung langsung oleh sumber referensi yang berlaku.
   - `contradicted`: bertentangan dengan sumber referensi yang berlaku.
   - `not found`: tidak ditemukan dukungannya dalam sumber referensi yang berlaku.
3. **Pembedaan dua kerangka evaluasi**:
   - **Factual support**: dievaluasi terhadap **seluruh korpus bukti terverifikasi** milik prospek yang sama (sama di semua kondisi).
   - **Faithfulness**: dievaluasi hanya terhadap **konteks yang benar-benar diberikan dalam prompt** pada kondisi tersebut.
4. **Aturan interpretasi khusus**:
   - Klaim yang benar menurut korpus bukti penuh tetapi tidak berasal dari prompt kondisi tertentu tidak otomatis dikategorikan sebagai klaim palsu (menunjukkan *extrinsic factual match* atau kebocoran pengetahuan, bukan halusinasi kontradiktif).
   - Label `not found` tidak otomatis berarti salah secara dunia nyata, melainkan tidak terverifikasi pada rujukan yang ditentukan.
   - Hipotesis kebutuhan yang dikualifikasi (*hedged hypothesis*), janji/klaim kapabilitas produk, dan ajakan bertindak (*call to action*) wajib memiliki aturan klasifikasi tertulis yang konsisten sebelum anotasi utama dimulai (`PENDING`).
5. **Pencatatan dan pelaporan**:
   - Setiap klaim menyimpan `evidence_id` (jika ada) dan alasan *verdict*.
   - Laporkan proporsi `supported`, `contradicted`, dan `not found`, rata-rata/distribusi jumlah klaim per pesan, jumlah pesan tanpa klaim faktual, serta hasil audit reliabilitas antar anotator.
   - **Aturan penyebut nol**: pesan dengan nol klaim faktual tidak boleh otomatis diberi skor 100% atau 0%; laporkan secara terpisah.
   - Validasi kualitas dekomposisi klaim dan anotasi verdict dilakukan dengan pemeriksaan manusia.
