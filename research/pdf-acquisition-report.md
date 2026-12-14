# Laporan Akuisisi PDF, Lisensi, & Cakupan Korpus (Phase 2)

Pembaruan: **2026-12-10** (incremental P0 intake: `+3` PDF P0 lokal `ID 47` MSMF-MIL, `ID 48` Gil-Pita ATS, `ID 49` Zhang Two-Stage MIL -> total `49` PDF fisik, `14/14` P0 `COMPLETE`; manifest akses eksplisit di `research/corpus-access.json`). Dokumen ini mencatat hasil akuisisi PDF, verifikasi integritas berkas (`%PDF-`, parsing `pypdf`, jumlah halaman, lapisan teks, SHA-256), audit lisensi dan cakupan redistribusi (`PUBLIC_ALLOWED` [lama: `PUBLIC_CC`] vs `LOCAL_ONLY`), status P0, cakupan kategori `G1`–`G8`, serta catatan audit awal checkpoint `Emotion2Vec+ Large` dan akses dataset.

> **Pemisahan Status & Peringatan Hak Redistribusi:**
> - Seluruh 49 PDF di bawah berstatus fisik terverifikasi (`34` `PDF_ACQUIRED` / `PUBLIC_ALLOWED`, `15` `PDF_LOCAL_ONLY` / `LOCAL_ONLY`). Status `VERIFIED` pada evidence hanya diberikan setelah telaah full-text per halaman fisik 1-based dan verifikasi kutipan verbatim dual-engine.
> - Berkas `LOCAL_ONLY` (`33`–`36`, `39`–`49`) tidak memiliki lisensi redistribusi Creative Commons (copyright Elsevier/ISCA/Springer/IEEE/PMC NIHMS/arXiv non-exclusive). Gunakan hanya di workspace lokal/privat; **jangan di-push ke GitHub publik atau GitHub Pages**.
> - Satu berkas unduhan manual yang tidak cocok (`Emofilt: the Simulation of Emotional Speech by Prosody-Transformation.pdf`, Burkhardt 2005 *Emofilt*, bukan *Emo-DB*) telah dikarantina keluar dari `articles/proposal/`; berkas Emo-DB asli kini tersedia legal pada **`ID 45`**.

## 1. Ringkasan Statistik Akuisisi

| Metrik | Nilai Aktual | Keterangan |
| :--- | :---: | :--- |
| Total input kandidat mentah (gabungan 4 sumber + discovery) | `91` | 10 seed repo + 18 tabel 1 + 30 tabel 2 Consensus High + 12 P2 Audio-LLM + 21 tambahan terarah G1-G8/citation chasing |
| Duplikat lintas daftar yang digabung | `15` | 10 tumpang tindih seed repo vs tabel 1; 5 tumpang tindih tabel 1 vs tabel 2 |
| Total kandidat unik terdeduplikasi (`L01`–`L76`) | `76` | Seluruhnya diverifikasi metadata lewat Crossref/OpenAlex/penerbit/arXiv |
| **Total PDF fisik valid di `articles/proposal/` (`01`–`49`)** | **`49`** | `29` Utama, `20` Pendukung; 100% ber-*text-layer*, `0` duplikat SHA-256 |
| - **`PDF_ACQUIRED` (`PUBLIC_ALLOWED`, aman redistribusi publik)** | `34` | `01`–`32`, `37` (`L33` HAL CC BY 4.0), `38` (`L15` IOS Press CC BY-NC 4.0) |
| - **`PDF_LOCAL_ONLY` (`LOCAL_ONLY`, non-CC khusus lokal)** | `15` | `33`–`36` (`L35, L02, L03, L37`), `39`–`43` (`L25, L73, L21, L26, L75`), `44`–`46` (`L13, L71, L72`), `47`–`49` (`L07, L28, L43`) |
| **`PENDING_RIGHTS` (belum diunduh lokal, non-CC)** | `9` | `L08, L12, L18, L29, L32, L39, L40, L74, L76` |
| **`PENDING_FULLTEXT` (paywalled non-P0, belum tersedia lokal)** | `5` | `L22, L24, L30, L34, L42` (**0** P0 tersisa) |
| **`EXCLUDED` (di luar ruang lingkup)** | `13` | `L44`–`L55` (Audio-LLM/Omni-LLM/AV captioning) + `L20` (SLAM-LLM) |

## 2. Daftar 49 PDF di `articles/proposal/` & Verifikasi Integritas

