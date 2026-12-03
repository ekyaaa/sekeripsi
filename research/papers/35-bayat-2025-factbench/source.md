# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 21), berbeda dari nomor halaman cetak prosiding ACL 2025 (33090 sampai 33110, selisih +33089).

## Access Status

Full-text local PDF verified (`articles/proposal/35 - Bayat (2025) - FactBench A Dynamic Benchmark for In-the-Wild Language Model.pdf`)

## Total PDF Pages

21

## Abstract (verified summary or excerpt)

Penulis memperkenalkan **VERIFY** (*Verification and Evidence RetrIeval for FactualitY*), pipeline evaluasi faktualitas berbasis bukti web yang mempertimbangkan *verifiability* unit konten (memisahkan `Fact`/`Claim` dari `Instruction`, `Disclaimer`, `Question`, dkk.), melakukan dekontekstualisasi unit menjadi unit mandiri, lalu mengklasifikasikan setiap unit ke tiga kelas: **`Supported`**, **`Unsupported`**, atau **`Undecidable`**. Dengan VERIFY, penulis menyusun **FactBench**, benchmark dinamis berisi 1.000 prompt dunia nyata (*in-the-wild*) dari LMSYS-Chat-1M lintas 150 topik yang dibagi ke tier *Hard*, *Moderate*, dan *Easy*. Evaluasi 7 LLM menemukan: (i) presisi faktual turun konsisten dari Easy ke Hard, (ii) skala parameter lebih besar tidak selalu menaikkan faktualitas (Llama3.1-405B setara/lebih buruk dari 70B karena bahasa subjektif memicu `Undecidable`), dan (iii) Gemini1.5-Pro mengalami *over-refusal* (25% penolakan tidak valid).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Definisi *factuality* (*consistency with real-world facts*) dan ringkasan FactBench & VERIFY.
- Section 2: Related Work (PDF pp. 2-3): Kritik keterbatasan FActScore (biografi saja), SAFE, FactCheck-GPT (ketergantungan pengetahuan parametrik), dan VeriScore (ekstraksi satu tahap & jendela konteks tetap).
- Section 3: Harvesting Real-World Prompts (PDF pp. 3-4): Pembersihan 294.333 prompt LMSYS-Chat-1M, klasterisasi BERTopic (382 klaster), klasifikasi verifiability (45,8% verifiable), dan skor usefulness.
- Section 4: VERIFY Pipeline (PDF pp. 4-5):
  - 4.1 Verifiability-driven Factual Evaluation (*context-independent* vs *context-dependent statements*).
  - 4.2 Unit Extraction and Labeling (`Fact`, `Claim`, `Instruction`, `Data Format`, `Meta Statement`, `Question`, `Other`; hanya `Fact` & `Claim` diverifikasi).
  - 4.3 Unit Decontextualization (*molecular units*).
  - 4.4 Interactive Query Generation & Evidence Retrieval (SerperAPI Google Search, 5 iterasi).
  - 4.5 Final Answer Generation (Llama3-70B-Instruct dengan CoT -> `Supported` / `Unsupported` / `Undecidable`).
  - 4.6 Hallucination Score Eq. (1): `H(R) = (|US| + alpha * |UD|) / sqrt(|V|)` dengan `alpha = 0,5`.
- Section 5-6: FactBench Dataset (532 Hard, 332 Moderate, 136 Easy) & Experimental Setup (PDF pp. 5-6).
- Section 7: Results and Analyses (PDF pp. 6-9):
  - 7.1-7.2 Leaderboard (Table 1 & Table 2) & fenomena subjektivitas Llama3.1-405B (Figure 3).
  - 7.3 Alignment with Human Judgment: Anotasi manusia 4.467 unit (160 respons x 2 anotator; Cohen's Kappa 0,53 independence, 0,57 factuality), balanced accuracy (+15,7% VERIFY), dan korelasi respons (Table 3).
  - 7.4 Refusal Rate & Over-Refusal (Figure 5).
  - 7.5 Tuning `alpha = 0,5` via audit manual 570 unit `Undecidable` (57% factual, 43% not factual; Table 4).
- Section 8: Conclusion & Limitations (PDF pp. 9-10).
- References (PDF pp. 10-11) & Appendix A.1-A.14 (PDF pp. 12-21): Recall ekstraksi unit 78,4% vs 3 manusia (A.5 Table 6), sensitivitas `alpha` (A.6 Table 5), rumus Factual Precision Eq. (2)-(3) & alasan menolak factual recall (A.9 p. 14), studi kasus subjektivitas 405B vs 70B (A.13 p. 16), serta prompt lengkap (A.14 pp. 17-21).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): Diagram dua tahap Collect & VERIFY.
- Equation (1) (PDF p. 5, terverifikasi visual): Rumus Hallucination Score `H(R) = (|US| + alpha * |UD|) / sqrt(|V|)`.
- Table 2 & Table 3 (PDF pp. 7-8): Perbandingan FActScore, SAFE, FactCheck-GPT, dan VERIFY; korelasi Pearson respons dengan manusia (`0,97` Factual / `0,73` Other untuk VERIFY vs `0,90 / 0,29` untuk FActScore).
- Table 4 (PDF p. 9): Audit manual 570 unit `Undecidable` (rata-rata 57,0% factual, 43,0% not factual -> bukti bahwa `Undecidable`/`not found` tidak otomatis salah di dunia nyata!).
- Appendix A.5 Table 6 (PDF p. 13) & Appendix A.9 Eq. (2)-(3) (PDF p. 14): Recall ekstraksi 78,4% dan argumen mengapa jumlah unit tidak dapat dipakai sebagai indikator kualitas atau recall tetap.
