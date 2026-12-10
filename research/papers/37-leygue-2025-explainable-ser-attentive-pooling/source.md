# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/37 - Leygue (2025) - Explainable SER Through Attentive Pooling.pdf` (HAL `cea-05109144v3`). **Perhatian**: PDF Page 1 adalah sampul HAL; halaman makalah 1-5 (halaman cetak Interspeech 2025 `4658-4662`) terletak pada **PDF Pages 2-6 (1-based)**.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, HAL `acceptedVersion` `cea-05109144v3`, 6 halaman fisik PDF)

## Total PDF Pages

6 (PDF p. 1 = sampul HAL; PDF p. 2-6 = 5 halaman makalah, printed pp. 4658-4662)

## Abstract (verified summary or excerpt)

Penulis membandingkan berbagai strategi *temporal pooling* untuk SER multimodal berbasis transformer (W2V-BERT 2.0 + DeBERTa v3) pada tantangan Interspeech 2025 SER in Naturalistic Conditions (MSP-Podcast), termasuk *Multi-Query Multi-Head Attentive Statistics (MQMHA) Pooling* yang mencapai peningkatan `3.5` poin persentase Macro F1 atas *average pooling* di *development set* (`0.3912` vs `0.3559`), serta `0.3649` Macro F1 di *test set* menggunakan *Attentive Statistics (AS)*. Analisis distribusi bobot attention melaporkan rata-rata `15%` frame mencakup `80%` bobot attention kumulatif, dan analisis Bayesian likelihood ratio terhadap anotasi fonem menyoroti vokalisasi non-linguistik (`spn`) serta vokal bertekanan (PDF p. 2).

## Structure & Key Sections (with 1-based PDF pages)

- **HAL Cover Page** (PDF p. 1): Metadata sitasi Interspeech 2025 (`pp. 4658-4662`, DOI `10.21437/Interspeech.2025-1841`, HAL `cea-05109144v3`, CC BY 4.0).
- **Title, Abstract & Section 1: Introduction** (PDF p. 2-3): Evolusi fitur SER ke SSL (`W2V-BERT 2.0`, 600M param), pendekatan multimodal, transisi frame-level ke utterance-level pooling (`Statistics`, `AS`, `SA`, `MHA`, `MQMHA`), tiga kontribusi.
- **Section 2: Methodology** (PDF p. 3-4):
  - `2.1 Model architecture` (PDF p. 3): `W2V-BERT 2.0` (audio) + `DeBERTa v3` (transkrip dari `Whisper large-v3`) + concatenation + MLP classifier (Figure 1).
  - `2.2 Pooling Strategies` (PDF p. 3-4): `2.2.1 Basic Pooling Methods` dengan masking biner $M_{b,t} \in \{0,1\}$ (Eq. 1-3: Max, Average, Statistics), dan `2.2.2 Advanced Pooling strategies` (`MQMHA`, Eq. 4-7 dengan masking $-\infty$ pra-softmax pada Eq. 5).
  - `2.3 Training protocol` (PDF p. 4): *Gradual unfreezing* 3 fase, *class-weighted focal loss* (Eq. 8, $\gamma = 2$), AdamW.
- **Section 3: Experimental setup** (PDF p. 4): MSP-Podcast (train subsampled ke rasio imbalance maks `8:1` dari `26:1` -> 49.248 utterance / 1.994 penutur / 78 jam; balanced dev set 2.608 utterance / 473 penutur / 5 jam; original test set; transkrip via `Whisper large-v3`).
- **Section 4: Results and dicussion** (PDF p. 4-5; ejaan asli "dicussion"): `4.1 Multimodal approach` (Table 1), `4.2 Comparative pooling analysis` (Table 2), `4.3 Localization of emotional cues` (Figures 3-5: heatmap sampel sadness, CDF bobot attention `15% -> 80%`, korelasi attention vs energi $\rho = 0.20 \pm 0.13$, Bayesian likelihood ratio fonem).
- **Section 5: Conclusions** (PDF p. 5): Klaim efisiensi arsitektur multimodal `< 1B parameters` tanpa angka runtime terukur.
- **Section 6-7: Acknowledgements & References** (PDF p. 6): Komputasi di CEA-List FactoryIA supercomputer; 32 referensi.

## Tables & Figures Relevant to Thesis

- **Figure 1 & Figure 2** (PDF p. 3): Arsitektur multimodal (`Custom Pooler` pasca-encoder) dan distribusi panjang frame audio vs token teks.
- **Equations (1)-(8)** (PDF p. 3-4): Formulasi *masked pooling* ($M_{b,t} \in \{0,1\}$), *masked MQMHA* ($\tilde{e}_{b,t} = -\infty$ untuk padding pada Eq. 5), dan *class-weighted focal loss* (Eq. 8).
- **Table 1 & Table 2** (PDF p. 4-5): Macro F1 multimodal vs unimodal dan perbandingan 9 strategi pooling pada dev/test set MSP-Podcast.
- **Figure 3, Figure 4 & Figure 5** (PDF p. 5): Heatmap attention pada sampel sadness (`5244_0119`), kurva distribusi kumulatif bobot attention (`15%` frame = `80%` bobot), dan Bayesian likelihood ratios fonem.
