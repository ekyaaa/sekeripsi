# Batch G Completion Report (`batch-g-dataset`)

## 1. Baseline & Ruang Lingkup Eksekusi

- **Tanggal eksekusi (Recovery)**: `2026-12-10`
- **Branch / Baseline commit**: `main` @ `85d29800758fa68aa05985bd0638d22708e8960a`
- **Otoritas assignment**: `research/parallel-review-assignment.md` (`8` PDF ditugaskan ke Batch G: 5 ID awal `11`, `30`, `31`, `32`, `39` + 3 paper primer dataset baru hasil recovery Phase 2B `44`, `45`, `46`).
- **Status keseluruhan Batch G**: **`COMPLETE`** (`8/8` artikel `COMPLETE`, **`46/46`** bukti verbatim `VERIFIED` dual-engine `pypdf` + `pdftotext`, `0` `PENDING`, `0` `BLOCKED`).

## 2. Status per Artikel yang Ditugaskan

| Article ID | Exact PDF Filename (`articles/proposal/`) | SHA-256 Aktual (16 awal) | Hal. PDF | Versi / Hak | Status | Evidence `VERIFIED` |
| :---: | :--- | :--- | :---: | :--- | :---: | :---: |
| `11` | `11 - Martinez-Lucas (2024) - Analyzing Continuous-Time and Sentence-Level Annotations SER.pdf` | `3af64fef2a10fdf8` | 15 | `publishedVersion` / `PUBLIC_ALLOWED` (CC BY-NC-ND 4.0) | `COMPLETE` | 6 |
| `30` | `30 - Stefanowska (2024) - SER Multi-Time-Scale Approach Feature Aggregation.pdf` | `1ffc825d3a3c9e82` | 16 | `publishedVersion` / `PUBLIC_ALLOWED` (CC BY 4.0) | `COMPLETE` | 6 |
| `31` | `31 - Santoso (2026) - Development of a Speech Emotion Recognition Dataset for Indonesian.pdf` | `298d39c7694c64cc` | 13 | `publishedVersion` / `PUBLIC_ALLOWED` (CC BY 4.0) | `COMPLETE` | 6 |
| `32` | `32 - Septiyanto (2025) - Improving Indonesian Speech Emotion Classification MFCC BiLSTM.pdf` | `01a0e74462f3b40b` | 8 | `publishedVersion` / `PUBLIC_ALLOWED` (CC BY 4.0) | `COMPLETE` | 5 |
| `39` | `39 - Cao (2014) - CREMA-D Crowd-Sourced Emotional Multimodal Actors Dataset.pdf` | `e6585effdf545f93` | 41 | `acceptedVersion` / `LOCAL_ONLY` (PMC NIHMS) | `COMPLETE` | 6 |
| `44` | `44 - Busso (2008) - IEMOCAP Interactive Emotional Dyadic Motion Capture Database.pdf` | `960d9282b4ef98c2` | 30 | `acceptedVersion` / `LOCAL_ONLY` (USC SAIL) | `COMPLETE` | 6 |
| `45` | `45 - Burkhardt (2005) - A Database of German Emotional Speech Emo-DB.pdf` | `6c6f797d23fca09f` | 4 | `publishedVersion` / `LOCAL_ONLY` (ISCA VoR) | `COMPLETE` | 5 |
| `46` | `46 - Busso (2017) - MSP-IMPROV An Acted Corpus of Dyadic Interactions.pdf` | `d227afc4836f5170` | 16 | `acceptedVersion` / `LOCAL_ONLY` (UT Dallas MSP Lab) | `COMPLETE` | 6 |

## 3. Metode Validasi & Hasil

- Seluruh 8 PDF diekstraksi penuh halaman-demi-halaman (`pdftotext` + `pypdf`) dan dibaca langsung sebelum penulisan `metadata.md`, `source.md`, dan `analysis.md`.
- Seluruh `46` kutipan verbatim diuji sebelum dan sesudah penulisan menggunakan `verify_citations.verify_quote_in_pdf` (`pypdf 6.21.2`) dan `pdftotext` per halaman fisik 1-based -> **`46/46 PASS`**, `0` duplikasi ID, `0` ketidakcocokan paritas `analysis.md` <-> `evidence-candidates.md`.
- `5` kesimpulan analitis lintas bukti (`INF-G-01` sampai `INF-G-05`) dipisahkan secara eksplisit di Bagian 2 `evidence-candidates.md`.

## 4. Daftar File Output Batch G

- `research/papers/11-martinez-lucas-2024-continuous-sentence-ser/{metadata.md, source.md, analysis.md}`
- `research/papers/30-stefanowska-2024-multi-time-scale-ser/{metadata.md, source.md, analysis.md}`
- `research/papers/31-santoso-2026-indonesian-ser-dataset/{metadata.md, source.md, analysis.md}`
- `research/papers/32-septiyanto-2025-indonesian-ser-mfcc-bilstm/{metadata.md, source.md, analysis.md}`
- `research/papers/39-cao-2014-crema-d-dataset/{metadata.md, source.md, analysis.md}`
- `research/papers/44-busso-2008-iemocap-dataset/{metadata.md, source.md, analysis.md}`
- `research/papers/45-burkhardt-2005-emo-db-dataset/{metadata.md, source.md, analysis.md}`
- `research/papers/46-busso-2017-msp-improv-dataset/{metadata.md, source.md, analysis.md}`
- `research/batches/batch-g-dataset/{batch-summary.md, evidence-candidates.md, critical-findings.md, dataset-literature-matrix.md, completion-report.md}`

## 5. Keterbatasan & Rekomendasi Langkah Berikutnya

- Paper primer `39` (CREMA-D) dan `45` (Emo-DB) tidak melaporkan distribusi durasi audio dalam detik; paper `44` (IEMOCAP) dan `46` (MSP-IMPROV) hanya melaporkan rerata durasi. Oleh sebab itu pengukuran fisik audio nyata pada **Phase 5A** wajib dilakukan untuk mengevaluasi proporsi bag $N=1$ dan $K<N$.
- `39`, `44`, `45`, dan `46` berstatus `LOCAL_ONLY` dan tetap diblokir dari public packaging.
