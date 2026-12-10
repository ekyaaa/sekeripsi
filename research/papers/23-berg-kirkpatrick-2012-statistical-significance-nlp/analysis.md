# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Penulis menyelidiki perilaku empiris uji signifikansi berpasangan (*paired bootstrap*) pada lima tugas NLP guna menjawab dua pertanyaan: (1) bagaimana hubungan antara besarnya kenaikan metrik $\delta(x)$, korelasi antar-sistem, dan ukuran test set terhadap tingkat signifikansi (`p-value`), serta (2) sejauh mana `p-value` yang dihitung pada satu test set terkalibrasi secara empiris untuk memprediksi keunggulan sistem pada data baru (*in-domain* vs *out-of-domain*).

## Methodology & Experimental Setup

- **Prosedur Paired Bootstrap (Author statement, PDF p. 2-3, Figure 1)**:
  - Menarik $b = 10^6$ sampel bootstrap $x^{(i)}$ berukuran $n$ dengan pengembalian dari test set $x$.
  - **Mean re-centering (PDF p. 2)**: Karena rata-rata $\delta(x^{(i)})$ berpusat di sekitar $\delta(x)$ (bukan 0 seperti tuntutan $H_0$), dihitung proporsi sampel di mana $\delta(x^{(i)}) > 2\delta(x)$ (atau ekuivalen $\delta(x^{(i)}) < 0$ bila distribusi simetris, Footnote 2 p. 2).
  - **Efisiensi statistik cukup (Footnote 4, PDF p. 3)**: Untuk metrik non-linear seperti `F1`, statistik cukup per contoh (mis. jumlah gold, guess, dan benar) disimpan per unit lalu dijumlahkan kembali pada setiap sampel bootstrap sehingga $10^6$ resampling sangat cepat.
- **Perbandingan Natural & Sintetis (Author statement, PDF p. 3-7)**:
  - Natural: 58 sistem TAC 2008 (`ROUGE`), 21 sistem CoNLL 2007 (`Unlabeled Acc.`), 31 sistem WMT 2010 (`BLEU`).
  - Sintetis: Resampling data latih (*training set resampling*) untuk menghasilkan puluhan variasi model pada 4 tugas (`Dependency Parsing`, `Machine Translation`, `Word Alignment AER`, `Constituency Parsing F1`), memisahkan pasangan `same model type` vs `different model types`.
- **Kalibrasi Ukuran Test Set & Pergeseran Domain (Author statement, PDF p. 8-9)**:
  - Variasi ukuran test set: 100 hingga 1.600 kalimat (MT) dan 100 hingga 24.000 kalimat (Brown corpus parsing).
  - Kalibrasi lintas domain: Menguji seberapa sering pasangan dengan $p \in [0.00125, 0.08]$ pada WSJ Section 23 mempertahankan tanda keunggulan ($A > B$) pada WSJ Section 22, WSJ Section 24, dan Brown corpus (Table 1, PDF p. 9).

## Dataset / Domain / Sample Size

- **Domain**: NLP (teks), bukan audio SER.
- **Korpus (PDF p. 3-9)**: TAC 2008 (48 koleksi dokumen), CoNLL 2007 Chinese (690 kalimat uji), WMT 2010 German-English (2.034 kalimat uji), Hansard (100 kalimat uji), WSJ Sections 22/23/24, dan Brown corpus (~24.000 kalimat).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `ROUGE`, `Unlabeled Dependency Accuracy`, `BLEU`, `AER`, dan `F1-measure` (dilaporkan dalam persen).
- **Metode statistik**: *Paired bootstrap* satu arah dengan *mean re-centering* ($b = 10^6$).
- **Tidak dibahas**: *Clustered bootstrap*, *non-inferiority / equivalence*, koreksi multiplisitas formal, serta pengukuran latensi komputasi.

## Key Findings (Author Statement Only)

