# Parallel Review Assignment Manifest (Recovery Reconciliation)

> **Catatan Provenance:** Manifest ini awalnya dibuat sebagai rekonsiliasi recovery pada **2026-12-10** (baseline `85d2980`) dan diperbarui secara inkremental pada **2026-12-10** (baseline `ad600a0fa5f07eae50cf274ac982d83a08eb05ca`) setelah intake serta telaah full-text 3 pembanding P0 terakhir (`47`, `48`, `49` -> `batch-a-closest-work`). Tabel §1–2 merekam pembagian historis untuk seluruh **`49` PDF fisik lokal** (`01`–`49`), tepat satu owner per ID, lengkap dengan status terkini (**`49/49` `COMPLETE`**, **`374/374` `VERIFIED`**).

## 1. Ringkasan Kepemilikan per Batch

| Batch Owner | Scope Tematik | Article IDs | Jumlah PDF | Tindakan Recovery / Inkremental | Status Akhir | Bukti `VERIFIED` |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| `batch-a-closest-work` | Pembanding terdekat pra/pasca-backbone | `01, 04, 05, 06, 33, 47, 48, 49` | 8 | `REPAIR` (`01,04,05`) + `INCREMENTAL_P0` (`47,48,49` baru ditelaah) | `COMPLETE` | `89` |
| `batch-b-mil` | Fondasi matematis MIL & kontrak train/inference | `03, 34, 35, 36` | 4 | `REUSE_VALID` | `COMPLETE` | `39` |
| `batch-c-backbone` | Backbone SSL (`emotion2vec`, EmoBox, Vesper, IEMOCAP reality check) | `02, 07, 08, 09, 10, 42` | 6 | `REUSE_VALID` | `COMPLETE` | `50` |
| `batch-d-efficiency` | Efisiensi CPU/edge, fitur GeMAPS, pruning, quantization | `12, 13, 14, 15, 16, 17, 18, 19, 38, 41, 43` | 11 | `REUSE_VALID` (+ sync penulis ke-3 ID `17`) | `COMPLETE` | `62` |
| `batch-e-theory` | Survei SER & survei MIL untuk BAB II | `24, 25, 26, 27, 28, 29` | 6 | `REUSE_VALID` (+ fix `ERR-03` ID silang) | `COMPLETE` | `43` |
| `batch-f-statistics` | Faithfulness attention, metrik SER (`UAR`/`Macro F1`), uji statistik | `20, 21, 22, 23, 37, 40` | 6 | `REUSE_VALID` | `COMPLETE` | `45` |
| `batch-g-dataset` | Literatur korpus SER, anotasi kontinu, multi-skala, ID, & paper primer (`44, 45, 46` baru di-intake) | `11, 30, 31, 32, 39, 44, 45, 46` | 8 | `MISSING_EXECUTE` (ditelaah penuh di recovery) | `COMPLETE` | `46` |
| **TOTAL** | **Seluruh Korpus PDF Lokal** | **`01`–`49`** | **`49`** | **`0` multi-owner, `0` unowned** | **`49/49 COMPLETE`** | **`374`** |

## 2. Tabel Indeks Lengkap per Article ID (`01`–`49`)

