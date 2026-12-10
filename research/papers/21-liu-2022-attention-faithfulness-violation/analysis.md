# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-3)**: Penulis menyatakan bahwa penjelasan yang setia (*faithful explanation*) wajib memenuhi dua sifat: (1) *importance correlation* (magnitudo bobot mencerminkan besarnya kepentingan fitur) dan (2) *polarity consistency* (tanda bobot mencerminkan arah dampak fitur, yakni kontribusi vs supresi terhadap prediksi model). Evaluasi *faithfulness* terdahulu (Jain & Wallace 2019; DeYoung et al. 2020; Atanasova et al. 2020) hanya menguji sifat pertama. Penulis mengusulkan **Faithfulness Violation Test** untuk menguji konsistensi polaritas pada 9 metode penjelasan berbasis attention dan gradien lintas 8 arsitektur dan 9 dataset.

## Methodology & Experimental Setup

- **Formulasi Faithfulness Violation Test (Author statement, PDF p. 3)**:
  - Untuk input $x = \{x_i\}_{i=1}^N$, model $f(\cdot)$ dengan prediksi $\hat{y} = \arg\max_y f(x)_y$, dan skor penjelasan $e_i = w(x_i)$, tentukan fitur dengan bobot absolut terbesar $x^* = \arg\max_{x_i \in x} \|w(x_i)\|$.
  - Hitung perturbasi kepercayaan (*confidence perturbation*) ketika $x^*$ diganti/dihapus:
    $$\Delta C(x, x^*) = f(x)_{\hat{y}} - f(x \setminus x^*)_{\hat{y}} \quad \text{(Eq. 1, PDF p. 3)}$$
  - Jika $w(x^*) > 0$ tetapi penghapusan $x^*$ justru **meningkatkan** kepercayaan prediksi ($\Delta C(x, x^*) < 0$, artinya $x^*$ sebenarnya menekan prediksi), terjadi pelanggaran polaritas:
    $$\text{Violation} = \mathbb{1}[\operatorname{sign}(w(x^*) \cdot \Delta C(x, x^*)) < 0] \quad \text{(Eq. 2, PDF p. 3)}$$
- **Fungsi Penggantian Anti-OOD (Author statement, PDF p. 5)**:
  - Untuk memitigasi isu *out-of-distribution* (OOD) pada perturbasi, seluruh hasil dirata-ratakan lintas 3 fungsi penggantian: `Slice Out` (menghapus token), `Attention Mask` (mengatur bobot attention token ke 0), dan `MASK Token` (mengganti token kata dengan `MASK` atau region citra dengan vektor nol).
- **Pembanding Metode Penjelasan & Metrik (Author statement, PDF p. 4-5, 12-13)**:
  - 9 metode dalam 3 grup (Table 2): generik (`RawAtt` $\alpha$, `AttGrad` $\alpha \odot \nabla_\alpha$, `AttIN` $\alpha \odot \|v(x)\|$), khusus Transformer (`PLRP`, `Rollout`, `TransAtt`, `GenAtt`), dan berbasis gradien (`InputGrad`, `IG`), ditambah kontrol `Random`.
  - 4 metrik *faithfulness* pembanding (Table 3 & Appendix C Eq. 3-5): `AUC-TP` ($\downarrow$, masking top-0..90%), `Sufficiency` ($\downarrow$, rata-rata $\Delta C$ dengan hanya mempertahankan top-5/10/20/50%), `Comprehensiveness` ($\uparrow$, rata-rata $\Delta C$ dengan menghapus top-5/10/20/50%), dan `Rank Correlation` ($\uparrow$, Spearman $\rho$ terhadap perubahan total output per token).
- **Arsitektur Model (PDF p. 4)**: 4 model attention umum (`LSTM+TanhAtt`, `LSTM+DotAtt`, `CNN+TanhAtt`, `CNN+DotAtt`) + 2 model VQA non-transformer (`StrongBaseline` ResNet-101, `BUTD` Faster R-CNN) + 2 Transformer VQA (`VisualBERT`, `LXMERT`).

## Dataset / Domain / Sample Size

- **Domain**: NLP & Multimodal VQA (**bukan audio SER**).
- **6 Tugas, 9 Dataset (Table 1, PDF p. 3 & Appendix A, p. 12)**: Sentiment Analysis (`SST` 5 kelas, `Yelp` 5 kelas 650K), Topic Classification (`AGNews` 4 kelas, `20News` 20 kelas), Paraphrase Detection (`QQP` 2 kelas), NLI (`SNLI` 3 kelas), QA (`bAbI-1` 20 kelas), dan VQA (`VQA 2.0` 3.130 kelas, `GQA` 1.842 kelas).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `AUC-TP` ($\downarrow$), `Violation` ($\downarrow$, rasio pelanggaran polaritas), `Sufficiency` ($\downarrow$), `Comprehensiveness` ($\uparrow$), dan `Rank Correlation` ($\uparrow$) dirata-ratakan lintas 3 *replacement functions*, model, dan dataset (Table 5, PDF p. 14).
- **Uji signifikansi formal & efisiensi runtime**: `Not reported`.

