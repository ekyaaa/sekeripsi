# Evidence Matrix (SER Segment Selection)

Matriks ini memetakan setiap klaim ilmiah yang direncanakan untuk naskah skripsi ke bukti PDF fisik lokal di `articles/proposal/`, nomor halaman fisik **1-based**, dan kutipan verbatim terverifikasi.

> **Status saat ini (Reset 2026-12-09):** `0` baris `VERIFIED`. Seluruh klaim lama telah dihapus saat reset konteks. Jangan menambahkan baris `VERIFIED` sebelum PDF fisik diunduh ke `articles/proposal/`, didaftarkan di `articles/proposal/article-list.md`, dibaca langsung, dan diverifikasi halamannya.

## Aturan Pengisian

1. `Verification Status` hanya boleh bernilai `VERIFIED` jika PDF fisik ada di `articles/proposal/` dan `Exact Quote` cocok verbatim pada `PDF Page (1-based)`.
2. Bedakan secara ketat antara `author statement` (dinyatakan eksplisit pada teks PDF) dan `inference` (kesimpulan analitis peneliti).
3. Jangan menyalin klaim dari ringkasan Consensus, abstrak saja, atau daftar [../literature-leads.md](../literature-leads.md) sebagai entri `VERIFIED`.

## Matriks Bukti Terverifikasi

| Claim ID | Evidence ID | Theme / RQ | Article ID | Exact PDF Filename (`articles/proposal/`) | PDF Page (1-based) | Section | Exact Quote (Verbatim) | Claim Type (`author statement` / `inference`) | Verification Status |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| *(kosong: belum ada PDF terverifikasi yang di-intake)* | | | | | | | | | `PENDING` |
