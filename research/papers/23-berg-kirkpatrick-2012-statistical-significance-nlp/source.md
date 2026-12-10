# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/23 - Berg-Kirkpatrick (2012) - An Empirical Investigation of Statistical Significance in NLP.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1-11`, disertai padanan halaman cetak prosiding `995-1005`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY-NC-SA 3.0, 11 halaman lengkap)

## Total PDF Pages

11 (printed proceedings pages 995-1005)

## Abstract (verified summary or excerpt)

Penulis menyelidiki dua aspek empiris uji signifikansi berpasangan (*paired bootstrap*) pada sistem NLP: (1) bagaimana hubungan antara besarnya kenaikan metrik ($\delta(x)$), korelasi/kemiripan antar-sistem, dan ukuran test set terhadap tingkat signifikansi ($p\text{-value}$); dan (2) seberapa baik kalibrasi $p\text{-value}$ bertahan saat distribusi data baru bergeser domain (*out-of-domain*). Hasil menunjukkan sistem yang berkorelasi lebih tinggi mencapai signifikansi pada gain lebih kecil, ukuran test set memperkecil ambang signifikansi dengan *diminishing returns* ($\propto 1/\sqrt{n}$), dan kalibrasi $p\text{-value}$ merosot tajam saat terjadi pergeseran domain (PDF p. 1-2 / printed p. 995-996).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction** (PDF p. 1-2 / printed p. 995-996): Motivasi investigasi empiris uji signifikansi berpasangan dan batas aturan praktis (*rules-of-thumb*).
- **Section 2: Statistical Significance Testing in NLP** (PDF p. 2-3 / printed p. 996-997): `2.1 Hypothesis Tests` (pilihan paired bootstrap untuk metrik kompleks seperti F1/BLEU), `2.2 The Bootstrap` (prosedur re-centering $\delta(x^{(i)}) > 2\delta(x)$ pada Figure 1 dengan $b = 10^6$, sumber kesalahan aproksimasi di footnote 3, dan percepatan dengan *sufficient statistics* di footnote 4).
- **Section 3: Experiments** (PDF p. 3-8 / printed p. 997-1002): `3.1 Natural Comparisons` (TAC 2008 Summarization, CoNLL 2007 Dependency Parsing, WMT 2010 MT, Figures 2-4) dan `3.2 Synthetic Comparisons` via *training set resampling* (Dependency Parsing, MT, Word Alignment, Constituency Parsing, Figures 5-8).
- **Section 4: Properties of the Test Corpus** (PDF p. 8-9 / printed p. 1002-1003): `4.1 Varying the Size` (Figures 9-11: dampak ukuran test set 100-24K kalimat) dan `4.2 Empirical Calibration across Domains` (Table 1: kalibrasi $p$-value WSJ Sec. 23 pada Sec. 22, Sec. 24, dan Brown corpus).
- **Section 5: Conclusion, Acknowledgements & References** (PDF p. 9-11 / printed p. 1003-1005).

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 2): Pseudocode *paired bootstrap* ber-recentering ($b = 10^6$, cek $\delta(x^{(i)}) > 2\delta(x)$).
- **Figures 2-8** (PDF p. 3-7): Kurva $1 - p\text{-value}$ vs gain metrik yang memisahkan pasangan sistem berkorelasi (*same group / same model type*) vs berbeda (*different group / model type*).
- **Figures 9-11** (PDF p. 8): Sensitivitas uji signifikansi terhadap ukuran test set (`100` hingga `24K` kalimat) vs domain.
- **Table 1** (PDF p. 9): Kalibrasi empiris $p\text{-value}$ pada WSJ Sec. 23 terhadap probabilitas sistem $A$ benar-benar mengungguli $B$ pada WSJ Sec. 22, Sec. 24, dan out-of-domain Brown corpus.
