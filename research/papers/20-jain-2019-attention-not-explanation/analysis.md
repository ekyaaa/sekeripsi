# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Menguji secara empiris klaim umum bahwa bobot *attention* pada model NLP menyediakan penjelasan transparan (yaitu menunjukkan unit input mana yang "bertanggung jawab" atas prediksi model). Penulis merumuskan dua uji: (1) apakah bobot *attention* berkorelasi dengan ukuran kepentingan fitur berbasis gradien ($\tau_g$) dan *leave-one-out* ($\tau_{\text{loo}}$), dan (2) apakah distribusi *attention* tandingan (*counterfactual*: permutasi acak dan optimisasi *adversarial*) mengubah prediksi secara sepadan.

## Methodology & Experimental Setup

- **Arsitektur yang diuji (Author statement, PDF p. 2, 11)**:
  - Tiga jenis encoder: `BiLSTM` (utama, kontekstual/rekuren), `CNN` (konvolusional lokal), dan `Average` (proyeksi linear + ReLU *per-token* secara independen tanpa urutan/kontekstualisasi).
  - Dua fungsi skor attention: *Additive* (Bahdanau: $v^\top \tanh(W_1 h + W_2 Q)$) dan *Scaled Dot-Product* ($hQ / \sqrt{m}$).
  - Decoder: lapisan dense $Dec(h_\alpha)$ pada vektor konteks $h_\alpha = \sum_t \hat{\alpha}_t h_t$.
- **Uji 1: Korelasi Gradien & LOO (Author statement, PDF p. 4-5, Algorithm 1, Appendix B)**:
  - Mengukur Kendall-$\tau$ antara $\hat{\alpha}$ dan (i) magnitudo gradien input $g_t = |\partial y / \partial x_t|$ (dengan graf komputasi diputus pada modul attention agar gradien tidak mengalir balik melalui $\alpha$), serta (ii) *leave-one-out* (LOO) erasure $\Delta \hat{y}_t = \text{TVD}(\hat{y}(x_{-t}), \hat{y}(x))$.
- **Uji 2: Counterfactual Attention (Author statement, PDF p. 6-7, Algorithms 2-3, Eq. 1-2)**:
  - *Attention Permutation*: mengacak $\hat{\alpha}$ sebanyak 100 kali dengan $h$ tetap, lalu mengukur median perubahan output $\Delta \hat{y}_{\text{med}} = \text{Median}_p(\text{TVD}(\hat{y}_p, \hat{y}))$.
  - *Adversarial Attention*: memaksimalkan *Jensen-Shannon Divergence* (JSD, batas atas `0.69`) antara distribusi adversarial $\alpha^{(i)}$ dan $\hat{\alpha}$ asli dengan kendala $\text{TVD}(\hat{y}(x, \alpha^{(i)}), \hat{y}(x, \hat{\alpha})) \le \epsilon$ ($\epsilon = 0.01$ untuk klasifikasi teks, $0.05$ untuk QA).

## Dataset / Domain / Sample Size

- **Domain**: Murni teks NLP (bukan audio/SER).
- **12 benchmark lintas 3 tugas (PDF p. 3, Table 1)**: Klasifikasi biner (`SST`, `IMDB`, `ADR Tweets`, `20 Newsgroups`, `AG News`, `MIMIC Diabetes`, `MIMIC Anemia`), QA (`CNN News`, `bAbI Task 1/2/3`), dan NLI 3-kelas (`SNLI`).

## Evaluation Metrics & Statistical Methods

- **Metrik performa tugas**: F1-score (klasifikasi), Accuracy (QA), Micro-F1 (NLI) pada test set (Table 1, PDF p. 3).
- **Metrik faithfulness**: Kendall-$\tau$ (korelasi peringkat) dengan fraksi instans signifikan secara statistik (`Sig. Frac.`, Table 2), *Total Variation Distance* (TVD) untuk selisih output, dan *Jensen-Shannon Divergence* (JSD) untuk selisih distribusi attention.
- **Efisiensi komputasi / runtime**: `Not reported`.

## Key Findings (Author Statement Only)

