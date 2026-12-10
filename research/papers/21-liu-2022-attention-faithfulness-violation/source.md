# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/21 - Liu (2022) - Rethinking Attention-Model Explainability Faithfulness Violation Test.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** `1-18` (tidak ada nomor halaman prosiding terpisah di margin).

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, 18 halaman lengkap dengan Appendices A-D)

## Total PDF Pages

18

## Abstract (verified summary or excerpt)

Penulis mengidentifikasi keterbatasan kritis dalam penjelasan berbasis *attention*: ketidakmampuan mengenali **polaritas dampak fitur** (*polarity of feature impact*), sehingga fitur dengan bobot attention tinggi justru dapat memberikan efek **supresi** (menurunkan keyakinan prediksi, sehingga menghilangkannya malah menaikkan keyakinan prediksi). Penulis mengusulkan *faithfulness violation test* untuk mengukur konsistensi polaritas dan mengujinya pada 9 metode penjelasan lintas 6 tugas dan 9 dataset, menemukan bahwa *raw attention* berkinerja terburuk pada konsistensi polaritas sementara kombinasi `Attention ⊙ Gradient` menurunkan pelanggaran secara tajam (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction** (PDF p. 1-2): Figure 1 (data map VQA v2), dua sifat faithfulness (*importance correlation* dan *polarity consistency*), ringkasan kontribusi.
- **Section 2: Related Work** (PDF p. 2-3): `2.1 Model Explainability` dan `2.2 Faithfulness in Attention Models` (merujuk debat Jain & Wallace 2019 vs Wiegreffe & Pinter 2019).
- **Section 3: Faithfulness Violation Test** (PDF p. 3): Formulasi matematis $\Delta C(x, x^*) = f(x)_{\hat{y}} - f(x \setminus x^*)_{\hat{y}}$ (Eq. 1) dan $\text{Violation} = \mathbb{1}_{\text{sign}(w(x^*) \cdot \Delta C(x, x^*)) < 0}$ (Eq. 2), Table 1.
- **Section 4: Experimental Setup** (PDF p. 3-5): `4.1 Tasks and Datasets` (6 tugas, 9 dataset), `4.2 Models` (4 general attention + 4 VQA/Transformer), `4.3 Explanation Methods` (9 metode, Table 2), `4.4 Faithfulness Evaluation Metrics` (`AUC-TP`, `Sufficiency`, `Comprehensiveness`, `Rank Correlation`, Table 3), `4.5 Replacement Functions` (`Slice Out`, `Attention Mask`, `MASK Token`).
- **Section 5: Experimental Results** (PDF p. 5-8): `5.1 Why violation test is necessary?` (Figures 2-3), `5.2 Evaluation results` (Figures 4-5), `5.3 Factors affecting faithfulness violation` (kedalaman lapisan Figure 6, ablasi polaritas gradien Table 4 & Figure 7).
- **Section 6: Discussions and Conclusions** (PDF p. 8-9): Batas evaluasi berbasis perturbasi/OOD dan penegasan bahwa temuan ini tidak berarti penjelasan attention tidak bermakna sama sekali.
- **Acknowledgements & References** (PDF p. 9-11).
- **Appendices A-D** (PDF p. 12-18): Detail dataset, 9 metode penjelasan, rumus eksplisit `Sufficiency` (Eq. 3), `Comprehensiveness` (Eq. 4), `Rank Correlation` (Eq. 5), Table 5 (skor rata-rata lengkap seluruh metode), dan Figures 8-11.

## Tables & Figures Relevant to Thesis

- **Equations (1)-(2)** (PDF p. 3): Definisi perturbasi keyakinan bertanda $\Delta C(x, x^*)$ dan indikator *Faithfulness Violation*.
- **Table 2 & Table 3** (PDF p. 4): Daftar 9 metode penjelasan dan 5 metrik evaluasi faithfulness (arah optimisasi $\downarrow$/$\uparrow$).
- **Figure 6** (PDF p. 8): Korelasi positif antara jumlah lapisan non-linear mendalam dengan peningkatan rasio pelanggaran faithfulness.
- **Table 4** (PDF p. 8): Ablasi polaritas pada `Yelp`, `AgNews`, `VQA 2.0`: `RawAtt` ($\alpha$: `0.31`, `0.28`, `0.40`) vs $\alpha \odot \nabla_\alpha$ (`0.02`, `0.03`, `0.06`) vs $\alpha \odot |\nabla_\alpha|$ (`0.15`, `0.07`, `0.25`) vs $\alpha \odot \text{sign}(\nabla_\alpha)$ (`0.16`, `0.18`, `0.27`).
- **Equations (3)-(5)** (PDF p. 13): Formulasi resmi `Sufficiency`, `Comprehensiveness`, dan `Rank Correlation`.
- **Table 5** (PDF p. 14): Rata-rata `AUCTP`, `Violation`, `Sufficiency`, `Comprehensiveness`, dan `RC` untuk seluruh metode (termasuk `Random` vs `RawAtt` vs `AttGrad`/`GenAtt`) pada General Attention Models dan Transformer-based models.