| ID | Lead | Prio | Kat. | Grup | Penulis (Tahun) | Versi | Scope | Lisensi | Hal. | KB | Text | SHA-256 (16 awal) | Nama Berkas Eksak |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| `01` | `L06` | P0 | Utama | G4 | Zhao et al. (2026) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 21 | 919 | Ya | `022a06d5e0adcbf4` | `01 - Zhao (2026) - Not All Segments Are Needed Lightweight Adaptive Pre-Selection.pdf` |
| `02` | `L01` | P0 | Utama | G2 | Ma et al. (2024) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 14 | 936 | Ya | `5e6f3ad6a10b71b0` | `02 - Ma (2024) - emotion2vec Self-Supervised Pre-Training for Speech Emotion Representation.pdf` |
| `03` | `L11` | P0 | Utama | G3 | Ilse, Tomczak & Welling (2018) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 10 | 2273 | Ya | `ec7645cd55e48d69` | `03 - Ilse (2018) - Attention-based Deep Multiple Instance Learning.pdf` |
| `04` | `L04` | P0 | Utama | G4 | Mustaqeem, Sajjad & Kwon (2020) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 15 | 2087 | Ya | `e3c9cc8def17fe1a` | `04 - Mustaqeem (2020) - Clustering-Based Speech Emotion Recognition.pdf` |
| `05` | `L05` | P0 | Utama | G4 | Lin & Busso (2023) | `publishedVersion` | `PUBLIC_CC` | CC BY-NC-ND 4.0 | 13 | 1227 | Ya | `0387d3b92af88fc7` | `05 - Lin (2023) - Chunk-Level Speech Emotion Recognition.pdf` |
| `06` | `L41` | P0 | Utama | G4 | Xia, Jiang & Sahli (2020) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 13 | 1739 | Ya | `a2acb3baec2df504` | `06 - Xia (2020) - Learning Salient Segments for Speech Emotion Recognition.pdf` |
| `07` | `L23` | P0 | Utama | G8 | Antoniou et al. (2023) | `acceptedVersion` | `PUBLIC_CC` | CC BY 4.0 | 5 | 171 | Ya | `e627785d34773026` | `07 - Antoniou (2023) - Designing and Evaluating SER Systems Reality Check IEMOCAP.pdf` |
| `08` | `L19` | P1 | Utama | G2/G7 | Ma et al. (2024) | `acceptedVersion` | `PUBLIC_CC` | CC BY 4.0 | 6 | 268 | Ya | `6e64320b71296de0` | `08 - Ma (2024) - EmoBox Multilingual Multi-corpus Speech Emotion Recognition.pdf` |
| `09` | `L60` | P1 | Utama | G2/G6 | Wagner et al. (2023) | `submittedVersion` | `PUBLIC_CC` | CC BY-NC-SA 4.0 | 20 | 1833 | Ya | `24c183a619321cf2` | `09 - Wagner (2023) - Dawn of the Transformer Era in Speech Emotion Recognition.pdf` |
| `10` | `L61` | P1 | Pendukung | G2 | Pepino, Riera & Ferrer (2021) | `submittedVersion` | `PUBLIC_CC` | CC BY 4.0 | 5 | 337 | Ya | `18cae92c1d943299` | `10 - Pepino (2021) - Emotion Recognition from Speech Using Wav2vec 2.0 Embeddings.pdf` |
| `11` | `L64` | P1 | Utama | G4/G1 | Martinez-Lucas, Lin & Busso (2024) | `publishedVersion` | `PUBLIC_CC` | CC BY-NC-ND 4.0 | 15 | 1788 | Ya | `3af64fef2a10fdf8` | `11 - Martinez-Lucas (2024) - Analyzing Continuous-Time and Sentence-Level Annotations SER.pdf` |
| `12` | `L27` | P1 | Utama | G5 | Eyben et al. (2016) | `publishedVersion` | `PUBLIC_CC` | CC BY 3.0 | 13 | 490 | Ya | `9facd6fd7c2d24c2` | `12 - Eyben (2016) - The Geneva Minimalistic Acoustic Parameter Set GeMAPS.pdf` |
| `13` | `L14` | P1 | Utama | G6 | Azeemi, Qazi & Raza (2025) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 20 | 8291 | Ya | `f8516cd6e48c304f` | `13 - Azeemi (2025) - A Survey on Data Selection for Efficient Speech Processing.pdf` |
| `14` | `L65` | P1 | Utama | G4/G6 | Wang et al. (2026) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 15 | 845 | Ya | `64c2a8ece4f315dc` | `14 - Wang (2026) - MelTrim Coarse-to-Fine Data Pruning for Speech Classification.pdf` |
| `15` | `L16` | P1 | Pendukung | G6 | Lin et al. (2025) | `submittedVersion` | `PUBLIC_CC` | CC BY 4.0 | 6 | 1231 | Ya | `dd02e209b91f8cec` | `15 - Lin (2025) - SpeechPrune Context-Aware Token Pruning.pdf` |
| `16` | `L17` | P1 | Utama | G6 | Someki et al. (2025) | `submittedVersion` | `PUBLIC_CC` | CC BY 4.0 | 5 | 2803 | Ya | `4c553a39f2fdbf82` | `16 - Someki (2025) - Context-Driven Dynamic Pruning for Large Speech Foundation Models.pdf` |
| `17` | `L68` | P1 | Pendukung | G6 | Shinde, Jain & Sharma (2024) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 12 | 4268 | Ya | `445789843a3f88c2` | `17 - Shinde (2024) - Lightweight Neural Networks for SER Layer-wise Adaptive Quantization.pdf` |
| `18` | `L66` | P1 | Pendukung | G6 | Bertero et al. (2016) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 6 | 314 | Ya | `2339f3a1bc175142` | `18 - Bertero (2016) - Real-Time Speech Emotion and Sentiment Recognition.pdf` |
| `19` | `L67` | P1 | Pendukung | G6 | Lech et al. (2020) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 14 | 1524 | Ya | `7de53073dbff45ae` | `19 - Lech (2020) - Real-Time Speech Emotion Recognition Pre-trained Image Network.pdf` |
| `20` | `L31` | P1 | Utama | G8 | Jain & Wallace (2019) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 14 | 1177 | Ya | `3750735a8bfd5f7d` | `20 - Jain (2019) - Attention is not Explanation.pdf` |
| `21` | `L36` | P1 | Utama | G8 | Liu et al. (2022) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 18 | 1949 | Ya | `a55e2d705583bd41` | `21 - Liu (2022) - Rethinking Attention-Model Explainability Faithfulness Violation Test.pdf` |
| `22` | `L69` | P1 | Utama | G8 | Dror et al. (2018) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 10 | 233 | Ya | `e3b6e07cf7e40444` | `22 - Dror (2018) - The Hitchhikers Guide to Testing Statistical Significance in NLP.pdf` |
| `23` | `L70` | P1 | Pendukung | G8 | Berg-Kirkpatrick, Burkett & Klein (2012) | `publishedVersion` | `PUBLIC_CC` | CC BY-NC-SA 3.0 | 11 | 1041 | Ya | `19b5c26e57288571` | `23 - Berg-Kirkpatrick (2012) - An Empirical Investigation of Statistical Significance in NLP.pdf` |
| `24` | `L56` | P1 | Pendukung | G1 | Wani et al. (2021) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 20 | 5502 | Ya | `a2b9f7bdf4aa7e8d` | `24 - Wani (2021) - A Comprehensive Review of Speech Emotion Recognition Systems.pdf` |
| `25` | `L57` | P1 | Pendukung | G1/G5/G7 | Dar & Delhibabu (2024) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 31 | 5100 | Ya | `c644d027b778245c` | `25 - Dar (2024) - Speech Databases Speech Features and Classifiers in SER Review.pdf` |
| `26` | `L58` | P1 | Pendukung | G1/G2 | Latif et al. (2023) | `acceptedVersion` | `PUBLIC_CC` | CC BY-NC 4.0 | 21 | 9513 | Ya | `fb4f5350bb725816` | `26 - Latif (2023) - Survey of Deep Representation Learning for SER.pdf` |
| `27` | `L59` | P1 | Pendukung | G1 | Khalil et al. (2019) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 19 | 6251 | Ya | `9f1b5d67c0e16e27` | `27 - Khalil (2019) - Speech Emotion Recognition Using Deep Learning Techniques Review.pdf` |
| `28` | `L62` | P1 | Pendukung | G3 | Fatima, Ali & Kim (2023) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 25 | 5570 | Ya | `25518c3bcdfdec05` | `28 - Fatima (2023) - A Comprehensive Review on Multiple Instance Learning.pdf` |
| `29` | `L63` | P1 | Pendukung | G3 | Jalil & Zafra (2025) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 41 | 4735 | Ya | `4acc295a27d703a8` | `29 - Jalil (2025) - Deep Learning in Multiple Instance Learning.pdf` |
| `30` | `L38` | P2 | Pendukung | G5 | Stefanowska & Zielinski (2024) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 16 | 1451 | Ya | `1ffc825d3a3c9e82` | `30 - Stefanowska (2024) - SER Multi-Time-Scale Approach Feature Aggregation.pdf` |
| `31` | `L09` | P2 | Pendukung | G7 | Santoso, Budianto & Dutono (2026) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 13 | 1149 | Ya | `298d39c7694c64cc` | `31 - Santoso (2026) - Development of a Speech Emotion Recognition Dataset for Indonesian.pdf` |
| `32` | `L10` | P2 | Pendukung | G5/G7 | Septiyanto, Susanto & Sugianti (2025) | `publishedVersion` | `PUBLIC_CC` | CC BY 4.0 | 8 | 644 | Ya | `01a0e74462f3b40b` | `32 - Septiyanto (2025) - Improving Indonesian Speech Emotion Classification MFCC BiLSTM.pdf` |
| `33` | `L35` | P0 | Utama | G3 | Li et al. (2027) | `publishedVersion` | `LOCAL_ONLY` | Elsevier Copyright (Local-Only; tidak untuk redistribusi publik) | 11 | 2791 | Ya | `f43d8f93aa20e9a5` | `33 - Li (2027) - SEAEI-MIL Sub-Emotion Aggregation and Emotion Interaction.pdf` |
| `34` | `L02` | P0 | Utama | G3 | Mao, Ching & Lee (2019) | `publishedVersion` | `LOCAL_ONLY` | ISCA Copyright (Local-Only; free-to-read non-CC) | 5 | 1062 | Ya | `4e1f0bfc05e7c8d7` | `34 - Mao (2019) - Deep Learning of Segment-Level Feature Representation with MIL.pdf` |
| `35` | `L03` | P0 | Utama | G3 | Mao et al. (2020) | `submittedVersion` | `LOCAL_ONLY` | ISCA Copyright / arXiv nonexclusive-distrib/1.0 (Local-Only) | 5 | 828 | Ya | `5572218644fd648d` | `35 - Mao (2020) - Advancing MIL with Attention Modeling for Categorical SER.pdf` |
| `36` | `L37` | P0 | Utama | G3/G4 | Mao, Ching & Lee (2022) | `submittedVersion` | `LOCAL_ONLY` | arXiv nonexclusive-distrib/1.0 (Local-Only) | 12 | 772 | Ya | `91dc502cd3e3d7ff` | `36 - Mao (2022) - Enhancing Segment-Based SER by Iterative Self-Learning.pdf` |
| `37` | `L33` | P1 | Utama | G8 | Leygue et al. (2025) | `acceptedVersion` | `PUBLIC_CC` | CC BY 4.0 | 6 | 407 | Ya | `6f622a730ffc9cda` | `37 - Leygue (2025) - Explainable SER Through Attentive Pooling.pdf` |
| `38` | `L15` | P1 | Pendukung | G6 | Lee & Lee (2025) | `publishedVersion` | `PUBLIC_CC` | CC BY-NC 4.0 | 8 | 2360 | Ya | `4a261bcd7e6268ea` | `38 - Lee (2025) - Token Pruning in Audio Transformers.pdf` |
| `39` | `L25` | P1 | Utama | G7 | Cao et al. (2014) | `acceptedVersion` | `LOCAL_ONLY` | IEEE Copyright / PMC NIH Author Manuscript (Local-Only) | 41 | 1806 | Ya | `e6585effdf545f93` | `39 - Cao (2014) - CREMA-D Crowd-Sourced Emotional Multimodal Actors Dataset.pdf` |
| `40` | `L73` | P1 | Utama | G7 | Schuller, Steidl & Batliner (2009) | `publishedVersion` | `LOCAL_ONLY` | ISCA Copyright (Local-Only; free-to-read non-CC) | 4 | 294 | Ya | `452f9411098d4bfd` | `40 - Schuller (2009) - The INTERSPEECH 2009 Emotion Challenge.pdf` |
| `41` | `L21` | P1 | Pendukung | G6 | Aftab et al. (2022) | `submittedVersion` | `LOCAL_ONLY` | arXiv nonexclusive-distrib/1.0 (Local-Only) | 5 | 695 | Ya | `2d123ee1adf4df34` | `41 - Aftab (2022) - LIGHT-SERNET Lightweight FCNN for Speech Emotion Recognition.pdf` |
| `42` | `L26` | P1 | Pendukung | G2/G6 | Chen et al. (2024) | `submittedVersion` | `LOCAL_ONLY` | arXiv nonexclusive-distrib/1.0 (Local-Only) | 14 | 3460 | Ya | `a53f8137120497b6` | `42 - Chen (2024) - Vesper Compact and Effective Pretrained Model for SER.pdf` |
| `43` | `L75` | P1 | Pendukung | G6 | Chang, Yang & Lee (2022) | `submittedVersion` | `LOCAL_ONLY` | arXiv nonexclusive-distrib/1.0 (Local-Only) | 5 | 503 | Ya | `42975b9b7e4b8941` | `43 - Chang (2022) - DistilHuBERT Layer-Wise Distillation of Hidden-Unit BERT.pdf` |
| `44` | `L13` | P1 | Utama | G7 | Busso et al. (2008) | `acceptedVersion` | `LOCAL_ONLY` | Springer Copyright / USC SAIL Author Manuscript Oct 2007 (Local-Only) | 30 | 1502 | Ya | `960d9282b4ef98c2` | `44 - Busso (2008) - IEMOCAP Interactive Emotional Dyadic Motion Capture Database.pdf` |
| `45` | `L71` | P1 | Utama | G7 | Burkhardt et al. (2005) | `publishedVersion` | `LOCAL_ONLY` | ISCA Copyright (Local-Only; free-to-read non-CC) | 4 | 215 | Ya | `6c6f797d23fca09f` | `45 - Burkhardt (2005) - A Database of German Emotional Speech Emo-DB.pdf` |
| `46` | `L72` | P1 | Pendukung | G7 | Busso et al. (2017) | `acceptedVersion` | `LOCAL_ONLY` | IEEE Copyright / UT Dallas MSP Lab Author Manuscript Sep 2015 (Local-Only) | 16 | 4673 | Ya | `d227afc4836f5170` | `46 - Busso (2017) - MSP-IMPROV An Acted Corpus of Dyadic Interactions.pdf` |
| `47` | `L07` | P0 | Utama | G3/G4 | Li et al. (2025) | `publishedVersion` | `LOCAL_ONLY` | IEEE Copyright (Local-Only; tidak untuk redistribusi publik) | 12 | 3564 | Ya | `051dfb7d670a09cb` | `47 - Li (2025) - MSMF-MIL Multi-Scale Mixed Feature-Based MIL for SER.pdf` |
| `48` | `L28` | P0 | Utama | G4/G6 | Gil-Pita et al. (2025) | `publishedVersion` | `LOCAL_ONLY` | IEEE Copyright (Local-Only; tidak untuk redistribusi publik) | 6 | 935 | Ya | `01f1ecd1bbf682a3` | `48 - Gil-Pita (2025) - SER Using Transfer Learning and Adaptive Timeframe Segmentation.pdf` |
| `49` | `L43` | P0 | Utama | G3/G4 | Zhang et al. (2026) | `publishedVersion` | `LOCAL_ONLY` | Elsevier Copyright (Local-Only; tidak untuk redistribusi publik) | 13 | 1532 | Ya | `7c6f0def88b62901` | `49 - Zhang (2026) - Two-Stage MIL Networks with Attention-Based Hybrid Aggregation for SER.pdf` |

