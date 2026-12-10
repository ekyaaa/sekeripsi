# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Penulis menyusun panduan sistematis untuk memilih uji signifikansi statistik berpasangan (*paired significance test*) yang sah saat membandingkan dua algoritma $A$ dan $B$ pada test set yang sama $X$ ($\delta(X) = M(A, X) - M(B, X)$, Eq. 1), mengaudit apakah komunitas NLP (ACL & TACL 2017) menerapkan pengujian secara benar, serta mengidentifikasi masalah metodologis yang masih terbuka (ketergantungan antar-observasi dan ketergantungan antar-fold *cross-validation*).

## Methodology & Experimental Setup

- **Taksonomi Uji Signifikansi & Syarat Asumsi (Author statement, PDF p. 3-6)**:
  - **Uji parametrik (`Paired Student's t-test`)**: Mengasumsikan distribusi statistik uji diketahui (normal) dan observasi i.i.d.; biasa dipakai untuk metrik berbentuk rata-rata (mis. akurasi per contoh berbasis CLT), tetapi **tidak sesuai** untuk metrik non-rata-rata seperti **F-score**, BLEU, ROUGE, METEOR (PDF p. 4) maupun observasi kategorikal biner klasifikasi (footnote 3, PDF p. 7).
  - **Uji non-parametrik *sampling-free*** (efisien namun *power* lebih rendah karena mengabaikan nilai aktual metrik): `Sign test` (asumsi i.i.d., kontinu, terurut), `McNemar's test` (klasifikasi biner berpasangan pada tabel kontingensi $2 \times 2$), `Cochran's Q` (generalisasi McNemar ke multiclass), dan `Wilcoxon signed-rank test` (asumsi distribusi selisih simetris sekitar nol).
  - **Uji non-parametrik *sampling-based*** (*power* lebih tinggi karena memakai nilai metrik aktual, tanpa asumsi normalitas):
    - `Pitman's permutation test` / `Approximate randomization` (sampling *without replacement* atas pelabelan/pertukaran output dua sistem).
    - `Paired bootstrap test` (sampling *with replacement* dari test set; catatan eksplisit PDF p. 6: *"less effective for small test sets, as it assumes that the test set distribution does not deviate too much from the population distribution"*).
- **Pohon Keputusan Pemilihan Uji (Figure 1, PDF p. 6)**:
  1. Distribusi statistik uji diketahui? Jika Ya -> uji parametrik; jika Tidak -> uji non-parametrik.
  2. Jika non-parametrik: apakah ukuran data kecil/moderat sehingga komputasi resampling masih layak? Jika Ya -> *bootstrap* atau *approximate randomization*; jika sangat besar hingga resampling tidak tractable -> uji non-parametrik *sampling-free*. *(Catatan: untuk bootstrap, footnote 3 p. 7 & teks p. 6 sekaligus memperingatkan jangan memakai bootstrap pada test set yang terlalu kecil!)*
- **Audit Praktik Komunitas & Multiplisitas (Author statement, PDF p. 7-8)**:
  - Mengaudit 180 makalah empiris ACL 2017 dan 33 makalah TACL 2017.
  - Tiga kategori penggunaan uji salah (footnote 3, p. 7): (1) t-test pada metrik non-rata-rata (mis. F1), (2) t-test pada klasifikasi berkategori (bukan kontinu), (3) bootstrap pada test set terlalu kecil.
  - Menggarisbawahi inflasi kesalahan Tipe I pada **multiple hypothesis testing** (membandingkan banyak pasangan/dataset) dan koreksi **Bonferroni**.
- **Dua Masalah Terbuka Kritis (Author statement, PDF p. 8-9)**:
  1. **Dependent observations**: Hampir semua uji standar mengasumsikan sampel i.i.d., yang dilanggar saat contoh berasal dari dokumen/penulis/sumber yang sama.
  2. **Cross-validation dependence**: Fold CV tidak independen (training fold tumpang tindih; pada CV berulang, test fold bahkan bisa tumpang tindih). Penulis mengusulkan menghitung p-value terpisah per fold lalu menggabungkannya dengan *replicability analysis* $K_{\text{Bonferroni}}$ (Dror et al., 2017) untuk data dependen.

## Dataset / Domain / Sample Size

- **Domain**: NLP (survei 196 makalah ACL 2017 -> 180 empiris; 37 makalah TACL 2017 -> 33 empiris; Table 2, PDF p. 7). Tidak mengevaluasi dataset audio SER.

## Evaluation Metrics & Statistical Methods

