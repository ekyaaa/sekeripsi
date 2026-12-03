# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

15

## Abstract (verified summary or excerpt)

Makalah memperkenalkan sistem Record Linkage (RLS) berkecepatan tinggi khusus untuk entitas perusahaan yang menggabungkan blocking MinHash LSH, ekstraksi short company name berbasis CRF (memisahkan nama inti dari penanda bentuk badan hukum/keluarga korporasi), serta pohon penilaian hierarkis atas nama perusahaan (Jaccard + Levenshtein dengan pembobotan rendah atas diakritik dan legal entity types), lokasi (kode pos, Haversine kota, negara), dan kode industri SIC.

## Structure & Key Sections (with 1-based PDF pages)

- Section 1 Introduction & Related Work (PDF p. 1-3): kelangkaan data latih berlabel untuk pencocokan nama perusahaan dan tinjauan LSH/blocking.
- Section 2 Preliminaries (PDF p. 3): MinHash LSH dan kurva-S probabilitas pencocokan.
- Section 3 Record Linkage System Architecture (PDF p. 3-9): preprocessing & CRF short name extraction (3.1-3.2, p. 4-6), blocking MinHash (p. 6), scoring tree & company name/address/industry scoring (3.3, p. 7-9), dan implementasi C++/Kubernetes (3.4, p. 9).
- Section 4 Evaluation (PDF p. 9-13): 3 dataset (Swiss 450 perusahaan dengan kategori Matched/Unmatched/Undecided, Accounting 55k, News 104 artikel), tuning MinHash (4.1), evaluasi scoring (4.2), akurasi vs Trivial & Solr (4.3, Table 3 p. 12), dan skalabilitas (4.4, 17 ms/request).
- Section 5 Conclusions, Future Work & References (PDF p. 13-15): rencana penanganan singkatan dan evolusi nama historis.

## Tables & Figures Relevant to Thesis

- Table 1 & Table 2 (PDF p. 10-11): trade-off konfigurasi MinHash (4/10, 5/18, 6/30) pada recall (~87%), memori (38,8-99,5 GiB), dan jumlah perbandingan kandidat.
- Table 3 (PDF p. 12): performa matching Trivial vs Solr vs RLS pada Swiss (RLS R:91%, P:65%), Accounting (R:89%, P:89%), dan News teks tidak terstruktur (R:64%, P:58%).