### Tabel SHA-256 Lengkap & Sumber PDF

| ID | Lead | Scope | SHA-256 Lengkap | Sumber / URL PDF |
| :---: | :---: | :---: | :--- | :--- |
| `01` | `L06` | `PUBLIC_CC` | `022a06d5e0adcbf410b9a619f480f5e3a2dd76cebfd12060c15462db171ebf23` | https://mdpi-res.com/d_attachment/electronics/electronics-15-02608/article_deploy/electronics-15-02608.pdf?version=1781272289 |
| `02` | `L01` | `PUBLIC_CC` | `5e6f3ad6a10b71b08150ee1ba2a6f6473e23b223263f59afa84794c43aadecac` | https://aclanthology.org/2024.findings-acl.931.pdf |
| `03` | `L11` | `PUBLIC_CC` | `ec7645cd55e48d692817f0f6994648b4bd2c4e8b9a76b159cd06779541177e4a` | https://proceedings.mlr.press/v80/ilse18a/ilse18a.pdf |
| `04` | `L04` | `PUBLIC_CC` | `e3c9cc8def17fe1a8d943f966624bbb939b7695605574230d1c61de13547b8f5` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=9078789 |
| `05` | `L05` | `PUBLIC_CC` | `0387d3b92af88fc74228b6a87ad4ce2cea42aca21b73cef333051be702bbe153` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=9442335 |
| `06` | `L41` | `PUBLIC_CC` | `a2acb3baec2df504ec91534d413fa191485b454b64eceb7492c52ad34784a52c` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=9160979 |
| `07` | `L23` | `PUBLIC_CC` | `e627785d34773026feb2c93df2769ce4a1251bc9c81eb20c4b17b5945e17ef6f` | https://zenodo.org/api/records/8367342/files/AntoniouKatsamanisEtAl_IEMOCAPS_SER_icassp2023.pdf/content |
| `08` | `L19` | `PUBLIC_CC` | `6e64320b71296de0a8cb6ca8dbf4f8b4edaf4e14da1d6d17a928d2282f8084b1` | https://eprints.whiterose.ac.uk/id/eprint/222971/1/INTERSPEECH2024_EmoBox-2.pdf |
| `09` | `L60` | `PUBLIC_CC` | `24c183a619321cf2ab4e519651cb54008134c2b358d2353421219bfa63a55b15` | https://arxiv.org/pdf/2203.07378 |
| `10` | `L61` | `PUBLIC_CC` | `18cae92c1d94329990ec906bfbca84466b973461914a79dd51614903c868b55c` | https://arxiv.org/pdf/2104.03502 |
| `11` | `L64` | `PUBLIC_CC` | `3af64fef2a10fdf8dda4ba7e2c10fff94a48440668134e8d07107704594af3c7` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=10457571 |
| `12` | `L27` | `PUBLIC_CC` | `9facd6fd7c2d24c2990413e9405bd8567e581972832a82a25e2bb5de44d50280` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=7160715 |
| `13` | `L14` | `PUBLIC_CC` | `f8516cd6e48c304f15b3a2787fb65a3e7b9ab4fe8c29dc93950f222ac6fd3b36` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=11048490 |
| `14` | `L65` | `PUBLIC_CC` | `64c2a8ece4f315dcb1489c4db3bc88a0e0b02be5a7f684a03ed9aa832c041346` | https://aclanthology.org/2026.findings-acl.672.pdf |
| `15` | `L16` | `PUBLIC_CC` | `dd02e209b91f8cec3dfdfe6ac430b32329c86490d1077dd5fc2001de535db7f4` | https://arxiv.org/pdf/2412.12009 |
| `16` | `L17` | `PUBLIC_CC` | `4c553a39f2fdbf8230b1e22083cdccf693c15b1ef89d76f7a90bcf807ce1dbbd` | https://arxiv.org/pdf/2505.18860 |
| `17` | `L68` | `PUBLIC_CC` | `445789843a3f88c2a14ac3533a8188f76ef5477f6f88c967fd3e25e439cc98ae` | https://raw.githubusercontent.com/mlresearch/v262/main/assets/shinde24a/shinde24a.pdf |
| `18` | `L66` | `PUBLIC_CC` | `2339f3a1bc17514211f36759cdde07f5cab8551f2faa0a5c796e26f5262626b2` | https://aclanthology.org/D16-1110.pdf |
| `19` | `L67` | `PUBLIC_CC` | `7de53073dbff45aed16d473b1245179b8d6bd85fc09a268291b53780425f8dfa` | https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2020.00014/pdf |
| `20` | `L31` | `PUBLIC_CC` | `3750735a8bfd5f7d960a7cdb1bbdf6e16ac34cf0d449cf5c4bc45e3c3549e607` | https://aclanthology.org/N19-1357.pdf |
| `21` | `L36` | `PUBLIC_CC` | `a55e2d705583bd418aa7a7b36460839a9f21c3c484f8024ddb772cedcbac3da1` | https://proceedings.mlr.press/v162/liu22i/liu22i.pdf |
| `22` | `L69` | `PUBLIC_CC` | `e3b6e07cf7e404443e4b516db9b2a72c5d24a38285a9a6691ed2e3b01b02235b` | https://aclanthology.org/P18-1128.pdf |
| `23` | `L70` | `PUBLIC_CC` | `19b5c26e5728857156f2416a43c6e9d10354fe9dde702b69cd65c38756222aee` | https://aclanthology.org/D12-1091.pdf |
| `24` | `L56` | `PUBLIC_CC` | `a2b9f7bdf4aa7e8da22b3835aaada6384d973b688cf19bc04fb812cb2bbcb292` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=9383000 |
| `25` | `L57` | `PUBLIC_CC` | `c644d027b778245cefd9d18671c656a103d1cd522d1fd50e6661809749acf4ef` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=10711189 |
| `26` | `L58` | `PUBLIC_CC` | `fb4f5350bb725816bc5c349f423bef0d8b4843b0fe6b8027505ec9e2f0fe3410` | https://eprints.qut.edu.au/213410/1/Emotional_Representations_Review_minor_revision_2_3.pdf |
| `27` | `L59` | `PUBLIC_CC` | `9f1b5d67c0e16e273f13a9c3e36cb53223ef93112fa1da534a9e84e62d183029` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=8805181 |
| `28` | `L62` | `PUBLIC_CC` | `25518c3bcdfdec05f9d41bc9febd6ea3357fa4e1d4abe924375352d2cdf6a2a2` | https://mdpi-res.com/d_attachment/electronics/electronics-12-04323/article_deploy/electronics-12-04323.pdf?version=1697625473 |
| `29` | `L63` | `PUBLIC_CC` | `4acc295a27d703a8d67a0f90ac92400a566e37f2122729bcada267c335ff9738` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=11216152 |
| `30` | `L38` | `PUBLIC_CC` | `1ffc825d3a3c9e8232f3d20ed6558e5d9e05aae5c2b9e5a648e5348654b58ae0` | https://journals.pan.pl/Content/131532/aoa.2024.148784.pdf |
| `31` | `L09` | `PUBLIC_CC` | `298d39c7694c64cc0a2cdd89dc3a58b60302a41819451385c9ef8e4ea4105702` | https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber=11343801 |
| `32` | `L10` | `PUBLIC_CC` | `01a0e74462f3b40b70eba504268aab6edfca3cbcd9a74e5a8c86360e9352337a` | https://ejournal.unkhair.ac.id/index.php/jiko/article/download/10820/6267 |
| `33` | `L35` | `LOCAL_ONLY` | `f43d8f93aa20e9a5ca561f010bb867d44f346343bd87c5687e905a43b09c28a8` | User-supplied local VoR (Elsevier Copyright) |
| `34` | `L02` | `LOCAL_ONLY` | `4e1f0bfc05e7c8d7b11541dd0a38ae0df9ee8e9f517210fb3af2890b28e3ee44` | https://www.isca-archive.org/interspeech_2019/mao19_interspeech.pdf |
| `35` | `L03` | `LOCAL_ONLY` | `5572218644fd648ddbab3fe19dfa3a20097b81cc280606aab20d50818d6f6c2c` | https://arxiv.org/pdf/2008.06667 |
| `36` | `L37` | `LOCAL_ONLY` | `91dc502cd3e3d7ffb361060831cc191359dd156310bae387da32841104fe42f2` | https://arxiv.org/pdf/2103.16456 |
| `37` | `L33` | `PUBLIC_CC` | `6f622a730ffc9cdaf81820ee8670d6c1341db84bf054d5ba2b432740d670e5f8` | https://cea.hal.science/cea-05109144v3/document |
| `38` | `L15` | `PUBLIC_CC` | `4a261bcd7e6268ea1ef64ef966cd8f6ceaea5e1317e5592d8ad138d0c9ca7373` | https://ebooks.iospress.nl/doi/10.3233/FAIA251136 |
| `39` | `L25` | `LOCAL_ONLY` | `e6585effdf545f93d31114d70ad4830b7a0fb86d62e4e36bdca2ea376eb4377d` | https://pmc.ncbi.nlm.nih.gov/articles/PMC4313618/ |
| `40` | `L73` | `LOCAL_ONLY` | `452f9411098d4bfda025f59d2e237d274dc4eddb6e34c9e68e53c54f8b73e9f1` | https://www.isca-archive.org/interspeech_2009/schuller09_interspeech.pdf |
| `41` | `L21` | `LOCAL_ONLY` | `2d123ee1adf4df34259873d749a865b72e979198a60c91bed4e5aef3412eafa8` | https://arxiv.org/pdf/2110.03435 |
| `42` | `L26` | `LOCAL_ONLY` | `a53f8137120497b617f3b8b7468992c2281b64937d2921a018826eda4952f7b2` | https://arxiv.org/pdf/2307.10757 |
| `43` | `L75` | `LOCAL_ONLY` | `42975b9b7e4b8941e06ac7aeb0f687849a67b60c2ec260dc5291c55ac333e74b` | https://arxiv.org/pdf/2110.01900 |
| `44` | `L13` | `LOCAL_ONLY` | `960d9282b4ef98c29e474fa0a9757ce2a6d896fbfd94a0f36f92c285f03fe0b3` | https://sail.usc.edu/publications/files/BussoLRE2008.pdf |
| `45` | `L71` | `LOCAL_ONLY` | `6c6f797d23fca09fe4fb385548891309b2cdfb2708663b378847532c909fe3da` | https://www.isca-archive.org/interspeech_2005/burkhardt05b_interspeech.pdf |
| `46` | `L72` | `LOCAL_ONLY` | `d227afc4836f5170f4dd7aa3a0b9fce1ff0954721aeec514cfe7aef62ce6f123` | https://lab-msp.com/MSP/publications/Busso_2017.pdf |
| `47` | `L07` | `LOCAL_ONLY` | `051dfb7d670a09cb839210d6dab1de6b82aaab68c445d579f3258e9733743796` | User-supplied local VoR (IEEE Copyright, DOI 10.1109/TCE.2025.3596056) |
| `48` | `L28` | `LOCAL_ONLY` | `01f1ecd1bbf682a3964c2306efbf9931aa70692e17a3432a2dad2f9979742ef3` | User-supplied local VoR (IEEE Copyright, DOI 10.1109/ICSPCC66825.2025.11194503) |
| `49` | `L43` | `LOCAL_ONLY` | `7c6f0def88b62901f012ce591b493ad1018d311e9080b8328c7e5185fb0dc383` | User-supplied local VoR (Elsevier Copyright, DOI 10.1016/j.csl.2026.101946) |