- (PDF p. 4-5, Table 2): Pada encoder `BiLSTM`, korelasi Kendall-$\tau$ antara attention dan gradien ($\tau_g$) maupun LOO ($\tau_{\text{loo}}$) umumnya lemah hingga moderat (mis. `SST` $\tau_g = 0.34 \pm 0.21$, $\tau_{\text{loo}} = 0.27 \pm 0.19$; `20News` kelas 0 $\tau_g = 0.07 \pm 0.17$, $\tau_{\text{loo}} = 0.06 \pm 0.15$; `bAbI 2` $\tau_g = -0.02 \pm 0.14$).
- (PDF p. 4-5, 12, Table 2 & Figure 8): Sebaliknya, pada encoder non-rekuren `Average` (proyeksi feedforward independen), korelasi attention dengan gradien (`0.50-0.79`) dan LOO **jauh lebih tinggi** (rata-rata $\sim 0.375$ poin lebih tinggi daripada `BiLSTM` lintas korpus).
- (PDF p. 6-8, Figures 3-5): Mengacak bobot attention (`BiLSTM`) sering menghasilkan $\Delta \hat{y}_{\text{med}}$ kecil meski bobot attention maksimum besar; pencarian adversarial kerap menemukan distribusi dengan JSD mendekati batas atas `0.69` namun perubahan prediksi $\le \epsilon$ (kecuali pada sebagian kelas positif `MIMIC Diabetes` yang memiliki token indikator berpresisi tinggi).
- (PDF p. 8, Section 5): Penulis mencatat bahwa varian **hard, sparse attention** yang secara eksplisit hanya memilih subset kecil input untuk dikonsumsi saat prediksi membuat subset terpilih tersebut *by construction* bertanggung jawab atas keluaran model.
- (PDF p. 9, Section 6): Penulis mengakui bahwa modul attention secara konsisten **meningkatkan performa prediktif** pada tugas NLP, namun transparansi kausalnya dipertanyakan, khususnya untuk encoder rekuren (`BiRNN`).

## Explicit Limitations

Author statement:
- (PDF p. 9, Section 6): Ukuran gradien dan LOO bukanlah *ground truth* penjelasan yang ideal; distribusi attention adversarial yang ditemukan lewat optimisasi mungkin tidak realistis (*unlikely*) di bawah parameter modul attention sebenarnya; bisa ada banyak penjelasan yang sama-sama masuk akal (*multiple plausible explanations*); serta evaluasi terbatas pada sejumlah varian attention standar dan tugas non-seq2seq.
- (PDF p. 12, Appendix C): Metrik Kendall-$\tau$ peka terhadap derau dari banyak fitur tidak relevan (meski kontras tajam antara encoder `Average` vs `BiLSTM` menunjukkan korelasi rendah di `BiLSTM` bukan semata karena derau).

Analytical observation:
- **Domain NLP, bukan SER**: Seluruh eksperimen pada token diskret teks; tidak ada pengukuran pada sinyal audio kontinu atau chunk berdurasi detik.
- **Manipulasi $h$ tetap (*frozen hidden states*) pada uji permutasi/adversarial**: Mengubah $\alpha$ tanpa melatih ulang encoder $h$ (sebagaimana nanti dikritik dalam literatur lanjutan seperti Wiegreffe & Pinter, 2019, dirujuk pada paper `21`) menunjukkan non-uniknya *soft pooling* pada hidden state tercampur (`BiLSTM`), bukan bukti bahwa attention tidak berguna sama sekali.

## Critical Appraisal

1. **Pembedaan krusial *Saliency* vs *Causality***: Jain & Wallace (2019) mematahkan asumsi naif bahwa *bobot attention tinggi = penyebab kausal tunggal dari prediksi*, terutama ketika encoder melakukan pencampuran kontekstual lintas posisi (`BiLSTM`).
2. **Nuansa yang sering disalahpahami (jangan menyatakan attention selalu tidak berguna!)**: Paper ini justru memuat **dua temuan yang sangat relevan dan konstruktif** bagi desain selector `B5` kita:
   - Pertama, pada encoder **non-kontekstual / independen per-unit** (`Average` feedforward projection, yang strukturnya sepadan dengan encoder chunk independen $h_i = f_\psi(x_i)$ pada MIL `B5`!), korelasi attention terhadap LOO melonjak rata-rata `+0.375` poin dibanding `BiLSTM` (`ev-jain-20-04`) karena tidak ada kebocoran informasi lintas unit melalui *hidden state* rekuren!
   - Kedua, ketika kita menerapkan **hard top-K selection** sebelum `Emotion2Vec+ Large` (`ev-jain-20-06`), chunk yang dibuang benar-benar **tidak pernah dilihat** oleh backbone, sehingga subset terpilih *secara mekanis* adalah satu-satunya input bagi prediksi akhir (menghilangkan ilusi *soft heatmap* pada `Emotion2Vec`, meski masih tetap menyisakan pertanyaan empiris apakah subset tersebut *optimal* bagi `Emotion2Vec`).
