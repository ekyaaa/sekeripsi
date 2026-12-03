# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

10

## Abstract (verified summary or excerpt)

Dokumen komputasional yang mendefinisikan Krippendorff's alpha (alpha = 1 - D_o / D_e) untuk mengukur reliabilitas/kesepakatan antar penilai lintas jumlah penilai bebas, data tidak lengkap/hilang (missing data), berbagai ukuran sampel, dan berbagai tingkat skala pengukuran (biner, nominal, ordinal, interval, rasio, sirkular, bipolar) melalui matriks koinsidensi maupun bentuk komputasi umum.

## Structure & Key Sections (with 1-based PDF pages)

- Introduction & General Form (PDF p. 1-2): definisi alpha = 1 - D_o / D_e, interpretasi alpha = 1 dan alpha = 0, ruang lingkup 5 properti umum, dan alur 4 langkah komputasi.
- Section A Binary, 2 Observers, No Missing (PDF p. 2-3): contoh 2x10, matriks koinsidensi vs kontingensi, alpha_binary = 0,095.
- Section B Nominal, 2 Observers, No Missing (PDF p. 3-4): contoh 2x12, alpha_nominal = 0,692.
- Section C Nominal, Any Number of Observers, Missing Data (PDF p. 4-5): contoh 4x12 dengan 7 nilai hilang dan 1 unit bernilai tunggal (unit 12) yang otomatis diabaikan karena tidak dapat dipasangkan (n = 40 nilai pairable), alpha_nominal = 0,743.
- Section D Any Metric, Any Observers, Missing Data (PDF p. 5-8): fungsi jarak kuadratik delta^2_{ck} untuk nominal (p. 5), ordinal berbasis frekuensi rank (p. 6), interval (p. 6), rasio/sirkular/bipolar (p. 7), dan perbandingan contoh data C sebagai ordinal (0,815), interval (0,849), dan rasio (0,797) pada p. 8.
- Section E General Computational Form & References (PDF p. 9-10): bentuk tanpa matriks koinsidensi melalui matriks nilai-per-unit, referensi Hayes KALPHA, dan 3 rujukan primer Krippendorff (2004) & Hayes & Krippendorff (2007).

## Tables & Figures Relevant to Thesis

- Section D (PDF p. 5-8): tabel fungsi perbedaan kuadratik nominal, ordinal (tergantung frekuensi margin rank), interval, dan rasio beserta hasil perbandingan nilai alpha pada dataset contoh yang sama (0,743 nominal; 0,815 ordinal; 0,849 interval; 0,797 rasio).