## 3. Audit Status Seluruh 14 Kandidat P0 (14/14 Tersedia Lokal & COMPLETE)

| Lead | ID PDF | Kandidat P0 | Status | Scope / Lisensi | Catatan / Blocker |
| :---: | :---: | :--- | :---: | :--- | :--- |
| `L06` | `01` | Zhao et al. (2026) - Lightweight Adaptive Pre-Selection (MDPI Electronics) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY 4.0, VoR) | Siap ditelaah pertama pada Phase 3 |
| `L01` | `02` | Ma et al. (2024) - emotion2vec (Findings of ACL 2024) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY 4.0, VoR) | Siap ditelaah; pisahkan dari dokumentasi `Emotion2Vec+ Large` |
| `L11` | `03` | Ilse, Tomczak & Welling (2018) - Attention-based Deep MIL (ICML/PMLR v80) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY 4.0, VoR) | Fondasi matematis attention MIL |
| `L04` | `04` | Mustaqeem, Sajjad & Kwon (2020) - Clustering-Based SER (IEEE Access) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY 4.0, VoR) | Audit clustering pra-CNN & bukti runtime |
| `L05` | `05` | Lin & Busso (2023; online 2021) - Chunk-Level SER (IEEE TAFFC) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY-NC-ND 4.0, VoR) | Kerangka chunk-level SER |
| `L41` | `06` | Xia, Jiang & Sahli (2020) - Learning Salient Segments ATP (IEEE Access) | `PDF_ACQUIRED` | `PUBLIC_CC` (CC BY 4.0, VoR) | Audit posisi attentive temporal pooling pasca-encoder |
| `L23` | `07` | Antoniou et al. (2023) - Reality Check Case Study with IEMOCAP (ICASSP) | `PDF_ACQUIRED` | `PUBLIC_CC` (Zenodo CC BY 4.0) | Validasi speaker-independent & leakage IEMOCAP |
| `L35` | `33` | Li et al. (2027; online 2026) - SEAEI-MIL (Elsevier Speech Communication) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (Elsevier VoR, 11 hal.) | Siap ditelaah lokal; **jangan publish PDF ke repo publik** |
| `L02` | `34` | Mao, Ching & Lee (2019) - Segment-Level MIL (Interspeech 2019) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (ISCA VoR, 5 hal.) | Siap ditelaah lokal; non-CC |
| `L03` | `35` | Mao et al. (2020) - MIL with Attention Modeling (Interspeech 2020) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (ISCA/arXiv, 5 hal.) | Siap ditelaah lokal; non-CC |
| `L37` | `36` | Mao, Ching & Lee (2022; preprint 2021) - Iterative Self-Learning (IEEE/ACM TASLP) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (arXiv:2103.16456, 12 hal.) | Judul preprint: *Deep Self-Learning*; siap ditelaah lokal |
| `L07` | `47` | Li et al. (2025) - MSMF-MIL (IEEE TCE) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (IEEE VoR, 12 hal.) | Ditelaah full-text (`COMPLETE`); klaim top-K 30% terbantahkan (`0%` hard pruning) |
| `L43` | `49` | Zhang et al. (2026) - Two-Stage MIL Hybrid Aggregation (Elsevier CSL) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (Elsevier VoR, 13 hal.) | Ditelaah full-text (`COMPLETE`); terkonfirmasi 100% pasca-encoder (`0%` skipped compute) |
| `L28` | `48` | Gil-Pita et al. (2025) - Adaptive Timeframe Segmentation (IEEE ICSPCC) | `PDF_LOCAL_ONLY` | `LOCAL_ONLY` (IEEE VoR, 6 hal.) | Ditelaah full-text (`COMPLETE`); rule-based uniform spacing, `-29%` FLOPs teoretis vs 85%-overlap STS |

