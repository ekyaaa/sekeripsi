# Dataset Datasheet Template (`[PLACEHOLDER: dataset_name / split_version]`)

> **Status Templat**: Kosong (belum ada dataset yang diaudit dan dikunci). Diisi secara reflektif oleh peneliti setiap kali satu dataset atau versi partisi eksperimen SER ditetapkan.

## 1. Motivation
- **Tujuan penggunaan dataset**: Evaluasi eksperimen seleksi segmen audio berbasis *machine learning* untuk inferensi `Emotion2Vec+ Large` pada lingkungan CPU terbatas ([../research-requirements.md](../research-requirements.md)).
- **Pembuat / sumber asli korpus**: `[PLACEHOLDER: nama institusi/penulis korpus asli, tahun rilis, DOI/tautan resmi]`.
- **Pendanaan / izin akses / lisensi**: `[PLACEHOLDER: jenis lisensi akademik/riset, status persetujuan akses, syarat redistribusi]`.

## 2. Composition
- **Jumlah utterance, penutur, dan sesi**: `[PLACEHOLDER: total utterance, jumlah speaker, jumlah session, bahasa]`.
- **Distribusi kelas emosi**: `[PLACEHOLDER: daftar kelas emosi asli, skema pemetaan kelas, jumlah dan proporsi per kelas]`.
- **Distribusi durasi utterance & kelayakan chunking**: `[PLACEHOLDER: min, p25, median, p75, p95, max durasi (detik); distribusi jumlah candidate chunks untuk durasi chunk uji; persentase bag dengan 1 instance]`.
- **Data hilang / anomali**: `[PLACEHOLDER: berkas audio rusak, durasi nol, label ambigu/disagreement yang dibuang atau dipertahankan]`.

## 3. Collection & Access Process
- **Metode perolehan data**: `[PLACEHOLDER: unduhan resmi/permohonan akses akademik, tanggal akses]`.
- **Kondisi rekam korpus asli**: `[PLACEHOLDER: studio/acted/improvised/natural, sample rate asli, jumlah kanal, tingkat noise]`.
- **Bias dan keterbatasan yang diketahui**: `[PLACEHOLDER: domain bahasa, bias aktor/naskah, ketidakseimbangan kelas, keterbatasan durasi pendek]`.

## 4. Preprocessing, Chunking, & Split Protocol
- **Preprocessing audio**: `[PLACEHOLDER: resampling, konversi mono, normalisasi amplitudo, trimming silence (jika ada)]`.
- **Pembentukan candidate chunks**: `[PLACEHOLDER: durasi chunk, stride, overlap, strategi padding, aturan utterance < 1 chunk]`.
- **Skema split anti-leakage**: `[PLACEHOLDER: speaker-independent / session-independent split, mis. 5-fold LOSO; konfirmasi split dilakukan sebelum chunking dan tidak ada kebocoran scaler/selector/classifier]`.

## 5. Uses
- **Penggunaan yang diizinkan**: Eksperimen *offline* klasifikasi emosi akustik (`RQ1-RQ3`), pelatihan selector ringan pada *train split*, dan benchmark efisiensi inferensi CPU terkontrol.
- **Penggunaan yang dilarang**: Klaim diagnosis psikologis/medis, redistribusi ulang berkas audio melanggar lisensi, atau pelatihan pada data *test split*.

## 6. Distribution, Access, & Retention
- **Penyimpanan lokal**: Berkas audio mentah disimpan terpisah di luar repositori Git; hanya manifest/ringkasan agregat non-sensitif yang dicatat.
- **Retensi & kepatuhan lisensi**: `[PLACEHOLDER: aturan penyimpanan dan penghapusan sesuai perjanjian lisensi korpus]`.

## 7. Maintenance & Versioning
- **Versi manifest & hash integritas**: `[PLACEHOLDER: manifest_version, freeze_timestamp, sha256_manifest]`.
- **Immutabilitas split**: Perubahan definisi split atau filtering data wajib membuat versi manifest dan datasheet baru.
