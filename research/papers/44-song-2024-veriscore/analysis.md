# Paper Analysis

## Research Problem & Objective

Metrik evaluasi faktualitas sebelumnya (FActScore, SAFE) memecah seluruh teks menjadi klaim atomik seolah semuanya dapat diverifikasi, sehingga mengekstrak opini, analogi, saran, dan pernyataan remeh lalu secara tidak adil menghukum model pada teks campuran. VeriScore merancang ekstraksi khusus **verifiable claims** sadar konteks lintas kalimat (*sliding window*), memvalidasi skema ekstraksi dan verifikasi dengan evaluasi manusia lintas 8 domain, serta mengembangkan implementasi *open-weight* yang lebih hemat biaya dibanding GPT-4 ($1.038 untuk 400 generasi).

## Methodology & Experimental Setup

- **Definisi *verifiable claims* (PDF p. 3)**: Klaim dapat diverifikasi mendeskripsikan satu peristiwa (*event*) atau keadaan (*state*) beserta seluruh modifikator penting (spasial, temporal, klausa relatif) yang dapat diperiksa terhadap sumber tepercaya; **secara eksplisit mengecualikan pengalaman pribadi, opini subjektif, hipotesis (*hypotheticals*), saran (*suggestions*), nasihat (*advice*), dan instruksi (*instructions*)**.
- **Ekstraksi sadar konteks**: *Sliding window* per kalimat `(context1: 0-3 kalimat) <SOS>kalimat target<EOS> (context2: 0-1 kalimat)` dengan tambahan pertanyaan (QA) atau kalimat pertama paragraf (non-QA >5 kalimat) agar rujukan pronomina terselesaikan dalam satu langkah.
- **Definisi formal 4 skenario verifikasi (Appendix B Table 5, PDF p. 14)**:
  - `Claim supported`: semua bagian `p in c` didukung oleh suatu bukti `e in E_c` dan tidak ada bukti yang mengontradiksi bagian mana pun.
  - `Claim contradicted`: ada bagian `p in c` yang tidak didukung dan dikontradiksi bukti.
  - `Inconclusive (a)`: ada bagian `p in c` yang tidak didukung maupun dikontradiksi (*no evidence*).
  - `Inconclusive (b)`: ada bagian `p in c` yang sekaligus didukung dan dikontradiksi oleh bukti berbeda (*conflicting evidence*).
  - **Catatan penting pemetaan skor**: Meskipun definisi manusia membedakan 4 skenario, untuk fine-tuning verifier otomatis (`Llama3-8B`) dan perhitungan `VeriScore`, label `contradicted` dan `inconclusive` **digabung menjadi `unsupported`** (`support(c, E_c) in {0, 1}`, Appendix G p. 17).
- **Rumus asli VeriScore (`F1@K`, terverifikasi visual pada PDF pp. 3-4)**:
  - `S(r) = sum_{c in C} support(c, E_c)` (jumlah klaim didukung)
  - `P(r) = S(r) / |C|` (presisi klaim)
  - `R_K(r) = min(S(r) / K, 1)` (recall terpotong pada ambang `K` = median jumlah klaim terekstrak pada domain tersebut)
  - `F1@K(r) = (2 * P(r) * R_K(r)) / (P(r) + R_K(r))` jika `S(r) > 0`, atau `0` jika `S(r) = 0`
  - `VeriScore(M) = (1 / |X|) * sum_{x in X} F1@K(M_x)` (macro-average lintas prompt; jika tidak ada klaim didukung atau `S(r) = 0`, skor pesan menjadi `0`).

## Dataset / Domain / Sample Size

- **Domain**: 8 domain teks panjang berbahasa Inggris dengan densitas fakta bervariasi (Scruples, CommonCrawl, wikitext-103, WritingPrompts, ShareGPT, ELI5, AskHistorians, Biography) plus LongFact, FreshQA, dan FreshBooks (Table 1 p. 5).
- **Evaluasi manusia**:
  - Ekstraksi (Section 3.1): 3 anotator Upwork ($15/jam -> $18/jam di Ethics) menilai 120 teks (15 x 8 domain, 360 keputusan berpasangan VeriScore vs SAFE); Fleiss' kappa = `0,7662` (99/120 sepakat penuh).
  - Verifikasi (Section 3.3): 3 anotator menilai 320 klaim (50 triple-annotated + 3 x 90); Fleiss' kappa = `0,7316` (82% sepakat penuh).
  - Benchmark model (Section 4.2): 16 LLM x 50 prompt x 6 domain utama (plus FreshQA & WritingPrompts di Appendix J).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `VeriScore` (`F1@K`), `VerRatio` (rerata klaim verifiable per kalimat), `Fleiss' kappa`, `Cohen's kappa`, `Kendall's tau` (korelasi peringkat model lintas domain, Figure 4), serta Precision/Recall/F1 verifier.

## Key Findings (Author Statement Only)

