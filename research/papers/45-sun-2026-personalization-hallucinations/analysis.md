# Paper Analysis

## Research Problem & Objective

Menyelidiki mengapa dan seberapa parah penambahan konteks personalisasi pengguna memicu halusinasi faktual pada LLM (*personalization-induced hallucinations*), serta merancang mekanisme *inference-time steering* (FPPS) untuk menyeimbangkan utilitas personalisasi dan keandalan faktual.

## Methodology & Experimental Setup

Membangun *PFQABench* yang memadukan pertanyaan faktual dan pertanyaan terpersonalisasi dalam sesi pengguna terstruktur; menguji 4 pendekatan personalisasi (`PAG`, `DPL`, `RAG`, `LLM-TRSR`) pada 3 model *open-weight* (`LLaMA3.1-8B-IT`, `Qwen2.5-7B-IT`, `Qwen2.5-14B-IT`). Mengukur efek rasio panjang riwayat pengguna (`0.1` hingga `1.0`) pada *F-Score* dan melakukan simulasi *teacher-student* terkontrol untuk mengukur propagasi miskonsepsi ke pengguna.

## Dataset / Domain / Sample Size

Benchmark sintetik/publik *PFQABench* (tanpa data pribadi nyata) yang mengombinasikan riwayat percakapan pengguna dan pertanyaan faktual multi-hop/QA, dievaluasi pada 3 model *open-weight* 7B-14B dan 6 pasangan *teacher-student* simulasi.

## Evaluation Metrics & Statistical Methods

*P-Score* (akurasi personalisasi), *F-Score* (akurasi faktual), rata-rata *Overall*, *cosine similarity* representasi lapisan akhir (`p < 0.001`), uji signifikansi penurunan akurasi simulasi (`p = 0.016`), serta kurva ablasi panjang riwayat dan komponen detektor/steering.

## Key Findings (Author Statement Only)

- (PDF p. 1 & p. 2): Penyuntikan riwayat pengguna memicu *personalization-induced hallucinations* akibat *representational entanglement* antara arah preferensi personalisasi dan subruang faktual (`p < 0.001`).
- (PDF p. 8): Semakin besar rasio panjang riwayat pengguna yang dimasukkan ke prompt personalisasi berbasis RAG, semakin turun *F-Score* secara konsisten pada ketiga backbone model, menunjukkan bahwa konteks berlebih memperparah halusinasi dan mengganggu penalaran faktual.
- (PDF p. 8): Pada simulasi terkontrol, model guru terpersonalisasi menurunkan akurasi pembelajaran faktual pengguna dari rata-rata `59.0%` menjadi `48.2%` sebelum mitigasi.
- (PDF pp. 8-9): Personalisasi perlu diperlakukan sebagai sinyal terkendali yang dibatasi konsistensi faktual, dan keluaran LLM terpersonalisasi tidak boleh dianggap sumber kebenaran otoritatif tanpa pengawasan manusia.

## Explicit Limitations

Author statement:
- (PDF p. 9): Eksperimen terbatas pada beberapa backbone *open-weight* karena FPPS membutuhkan akses ke representasi internal dan tidak dapat langsung diterapkan pada model API tertutup.
- (PDF p. 9): *PFQABench* memakai benchmark publik dan riwayat sintetik, belum mencakup studi longitudinal atau interaksi manusia nyata.
- (PDF p. 9): FPPS bukan perlindungan penuh terhadap seluruh bentuk halusinasi; pengawasan manusia tetap wajib.

Analytical observation:
- Masih berstatus preprint (Jan 2026) dan berfokus pada QA faktual sintetik, bukan email penawaran B2B. Namun sebagai **kontra-bukti lintas domain**, temuan efek panjang konteks terhadap penurunan faktualitas sangat kuat untuk membantah asumsi naif bahwa "semakin banyak konteks pasti semakin baik".

## Relevance to Context Ablation Study

Menyediakan **kontra-bukti penting** lintas domain untuk desain Context Ablation dan `business-logic.md`: (1) mendukung hipotesis adanya *trade-off* antara penambahan konteks personalisasi (kualitas/relevansi) dan risiko distorsi faktual, sehingga `Relevance` dan `Factual Support`/`Faithfulness` wajib dievaluasi bersama; (2) memotivasi kontrol panjang dan kurasi blok konteks (tidak menumpuk riwayat mentah yang bising ke prompt); dan (3) memperkuat keharusan tahap *Human Review* operasional sebelum pengiriman pesan di NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-sun-01` | `CLM-FACT-07` | 1 | Abstract | "We show that when personalized LLMs face factual queries, there exists a phenomenon where the model generates answers aligned with a user's prior history rather than the objective truth, resulting in personalization-induced hallucinations that degrade factual reliability and may propagate incorrect beliefs, due to representational entanglement between personalization and factual representations." | `author statement` |
| `ev-sun-02` | `CLM-FACT-07b` | 8 | Section 5.3 Further Analysis | "Increasing history length substantially reduces F-score, indicating that excessive reliance on long-term user context amplifies personalization-induced hallucinations and disrupts factual reasoning." | `author statement` |
| `ev-sun-03` | `CLM-FACT-07c` | 8 | Section 6 Conclusion | "Our findings point to a broader design principle: personalization should function as a controlled signal, dynamically constrained by factual consistency, rather than an unconditional bias injected into reasoning." | `author statement` |
| `ev-sun-04` | `CLM-FACT-07d` | 9 | Ethic Statements | "Personalized LLM outputs should not be treated as authoritative sources of truth, and human oversight remains essential, especially in high-risk applications." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
