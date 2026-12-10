# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY-NC 4.0 via QUT ePrints `213410`, acceptedVersion)

## Total PDF Pages

21 (PDF p. 1 = sampul QUT ePrints; PDF pp. 2-21 = halaman manuskrip 1-20)

## Abstract (verified summary or excerpt)

Survei ini meninjau teknik *deep representation learning* untuk SER dibandingkan rekayasa fitur buatan tangan (*handcrafted features*), mencakup arsitektur dasar (DNN, CNN, RNN, AE, VAE, GAN), korpus dan metrik evaluasi (UAR/CCC), taksonomi lima paradigma pelatihan (*supervised*, *unsupervised*, *semi-supervised*, *representation transfer learning* termasuk *domain adaptation*, *multi-task*, dan *self-supervised learning*, serta *deep reinforcement learning*), tantangan ketidakseimbangan label, variasi korpus/bahasa, entanglement atribut bicara, privasi, dan arah riset ke Transformer serta SSL (PDF pp. 2-16).

## Structure & Key Sections (with 1-based PDF pages)

- QUT ePrints Cover Page (PDF p. 1): sitasi resmi `IEEE Trans. Affective Computing, 14(2), pp. 1634-1654`, DOI, dan lisensi CC BY-NC 4.0.
- Title, Abstract & Section 1 Introduction (PDF pp. 2-3): sinyal linguistik vs paralinguistik, keterbatasan fitur buatan tangan, perbandingan terhadap survei lama (Table 1, PDF p. 3).
- Section 2 Background and Concepts (PDF pp. 3-6): `2.1` Representation Learning vs Feature Engineering (MFCC, LogMel, GeMAPS/eGeMAPS, Table 2), `2.2` Shallow vs Deep Representation, `2.3` Model DL (DNN, CNN, RNN/LSTM/GRU, AE/SAE/DAE, DBN/GAN/VAE, Table 3), `2.4` Emotional Corpus (*simulated/elicited/natural*, categorical vs dimensional), `2.5` Evaluation Metrics (`UA`/`UAR` sejak Interspeech 2009 dan `CCC`/`MSE`).
- Section 3 Deep Representation Learning in SER (PDF pp. 6-12):
  - `3.1` Supervised Representation Learning (PDF pp. 6-7, termasuk *attention mechanisms* & affect-salient components).
  - `3.2` Unsupervised Representation Learning (PDF pp. 7-9, Table 5 ringkasan studi).
  - `3.3` Semi-supervised Representation Learning (PDF pp. 9-10).
  - `3.4` Representation Transfer Learning (PDF pp. 10-12): Domain Adaptation (`3.4.1`), Multi-Task (`3.4.2`), dan **Self-Supervised Representation Learning (`3.4.3`)**.
  - `3.5` DRL for Representation Learning (PDF p. 12).
- Section 4 Challenges of Deep Representation Learning in SER (PDF pp. 12-14): `4.1` Training Complexity & entanglement atribut bicara, `4.2` Lack of Emotional Speech Data & *"outer emotion vs inner emotion"*, `4.3` Corpus and Lingual Variance, `4.4` Privacy and Robustness (edge computation & adversarial attacks).
- Section 5 Discussion and Future Directions & Section 6 Conclusions (PDF pp. 14-16): Table 6-7, pergeseran dari BPTT RNN ke Transformer self-attention (`5.2`), serta kesimpulan.
- References (PDF pp. 16-21): 239 referensi.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 2): alur konseptual sistem SER berbasis *deep representation learning*.
- Table 2 (PDF p. 4) & Table 3 (PDF p. 4): perbandingan *feature engineering* vs *representation learning*, serta karakteristik model DL.
- Table 4 (PDF p. 7): ringkasan 8 korpus SER standar (`EMODB`, `MSP-IMPROV`, `MSP-Podcast`, `SEMAINE`, `IEMOCAP`, `EMOVO`, `RECOLA`, `CMU-MOSEI`).
- Table 5 (PDF p. 8): kompilasi studi representasi DL beserta korpus, input, model, dan metrik (`UAR`, `UA`, `WA`, `CCC`, `AAC`, `F1`), termasuk `Siriwardhana et al. (2020)` pada `wav2vec`.
- Table 6 (PDF p. 14) & Table 7 (PDF p. 15): sintesis tantangan-solusi-gap dan perbandingan 4 paradigma pelatihan representasi.