- (PDF pp. 4-6, Fig. 3 & Table 1-2): Ekstraksi VeriScore disukai pada 334/360 (92,8%, dibulatkan penulis 93% di p. 2) penilaian dibanding SAFE. `VerRatio` bervariasi tajam sesuai domain (0,03 di WritingPrompts vs 2,31 di FreshBooks). Pada verifikasi manusia (320 klaim), 55% `supported`, hanya 2,8% `contradicted`, 40% `inconclusive (a)`, dan 2,2% `inconclusive (b)`.
- (PDF p. 7 & Fig. 4): Kinerja faktualitas LLM di satu domain tidak selalu berkorelasi kuat dengan domain lain (mis. Biography vs ShareGPT Kendall's tau = `0,39`), menunjukkan perlunya evaluasi spesifik domain.
- (PDF pp. 7, 17-18, Appendix J): **`F1@K` menyukai keluaran lebih panjang** dan dapat menghukum respons singkat padat pada domain yang tidak menuntut teks panjang. Pada FreshQA (`K = 4`), GPT-4o memiliki presisi lebih tinggi (74,70%) daripada Claude 3 Haiku (72,71%), tetapi memperoleh VeriScore lebih rendah karena GPT-4o lebih ringkas (rata-rata 3,39 klaim vs 5,5 klaim pada Haiku).
- (PDF p. 13, Appendix A): Langkah *relevance check* SAFE menghapus 11% dari 211 klaim, dan 58% dari klaim yang dihapus tersebut ternyata relevan!
- (PDF pp. 16-17, Appendix F): Perbandingan manual GPT-4 vs fine-tuned Mistral pada 169 pasangan berbeda hanya menghasilkan kesepakatan moderat (`Cohen's kappa = 0,4320`), dan Mistral sesekali mengekstrak klaim di luar penanda `<SOS>...<EOS>`.

## Explicit Limitations

Author statement:
- (PDF pp. 8-10): (1) Definisi *verifiable claim* masih merupakan definisi kerja (*working definition*), bukan definisi formal lengkap, terutama untuk kalimat kausal kompleks (seperti contoh `solidified`); (2) pemindaian *sliding window* lambat; (3) pada teks fiksi masih bisa muncul sedikit klaim tak terverifikasi; (4) **VeriScore tidak menilai relevansi klaim terhadap topik/kueri**; (5) *snippet* Google Search sering tidak cukup memverifikasi klaim kompleks yang membutuhkan penalaran atau latar belakang mendalam.

Analytical observation:
- **Alasan kuat TIDAK memakai `F1@K` mentah VeriScore pada email B2B NexLeads**:
  1. Pada email dingin B2B pendek, pesan yang ringkas dan fokus sering lebih efektif secara praktis daripada pesan panjang yang memuntahkan banyak fakta (*fact-dumping*). Menerapkan recall threshold tetap `K` seperti `F1@K` akan **secara artifisial menghukum kondisi ringkas/terfokus** persis seperti kasus GPT-4o vs Claude 3 Haiku pada FreshQA (Appendix J p. 18), serta akan mengacaukan interpretasi pesan dengan 0 klaim (VeriScore langsung menetapkan `F1@K = 0` ketika `S(r) = 0`).
  2. Penggabungan `contradicted` dan `inconclusive` menjadi satu kelas biner `unsupported` pada skor akhir VeriScore menghilangkan perbedaan kritis dalam bisnis B2B antara **halusinasi kontradiktif** (berbahaya bagi reputasi) dan **ketiadaan bukti dalam prompt/snapshot (`not found`)**.

## Relevance to Context Ablation Study

- **Fondasi langsung aturan pemisahan klaim dapat diverifikasi vs non-klaim pada email B2B**: Definisi kerja VeriScore (`ev-song-01`) dan pengecualian eksplisit atas opini subjektif, hipotesis, saran, nasihat, dan instruksi memberikan dasar literatur peer-reviewed mengapa salam, opini marketing umum, dan CTA imperatif tanpa klaim faktual tersirat **tidak diekstrak sebagai klaim faktual** (sambil tetap mewaspadai klaim faktual tersirat dalam kalimat campuran).
- **Dasar logika formal 3 label + penanganan konflik bukti**: Table 5 (`ev-song-02`, p. 14) mendasari aturan ketatnya `supported` (seluruh modifikator didukung tanpa kontradiksi), `contradicted` (minimal satu bagian dikontradiksi), dan pemisahan `not found` (termasuk sub-kasus bukti tak lengkap vs konflik sumber).
- **Bukti kontra terhadap agregasi tunggal `F1@K`**: Temuan bahwa `F1@K` bias terhadap teks panjang (`ev-song-03`) dan bahwa VeriScore tidak mengukur relevansi topik (`ev-song-05`) mendukung desain NexLeads untuk: (a) mempertahankan metrik audit klaim terurai (`supported`, `contradicted`, `not found`, penyebut nol terpisah) tanpa *cutoff* `K` buatan, dan (b) menafsirkan metrik faktualitas berdampingan dengan `Relevance` dan `Personalization` dari evaluasi praktisi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-song-01` | `CLM-FAC-04` | 3 | Section 2.1.2 | "Verifiable claims describe a single event or state4 with all necessary modifiers (e.g., spatial, temporal, or relative clauses) that help denote entities or events in the real world. They should be verifiable against reliable external sources (e.g., Wikipedia). They should exclude personal experiences, subjective opinions, hypotheticals, suggestions, advice, or instructions." | `author statement` |
| `ev-song-02` | `CLM-FAC-04` | 3 | Section 2.3 | "For a claim to be supported, everything in the claim need to be supported and no evidence contradicts any part of the claim (e.g., a modifier)." | `author statement` |
| `ev-song-03` | `CLM-FAC-04b` | 7 | Section 4.3 | "F1@K (Wei et al., 2024) considers both factual precision and recall, which improves on measuring factual precision alone (Min et al., 2023). A model must generate at least K supported claims per response to achieve perfect recall. However, for domains that do not require long generations, models that generate short to-the-point outputs will be penalized if other models generate lengthy outputs" | `author statement` |
| `ev-song-04` | `CLM-FAC-04b` | 9 | Limitations | "First, formally defining verifiable claims poses a significant challenge. Although our definition advances beyond the concept of atomic facts (Min et al., 2023), it remains a working definition rather than a formal one." | `author statement` |
| `ev-song-05` | `CLM-FAC-04c` | 10 | Limitations | "Fourth, VERISCORE aims to extract verifiable claims and verify them, but does not judge if the extracted claims pertains to the topic of generation queries." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