## Key Findings (Author Statement Only)

- (PDF p. 5-6, Figures 2-3): Metrik faithfulness yang ada (`AUC-TP`, `Sufficiency`, `Comprehensiveness`, `Rank Correlation`) tidak mampu mendeteksi pelanggaran polaritas pada fitur berperingkat teratas karena agregasi atas proporsi besar token menyembunyikan pelanggaran pada fitur terdepan.
- (PDF p. 6-7, 14, Table 5): Seluruh metode yang diuji mengalami `Violation > 0`. Pada **General Attention Models** (Table 5, p. 14), `RawAtt` mencatat `Violation = 0.309` (lebih baik dari `Random = 0.425`, tetapi jauh lebih buruk dari `AttGrad = 0.069` dan `IG = 0.095`); pada **Transformer-based models**, `RawAtt` mencatat `Violation = 0.454` (hampir setara `Random = 0.468`), sedangkan `GenAtt` menekan pelanggaran ke `0.212`.
- (PDF p. 7, 14, Table 5): Meskipun `RawAtt` mengalami pelanggaran polaritas tinggi (~31% di model umum dan ~45% di Transformer), pada metrik `AUC-TP`, `Sufficiency`, dan `Comprehensiveness` di model attention umum, `RawAtt` tetap **jauh melampaui `Random`** (`Sufficiency 0.105` vs `0.226`; `Comprehensiveness 0.248` vs `0.060`; `AUC-TP 0.422` vs `0.570`; `RC 0.411` vs `-0.030`).
- (PDF p. 7-8, Figure 6): Terdapat korelasi positif antara **jumlah lapisan non-linear dalam (*deep layers*)** dengan tingkat pelanggaran faithfulness pada hampir semua metode di `Yelp` dan `SST` (mis. `AttGrad` meningkat 14% pelanggarannya dari model attention umum ke Transformer).
- (PDF p. 8, Table 4): Ablasi membuktikan kemampuan mendeteksi **polaritas (tanda)** sangat krusial: pada `Yelp` / `AGNews` / `VQA 2.0`, `RawAtt` ($\alpha$) melanggar `0.31 / 0.28 / 0.40`, sekadar menambahkan tanda gradien $\alpha \odot \operatorname{sign}(\nabla_\alpha)$ sudah memangkas pelanggaran menjadi `0.16 / 0.18 / 0.27`, dan $\alpha \odot \nabla_\alpha$ menurunkannya hingga `0.02 / 0.03 / 0.06`.
- (PDF p. 8, Section 6): Penulis secara tegas memberi nuansa bahwa tingginya pelanggaran polaritas **tidak berarti penjelasan berbasis attention sama sekali tidak bermakna**, melainkan menandakan metode tersebut belum matang dan wajib diuji konsistensi polaritasnya.

## Explicit Limitations

Author statement:
- (PDF p. 9, Section 6): Penggunaan perturbasi kepercayaan ($\Delta C$) sendiri memiliki keterbatasan (potensi artefak OOD dan bias/noise model) meski telah dimitigasi dengan rata-rata 3 *replacement functions*.
- (PDF p. 9, Section 6): Cakupan studi dibatasi pada metode penjelasan attention standar dalam lingkup sempit untuk analisis mendalam; generalisasi lintas tugas dan arsitektur tidak otomatis.

Analytical observation:
- **Fokus pada satu fitur teratas ($x^*$) pada Eq. (2)**: *Violation Test* hanya memeriksa argmax tunggal $x^*$, bukan subset top-$K$ (yang relevan dengan budget seleksi segmen $K \ge 1$), meskipun `Sufficiency` dan `Comprehensiveness` (Eq. 3-4) mengevaluasi subset bertingkat `5, 10, 20, 50%`.
- **Tidak ada evaluasi lintas-backbone (selector != downstream classifier)**: Seperti Jain & Wallace (`20`), perturbasi dilakukan pada model yang sama yang menghasilkan attention, bukan pada backbone *frozen* terpisah seperti `Emotion2Vec+ Large`.
- **Domain NLP/VQA, bukan audio SER**.

## Critical Appraisal

1. **Penjelasan teoretis mengapa `RawAtt` tetap bisa mengungguli `Random` tetapi punya kegagalan tersembunyi**: Table 5 (p. 14) sangat instruktif bagi tesis kita. Pada model attention umum (yang dangkal dibanding Transformer!), `RawAtt` tetap jauh mengungguli `Random` pada `Sufficiency` dan `Comprehensiveness` (sehingga **tidak benar** mengklaim attention selalu gagal sebagai pemeringkat seleksi!). Namun, karena bobot softmax $a_i \ge 0$ hanya berpolaritas positif (*single-polarity*), `RawAtt` tidak bisa membedakan antara segmen yang **mendukung** kelas target vs segmen yang sangat menonjol secara akustik tetapi **menekan** (*suppress*) kelas target (kasus $\Delta C < 0$, misalnya interjeksi/suara napas atau lonjakan energi pada ujaran `sadness`).
2. **Dukungan langsung bagi desain `B6` (signed LOO) dan kedalaman selector `B5`**:
   - Temuan bahwa `deep layers` memperburuk faithfulness violation (Figure 6, p. 8) justru merupakan argumen pendukung (*analytical inference*) agar encoder selector `B5` dijaga tetap **dangkal/ringan** (1-2 lapis), selain demi kecepatan CPU.
   - Fenomena supresi ($\Delta C < 0$) memberikan dasar ilmiah bagi aturan `methodology.md` Section 1.4 bahwa target LOO pada pembanding `B6` wajib menyimpan **signed importance** dan mencatat kasus bernilai negatif (di mana membuang chunk tertentu justru menaikkan skor kelas benar!).
