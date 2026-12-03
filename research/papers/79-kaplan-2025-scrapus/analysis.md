# Paper Analysis

## Research Problem & Objective

Mengintegrasikan pengumpulan data web terbuka, ekstraksi informasi, kualifikasi ICP, resolusi entitas pada knowledge graph, dan peringkasan prospek B2B berbasis LLM dalam satu arsitektur end-to-end.

## Methodology & Experimental Setup

Crawler terfokus berbasis Q-learning/bandit (+1 reward per halaman berpotensi prospek); pembersihan boilerplate + fine-tuned BERT NER + RE terarah + LDA/BERTopic; klasifikasi prospek Siamese triplet-loss + ensemble XGBoost/LR/RF; penyimpanan Neo4j dengan threshold merge 0,95 dan aturan penolakan merge bila lokasi/atribut kritis bertentangan; generasi ringkasan brief 50-100 kata dengan GPT-4/Gemini 1.5 berbasis fakta KG.

## Dataset / Domain / Sample Size

Lebih dari 200.000 halaman web terbuka lintas 5 profil ICP (50.000 halaman/profil); evaluasi NER pada ~500 halaman beranotasi manual; evaluasi RE hanya spot-check manual 100 fakta; evaluasi ringkasan pada 100 lead oleh 12 partisipan sales/marketing.

## Evaluation Metrics & Statistical Methods

Harvest rate crawling, NER F1 (~500 halaman), spot-check precision RE (100 fakta), Precision/Recall/F1/AUPRC klasifikasi lead, rating kegunaan ringkasan skala 1-5 (Wilcoxon signed-rank test, p < 0,01), dan pengecekan halusinasi manual (97% akurasi faktual; 3/100 halusinasi minor).

## Key Findings (Author Statement Only)

- (PDF p. 14): RL-guided crawler mencapai harvest rate ~15% (~7.500 halaman relevan dari 50.000) dibanding baseline ~5% (~2.500 halaman).
- (PDF p. 14-15): Fine-tuned BERT NER mencapai 92,3% F1 pada ~500 halaman beranotasi manual (~85% pada NER generik), sedangkan spot-check 100 fakta relation extraction mencapai ~80% presisi dengan kegagalan utama pada negasi/spekulasi seperti 'rumored acquisition'.
- (PDF p. 15-16): Klasifikasi lead mencapai rata-rata presisi 89,7%, recall 86,5%, F1 ~88,0%, dan AUPRC 0,92 (vs keyword matching 0,79).
- (PDF p. 16-17): Pada 100 ringkasan lead yang dinilai 12 partisipan, 92% dinilai memuaskan/berguna (rata-rata 4,6 vs 3,9 baseline, p < 0,01) dengan 3/100 mengandung halusinasi minor.

## Explicit Limitations

Author statement:
- (PDF p. 17): Latensi dan biaya API LLM (5-10 detik per lead) membatasi skalabilitas untuk ratusan hingga ribuan prospek.
- (PDF p. 17): Penurunan kinerja adaptasi domain pada vertikal/industri baru dengan jargon belum terlatih; sistem masih terbatas pada bahasa Inggris.
- (PDF p. 17-18): Masih ada halusinasi residual LLM yang membutuhkan modul verifikasi KG/RAG tambahan, serta seluruh evaluasi masih berupa metrik proksi tanpa uji konversi penjualan maupun ROI pada kampanye nyata.

Analytical observation:
- Denominator evaluasi ekstraksi relasi sangat kecil (spot-check 100 fakta tanpa dataset emas besar), dan kualifikasi supervised membutuhkan data latih berlabel sehingga tidak langsung portabel ke skenario cold-start tanpa label historis.
- Terdapat potensi konflik kepentingan industri (penulis ketiga bekerja di OptiWisdom Inc., PDF p. 19) dan tidak ada eksperimen cold outreach email maupun ablasi blok konteks B2B.

## Relevance to Context Ablation Study

Menjadi bukti arsitektural langsung bagi pipeline pendukung NexLeads (Tahap 3-6: discovery, ekstraksi terstruktur, kehati-hatian entity merge saat atribut kritis bertentangan, serta risiko RE keliru menafsirkan berita spekulatif seperti 'rumored acquisition' sebagai buying signal sah). Sekaligus mempertegas pemisahan ruang lingkup: Scrapus menghasilkan ringkasan lead internal dan belum mengukur konversi aktual, sedangkan NexLeads meneliti kontribusi blok konteks pada pesan email penawaran B2B secara terkontrol.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-kaplan-01` | `CLM-PIPE-07` | 1 | Abstract | "Scrapus autonomously crawls the open web for company information, extracts and enriches relevant data (using natural language processing and knowledge graphs), matches findings to user-defined ideal customer profiles, and generates concise natural-language lead summaries using large language models." | `author statement` |
| `ev-kaplan-02` | `CLM-PIPE-07b` | 15 | Section 4.2 | "For relation extraction, we did not have a large annotated set to compute precise metrics, but manual spot-checking of 100 extracted facts showed ~80% precision (most errors were either extracting a phrase that wasn’t a true relation, or missing subtle negations like “rumored acquisition” being taken as actual acquisition)." | `author statement` |
| `ev-kaplan-03` | `CLM-PIPE-07c` | 15 | Section 4.3 | "In our evaluation across the test profiles, Scrapus achieved an average precision of 89.7% and recall of 86.5% in classifying leads (with an F1-score around 88.0)." | `author statement` |
| `ev-kaplan-04` | `CLM-PIPE-07d` | 17 | Section 5 | "Another limitation is that our current evaluation measured proxy metrics (precision, F1, user ratings), whereas the ultimate business metric is whether leads identified by Scrapus convert to actual sales." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
