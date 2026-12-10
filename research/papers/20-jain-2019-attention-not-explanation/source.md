# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/20 - Jain (2019) - Attention is not Explanation.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1-14`, disertai padanan nomor halaman cetak prosiding (`3543-3556`).

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, 14 halaman termasuk Appendices A-E)

## Total PDF Pages

14 (printed proceedings pages 3543-3556)

## Abstract (verified summary or excerpt)

Penulis mengevaluasi secara empiris apakah bobot *attention* pada model NLP saraf memberikan penjelasan yang bermakna (*meaningful explanations*) atas prediksi model pada tugas klasifikasi teks, *question answering* (QA), dan *natural language inference* (NLI). Penulis menemukan bahwa pada encoder rekuren (`BiLSTM`), bobot *attention* sering hanya berkorelasi lemah dengan ukuran kepentingan fitur berbasis gradien maupun *leave-one-out* (LOO), dan distribusi *attention* yang sangat berbeda (hasil permutasi maupun pencarian *adversarial*) kerap menghasilkan prediksi model yang secara efektif identik (PDF p. 1 / printed p. 3543).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction and Motivation** (PDF p. 1-2 / printed p. 3543-3544): Figure 1, dua kriteria transparansi attention, dan dua pertanyaan penelitian.
- **Section 2: Preliminaries and Assumptions** (PDF p. 2 / printed p. 3544): Notasi encoder (`Bi-RNN`, `CNN`, `Average` feedforward), *Additive* (Bahdanau) dan *Scaled Dot-Product* attention, serta decoder $Dec(h_\alpha)$.
- **Section 3: Datasets and Tasks** (PDF p. 2-3 / printed p. 3544-3545): 7 tugas klasifikasi biner (`SST`, `IMDB`, `ADR Tweets`, `20 Newsgroups`, `AG News`, `MIMIC Diabetes`, `MIMIC Anemia`), QA (`CNN`, `bAbI 1-3`), NLI (`SNLI`), Table 1.
- **Section 4: Experiments** (PDF p. 3-8 / printed p. 3545-3550):
  - **4.1 Correlation Between Attention and Feature Importance Measures** (PDF p. 4-6): Algorithm 1 (gradien $\tau_g$ dan LOO $\tau_{loo}$ via Kendall-$\tau$ dan TVD), Table 2, Figure 2.
  - **4.2 Counterfactual Attention Weights** (PDF p. 6-8): `4.2.1 Attention Permutation` (Algorithm 2, Figure 3) dan `4.2.2 Adversarial Attention` (Eq. 1-2, Algorithm 3, Figures 4-5, JSD vs TVD $\le \epsilon$).
- **Section 5: Related Work** (PDF p. 8 / printed p. 3550): Gradien/erasure, causal explanations, serta catatan penting bahwa **hard, sparse attention** memilih subset input yang secara konstruksi bertanggung jawab atas keluaran.
- **Section 6: Discussion and Conclusions** (PDF p. 8-9 / printed p. 3550-3551): Sintesis temuan dan keterbatasan eksplisit (gradien/LOO bukan ground truth sempurna; adversarial weights bisa tidak realistis di bawah parameter modul; fokus encoder RNN & tugas non-seq2seq).
- **References** (PDF p. 10-11 / printed p. 3552-3553).
- **Appendices A-E** (PDF p. 11-14 / printed p. 3553-3556): Detail arsitektur (`BiLSTM`, `CNN`, `Average`), pemutusan graf komputasi gradien di modul attention, Figures 6-8 (perbandingan korelasi `LOO vs Grad` dan `Average vs BiLSTM`), dan contoh heatmap adversarial.

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 1): Contoh heatmap attention asli vs adversarial pada ulasan film IMDB dengan prediksi identik ($\hat{y} = 0.01$).
- **Table 1** (PDF p. 3): Statistik 12 dataset/tugas NLP dan performa BiLSTM.
- **Table 2** (PDF p. 4): Rata-rata +/- simpangan baku Kendall-$\tau$ antara attention vs gradien (`BiLSTM` vs `Average` feedforward encoder) dan attention vs LOO (`BiLSTM`).
- **Algorithms 1-3** (PDF p. 5, 6, 7): Prosedur komputasi korelasi gradien/LOO, permutasi attention, dan optimisasi adversarial attention (TVD & JSD).
- **Figures 3-5** (PDF p. 7-9): Hubungan *max attention* terhadap perubahan output permutasi ($\Delta \hat{y}_{\text{med}}$) dan $\epsilon$-max JSD adversarial.
- **Figure 8** (PDF p. 12): Selisih korelasi `Attention vs LOO` antara encoder `Average` (feedforward projection non-kontekstual) vs `BiLSTM` (~`+0.375` lebih tinggi pada feedforward!).
