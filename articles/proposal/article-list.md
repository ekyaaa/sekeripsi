# Katalog Korpus PDF Literatur Penelitian (SER Segment Selection)

Katalog ini adalah indeks resmi berkas PDF full-text lokal di direktori `articles/proposal/` untuk penelitian *Speech Emotion Recognition* (SER) berbasis seleksi segmen audio.

> **Status Korpus (Reset 2026-12-09):**
> - **Total artikel terdaftar di katalog:** `0`
> - **PDF fisik terverifikasi di disk:** `0`
> - **Daftar kandidat awal (belum diverifikasi full-text):** lihat [research/literature-leads.md](../../research/literature-leads.md)

## Aturan Intake Korpus PDF

1. **Gerbang PDF Lokal Ketat (*Strict PDF-Only Gate*)**: Hanya artikel yang berkas PDF fisiknya tersedia di `articles/proposal/` dan sudah dibaca langsung yang boleh disitasi di naskah aktif `latex/` atau dimasukkan ke `references.bib`.
2. **Proteksi Berkas**: Setelah PDF diunduh dan diverifikasi ke dalam `articles/proposal/`, berkas PDF tidak boleh diubah, ditimpa, dihapus, atau diganti namanya tanpa instruksi eksplisit pengguna.
3. **Penomoran ID Permanen**: Setiap artikel yang masuk katalog diberi ID numerik dua digit berurutan (`01`, `02`, dst.) dan dipasangkan dengan satu folder telaah di `research/papers/<ID>-<penulis>-<tahun>-<kata-kunci>/`.
4. **Format Baris Entri (Kompatibel dengan `verify_citations.py`)**:
   - Gunakan tanda centang markdown yang diawali tanda hubung diikuti kotak status (`x` jika PDF tersedia di disk, spasi jika belum tersedia), diikuti `**<ID>. <Penulis> (<Tahun>) - <Judul>**`, prioritas (`- Utama.` atau `- Pendukung.`), tautan DOI/sumber, serta nama berkas PDF eksak di dalam backtick untuk entri yang tersedia.
   - Jangan menambahkan baris checklist contoh ke dokumen ini sampai artikel aktual mulai di-intake, karena `verify_citations.py` mem-parsing seluruh baris checklist secara fail-closed.
   - Selama katalog berisi `0` entri, `verify_citations.py --check-corpus` dan `--strict` akan melaporkan status fail-closed (`0 valid article entries`) hingga PDF terverifikasi pertama masuk katalog.

## Daftar Artikel

Belum ada artikel PDF terverifikasi yang dimasukkan ke korpus setelah reset konteks penelitian.