| Article ID | Lead ID | Exact PDF Filename (`articles/proposal/`) | SHA-256 (16 char prefix) | Hal. | Versi | Access Scope | Owner Batch | Status Pra-Recovery | Status Pasca-Recovery | `VERIFIED` |
| :---: | :---: | :--- | :--- | :---: | :--- | :---: | :--- | :---: | :---: | :---: |
| `01` | `L06` | `01 - Zhao (2026) - Not All Segments Are Needed Lightweight Adaptive Pre-Selection.pdf` | `022a06d5e0adcbf4` | 21 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-a-closest-work` | `PARTIAL` | `COMPLETE` | 13 |
| `02` | `L01` | `02 - Ma (2024) - emotion2vec Self-Supervised Pre-Training for Speech Emotion Representation.pdf` | `5e6f3ad6a10b71b0` | 14 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 10 |
| `03` | `L11` | `03 - Ilse (2018) - Attention-based Deep Multiple Instance Learning.pdf` | `ec7645cd55e48d69` | 10 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-b-mil` | `COMPLETE` | `COMPLETE` | 10 |
| `04` | `L04` | `04 - Mustaqeem (2020) - Clustering-Based Speech Emotion Recognition.pdf` | `e3c9cc8def17fe1a` | 15 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-a-closest-work` | `PARTIAL` | `COMPLETE` | 11 |
| `05` | `L05` | `05 - Lin (2023) - Chunk-Level Speech Emotion Recognition.pdf` | `0387d3b92af88fc7` | 13 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-a-closest-work` | `PARTIAL` | `COMPLETE` | 11 |
| `06` | `L41` | `06 - Xia (2020) - Learning Salient Segments for Speech Emotion Recognition.pdf` | `a2acb3baec2df504` | 13 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-a-closest-work` | `COMPLETE` | `COMPLETE` | 10 |
| `07` | `L23` | `07 - Antoniou (2023) - Designing and Evaluating SER Systems Reality Check IEMOCAP.pdf` | `e627785d34773026` | 5 | `acceptedVersion` | `PUBLIC_ALLOWED` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 8 |
| `08` | `L19` | `08 - Ma (2024) - EmoBox Multilingual Multi-corpus Speech Emotion Recognition.pdf` | `6e64320b71296de0` | 6 | `acceptedVersion` | `PUBLIC_ALLOWED` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 9 |
| `09` | `L60` | `09 - Wagner (2023) - Dawn of the Transformer Era in Speech Emotion Recognition.pdf` | `24c183a619321cf2` | 20 | `submittedVersion` | `PUBLIC_ALLOWED` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 8 |
| `10` | `L61` | `10 - Pepino (2021) - Emotion Recognition from Speech Using Wav2vec 2.0 Embeddings.pdf` | `18cae92c1d943299` | 5 | `submittedVersion` | `PUBLIC_ALLOWED` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 7 |
| `11` | `L64` | `11 - Martinez-Lucas (2024) - Analyzing Continuous-Time and Sentence-Level Annotations SER.pdf` | `3af64fef2a10fdf8` | 15 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-g-dataset` | `UNREVIEWED` | `COMPLETE` | 6 |
| `12` | `L27` | `12 - Eyben (2016) - The Geneva Minimalistic Acoustic Parameter Set GeMAPS.pdf` | `9facd6fd7c2d24c2` | 13 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 10 |
| `13` | `L14` | `13 - Azeemi (2025) - A Survey on Data Selection for Efficient Speech Processing.pdf` | `f8516cd6e48c304f` | 20 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 5 |
| `14` | `L65` | `14 - Wang (2026) - MelTrim Coarse-to-Fine Data Pruning for Speech Classification.pdf` | `64c2a8ece4f315dc` | 15 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 7 |
| `15` | `L16` | `15 - Lin (2025) - SpeechPrune Context-Aware Token Pruning.pdf` | `dd02e209b91f8cec` | 6 | `submittedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 6 |
| `16` | `L17` | `16 - Someki (2025) - Context-Driven Dynamic Pruning for Large Speech Foundation Models.pdf` | `4c553a39f2fdbf82` | 5 | `submittedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 6 |
| `17` | `L68` | `17 - Shinde (2024) - Lightweight Neural Networks for SER Layer-wise Adaptive Quantization.pdf` | `445789843a3f88c2` | 12 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 4 |
| `18` | `L66` | `18 - Bertero (2016) - Real-Time Speech Emotion and Sentiment Recognition.pdf` | `2339f3a1bc175142` | 6 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 4 |
| `19` | `L67` | `19 - Lech (2020) - Real-Time Speech Emotion Recognition Pre-trained Image Network.pdf` | `7de53073dbff45ae` | 14 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 5 |
| `20` | `L31` | `20 - Jain (2019) - Attention is not Explanation.pdf` | `3750735a8bfd5f7d` | 14 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 8 |
| `21` | `L36` | `21 - Liu (2022) - Rethinking Attention-Model Explainability Faithfulness Violation Test.pdf` | `a55e2d705583bd41` | 18 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 8 |
| `22` | `L69` | `22 - Dror (2018) - The Hitchhikers Guide to Testing Statistical Significance in NLP.pdf` | `e3b6e07cf7e40444` | 10 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 8 |
| `23` | `L70` | `23 - Berg-Kirkpatrick (2012) - An Empirical Investigation of Statistical Significance in NLP.pdf` | `19b5c26e57288571` | 11 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 7 |
| `24` | `L56` | `24 - Wani (2021) - A Comprehensive Review of Speech Emotion Recognition Systems.pdf` | `a2b9f7bdf4aa7e8d` | 20 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 7 |
| `25` | `L57` | `25 - Dar (2024) - Speech Databases Speech Features and Classifiers in SER Review.pdf` | `c644d027b778245c` | 31 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 6 |
| `26` | `L58` | `26 - Latif (2023) - Survey of Deep Representation Learning for SER.pdf` | `fb4f5350bb725816` | 21 | `acceptedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 8 |
| `27` | `L59` | `27 - Khalil (2019) - Speech Emotion Recognition Using Deep Learning Techniques Review.pdf` | `9f1b5d67c0e16e27` | 19 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 5 |
| `28` | `L62` | `28 - Fatima (2023) - A Comprehensive Review on Multiple Instance Learning.pdf` | `25518c3bcdfdec05` | 25 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 8 |
| `29` | `L63` | `29 - Jalil (2025) - Deep Learning in Multiple Instance Learning.pdf` | `4acc295a27d703a8` | 41 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-e-theory` | `COMPLETE` | `COMPLETE` | 9 |
| `30` | `L38` | `30 - Stefanowska (2024) - SER Multi-Time-Scale Approach Feature Aggregation.pdf` | `1ffc825d3a3c9e82` | 16 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-g-dataset` | `UNREVIEWED` | `COMPLETE` | 6 |
| `31` | `L09` | `31 - Santoso (2026) - Development of a Speech Emotion Recognition Dataset for Indonesian.pdf` | `298d39c7694c64cc` | 13 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-g-dataset` | `UNREVIEWED` | `COMPLETE` | 6 |
| `32` | `L10` | `32 - Septiyanto (2025) - Improving Indonesian Speech Emotion Classification MFCC BiLSTM.pdf` | `01a0e74462f3b40b` | 8 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-g-dataset` | `UNREVIEWED` | `COMPLETE` | 5 |
| `33` | `L35` | `33 - Li (2027) - SEAEI-MIL Sub-Emotion Aggregation and Emotion Interaction.pdf` | `f43d8f93aa20e9a5` | 11 | `publishedVersion` | `LOCAL_ONLY` | `batch-a-closest-work` | `COMPLETE` | `COMPLETE` | 8 |
| `34` | `L02` | `34 - Mao (2019) - Deep Learning of Segment-Level Feature Representation with MIL.pdf` | `4e1f0bfc05e7c8d7` | 5 | `publishedVersion` | `LOCAL_ONLY` | `batch-b-mil` | `COMPLETE` | `COMPLETE` | 9 |
| `35` | `L03` | `35 - Mao (2020) - Advancing MIL with Attention Modeling for Categorical SER.pdf` | `5572218644fd648d` | 5 | `submittedVersion` | `LOCAL_ONLY` | `batch-b-mil` | `COMPLETE` | `COMPLETE` | 9 |
| `36` | `L37` | `36 - Mao (2022) - Enhancing Segment-Based SER by Iterative Self-Learning.pdf` | `91dc502cd3e3d7ff` | 12 | `submittedVersion` | `LOCAL_ONLY` | `batch-b-mil` | `COMPLETE` | `COMPLETE` | 11 |
| `37` | `L33` | `37 - Leygue (2025) - Explainable SER Through Attentive Pooling.pdf` | `6f622a730ffc9cda` | 6 | `acceptedVersion` | `PUBLIC_ALLOWED` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 7 |
| `38` | `L15` | `38 - Lee (2025) - Token Pruning in Audio Transformers.pdf` | `4a261bcd7e6268ea` | 8 | `publishedVersion` | `PUBLIC_ALLOWED` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 6 |
| `39` | `L25` | `39 - Cao (2014) - CREMA-D Crowd-Sourced Emotional Multimodal Actors Dataset.pdf` | `e6585effdf545f93` | 41 | `acceptedVersion` | `LOCAL_ONLY` | `batch-g-dataset` | `UNREVIEWED` | `COMPLETE` | 6 |
| `40` | `L73` | `40 - Schuller (2009) - The INTERSPEECH 2009 Emotion Challenge.pdf` | `452f9411098d4bfd` | 4 | `publishedVersion` | `LOCAL_ONLY` | `batch-f-statistics` | `COMPLETE` | `COMPLETE` | 7 |
| `41` | `L21` | `41 - Aftab (2022) - LIGHT-SERNET Lightweight FCNN for Speech Emotion Recognition.pdf` | `2d123ee1adf4df34` | 5 | `submittedVersion` | `LOCAL_ONLY` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 4 |
| `42` | `L26` | `42 - Chen (2024) - Vesper Compact and Effective Pretrained Model for SER.pdf` | `a53f8137120497b6` | 14 | `submittedVersion` | `LOCAL_ONLY` | `batch-c-backbone` | `COMPLETE` | `COMPLETE` | 8 |
| `43` | `L75` | `43 - Chang (2022) - DistilHuBERT Layer-Wise Distillation of Hidden-Unit BERT.pdf` | `42975b9b7e4b8941` | 5 | `submittedVersion` | `LOCAL_ONLY` | `batch-d-efficiency` | `COMPLETE` | `COMPLETE` | 5 |
| `44` | `L13` | `44 - Busso (2008) - IEMOCAP Interactive Emotional Dyadic Motion Capture Database.pdf` | `960d9282b4ef98c2` | 30 | `acceptedVersion` | `LOCAL_ONLY` | `batch-g-dataset` | `NEW_INTAKE` | `COMPLETE` | 6 |
| `45` | `L71` | `45 - Burkhardt (2005) - A Database of German Emotional Speech Emo-DB.pdf` | `6c6f797d23fca09f` | 4 | `publishedVersion` | `LOCAL_ONLY` | `batch-g-dataset` | `NEW_INTAKE` | `COMPLETE` | 5 |
| `46` | `L72` | `46 - Busso (2017) - MSP-IMPROV An Acted Corpus of Dyadic Interactions.pdf` | `d227afc4836f5170` | 16 | `acceptedVersion` | `LOCAL_ONLY` | `batch-g-dataset` | `NEW_INTAKE` | `COMPLETE` | 6 |
| `47` | `L07` | `47 - Li (2025) - MSMF-MIL Multi-Scale Mixed Feature-Based MIL for SER.pdf` | `051dfb7d670a09cb` | 12 | `publishedVersion` | `LOCAL_ONLY` | `batch-a-closest-work` | `INCREMENTAL_P0` | `COMPLETE` | 13 |
| `48` | `L28` | `48 - Gil-Pita (2025) - SER Using Transfer Learning and Adaptive Timeframe Segmentation.pdf` | `01f1ecd1bbf682a3` | 6 | `publishedVersion` | `LOCAL_ONLY` | `batch-a-closest-work` | `INCREMENTAL_P0` | `COMPLETE` | 10 |
| `49` | `L43` | `49 - Zhang (2026) - Two-Stage MIL Networks with Attention-Based Hybrid Aggregation for SER.pdf` | `7c6f0def88b62901` | 13 | `publishedVersion` | `LOCAL_ONLY` | `batch-a-closest-work` | `INCREMENTAL_P0` | `COMPLETE` | 13 |

## 3. Batch H — Phase 7A

Owner `option-b-literature` menangani 20 paper baru, ID 50–69. Keseluruhan korpus **69 PDF COMPLETE oleh 8 batch owner**, dengan **409 VERIFIED**. Cakupan 14/14 P0 historis tetap berlaku. Daftar satu owner per ID, status dan bukti Batch H ada pada [assignment.md](batches/option-b-literature/assignment.md).