## 4. Ringkasan Cakupan Kategori `G1`–`G8`

| Grup | Fokus Pencarian | Target Indikatif | PDF Lokal (`01`–`49`) | Pending | Status Cakupan | Catatan |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **G1** | Survei SER, keterbatasan label, variasi temporal & antarpenutur | 4–6 | **5** (`24, 25, 26, 27` + `11`) | 0 | **Memadai** | Lengkap |
| **G2** | `emotion2vec`, SSL audio, dokumentasi checkpoint `Emotion2Vec+ Large` | 4–6 | **6** (`02, 08, 09, 10, 26, 42`) + audit HF | 1 (`L29`) | **Memadai** | Termasuk `Vesper` (`42`) |
| **G3** | MIL klasik, attention MIL, weakly supervised SER, hard/budget-aware MIL | 6–8 | **9** (`03, 28, 29, 33, 34, 35, 36, 47, 49`) | 3 (`L32, L39, L40`) | **Lengkap (seluruh P0 MIL tersedia & COMPLETE)** | Mencakup `MSMF-MIL` (`47`) dan `Zhang 2026` (`49`); nol P0 MIL tersisa |
| **G4** | SER segment selection, adaptive cropping, learned pre-selection, chunking | 6–10 | **10** (`01, 04, 05, 06, 11, 14, 36, 47, 48, 49`) | 2 (`L12, L29`) | **Lengkap (seluruh P0 segment selection COMPLETE)** | Seluruh pembanding terdekat termasuk `47, 48, 49` telah diaudit full-text |
| **G5** | MFCC, prosody/F0, energy, ZCR, eGeMAPS/openSMILE, fitur akustik ringan | 4–6 | **4** (`12, 30, 32` + `25`) | 3 (`L34, L42, L74`) | **Memadai** | `GeMAPS` (`12`) dan survei fitur (`25`) tersedia |
| **G6** | Efisiensi inferensi SER CPU/edge, latency, RTF, pruning/quantization/distillation | 4–7 | **13** (`09, 13`–`19`, `38, 41, 42, 43, 48`) | 4 (`L18, L22, L24, L30`) | **Sangat Memadai** | Mencakup `48` (FLOPs teoretis YAMNet), `38`, `41`, `42`, `43`, kuantisasi (`17`) |
| **G7** | Paper primer IEMOCAP, CREMA-D, Emo-DB, MSP-IMPROV; evaluasi UAR/Macro F1 | 4–6 | **9** (`08, 25, 31, 32, 39, 40, 44, 45, 46`) | 0 | **Lengkap (seluruh paper primer korpus tersedia lokal)** | `IEMOCAP` (`44`), `Emo-DB` (`45`), `MSP-IMPROV` (`46`), `CREMA-D` (`39`), `Interspeech 2009 UAR` (`40`), `EmoBox` (`08`), dan 2 korpus Indonesia (`31, 32`) seluruhnya tersedia lokal |
| **G8** | Speaker/session-independent validation, leakage, paired/clustered stats, faithfulness | 4–6 | **6** (`07, 20, 21, 22, 23, 37`) | 1 (`L08`) | **Sangat Memadai** | Mencakup `Leygue 2025` (`37`, `CC BY 4.0`) |