3. **Batas klaim wajib**: Kita tidak boleh menafsirkan skor $a_i$ pada `B5` sebagai *ground truth* atau bukti kausal lokasi emosi; kita harus membuktikan *utilitas selektif*-nya secara operasional melalui ablasi (`B5 top-K` vs `B2 random` vs `B5 bottom-K` vs `B6 LOO`).

## Relevance to SER Segment Selection Study

Landasan utama *G8* tentang batas interpretabilitas bobot attention (`methodology.md` Section 1.3 & 7, `research-requirements.md` Non-Goal #6): mendokumentasikan perbedaan *saliency* vs *causality*, metode verifikasi berbasis LOO dan permutasi/counterfactual, serta alasan teoretis mengapa encoder chunk independen + seleksi keras (*hard top-K*) memiliki perilaku berbeda dari *soft attention* di atas encoder kontekstual rekuren.

## Implications for Proposed Study

- **Gunakan protokol uji *erasure*/LOO dan permutasi pada pilot (`PROPOSED`)**: Adaptasi uji Kendall-$\tau$ ($\tau_{\text{loo}}$) dari Algorithm 1 untuk mengukur korelasi peringkat antara skor attention `B5` dan skor utilitas LOO dari `Emotion2Vec+ Large` frozen (`B6`), serta uji kontrol negatif (`B5 bottom-K` & `B2 random`).
- **Tulis klaim secara proporsional di BAB I-III**: Jangan mengklaim attention `B5` sebagai bukti kausal emosi, dan sebaliknya jangan menyimpulkan dari Jain & Wallace (2019) bahwa attention selalu tidak berguna.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-jain-20-01` | `CLM-SER-20-01` | 1 | Abstract | "For example, learned attention weights are frequently uncorrelated with gradient-based measures of feature importance, and one can identify very different attention distributions that nonetheless yield equivalent predictions." | `author statement` |
| `ev-jain-20-02` | `CLM-SER-20-02` | 1 | Section 1 | "Assuming attention provides an explanation for model predictions, we might expect the following properties to hold. (i) Attention weights should correlate with feature importance measures (e.g., gradient-based measures); (ii) Alternative (or counterfactual) attention weight configurations ought to yield corresponding changes in prediction" | `author statement` |
| `ev-jain-20-03` | `CLM-SER-20-03` | 2 | Section 1 | "We thus caution against using attention weights to highlight input tokens \"responsible for\" model outputs and constructing just-so stories on this basis, particularly with complex encoders." | `author statement` |
| `ev-jain-20-04` | `CLM-SER-20-04` | 5 | Section 4.1 | "In contrast, gradients in \"average\" embedding based models show very high degree of correspondence with attention weights - on average across corpora, correlation between LOO scores and attention weights is ~0.375 points higher for this encoder, compared to the BiLSTM." | `author statement` |
| `ev-jain-20-05` | `CLM-SER-20-05` | 6 | Section 4.2.1 | "These are cases in which the attention weights might suggest explaining an output by a small set of features (this is how one might reasonably read a heatmap depicting the attention weights), but where scrambling the attention makes little difference to the prediction." | `author statement` |
| `ev-jain-20-06` | `CLM-SER-20-06` | 8 | Section 5 | "recent promising work has proposed more principled attention variants designed explicitly for interpretability; these may provide greater transparency by imposing hard, sparse attention. Such instantiations explicitly select (modest) subsets of inputs to be considered when making a prediction, which are then by construction responsible for model output" | `author statement` |
| `ev-jain-20-07` | `CLM-SER-20-07` | 9 | Section 6 | "These results suggest that while attention modules consistently yield improved performance on NLP tasks, their ability to provide transparency for model predictions is (in the sense of pointing to inputs responsible for outputs) questionable." | `author statement` |
| `ev-jain-20-08` | `CLM-SER-20-08` | 9 | Section 6 | "We note that the counterfactual attention experiments demonstrate the existence of alternative heatmaps that yield equivalent predictions; thus one cannot conclude that the model made a particular prediction because it attended over inputs in a specific way. But these adversarial weights may themselves be unlikely under the attention module parameters." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
