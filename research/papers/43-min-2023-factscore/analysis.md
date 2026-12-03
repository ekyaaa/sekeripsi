# Paper Analysis

## Research Problem & Objective

Evaluasi faktualitas teks panjang buatan LLM tidak dapat dilakukan dengan label biner tingkat teks atau tingkat kalimat karena satu kalimat sering memuat campuran informasi benar dan salah (40% pada ChatGPT). Artikel ini memperkenalkan **FActScore**, metode evaluasi presisi faktual bergranularitas *atomic fact* relatif terhadap sumber pengetahuan tepercaya tertentu (`C`), disertai protokol anotasi manusia dan estimator otomatis berbiaya rendah.

## Methodology & Experimental Setup

- **Rumus resmi FActScore (terverifikasi visual pada PDF p. 3)**:
  - Untuk respons `y = M_x` atas prompt `x in X` dan daftar fakta atomik `A_y`:
    `f(y) = (1 / |A_y|) * sum_{a in A_y} I[a is supported by C]`
  - Agregasi tingkat model (macro-average hanya pada respons yang tidak menolak menjawab):
    `FActScore(M) = E_{x in X}[ f(M_x) | M_x responds ]`
  - **Cek penalti panjang & recall (PDF pp. 3, 10)**: Rumus pada naskah EMNLP 2023 ini **tidak memiliki recall dan tidak memiliki *length penalty*** (0 kemunculan `length penalty` / `gamma` di PDF). Penulis secara eksplisit menyatakan bahwa FActScore tidak menghukum abstensi berlebih atau jumlah fakta sedikit, sehingga menyarankan pelaporan FActScore bersama `% abstention` dan rata-rata `# atomic facts`. (Catatan silang dengan ID `47` p. 13: paket kode hilir `factscore` menambahkan *length penalty* pada implementasinya, yang berbeda dari persamaan resmi di naskah EMNLP 2023).
- **Tiga asumsi eksplisit FActScore (PDF p. 3)**:
  1. Dukungan setiap fakta atomik oleh `C` bersifat biner tak terbantahkan (*undebatable*).
  2. Setiap fakta atomik dalam `A_y` memiliki bobot kepentingan yang sama.
  3. Potongan informasi di dalam sumber pengetahuan `C` tidak saling bertentangan atau tumpang tindih.
- **Protokol anotasi manusia (PDF pp. 4, 15)**:
  - 183 entitas manusia dari Wikidata (5 tingkat frekuensi x 4 wilayah).
  - Step 2: InstructGPT (`text-davinci-003`) memecah kalimat menjadi kandidat fakta atomik, lalu **direvisi oleh pakar manusia** (manusia memecah 18% dan menggabungkan 34% fakta atomik dari InstructGPT, Appendix A.2 p. 15!).
  - Step 3: Freelancer fact-checker Upwork (uji kualifikasi 2 jam, $15-25/jam, biaya ~$4/generasi) memberi label 3 kategori (`Supported`, `Not-supported`, `Irrelevant`) terhadap Wikipedia; 10% HIT dinilai ganda (agreement 96% InstructGPT, 90% ChatGPT, 88% PerplexityAI).
- **Estimator otomatis (PDF pp. 6-7, 17-19)**: Memakai dekomposisi InstructGPT + 4 varian validator (`No-context LM`, `Retrieve->LM` dengan GTR k=5, `NP` Nonparametric Probability, dan ensemble `Retrieve->LM + NP`) dengan `Inst-LLAMA 7B` atau `ChatGPT` memakai *TF Prompting* (`True or False?`).

## Dataset / Domain / Sample Size

- **Domain**: Biografi tokoh (teks panjang 110-155 kata, 26-41 fakta/respons) diverifikasi terhadap English Wikipedia (snapshot `04/01/2023`), ditambah uji skala kecil 10 ringkasan makalah NLP terhadap ACL Anthology (Appendix B.5, ER = 7,41).
- **Sampel**: 183 entitas x 3 LLM untuk anotasi manusia; 500 entitas x 13 subjek (12 LLM + Human DBPedia) = 6.500 generasi untuk evaluasi otomatis.

## Evaluation Metrics & Statistical Methods

- **Metrik**: `FActScore` (% macro-average presisi faktual pada respons non-abstensi), `% responding`, `# facts/response`, `Error Rate (ER)` (selisih absolut FActScore estimasi vs manusia di tingkat sistem), dan `F1_MICRO` (ketepatan deteksi label `Not-supported` di tingkat fakta individual, Appendix B.2 p. 17).

## Key Findings (Author Statement Only)

