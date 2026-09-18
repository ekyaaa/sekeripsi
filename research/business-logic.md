# Logika Penelitian — Otomasi Proses Lead Generation dan Outreach Berbasis AI

## Judul Penelitian

Analisis Otomasi Proses Lead Generation dan Outreach Berbasis AI Menggunakan Parameter Kualitas Lead, Personalisasi, dan Efisiensi

## Peneliti

- **Nama**: Ekya Muhammad Hasfi Fadlilurrahman
- **NIM**: 2341720111
- **Program Studi**: Sarjana Terapan Teknik Informatika
- **Jurusan**: Teknologi Informasi
- **Institusi**: Politeknik Negeri Malang

## Masalah Penelitian & Batasan Intervensi Manusia

Proses akuisisi prospek B2B tradisional sangat bergantung pada aktivitas manual yang memakan waktu dan tidak efisien. Tim penjualan menghabiskan waktu signifikan untuk pencarian bisnis, ekstraksi data kontak, kualifikasi prospek, analisis kebutuhan, dan penyusunan pesan *outreach*.

Pada arsitektur sistem penelitian ini, **intervensi manusia secara spesifik dibatasi hanya pada tahap awal (*Targeting & Offer Definition*)**, yaitu memasukkan tiga parameter input utama:
1. **Jenis Bisnis Target** (misal: B2B Software, Digital Agency, IT Consulting)
2. **Lokasi Target** (misal: Kota/Wilayah Spesifik)
3. **Produk / Layanan yang Ditawarkan** (misal: Layanan Pengembangan Perangkat Lunak, Otomasi AI, Pemasaran Digital)

Setelah tiga parameter input ini diberikan oleh pengguna, sistem mengeksekusi alur perayapan otomatis yang komprehensif:
- **Perayapan Google Maps**: Mencari seluruh entitas bisnis di lokasi target sesuai jenis bisnis yang diinputkan.
- **Ekstraksi Multi-Sumber Lengkap**: Mengambil seluruh informasi dari situs web resmi perusahaan, akun media sosial (LinkedIn, Instagram, Facebook, Twitter/X), deskripsi bisnis, hingga rincian kontak (email, nomor telepon).
- **Generasi Pesan Berbasis Konteks Hasil Scraping**: LLM menghasilkan draf naskah *outreach* yang disesuaikan secara dinamis berlandaskan seluruh informasi bisnis dan *pain points* yang berhasil diekstrak dari perayapan multi-sumber tersebut.
- **Pencatatan Jejak Penalaran & Eksekusi Otomatis**: Menyimpan *reasoning audit trail*, mengeksekusi pengiriman *outreach* otomatis, serta menyediakan antarmuka analisis efektivitas pasca-eksekusi (*post-hoc analytics*).

## Alur Kerja Akuisisi 10 Tahap

```text
Definisi Target & Penawaran Produk [Input Manusia: Jenis Bisnis, Lokasi, Produk] (1)
  ↓
Penemuan Prospek Otomatis via Google Maps (2)
  ↓
Pengumpulan Data Multi-Sumber / Scraping [Web, Media Sosial, Kontak] (3)
  ↓
Kualifikasi Prospek Otomatis [Bantuan AI] (4)
  ↓
Analisis Prospek & Pain Points [Bantuan AI] (5)
  ↓
Generasi Pesan Terpersonalisasi Berbasis Hasil Scraping [Bantuan LLM] (6)
  ↓
Penyimpanan Jejak Penalaran & Log Audit / AI Reasoning Traceability (7)
  ↓
Eksekusi Outreach Otomatis (8)
  ↓
Pemrosesan Respons Otomatis [Bantuan AI] (9)
  ↓
Analisis & Evaluasi Efektivitas Post-Hoc (10)
```

## Dimensi Evaluasi Utama

1. **Kapabilitas Otomasi Penuh Berbasis Parameter**: Eksekusi otonom alur kerja (Google Maps $\rightarrow$ Web/Medsos Scraping $\rightarrow$ LLM Outreach) setelah menerima 3 input parameter awal.
2. **Kualitas Data Multi-Sumber**: Keberhasilan *scraping* Google Maps, situs web, media sosial, dan data kontak, serta akurasi dan kelengkapannya.
3. **Kualitas Prospek (*Lead Quality*)**: Presisi kualifikasi AI dan keselarasan profil prospek terhadap jenis bisnis & lokasi target.
4. **Personalisasi Pesan & Penalaran LLM (*Message Personalization & Reasoning*)**: Keterikatan draf LLM yang mengintegrasikan informasi spesifik hasil *scraping* (situs web & medsos) dengan penawaran produk pengguna.
5. **Efisiensi Operasional Penuh**: Hemat waktu operasional (usaha manusia hanya terbatas pada input parameter awal di Tahap 1).
6. **Efektivitas Outreach & Analisis Post-Hoc**: Tingkat pengiriman, tingkat respons, dan konversi positif yang terhubung dengan jejak riwayat penalaran AI.

## Terakhir Diperbarui

2026-08-18