- (PDF p. 1, 4-7, Figures 2-8): Sistem yang lebih berkorelasi (*same research group*, *same model type*, atau *system combination*) mencapai signifikansi $p < 0.05$ pada selisih metrik yang **lebih kecil** dibanding sistem berbeda jenis (mis. Constituency Parsing WSJ Sec 23: `0.47 F1` untuk *same model type* vs `0.57 F1` untuk *different model types*; Dependency Parsing: `1.20` vs `1.51`; MT: `0.28` vs `0.37` BLEU).
- (PDF p. 8, Figures 9-10): Ukuran test set merupakan faktor terbesar bagi sensitivitas uji dengan pola *diminishing returns* mengikuti $\sqrt{n}$: pada Brown corpus, ambang $p < 0.05$ turun dari **`3.00 F1`** (100 kalimat) menjadi **`0.22 F1`** (24.000 kalimat).
- (PDF p. 9, Section 4.2): Pada kondisi i.i.d. buatan (resampling 1.600 kalimat dari populasi 24.000 kalimat Brown), **`92%`** pasangan dengan $p \in [0.04, 0.06]$ (869 dari 942) mengidentifikasi sistem terbaik dengan benar -> bootstrap terkalibrasi baik di bawah asumsi i.i.d.
- (PDF p. 9, Table 1): Kalibrasi merosot tajam saat domain bergeser: untuk $p \in [0.04, 0.08]$ pada WSJ Sec 23, sistem pemenang hanya unggul `83%` di Sec 22, `74%` di Sec 24, dan **`48%`** di Brown corpus (*"no information about performance on the Brown corpus"*); bahkan pada $p \in [0.00125, 0.0025]$, kesesuaian di Brown corpus hanya `73%`.
- (PDF p. 10, Section 5): Ambang aturan praktis (*rules-of-thumb*) tidak dapat menggantikan uji signifikansi formal, dan signifikansi formal pada satu test set tidak menjamin generalisasi lintas domain.

## Explicit Limitations

Author statement:
- (PDF p. 3, Footnote 3): Bootstrap hanya merupakan aproksimasi dengan tiga sumber galat: jumlah resampling $b$ hingga, asumsi distribusi sampel uji mewakili populasi, dan asumsi rata-rata bootstrap gain sama dengan gain test set.
- (PDF p. 9-10): Uji signifikansi standar mengasumsikan i.i.d., sehingga reliabilitasnya cepat merosot pada pergeseran domain.

Analytical observation:
- **Resampling pada level kalimat i.i.d. (bukan klaster)**: Paper ini tidak memformalkan *clustered bootstrap* untuk observasi berkelompok (seperti utterance dari penutur/sesi sama di SER), meskipun temuan pergeseran antar-seksi WSJ (Sec 23 -> Sec 24 turun ke 74%) secara tidak langsung mengilustrasikan efek struktur klaster/bagian korpus.
- **Tidak membahas uji *non-inferiority* / CI dua arah**: Hanya menyajikan p-value superioritas satu arah.

## Critical Appraisal

1. **Dukungan teknis kuat untuk *paired bootstrap* pada `Macro F1` dan `UAR`**: Footnote 4 (PDF p. 3) menjelaskan mengapa *paired bootstrap* dapat dihitung sangat cepat pada metrik non-aditif seperti `Macro F1` dan `UAR` (cukup menyimpan matriks kontingensi / TP-FP-FN per unit/klaster lalu menjumlahkannya ulang di setiap iterasi bootstrap!).
2. **Alasan teoretis mengapa desain berpasangan `B0`–`B6` jauh lebih sensitif**: Karena seluruh kondisi (`B1`–`B6`) memakai backbone `Emotion2Vec+ Large` frozen yang sama dan diuji pada utterance yang sama, keluaran antar-kondisi sangat berkorelasi -> sesuai temuan `ev-bergkirkpatrick-23-01`, uji berpasangan memiliki daya diskriminasi jauh lebih tajam daripada perbandingan tak berpasangan.
3. **Peringatan ganda untuk skala korpus SER & klaim generalisasi**:
   - Pada korpus kecil (mis. Emo-DB 535 utterances atau per-fold IEMOCAP ~1.000 utterances), ambang selisih yang terdeteksi secara statistik bisa lebar (`ev-bergkirkpatrick-23-04`); kegagalan mencapai $p < 0.05$ pada test set kecil **bukan** bukti kesetaraan performa!
   - Kemerosotan kalibrasi lintas domain ke `48%` (`ev-bergkirkpatrick-23-06`) menjadi landasan kuat untuk membatasi klaim generalisasi: hasil signifikan pada IEMOCAP tidak boleh diklaim otomatis berlaku di korpus/bahasa lain atau audio nyata Luna/EVA tanpa evaluasi lintas korpus terpisah.

