# Paper Analysis

## Research Problem & Objective

Menghubungkan dan mendeduplikasi entitas perusahaan lintas basis data komersial, data akuntansi internal, dan artikel berita tidak terstruktur dalam kondisi data latih berlabel yang sangat terbatas.

## Methodology & Experimental Setup

Blocking kandidat via MinHash LSH (r=6, b=30) pada nama pendek hasil ekstraksi CRF; penilaian kemiripan nama via kombinasi max-min (0,9*max + 0,1*min) atas Jaccard dan Levenshtein yang menurunkan bobot diakritik dan bentuk badan hukum alih-alih menghapusnya; pohon skor hierarkis menggabungkan lokasi (postal code, Haversine city, country) dan industri (SIC).

## Dataset / Domain / Sample Size

Basis data referensi 150M perusahaan AS/global, basis data finansial 15M, dan akuntansi internal 2M; 3 set uji: Swiss (450 perusahaan manual: 296 matched/196 unik, 114 unmatched, 80 undecided pascamerger/rename), Accounting (55k), dan News (104 artikel berita dengan Watson NLU).

## Evaluation Metrics & Statistical Methods

Recall, Precision, jumlah perbandingan kandidat, penggunaan memori (GiB), dan latensi per request (ms).

## Key Findings (Author Statement Only)

- (PDF p. 2): Metode record linkage berbasis pembelajaran mesin penuh menuntut banyak data latih berlabel yang umumnya tidak tersedia untuk pencocokan nama perusahaan.
- (PDF p. 7): Pembersihan naif dengan menghapus tanda diakritik (mis. Wachter vs Waechter) atau penanda bentuk badan hukum (mis. AG vs GmbH) justru berdampak negatif pada scoring karena memicu false merge atas dua perusahaan berbeda.
- (PDF p. 9-10): Dalam basis data nyata, terdapat kasus berulang anak usaha vs kantor pusat serta kategori 'Undecided' (80 dari 450 catatan Swiss) akibat merger atau perubahan nama yang bahkan sulit diputuskan manusia secara pasti.
- (PDF p. 12, Table 3): RLS meningkatkan recall jauh melampaui trivial matching dan Solr (Swiss R:91%/P:65%, Accounting R:89%/P:89%), namun pada teks berita tidak terstruktur tanpa konteks lokasi yang pasti akurasi turun drastis (R:64%, P:58%).

## Explicit Limitations

Author statement:
- (PDF p. 11-12): Presisi Swiss (65%) dan News (58%) relatif rendah karena sistem berupaya mengembalikan kandidat terbaik bahkan saat entitas tidak ada di basis data referensi; pada teks tidak terstruktur sulit mengaitkan kota/negara ke perusahaan yang tepat.
- (PDF p. 13): Singkatan perusahaan (abbreviations) dan evolusi nama historis pascamerger belum ditangani dan menjadi pekerjaan masa depan.

Analytical observation:
- Berkas lokal adalah preprint arXiv v3 (bukan prosiding terbit IEEE BigData 2019) dan sistem memprioritaskan recall tinggi pada skala 150M entitas (memori hingga 99,5 GiB), berbeda dari kebutuhan NexLeads yang mengutamakan presisi tinggi dan bebas false merge pada skala ratusan prospek.

## Relevance to Context Ablation Study

Menutup celah referensi Entity Resolution khusus entitas perusahaan pada Tahap 5 (business-logic.md). Menjadi bukti langsung bahwa: (1) normalisasi naif yang menghapus bentuk badan hukum (PT/CV/Tbk/GmbH) atau diakritik berisiko memicu false merge sehingga penanda hukum lebih aman dijadikan sinyal bobot atau verifikasi; (2) pencocokan nama saja pada teks berita rapuh sehingga perlu cross-check lokasi/industri/domain; dan (3) cabang/anak usaha/perubahan nama memerlukan status ambigu/manual review.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-gschwind-01` | `CLM-PIPE-11` | 2 | Section 1 | "However, we cannot apply such techniques as we consider cases where the amount of training data is very limited." | `author statement` |
| `ev-gschwind-02` | `CLM-PIPE-11b` | 7 | Section 3.3.1 | "However, we soon came across companies where the names differ only in the legal entity type but are actually distinct companies. This is one of several occurrences where cleaning had a negative effect on scoring, which confirms the observations made by Randall et al. [32]." | `author statement` |
| `ev-gschwind-03` | `CLM-PIPE-11c` | 12 | Section 4.3 | "This task is much harder as very limited context is available and company names may vary substantially. This leads to lower accuracy results." | `author statement` |
| `ev-gschwind-04` | `CLM-PIPE-11d` | 12 | Section 4.3 | "For example, an article may contain several company names, cities and countries and therefore it can be ambiguous to an automated entity resolution system which city/country refers to a given company." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