- Makalah ini adalah studi metodologis tentang pemilihan uji signifikansi statistik; tidak melaporkan eksperimen klasifikasi sendiri, melainkan statistik audit komunitas (Tables 1-3, PDF p. 3, 7).

## Key Findings (Author Statement Only)

- (PDF p. 7, Table 2): Di ACL 2017, hanya `63/180` (35%) makalah empiris melaporkan uji signifikansi, `21/63` tidak menyebut nama ujinya, dan `6/42` yang menyebut nama uji memakai uji yang salah; dari `110` makalah yang menguji banyak dataset, hanya `3` yang melakukan koreksi multiplisitas (Bonferroni). Di TACL 2017, `18/33` melaporkan signifikansi dan `4/19` mengoreksi multiplisitas.
- (PDF p. 4, 6-7): Untuk metrik non-rata-rata seperti **F-score**, distribusi normal tidak dapat diasumsikan sehingga uji parametrik `t-test` tidak tepat; uji non-parametrik *sampling-based* (**paired bootstrap** atau **approximate randomization/permutation**) lebih dianjurkan bila ukuran sampel memadai.
- (PDF p. 8): Kata *"significant"* sering disalahgunakan untuk makna kualitatif ("notable/substantial") tanpa bukti uji statistik; penggunaannya harus dibatasi pada signifikansi statistik.
- (PDF p. 8-9): Asumsi i.i.d. dilanggar oleh observasi berklaster/berkorelasi, dan fold *cross-validation* tidak bersifat independen sehingga menggabungkan seluruh fold secara naif ke satu uji standar melanggar asumsi independensi.

## Explicit Limitations

Author statement:
- (PDF p. 1, 8-9): Fokus pada perbandingan tunggal dua algoritma (analisis replikabilitas lintas banyak dataset dirujuk ke Dror et al. 2017); ketergantungan antar-observasi dan uji signifikansi pada cross-validation masih dinyatakan sebagai **masalah terbuka** (*open questions*).

Analytical observation:
- **Tidak mencakup *clustered bootstrap*, *non-inferiority/TOST*, maupun metrik *latency***: Dror et al. (2018) hanya membahas uji superioritas klasik ($H_0: \delta \le 0$) dengan asumsi i.i.d. (dan $K_{\text{Bonferroni}}$ lintas fold). Makalah ini **tidak** memberikan formulasi *clustered paired bootstrap/permutation* untuk struktur klaster penutur/sesi SER, tidak membahas uji *non-inferiority* / *equivalence* (seperti TOST untuk H1), dan tidak membahas analisis *repeated latency measurements* pada CPU.
- **Ambiguitas kecil pada Figure 1 vs teks soal "small data"**: Figure 1 (p. 6) menulis "Is the data size small? Yes -> Use bootstrap or randomization test" dalam arti *komputasi masih tractable dibanding dataset raksasa*, sementara p. 6 dan footnote 3 p. 7 memperingatkan bahwa *bootstrap tidak efektif jika test set terlalu kecil*. Pada praktik SER, kita harus membedakan kedua batas ini secara hati-hati (terutama pada 5 sesi IEMOCAP vs ribuan utterance!).

## Critical Appraisal

1. **Dasar kuat penolakan *t-test* naif untuk Macro F1 & UAR**: Dror et al. (2018) memberikan rujukan langsung mengapa `paired t-test` tidak layak dipakai secara otomatis untuk `Macro F1` (dan secara analogi `UAR` yang merupakan rasio non-linear atas jumlah kelas tidak seimbang), sekaligus mengarahkan ke keluarga *sampling-based non-parametric* (*paired bootstrap* / *approximate randomization*) dengan koreksi *multiple comparisons* saat membandingkan `B5` terhadap beberapa baseline (`B0`–`B6`) dan beberapa budget $K$.
2. **Peringatan langsung atas 5-fold LOSO IEMOCAP (`Analytical inference`)**: Peringatan Section 5 tentang **fold dependence** dan **dependent observations** tepat mengenai jantung eksperimen SER kita:
   - Menggabungkan 5.531 prediksi *out-of-fold* IEMOCAP seolah 5.531 sampel i.i.d. mengabaikan klaster penutur/sesi (10 penutur dalam 5 sesi) dan overlap data latih antar-fold (4/5 sesi sama antar dua fold).
   - Sebaliknya, melakukan *cluster bootstrap* atau *paired t-test* hanya atas $G = 5$ sesi memiliki resolusi p-value ekstrem rendah (exact paired sign-flip permutation dengan $G = 5$ hanya punya $2^5 = 32$ permutasi -> $p_{\min} = 1/32 = 0.03125$ satu sisi, $2/32 = 0.0625$ dua sisi, mustahil mencapai $p < 0.05$ dua sisi!).
   - Usulan Dror (`per-fold p-value` + $K_{\text{Bonferroni}}$) menarik untuk diadopsi sebagai **analisis pelengkap per-sesi/fold** bersama *speaker-clustered* atau *hierarchical uncertainty reporting* (dijabarkan rinci di `statistical-protocol-proposal.md`).