## Relevance to SER Segment Selection Study

Relevan pada *G8* (`statistical-analysis.md` Sections 4-5): memvalidasi penggunaan *paired bootstrap* berbasis statistik cukup untuk `Macro F1`/`UAR`, menjelaskan manfaat korelasi antar-sistem dalam desain berpasangan (`B0`–`B6`), serta membuktikan batas kalibrasi `p-value` terhadap ukuran test set dan pergeseran domain.

## Implications for Proposed Study

- **Implementasi efisien *paired bootstrap* (`PROPOSED`)**: Simpan vektor prediksi/label per utterance (serta ID penutur/sesi) untuk seluruh `B0`–`B6` agar bootstrap berpasangan (termasuk versi *clustered*) atas `Macro F1` dan `UAR` bisa dijalankan dengan $B \ge 10{,}000$ iterasi dalam hitungan detik tanpa menjalankan ulang inferensi.
- **Sertakan *confidence interval* (CI) & *effect size* ($\Delta$)**: Jangan hanya melaporkan *p-value* atau aturan praktis selisih persen; laporkan $\Delta$ beserta 95% CI untuk menunjukkan presisi estimasi pada ukuran korpus/fold aktual.
- **Batasi klaim lintas korpus**: Nyatakan bahwa signifikansi dalam satu korpus (mis. IEMOCAP) tidak menjamin generalisasi lintas domain/bahasa (cf. Table 1, `48%` lintas domain).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-bergkirkpatrick-23-01` | `CLM-SER-23-01` | 1 | Section 1 | "Here, we show that more similar systems tend to achieve significance with smaller metric gains, reflecting the fact that their outputs are more correlated." | `author statement` |
| `ev-bergkirkpatrick-23-02` | `CLM-SER-23-02` | 2 | Section 2.1 | "of the most widely used (Och, 2003; Bisani and Ney, 2004; Zhang et al., 2004; Koehn, 2004), and because it can be easily applied to any performance metric, even complex metrics like F1-measure or BLEU (Papineni et al., 2002)." | `author statement` |
| `ev-bergkirkpatrick-23-03` | `CLM-SER-23-03` | 2 | Section 2.2 | "The solution is a re-centering of the mean - we want to know how often A does more than δ(x) better than expected. We expect it to beat B by δ(x). Therefore, we count up how many of the x(i) have A beating B by at least 2δ(x)." | `author statement` |
| `ev-bergkirkpatrick-23-04` | `CLM-SER-23-04` | 8 | Section 4.1 | "At one extreme, the entire Brown corpus, which consists of approximately 24K sentences, has a threshold of 0.22 F1, while at the other extreme, the first 100 sentences of the Brown corpus have a threshold of 3.00 F1. Notice that we see diminishing returns as we increase the size of the test set." | `author statement` |
| `ev-bergkirkpatrick-23-05` | `CLM-SER-23-05` | 9 | Section 4.2 | "Thus, 92% of the significance tests with p-value in a tight range around 0.05 correctly identified the better system. This result is encouraging. It suggests that statistical significance computed using the bootstrap is reasonably well calibrated. However, test sets are almost never drawn i.i.d. from the distribution of instances the system will encounter in practical use." | `author statement` |
| `ev-bergkirkpatrick-23-06` | `CLM-SER-23-06` | 9 | Section 4.2 | "This indicates that reliability degrades as we switch the domain. In the extreme, achieving a p-value near 0.05 on section 23 provides no information about performance on the Brown corpus." | `author statement` |
| `ev-bergkirkpatrick-23-07` | `CLM-SER-23-07` | 10 | Section 5 | "Our results reveal that the relationship between metric gain and statistical significance is complex, and therefore simple thresholds are not a replacement for significance tests." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
