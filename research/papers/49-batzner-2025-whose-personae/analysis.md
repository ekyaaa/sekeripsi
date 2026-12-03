# Paper Analysis

## Research Problem & Objective

Mengaudit praktik eksperimen berbasis persona sintetik dalam riset LLM (2023-2025) untuk mengungkap kesenjangan spesifikasi populasi, sumber data, representativitas, dan validitas ekologis, lalu merumuskan kerangka transparansi yang dapat ditindaklanjuti.

## Methodology & Experimental Setup

Tinjauan sistematis terhadap 63 makalah *peer-reviewed* dari konferensi/jurnal NLP dan AI terkemuka (2023-2025) yang dikodekan sepanjang enam sumbu: definisi aplikasi/tugas, spesifikasi populasi target dan atribut sosiodemografis, asal-usul sumber data (*originality*, referensi dataset, metode konstruksi), pembahasan representativitas & validitas ekologis, reproduksibilitas (kode/dataset), serta geografi penulis.

## Dataset / Domain / Sample Size

63 makalah *peer-reviewed* (2023-2025) dalam korpus tinjauan lintas domain aplikasi personalisasi/alignment LLM.

## Evaluation Metrics & Statistical Methods

Statistik deskriptif (proporsi dan hitungan kategori lintas 63 studi) beserta sintesis kerangka checklist normatif enam dimensi.

## Key Findings (Author Statement Only)

- (PDF p. 1): Hanya `35%` dari 63 studi yang membahas representativitas persona LLM mereka (artinya `65%` mengabaikan pembahasan representativitas).
- (PDF p. 5): Sebanyak `43%` (`n=27`) studi menargetkan "populasi umum" yang tidak terdiferensiasi, sedangkan domain spesifik seperti *occupational* hanya `8%` (`n=5`) dan *healthcare* `5%` (`n=3`); sementara `33%` menggunakan ulang dataset seperti PersonaChat tanpa modifikasi dan `16%` hanya melakukan modifikasi ringan.
- (PDF p. 7): Data pengguna yang berlandaskan data empiris sekalipun tidak otomatis menjamin *ecological validity*; peneliti wajib menilai *population representativeness* dan *ecological validity* secara terpisah serta menjelaskan keterkaitan rancangan eksperimen dengan pola penggunaan dunia nyata.
- (PDF pp. 7-8): Rekomendasi transparansi mencakup spesifikasi tugas/domain yang tajam (merujuk Gebru et al., 2021 *Datasheets for Datasets*), definisi target populasi yang jelas, pelaporan sumber data, validitas ekologis, dan ketersediaan artefak reproduksibilitas.

## Explicit Limitations

Author statement:
- (PDF pp. 7-8): Mencapai *ecological validity* penuh pada eksperimen LLM berskala besar tetap menantang, sehingga peneliti perlu mendokumentasikan secara jujur konteks interaksi dan batas generalisasinya.

Analytical observation:
- Fokus tinjauan adalah studi persona sintetik pada *alignment* umum, bukan *B2B sales outreach* secara langsung; namun prinsip metodologisnya sangat relevan sebagai justifikasi penggunaan data prospek B2B nyata terverifikasi dibanding persona fiktif serta pelaporan jujur atas batas representativitas dan validitas ekologis.

## Relevance to Context Ablation Study

Menjadi landasan kuat untuk Bagian Dataset, Sampling, Provenance, dan Batas Generalisasi di `methodology.md`: (1) menjustifikasi penggunaan *frozen snapshot* prospek B2B nyata terverifikasi alih-alih persona fiktif/sintetik; (2) mewajibkan spesifikasi tegas atas populasi target, kerangka sampling, kriteria inklusi/eksklusi, serta pencatatan asal-usul data (*provenance*); dan (3) mewajibkan pembedaan antara *sample representativeness* (bias seleksi *top-ranked leads*, *complete-case*, dan satu mitra/produk) dan *ecological validity* (evaluasi draf *offline* tanpa pengiriman langsung).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-batzner-01` | `CLM-DATA-02` | 1 | Abstract | "Our analysis shows substantial differences in user representation, with most studies focusing on limited sociodemographic attributes and only 35% discussing the representativeness of their LLM personae." | `author statement` |
| `ev-batzner-02` | `CLM-DATA-02b` | 5 | Population | "Over a third of the reviewed papers (43%, n=27) target an undifferentiated \"general population,\" while more specific categories like occupational (8%, n=5) and healthcare populations (5%, n=3) receive much less attention." | `author statement` |
| `ev-batzner-03` | `CLM-DATA-02c` | 7 | Pathways Toward Enhanced Transparency | "Empirically grounded user data does not guarantee ecological validity. Whether an experiment can generalize to real-world user interactions (Schmuckler 2001) cannot be determined solely from user demographics or platform statistics." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
