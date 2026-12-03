# Paper Analysis

## Research Problem & Objective

Membangun benchmark terstandar untuk mengevaluasi platform pencarian profil manusia berbasis AI pada skenario nyata (termasuk *B2B sales prospecting*), yang tidak tercakup oleh benchmark *information retrieval* berbasis dokumen seperti BEIR/MTEB karena atribut target tersebar lintas banyak sumber web.

## Methodology & Experimental Setup

Mengevaluasi empat platform pencari profil (*Lessie* sebagai agen multi-sumber, *Exa* pencarian semantik web, *Juicebox* basis data profesional domain-tunggal, dan *Claude Code* agen pencarian web umum) pada 119 kueri (32 kueri B2B prospecting). Setiap kueri didekomposisi menjadi kriteria eksplisit (rata-rata 2,73 kriteria/kueri), diverifikasi terhadap web publik (Tavily + LLM verifier), dan dinilai pada tiga dimensi (*Relevance Precision* nDCG@10, *Effective Coverage*, *Information Utility*: kelengkapan struktural, bukti kecocokan + URL sumber, dan *actionability*) dengan bobot setara 1/3 ditambah uji sensitivitas 5 skema bobot.

## Dataset / Domain / Sample Size

119 kueri multibahasa lintas 4 skenario (32 B2B sales prospecting, recruiting, expert/deterministic, influencer/KOL); maksimal 15 hasil per kueri dievaluasi; validasi manusia terstratifikasi pada 200 pasangan orang-kueri (50 per skenario) oleh 2 anotator terlatih secara *blinded* terhadap identitas platform.

## Evaluation Metrics & Statistical Methods

Padded nDCG@10 (*Relevance Precision*), *Effective Coverage* (`rel >= 0.5`), *Information Utility*, *Task Completion Rate* (TCR), interval kepercayaan bootstrap 95%, Cohen's kappa (kesepakatan antar-anotator `kappa = 0.87` dan verifier-vs-manusia `kappa = 0.84` pada 3 tingkat kriteria serta `kappa = 0.88` pada status *qualified*), serta analisis sensitivitas terhadap threshold, cutoff `K`, dan skema bobot.

## Key Findings (Author Statement Only)

- (PDF p. 1 & p. 8): Pada skenario *B2B Prospecting*, agen pencarian multi-sumber (*Lessie* Relevance Precision `62.8 +/- 2.9`) mengungguli pencarian web semantik (*Exa* `50.0 +/- 3.2`) dengan selisih 12,8 poin, sementara platform domain-tunggal (*Juicebox* TCR `84.4%`, *Claude Code* TCR `75.0%`) mengalami penurunan karena pengambil keputusan B2B sering tidak memiliki profil terstruktur di satu basis data tunggal.
- (PDF p. 10): *False positive* banyak muncul akibat pencocokan kata kunci permukaan tanpa memenuhi kendala semantik (mis. Juicebox `24.6%`), sedangkan profil tidak lengkap mendominasi agen web umum (Claude Code `31.2%` karena tidak menyertakan data kontak terstruktur dan URL sumber).
- (PDF pp. 9-11): Peringkat dua platform teratas stabil terhadap variasi ambang *qualified* (`0.3, 0.5, 0.7`), skema bobot (5 skema), dan pengubahan skor parsial menjadi biner, sedangkan penghapusan dimensi *Information Utility* mengubah peringkat bawah karena kelengkapan profil merupakan sumbu kualitas terpisah.
- (PDF p. 7): Verifikasi web publik menyisakan bias terhadap profesional yang memiliki visibilitas daring tinggi; semua kueri hanya menargetkan data profesional publik dan laporan hanya mempublikasikan skor agregat tanpa catatan pribadi individu.

## Explicit Limitations

Author statement:
- (PDF p. 7): Verifikasi web bergantung pada informasi yang terindeks secara publik sehingga individu dengan kehadiran daring terbatas berisiko *under-evaluated* (bias visibilitas daring).
- (PDF p. 7): Evaluasi dibatasi maksimal top-15 hasil per kueri dan hanya mencerminkan satu jendela waktu (Januari 2025).
- (PDF p. 7): Dimensi *Information Utility* memberi keunggulan pada arsitektur yang memiliki pipeline verifikasi bawaan dan penjelasan kecocokan per hasil.

Analytical observation:
- Sebagian besar penulis berafiliasi dengan LESSIE Team (platform peringkat pertama), sehingga meskipun kode/kueri dirilis terbuka dan validasi manusia bersifat *blinded*, angka keunggulan absolut LESSIE tidak boleh dikutip sebagai bukti netral keunggulan komersial.
- Benchmark ini menguji tahap pencarian dan verifikasi prospek (*people search*), bukan generasi pesan penawaran B2B maupun *context ablation*.

## Relevance to Context Ablation Study

Menjadi bukti langsung lintas pipeline pendukung NexLeads untuk: (1) rasional *multi-source lead discovery* dibanding ketergantungan satu direktori/platform (mis. tidak terkunci ke Google Maps atau satu basis data); (2) keharusan *criteria-grounded evidence verification* dengan URL sumber dan status kecocokan terstruktur; (3) dasar uji sensitivitas bobot dan ambang pada tahap ranking WSM/ICP; serta (4) bukti literatur langsung atas **bias seleksi visibilitas daring** (*online visibility bias*) dan prinsip etika minimalisasi/agregasi data profesional publik pada `methodology.md`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-shi-01` | `CLM-PIPE-01` | 1 | Abstract | "We present PEOPLESEARCHBENCH, an open-source benchmark comprising 119 multilingual queries across four scenarios: corporate recruiting, B2B sales prospecting, expert search, and influencer discovery." | `author statement` |
| `ev-shi-02` | `CLM-PIPE-01b` | 8 | Appendix .1 Scenario Breakdown | "Lessie's Relevance Precision (62.8±2.9) leads Exa (50.0±3.2) by 12.8 points, suggesting that multi-source data fusion is especially valuable when queries target decision-makers outside standard professional databases." | `author statement` |
| `ev-shi-03` | `CLM-PIPE-02` | 10 | Appendix A.1 Pipeline Validation | "Agreement between the LLM verifier and human consensus reaches κ = 0.84 (0.79–0.89) on criterion match and κ = 0.88 (0.83–0.93) on qualified status (Table 5)." | `author statement` |
| `ev-shi-04` | `CLM-DATA-01` | 7 | Limitations | "Web verification depends on publicly indexed information; individuals with limited online presence may be systematically under-evaluated, introducing a bias toward publicly visible professionals." | `author statement` |
| `ev-shi-05` | `CLM-DATA-01b` | 7 | Ethics Statement | "All queries target publicly available professional information; we do not scrape private data. The benchmark publishes aggregated platform scores, not individual personal records." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
