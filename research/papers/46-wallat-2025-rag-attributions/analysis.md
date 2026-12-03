# Paper Analysis

## Research Problem & Objective

Memformalkan dan membedakan *citation correctness* dari *citation faithfulness* dalam sistem *Retrieval-Augmented Generation* (RAG), serta menguji secara empiris apakah sitasi yang dihasilkan model RAG benar-benar mencerminkan ketergantungan kausal pada dokumen konteks atau sekadar *post-rationalization*.

## Methodology & Experimental Setup

Menganalisis empat arsitektur atribusi (GTR post-hoc, RTG post-hoc, RTG direct, Verifiable RTG), merumuskan kondisi perlu berbasis intervensi kontrafaktual (mengubah dokumen tersitasi atau menambah dokumen tidak relevan), dan menguji model Command-R+ (104B, *4-bit quantization*) pada NaturalQuestions dengan KILT Wikipedia (BM25 top-30 -> ColBERT v2 top-5).

## Dataset / Domain / Sample Size

1.444 pertanyaan pengguna nyata dari NaturalQuestions yang dipasangkan dengan dump Wikipedia KILT (chunk 100 token); diuji pada 1 model RAG-teroptimasi (*Cohere Command-R+* 104B).

## Evaluation Metrics & Statistical Methods

Proporsi perubahan/ketidaksetiaan sitasi (*post-rationalization rate*) ketika dokumen yang tidak relevan disisipkan sementara jawaban tetap tidak berubah, dibandingkan terhadap dukungan tekstual (*citation correctness*).

## Key Findings (Author Statement Only)

- (PDF p. 1): Hingga `57%` sitasi pada keluaran RAG yang diuji tidak memenuhi *citation faithfulness* karena *post-rationalization*, sehingga evaluasi *citation correctness* saja tidak cukup untuk membangun kepercayaan.
- (PDF p. 4): Atribusi *post-hoc* (baik GTR maupun RTG *post-hoc*) secara desain tidak *faithful* terhadap proses keputusan model selama generasi jawaban.
- (PDF p. 12): Diperlukan desain eksperimen kontrafaktual yang ketat (*rigorous counterfactual setups*) untuk menguji hubungan kausal antara konteks masukan dan perilaku generasi model.
- (PDF p. 12): Keluaran LLM beserta atribusinya tidak dapat diasumsikan *faithful* secara bawaan sehingga tetap memerlukan verifikasi dan kehati-hatian peninjau manusia.

## Explicit Limitations

Author statement:
- (PDF p. 12): Tes pendahuluan yang diusulkan masih mengasumsikan keadaan internal model tidak berubah ketika dokumen pengganggu disisipkan; verifikasi penuh membutuhkan inspeksi *model internals* dan paradigma evaluasi baru.

Analytical observation:
- Pengujian empiris hanya mencakup 1 model (Command-R+ 104B terkuantisasi 4-bit) pada QA ensiklopedis (NaturalQuestions/Wikipedia), bukan generasi pesan B2B; selain itu PDF lokal adalah preprint arXiv v1 Dec 2024 sehingga keselarasan dengan versi terbit ACM 2025 tetap perlu dicek sebelum proposal final.

## Relevance to Context Ablation Study

Sangat relevan untuk dua klaim kritis di `business-logic.md` dan `methodology.md`: (1) membatasi klaim **Audit Trail** NexLeads secara jujur bahwa jejak audit mencatat input fakta, sumber, prompt, dan hasil *post-hoc verification* (dukungan bukti / *correctness*), **bukan** penjelasan internal *faithful* atas penalaran kausal LLM (`ev-wallat-02`, `ev-wallat-04`); dan (2) memperkuat dasar metodologis **Leave-One-Context-Out Context Ablation** sebagai desain intervensi kontrafaktual pada level input konteks (`ev-wallat-03`), melengkapi `ev-adlakha-01..04` dan `ev-rashkin-01..05` dari Batch 3.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-wallat-01` | `CLM-PIPE-04` | 1 | Abstract | "Our findings suggest that current attributed answers often lack citation faithfulness (up to 57% of the citations), highlighting the need to evaluate correctness and faithfulness for trustworthy attribution in language models." | `author statement` |
| `ev-wallat-02` | `CLM-PIPE-04b` | 4 | Section 2.1 Attribution Generation | "Thus, both GTR and RTG have post-hoc attributions, which are unfaithful to the model by design, i.e., the citation does not reflect the model's decision-making during the answer generation process." | `author statement` |
| `ev-wallat-03` | `CLM-PIPE-04c` | 12 | Section 6 Discussion and Outlook | "We advocate for rigorous counterfactual setups to establish a more reliable foundation for attribution-based evaluations." | `author statement` |
| `ev-wallat-04` | `CLM-PIPE-04d` | 12 | Section 6 Discussion and Outlook | "Our research shows that LLM-generated content cannot be taken as faithful by default." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