- (PDF pp. 4-5, Table 1 & Fig. 2): FActScore manusia: InstructGPT 42,5%, ChatGPT 58,3%, PerplexityAI 71,5%. Presisi faktual merosot tajam pada entitas makin langka (ChatGPT: 80% -> 16%; PerplexityAI turun relatif 50% di level atomik) dan lebih buruk pada fakta yang muncul di bagian akhir generasi.
- (PDF p. 6): Penyertaan sitasi otomatis oleh PerplexityAI hampir tidak berkorelasi dengan presisi faktual (36,0% kalimat *supported* vs 37,6% kalimat *unsupported* memiliki sitasi).
- (PDF pp. 7, 17-18, Table 3, 9, 10): Retrieval sangat krusial. Menariknya, `ChatGPT Retrieve->LM` lebih baik pada deteksi fakta individual (`F1_MICRO` 80,2% ChatGPT) tetapi **cenderung melebih-lebihkan (*overestimate*) FActScore** karena sering salah menandai fakta *Not-supported* sebagai *Supported*, sedangkan `Inst-LLAMA + NP` punya `ER` agregat < 2% karena kesalahan *over/underestimation* saling meniadakan (trade-off *segment-level* vs *system-level*).
- (PDF p. 15, Appendix A.2): Pakar manusia masih memecah 18% dan menggabungkan 34% fakta atomik hasil dekomposisi InstructGPT.
- (PDF p. 16, Appendix A.5): 70% ketidaksepakatan anotator berasal dari sifat *debatability* fakta; dan 10% (3/30) fakta entitas langka yang `Not-supported` di Wikipedia ternyata didukung di sumber web lain.

## Explicit Limitations

Author statement:
- (PDF pp. 9-10): Hanya diuji mendalam pada biografi tokoh terhadap Wikipedia; **tidak berlaku** apabila fakta bernuansa, terbuka, dapat diperdebatkan (*debatable*), atau sumber pengetahuan saling bertentangan.
- (PDF p. 10): Tidak mengukur *factual recall* dan tidak menghukum model yang sering abstain atau hanya menghasilkan sedikit fakta; penulis menyarankan melaporkan `% abstention` dan rerata jumlah fakta atomik bersama FActScore.
- (PDF p. 10): Estimator otomatis tidak sempurna di tingkat penilaian klaim individual dan varian terbaik bergantung pada model subjek yang dievaluasi.

Analytical observation:
- **Batas transfer ke email B2B pendek (larangan menyebut adaptasi NexLeads sebagai implementasi asli FActScore)**:
  1. FActScore menyatukan `contradicted` dan `no evidence` ke dalam satu label biner `Not-supported` (Appendix A.4 p. 15), serta memperlakukan seluruh kalimat teks biografi sebagai fakta objektif. Email penawaran B2B mencampurkan fakta prospek/produk dengan salam, CTA, opini, dan hipotesis kebutuhan berkualifikasi, sehingga menuntut pemilahan *verifiable claims* vs non-klaim serta pemisahan tegas `contradicted` vs `not found`.
  2. FActScore mengevaluasi satu sumber tunggal `C` (Wikipedia); NexLeads wajib menerapkan dua sumber evaluasi independen (`verdict_full` terhadap korpus bukti penuh terverifikasi vs `verdict_prompt` terhadap konteks prompt `E0-E6`).
  3. Fakta bahwa pakar manusia merevisi >50% pemecahan/penggabungan dekomposisi otomatis InstructGPT (18% split + 34% merge) menjadi peringatan keras agar dekomposisi klaim pada NexLeads wajib divalidasi manusia.

## Relevance to Context Ablation Study

- **Dasar adaptasi unit klaim atomik & relativitas sumber pengetahuan**: Prinsip memecah kalimat campuran menjadi klaim atomik (`ev-min-01`) dan mendefinisikan dukungan secara relatif terhadap sumber pengetahuan tepercaya `C` bukan kebenaran global abstrak (`ev-min-02`) menjadi fondasi protokol audit Bagian 8 `methodology.md`.
- **Justifikasi pemisahan penyebut nol & pelaporan jumlah klaim**: Pengakuan bahwa presisi faktual saja tidak menghukum keluaran minim fakta (`ev-min-03`) mendasari aturan NexLeads untuk melaporkan pesan tanpa klaim secara terpisah, melaporkan distribusi jumlah klaim per pesan, serta menafsirkan audit klaim bersama `Relevance`/`Personalization`.
- **Justifikasi batas interpretasi `not found` dan pembatasan klaim**: Bukti 10% fakta *Not-supported* di Wikipedia yang benar di sumber lain (`ev-min-05`) dan batasan asumsi FActScore terhadap klaim bernuansa/sumber berkonflik (`ev-min-04`) mendasari aturan *edge case* (konflik/perubahan waktu, hipotesis kebutuhan berkualifikasi, dan `not found != false`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-min-01` | `CLM-FAC-03` | 3 | Section 3.1 | "Prior work has explored using a sentence as a unit; however, even a single sentence is a mix of supported and unsupported facts, e.g., in 40% of the cases with ChatGPT." | `author statement` |
| `ev-min-02` | `CLM-FAC-03` | 3 | Section 3.1 | "Therefore, instead of whether an atomic fact is globally true or false, we consider whether it is supported by a given source of knowledge." | `author statement` |
| `ev-min-03` | `CLM-FAC-03b` | 10 | Limitations | "FACTScore does not penalize a model that abstains from responding too frequently or generates fewer facts, which can be unfair since there is an inherent trade-off between precision and recall." | `author statement` |
| `ev-min-04` | `CLM-FAC-03b` | 10 | Limitations | "Due to the assumptions made in Section 3.1, FACTScore is not applicable when the facts are more nuanced, open-ended, and debatable (Chen et al., 2019; Xu et al., 2023) or with a knowledge source whose text frequently conflicts with each other (Wadden et al., 2022)." | `author statement` |
| `ev-min-05` | `CLM-FAC-03c` | 16 | Appendix A.5 | "We found 10% (3 out of 30 facts) are in fact supported, even though they are not supported in Wikipedia." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