3. **Disiplin bahasa ilmiah**: Melarang pemakaian kata *"signifikan"* secara longgar di naskah proposal/skripsi kecuali benar-benar disertai uji statistik ber-koreksi.

## Relevance to SER Segment Selection Study

Landasan metodologis utama *G8* bagi `research/statistical-analysis.md`: pemilihan uji non-parametrik untuk `Macro F1`/`UAR`, peringatan ketergantungan antar-observasi (penutur/sesi/utterance) dan antar-fold CV, koreksi *multiple comparisons*, serta disiplin terminologi *"significant"*.

## Implications for Proposed Study

- **Tolak `paired t-test` untuk `Macro F1` / `UAR`**; gunakan pendekatan non-parametrik *sampling-based* yang menghormati struktur klaster (sesuai audit jumlah penutur/sesi dataset), dilengkapi **effect size & 95% CI** serta pelaporan **per-fold / per-speaker**.
- **Wajib koreksi multiplisitas** (mis. Holm-Bonferroni) bila menguji banyak kontras secara formal (`B5` vs `B2`, `B3`, `B4`, `B6` lintas beberapa budget $K$), atau batasi uji konfirmatori pada sedikit kontras primer yang ditetapkan di muka (*pre-specified*).
- **Kebutuhan literatur statistik tambahan (di luar korpus saat ini)**: Diperlukan sumber primer terpisah untuk *clustered bootstrap / block resampling* (mis. Field & Welsh 2007; Cameron et al. 2008), *cross-validation variance correction* (Nadeau & Bengio 2003; Dietterich 1998), dan *non-inferiority / TOST* (Schuirmann 1987; Wellek 2010; Lakens 2017) jika H1 diuji secara formal sebagai *non-inferiority*.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-dror-22-01` | `CLM-SER-22-01` | 2 | Section 1 | "A particularly challenging problem is that while most significance tests assume the test set consists of independent observations, most NLP datasets consist of dependent data points." | `author statement` |
| `ev-dror-22-02` | `CLM-SER-22-02` | 4 | Section 3.2.1 | "For other evaluation measures, such as F-score, BLEU, METEOR and ROUGE that do not compute means, the common practice is to assume that they are not normally distributed (Yeh, 2000; Berg-Kirkpatrick et al., 2012)." | `author statement` |
| `ev-dror-22-03` | `CLM-SER-22-03` | 6 | Section 3.2.2 | "The test is less effective for small test sets, as it assumes that the test set distribution does not deviate too much from the population distribution." | `author statement` |
| `ev-dror-22-04` | `CLM-SER-22-04` | 6 | Section 3.3 | "When the distribution of the test statistic is unknown, the first non-parametric family of choice is that of sampling-based tests. These tests consider the actual values of the evaluation measures and are not restricted to higher order properties (e.g. ranks) of the observed values - their statistical power is hence higher." | `author statement` |
| `ev-dror-22-05` | `CLM-SER-22-05` | 7 | Section 4 | "When testing multiple hypotheses, as in the case of comparing the participating algorithms across a large number of datasets, the probability of making one or more false claims may be very high, even if the probability of drawing an erroneous conclusion in each individual comparison is small." | `author statement` |
| `ev-dror-22-06` | `CLM-SER-22-06` | 8 | Section 4 | "One final note is about the misuse of the word significant. We noticed that in a considerable number of papers this word was used as a synonym for words such as important, considerable, meaningful, substantial, major, notable etc. We believe that we should be more careful when using this word, ideally keeping its statistical sense" | `author statement` |
| `ev-dror-22-07` | `CLM-SER-22-07` | 8 | Section 5 | "While cross-validation is surely a desired practice, it is challenging to report statistical significance when it is employed. Particularly, the test sets of the different folds are obviously not independent - their content is even likely to overlap." | `author statement` |
| `ev-dror-22-08` | `CLM-SER-22-08` | 8 | Section 5 | "One statistically sound way to test for significance when a cross-validation protocol is employed is hence to calculate the p-value for each fold separately, and then to perform replicability analysis for dependent datasets with KBonferroni." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
