# Paper Analysis

## Research Problem & Objective

Memetakan kemajuan, teknik, kinerja empiris, dan keterbatasan mendasar penggunaan LLM generatif untuk mengekstrak informasi terstruktur (entitas, relasi, peristiwa) dari teks tidak terstruktur.

## Methodology & Experimental Setup

Survei taksonomi dan kompilasi hasil benchmark empiris (Micro-F1) lintas subtugas NER, RE, EE, dan UIE pada paradigma ICL (zero-shot/few-shot), Data Augmentation, SFT, dan model diskriminatif.

## Dataset / Domain / Sample Size

Benchmark IE standar lintas domain (CoNLL03, OntoNotes, ACE05, NYT, TACRED, CrossNER, FabNER, dll.; Tables 1-4 dan 6-7).

## Evaluation Metrics & Statistical Methods

Micro-F1 (%) untuk entity identification/typing, relation extraction (strict/triplet/classification), dan event trigger/argument extraction.

## Key Findings (Author Statement Only)

- (PDF p. 4, Tables 1-4): LLM pada mode zero-shot dan few-shot masih memiliki kesenjangan performa besar di belakang model supervised fine-tuning (SFT) dan model diskriminatif pada benchmark IE standar.
- (PDF p. 9): Meski teknik Chain-of-Thought (CoT) membantu penalaran, tidak terhindarkan bahwa LLM tetap menghasilkan galat faktual dan halusinasi sehingga mendorong metode self-verification.
- (PDF p. 9-10): Constrained decoding (termasuk grammar-constrained decoding) membatasi ruang keluaran LLM autoregresif agar mematuhi skema/struktur yang ditentukan.
- (PDF p. 11-12): Metode Universal IE berbasis LLM masih terkendala input dokumen panjang (long context) dan ketidakselarasan format keluaran terstruktur (misalignment of structured output).

## Explicit Limitations

Author statement:
- (PDF p. 4, 9, 11-12): Kesenjangan performa prompt-based IE vs SFT/diskriminatif, halusinasi faktual yang tak terhindarkan meski dengan CoT, degradasi pada konteks panjang, ketidakselarasan keluaran terstruktur, dan sulitnya memperbarui pengetahuan internal model.

Analytical observation:
- Survei tidak memuat benchmark khusus pengayaan profil prospek B2B/sales; implikasinya ke NexLeads adalah bukti kehati-hatian desain ekstraksi terstruktur, bukan validasi empiris ekstraktor NexLeads.

## Relevance to Context Ablation Study

Menutup celah literatur generative Information Extraction pada Tahap 4 Multi-Source Data Enrichment (business-logic.md). Secara langsung menjustifikasi kebutuhan skema JSON/ekstraksi terkendala (constrained decoding / schema validation), penyimpanan bukti sumber+kutipan+tanggal per field, perlakuan hasil ekstraksi LLM sebagai kandidat (bukan fakta sah) hingga diverifikasi, status unknown, dan pemisahan tegas ekstraksi fakta dari inferensi bisnis.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-xud-01` | `CLM-PIPE-10` | 4 | Section 3 | "the models in few-shot and zero-shot settings still have a huge performance gap behind the SFT and DA." | `author statement` |
| `ev-xud-02` | `CLM-PIPE-10b` | 10 | Section 4.4 | "Constrained decoding generation in autoregressive LLMs refers to the process of generating text while adhering to specific constraints or rules" | `author statement` |
| `ev-xud-03` | `CLM-PIPE-10c` | 11 | Section 7 | "Although some unified methods [4] using LLMs have been proposed recently, they still suffer from certain limitations (e.g., long context input, and misalignment of structured output)." | `author statement` |
| `ev-xud-04` | `CLM-PIPE-10d` | 9 | Section 4.2 | "While COT technology can partially elicit the reasoning ability of LLM, it is unavoidable that LLM will still generate factual errors." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
