# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

24

## Abstract (verified summary or excerpt)

Survei sistematis mengenai penggunaan Large Language Models untuk Generative Information Extraction (IE), mencakup subtugas NER, Relation Extraction (RE), Event Extraction (EE), dan Universal IE (UIE), teknik pembelajaran/inferensi (data augmentation, prompt design, zero-shot, constrained decoding, few-shot, SFT), perbandingan empiris pada benchmark standar, analisis domain khusus, serta keterbatasan struktural LLM IE.

## Structure & Key Sections (with 1-based PDF pages)

- Sections 1-2 Introduction & Formulation (PDF p. 1-3): formulasi generatif Y = LLM(P, X) dan taksonomi penelitian (Fig. 2 p. 3).
- Section 3 IE Subtasks & Empirical Comparisons (PDF p. 4-7): NER (Table 1 p. 5), RE (Table 2 p. 6), EE (Table 3 p. 6), dan Universal IE (Table 4 p. 7; NL-LLM vs Code-LLM).
- Section 4 Learning & Generation Techniques (PDF p. 7-10): Data Augmentation (4.1), Prompt Design QA/CoT/Self-improvement (4.2, p. 9), Zero-shot (4.3), Constrained Decoding Generation (4.4, p. 9-10), Few-shot (4.5), dan SFT (4.6).
- Sections 5-7 Specific Domains, Evaluation Analysis & Future Directions (PDF p. 10-14): Table 5 domain khusus (p. 11), perbandingan benchmark (Tables 6-7 p. 12-13), keterbatasan long context & structured-output misalignment (p. 11-12), dan kesimpulan (p. 14).
- References & Author Bios (PDF p. 14-24).

## Tables & Figures Relevant to Thesis

- Tables 1-4 (PDF p. 5-7): perbandingan Micro-F1 lintas model zero-shot/few-shot/SFT/discriminative pada NER, RE, EE, dan UIE yang menunjukkan kesenjangan besar prompt-based LLM di bawah SFT/discriminative.
- Section 4.4 (PDF p. 9-10): uraian Constrained Decoding Generation (grammar-constrained decoding untuk menjamin keluaran patuh skema).
- Section 7 (PDF p. 11-12): keterbatasan Universal IE (input konteks panjang, ketidakselarasan keluaran terstruktur, halusinasi, dan Open IE).
