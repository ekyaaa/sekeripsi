# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 28), berbeda dari nomor halaman cetak prosiding Findings of EMNLP 2024 (9447 sampai 9474, selisih +9446).

## Access Status

Full-text local PDF verified (`articles/proposal/44 - Song (2024) - VeriScore Evaluating the factuality of verifiable claims in.pdf`)

## Total PDF Pages

28

## Abstract (verified summary or excerpt)

Metrik evaluasi faktualitas teks panjang seperti FActScore dan SAFE mengasumsikan seluruh bagian teks dapat dipecah menjadi klaim atomik yang dapat diverifikasi, sehingga keliru menghukum model pada tugas campuran konten faktual dan non-faktual (opini, analogi, saran, hipotesis). Penulis mengusulkan **VeriScore**, metrik evaluasi faktualitas yang hanya mengekstrak **verifiable claims** (berbasis kerangka peristiwa/keadaan linguistik Maienborn dengan jendela konteks geser untuk menyelesaikan pronomina dalam satu langkah), memverifikasinya terhadap hasil pencarian Google Search (Serper API), dan menghitung skor komposit `F1@K` (menggabungkan presisi dan recall berbasis median klaim domain `K`). Studi manusia pada 8 domain mengonfirmasi ekstraksi VeriScore disukai 93% dibanding SAFE (Fleiss' kappa = 0,7662), dan evaluasi 16 LLM menunjukkan kinerja faktualitas satu domain tidak selalu berkorelasi dengan domain lain.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Kritik asumsi *all-verifiable* FActScore & SAFE (ilustrasi *Betacyanin is like a superhero cape*, Figure 1).
- Section 2: VeriScore: an automatic factuality metric (PDF pp. 2-4):
  - 2.1 Claim extraction: Kritik kelemahan FActScore & SAFE (2.1.1) dan definisi *verifiable claims* + *sliding window* `(context1: 0-3 sentences) <SOS>current<EOS> (context2: 0-1 sentence)` (2.1.2).
  - 2.2 Evidence retrieval: Google Search Serper API (`n <= 10`) memakai klaim langsung sebagai kueri.
  - 2.3 Claim verification: `supported`, `contradicted`, dan 2 tipe `inconclusive` (formal pada Table 5 p. 14).
  - 2.4 Score calculation (PDF pp. 3-4, rumus terverifikasi visual): `P(r) = S(r)/|C|`, `R_K(r) = min(S(r)/K, 1)`, `F1@K(r)`, dan `VeriScore`.
- Section 3: Validation of VeriScore's claim extraction and verification (PDF pp. 4-6):
  - 3.1-3.2 Human eval ekstraksi vs SAFE (3 anotator, 120 teks x 3 = 360 keputusan, Fleiss' kappa = 0,7662; SAFE dipilih hanya 26/360 kali) & `VerRatio` lintas 8 domain (Table 1).
  - 3.3-3.4 Human eval verifikasi (320 klaim, 50 triple-annotated, Fleiss' kappa = 0,7316; distribusi Table 2: 55% supported, 2,8% contradicted, 40% inconclusive(a), 2,2% inconclusive(b)) & pengujian verifier otomatis (GPT-4o terbaik -> data latih 13.403 item).
- Section 4: Using VeriScore to benchmark LM factuality (PDF pp. 6-9): Fine-tuning open-weight (Mistral-7B ekstraktor, Llama3-8B verifier F1 = 0,841), hasil 16 LLM lintas 6 domain (Table 3, Figure 4), **temuan `F1@K favors longer outputs`** (p. 7), dan analisis kualitatif kompleksitas klaim & keterbatasan snippet Google Search (Section 4.4, pp. 8-9).
- Section 5-6: Related work, Conclusion, Limitations, Ethics (PDF pp. 9-10).
- References (PDF pp. 10-13) & Appendices A-K (PDF pp. 13-28): Kelemahan SAFE (Appendix A, Table 4: 58% klaim yang dihapus SAFE ternyata relevan), definisi logika formal 4 skenario (Appendix B Table 5 p. 14), detail studi manusia & penyebab ketidaksepakatan (Appendix D-E), fine-tuning & perbandingan manual GPT-4 vs Mistral (Appendix F-G), **analisis FreshQA & WritingPrompts tentang bias panjang `F1@K`** (Appendix J pp. 17-18), serta prompt ekstraksi & verifikasi lengkap (Appendix C & K pp. 19-28).

## Tables & Figures Relevant to Thesis

- Section 2.4 Equations (PDF pp. 3-4, terverifikasi visual): Rumus lengkap `P(r)`, `R_K(r)`, `F1@K(r)`, dan `VeriScore`.
- Table 1 (PDF p. 5) & Table 2 (PDF p. 6): Rasio klaim dapat diverifikasi (`VerRatio` 0,03 di WritingPrompts s.d. 2,31 di FreshBooks) dan distribusi 4 label verifikasi manusia (42,2% total inconclusive).
- Table 5 (PDF p. 14): Definisi predikat formal 4 skenario verifikasi (`Claim supported`, `Claim contradicted`, `Inconclusive (a)`, `Inconclusive (b)`), dengan `not support(a,b) != contradict(a,b)`.
- Appendix J (PDF pp. 17-18): Bukti empiris pada FreshQA bahwa GPT-4o (presisi lebih tinggi 74,70% vs 72,71%) justru kalah VeriScore dari Claude 3 Haiku karena lebih ringkas (3,39 vs 5,5 klaim terhadap `K = 4`).