3. **Metrik `Sufficiency` & `Comprehensiveness` cocok diadaptasi untuk audit pilot SER**: Mengukur perubahan kepercayaan/performa `Emotion2Vec+ Large` ketika mempertahankan top-$K$ (*Sufficiency*, persis evaluasi `B5`!) vs membuang top-$K$ (*Comprehensiveness*) vs mempertahankan bottom-$K$ menyediakan kerangka diagnosis yang jauh lebih ketat daripada sekadar memplot heatmap attention.

## Relevance to SER Segment Selection Study

Sangat relevan pada *G8 / Faithfulness Audit* dan *B5 vs B6*: melengkapi Jain & Wallace (`20`) dengan konsep **polaritas dampak** (kontribusi vs supresi), menjelaskan keterbatasan *single-polarity* dari bobot softmax MIL $a_i \in [0,1]$, menjustifikasi pencatatan *signed LOO* di `B6`, serta memberikan kerangka metrik perturbasi (`Sufficiency`, `Comprehensiveness`, `Violation`) untuk uji pilot ranking `B5`.

## Implications for Proposed Study

- **Tambahkan metrik perturbasi & polaritas pada uji diagnostik pilot (`PROPOSED`)**: Selain `Macro F1`/`UAR` akhir, laporkan (a) *Sufficiency* (mempertahankan top-$K$ vs random vs bottom-$K$) dan (b) proporsi pelanggaran polaritas (berapa % utterance di mana membuang chunk ber-attention tertinggi justru *menaikkan* probabilitas kelas benar pada `Emotion2Vec+ Large`).
- **Pertahankan *signed LOO* pada `B6`**: Jangan mengambil nilai absolut $|\Delta \mathcal{L}|$ untuk target LOO karena akan menghapus informasi polaritas kontribusi vs supresi.
- **Jaga arsitektur `B5` tetap dangkal**: Konsisten dengan kebutuhan efisiensi CPU dan temuan bahwa tumpukan lapisan dalam memperburuk pelanggaran polaritas (`ev-liu-21-07`).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-liu-21-01` | `CLM-SER-21-01` | 1 | Abstract | "However, in this paper, we find one critical limitation in attention explanations: weakness in identifying the polarity of feature impact. This would be somehow misleading - features with higher attention weights may not faithfully contribute to model predictions; instead, they can impose suppression effects." | `author statement` |
| `ev-liu-21-02` | `CLM-SER-21-02` | 1 | Section 1 | "We argue that a faithful explanation should at least possess two properties: 1) importance correlation: the magnitude of explanation weights should precisely reflect the importance of input components; 2) polarity consistency:" | `author statement` |
| `ev-liu-21-03` | `CLM-SER-21-03` | 3 | Section 3 | "In particular, if the explanation weights w(x*) are highly positive, the confidence degradation (ΔC(x, x*) > 0) should be observed after the feature replacement. Should the confidence upgrades, however, we can infer that such an explanation violates the polarity consistency." | `author statement` |
| `ev-liu-21-04` | `CLM-SER-21-04` | 6 | Section 5.1 | "In this sense, we can see that existing metrics do not equip capabilities of examining the violation issue, which highlights the necessity of our violation test." | `author statement` |
| `ev-liu-21-05` | `CLM-SER-21-05` | 6 | Section 5.2 | "Secondly, among the tested attention-based explanation methods, RawAtt and AttIN perform the worst on the violation test. We consider this is due to the fact that their explanation weights are only with one polarity, i.e., positive" | `author statement` |
| `ev-liu-21-06` | `CLM-SER-21-06` | 7 | Section 5.2 | "For instance, in BUTD and LXMERT models, while RawAtt and AttIN present severe violations (about 40%), they can still show promising performance on the AUCTP (A) and Sufficiency (S), which is even comparable or superior to the AttGrad" | `author statement` |
| `ev-liu-21-07` | `CLM-SER-21-07` | 7 | Section 5.3 | "Through the results, a positive correlation between the layer numbers and the faithfulness violation can be observed on almost all explanation methods over both datasets, which confirms our hypothesis in the negative effects of deep layers." | `author statement` |
| `ev-liu-21-08` | `CLM-SER-21-08` | 8 | Section 6 | "Nevertheless, this does not necessarily mean that the attention-based explanations examined are not meaningful, though the research has not yet reached the level of maturity." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
