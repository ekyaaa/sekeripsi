# Paper Source Notes

## Access Status

Full-text local PDF verified

## Total PDF Pages

20 (halaman fisik PDF 1-20; naskah utama pp. 1-9, referensi pp. 9-12, lampiran pp. 13-20)

## Abstract (verified summary or excerpt)

Mengidentifikasi fenomena *personalization-induced hallucinations* pada LLM terpersonalisasi: penyuntikan riwayat pengguna dapat mendistorsi penalaran faktual akibat *representational entanglement* antara sinyal personalisasi dan representasi faktual. Memperkenalkan benchmark *PFQABench* untuk mengevaluasi QA faktual dan personalisasi secara bersamaan, serta metode mitigasi *inference-time* bernama *Factuality-Preserving Personalized Steering* (FPPS).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF pp. 1-2): Definisi *personalization-induced hallucinations*, bukti *representational entanglement* (`p < 0.001`), dan kontribusi PFQABench serta FPPS.
- Section 2-3 Problem Formulation & Controlled Simulation (PDF pp. 2-4): Simulasi dampak halusinasi personalisasi terhadap pembelajaran fakta pengguna (penurunan akurasi 10,5%, `p = 0.016`).
- Section 4 Methodology FPPS (PDF pp. 4-6): *Representation Shift Locator*, *Factuality Entanglement Prober*, dan *Adaptive Knowledge Steering* (varian FPPS-H, FPPS-S, FPPS-M).
- Section 5 Experiments & Further Analysis (PDF pp. 6-8): Evaluasi lintas 3 backbone open-weight (`LLaMA3.1-8B-IT`, `Qwen2.5-7B-IT`, `Qwen2.5-14B-IT`) dan 4 metode personalisasi (`PAG`, `DPL`, `RAG`, `LLM-TRSR`), ablasi komponen (Table 2 p. 7), serta efek panjang riwayat pengguna terhadap halusinasi (Figure 5 p. 8).
- Section 6 Conclusion, Limitations & Ethics Statements (PDF pp. 8-9): Prinsip personalisasi sebagai sinyal terkendali dan keharusan pengawasan manusia pada aplikasi berisiko tinggi.
- References & Appendices A-C (PDF pp. 9-20).

## Tables & Figures Relevant to Thesis

- Table 1 (PDF pp. 6-7): Perbandingan *P-Score* (personalisasi) vs *F-Score* (faktualitas) lintas metode personalisasi (termasuk RAG) dan backbone.
- Figure 5 (PDF p. 8): Kurva penurunan *F-Score* secara konsisten ketika rasio panjang riwayat pengguna meningkat dari `0.1` hingga `1.0`.
- Figure 6 (PDF p. 8): Simulasi terkontrol dampak personalisasi terhadap akurasi pengetahuan faktual pengguna (`Control 59.0%` vs `Experimental 48.2%` vs `+FPPS 55.0%`).