## 5. Audit Awal Dokumentasi Resmi Checkpoint & Akses Dataset (Terpisah dari Korpus Paper)

Bagian ini merupakan catatan teknis dari dokumentasi resmi (bukan artikel peer-reviewed dan tidak dimasukkan ke `articles/proposal/`). Tidak ada berkas audio benchmark maupun bobot model yang diunduh pada tahap ini.

### 5.1 Checkpoint `Emotion2Vec+ Large` (`emotion2vec/emotion2vec_plus_large`)
- **Sumber resmi diaudit (2026-12-09)**: Hugging Face `https://huggingface.co/emotion2vec/emotion2vec_plus_large` (commit SHA `6c303ba987b86b93193de93e34bb2b077a6bedc4`, terakhir diperbarui `2024-06-24`); mirror ModelScope `iic/emotion2vec_plus_large`; kode asli `https://github.com/ddlBoJack/emotion2vec` dan `FunASR`.
- **Pemisahan dari paper ACL 2024**: Model card resmi membedakan `emotion2vec` (representasi dasar pada paper Ma et al., 2024, ID `02`) dari seri `emotion2vec+` (`seed` 201 jam, `base` ~90M / 4.788 jam, `large` ~300M / 42.526 jam data pseudo-label terfilter dari 160 ribu jam).
- **Spesifikasi teknis dari `README.md`, `config.yaml`, `configuration.json`, `tokens.txt`**:
  - Arsitektur: `data2vec_multi` (`embed_dim: 1024`, `depth: 8`, `prenet_depth: 4`, ALiBi encoder 16 head, ~300M parameter; berkas `model.pt` tersedia di repo HF).
  - Input audio: 16 kHz (`granularity`: `utterance` atau `frame` 50 Hz).
  - Output: 9 kelas pada `tokens.txt` (`angry`, `disgusted`, `fearful`, `happy`, `neutral`, `other`, `sad`, `surprised`, `<unk>`) saat `extract_embedding=False`, atau embedding saat `extract_embedding=True`.
  - Dukungan CPU: widget inferensi resmi memakai `cpu: 8, gpu: 0, memory: 4096` MB (inferensi CPU didukung resmi via PyTorch/FunASR; kebutuhan RAM aktual pada target `2 vCPU / 4 GB RAM` tetap `PENDING` uji pilot).
- **Lisensi model**: `FunASR Model Open Source License Agreement v1.1` (`https://raw.githubusercontent.com/modelscope/FunASR/main/MODEL_LICENSE`) - mengizinkan penggunaan, penyalinan, modifikasi, dan distribusi dengan atribusi dan retensi nama model, disertai klausul tata tertib komunitas (Bagian 4.2).
- **Temuan kritis risiko kontaminasi data**: Model card resmi menyatakan `emotion2vec+ seed` di-*fine-tune* menggunakan data emosi akademik dari **EmoBox** (yang mencakup IEMOCAP, Emo-DB, CREMA-D, dsb.), lalu digunakan secara iteratif untuk menghasilkan pseudo-label bagi `emotion2vec+ base` dan `emotion2vec+ large`. Evaluasi *zero-shot* kepala 9 kelas pada korpus EmoBox berpotensi mengalami **kontaminasi data latih hulu** dan wajib diaudit saat mengunci protokol classifier/dataset.

### 5.2 Audit Awal Akses & Lisensi Dataset Kandidat (Belum Diunduh)
| Dataset | Status Akses | Lisensi / Ketentuan Resmi | Catatan Risiko & Tindak Lanjut |
| :--- | :--- | :--- | :--- |
| **IEMOCAP** | Terbatas (formulir rilis USC SAIL) | Non-komersial riset internal; dilarang redistribusi | Ajukan rilis resmi akademik melalui `sail.usc.edu/iemocap/`; cek overlap dengan EmoBox |
| **CREMA-D** | Terbuka (GitHub/HF/repositori resmi) | ODbL v1.0 (wajib atribusi) | Dapat diunduh legal untuk audit durasi & jumlah chunk pada tahap data audit |
| **Emo-DB** | Terbuka (TU Berlin / Zenodo / audb) | CC0 1.0 / CC BY 4.0 (distribusi modern) | Umumnya berdurasi pendek; perlu audit proporsi bag 1-instance |
| **MSP-IMPROV** | Terbatas (EULA UT Dallas MSP Lab) | EULA akademik non-komersial | Ajukan EULA jika dijadikan korpus eksternal |
| **IndoWaveSentiment** | Terbuka (Mendeley Data) | CC BY 4.0 | Perlu audit jenis label (sentimen vs emosi akustik), durasi, dan ID penutur |
| **E-SERAVD** | Terbuka (Kaggle / tautan paper) | CC BY 4.0 | Perlu audit ukuran, durasi, ID penutur, dan kualitas anotasi |

## 6. Akuisisi Batch H — Phase 7A

Korpus pasca-intake mempunyai **69 PDF (43 PUBLIC_ALLOWED dan 26 LOCAL_ONLY)**. ID 50–69 menambah 20 PDF, termasuk delapan seed P0 dan satu pembanding temporal yang dipromosikan selama pencarian. L18 dan L46 diaktifkan kembali sebagai pembanding lintas tahap dan tetap LOCAL_ONLY. Hak versi, filename, hash, nomor halaman, sumber, serta lead pending/eksklusi tersedia di [laporan akuisisi Batch H](batches/option-b-literature/acquisition-report.md) dan [manifest](corpus-access.json). Angka 49 serta 14 P0 pada §1–4 adalah baseline historis.
