# Batch E Completion Report: Landasan Teori SER & MIL

- **Batch Identifier**: `Batch E` (`batch-e-theory`)
- **Baseline Commit**: `8d5b2924652e95e2fcb573bb1a733da678f7c051`
- **Assigned Article IDs**: `24, 25, 26, 27, 28, 29` (berdasarkan prompt Batch E; `research/parallel-review-assignment.md` tidak ada pada commit baseline `8d5b2924652e95e2fcb573bb1a733da678f7c051`)
- **Batch Status**: `COMPLETE` (`6/6` artikel `COMPLETE`, `0` `PARTIAL`, `0` `BLOCKED`)

## 1. Status per Artikel yang Ditugaskan

| Article ID | Folder Paper (`research/papers/`) | Exact PDF Filename (`articles/proposal/`) | SHA-256 Actual | PDF Pages | Rights | Status | Evidence Quotes |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- | :---: |
| `24` | `24-wani-2021-ser-comprehensive-review/` | `24 - Wani (2021) - A Comprehensive Review of Speech Emotion Recognition Systems.pdf` | `a2b9f7bdf4aa7e8da22b3835aaada6384d973b688cf19bc04fb812cb2bbcb292` | `20` | `PUBLIC_CC` (`CC BY 4.0`) | `COMPLETE` | `7` (`ev-wani-24-01`..`07`) |
| `25` | `25-dar-2024-ser-review/` | `25 - Dar (2024) - Speech Databases Speech Features and Classifiers in SER Review.pdf` | `c644d027b778245cefd9d18671c656a103d1cd522d1fd50e6661809749acf4ef` | `31` | `PUBLIC_CC` (`CC BY 4.0`) | `COMPLETE` | `6` (`ev-dar-25-01`..`06`) |
| `26` | `26-latif-2023-deep-representation-ser/` | `26 - Latif (2023) - Survey of Deep Representation Learning for SER.pdf` | `fb4f5350bb725816bc5c349f423bef0d8b4843b0fe6b8027505ec9e2f0fe3410` | `21` | `PUBLIC_CC` (`CC BY-NC 4.0`) | `COMPLETE` | `8` (`ev-latif-26-01`..`08`) |
| `27` | `27-khalil-2019-ser-deep-learning-review/` | `27 - Khalil (2019) - Speech Emotion Recognition Using Deep Learning Techniques Review.pdf` | `9f1b5d67c0e16e273f13a9c3e36cb53223ef93112fa1da534a9e84e62d183029` | `19` | `PUBLIC_CC` (`CC BY 4.0`) | `COMPLETE` | `5` (`ev-khalil-27-01`..`05`) |
| `28` | `28-fatima-2023-mil-review/` | `28 - Fatima (2023) - A Comprehensive Review on Multiple Instance Learning.pdf` | `25518c3bcdfdec05f9d41bc9febd6ea3357fa4e1d4abe924375352d2cdf6a2a2` | `25` | `PUBLIC_CC` (`CC BY 4.0`) | `COMPLETE` | `8` (`ev-fatima-28-01`..`08`) |
| `29` | `29-jalil-2025-dl-mil-review/` | `29 - Jalil (2025) - Deep Learning in Multiple Instance Learning.pdf` | `4acc295a27d703a8d67a0f90ac92400a566e37f2122729bcada267c335ff9738` | `41` | `PUBLIC_CC` (`CC BY 4.0`) | `COMPLETE` | `9` (`ev-jalil-29-01`..`09`) |

**Total Verbatim Evidence `VERIFIED`**: `43` kutipan unik (`CLM-SER-24-01`..`CLM-SER-29-09` / `ev-wani-24-01`..`ev-jalil-29-09`), ditambah `4` kandidat klaim analitis terpisah (`CLM-SER-BAT-E-INF-01`..`04`).

## 2. Daftar Berkas Keluaran Batch E (Strict File Ownership)

Seluruh perubahan Batch E hanya menyentuh folder assignment yang sah:
1. Paper folders (`6 x 3 = 18` berkas):
   - `research/papers/24-wani-2021-ser-comprehensive-review/{metadata.md,source.md,analysis.md}`
   - `research/papers/25-dar-2024-ser-review/{metadata.md,source.md,analysis.md}`
   - `research/papers/26-latif-2023-deep-representation-ser/{metadata.md,source.md,analysis.md}`
   - `research/papers/27-khalil-2019-ser-deep-learning-review/{metadata.md,source.md,analysis.md}`
   - `research/papers/28-fatima-2023-mil-review/{metadata.md,source.md,analysis.md}`
   - `research/papers/29-jalil-2025-dl-mil-review/{metadata.md,source.md,analysis.md}`
2. Batch synthesis folder (`5` berkas):
   - `research/batches/batch-e-theory/batch-summary.md` (termasuk tabel `konsep -> definisi -> bukti PDF -> relevansi ke pipeline -> batas klaim` dan audit selector/efisiensi)
   - `research/batches/batch-e-theory/evidence-candidates.md` (header sesuai `research/synthesis/evidence-matrix.md` + pemisahan `inference`)
   - `research/batches/batch-e-theory/bab2-outline-and-glossary.md` (glosarium + outline BAB II terikat RQ1-RQ3 + daftar lead primer untuk koordinator)
   - `research/batches/batch-e-theory/critical-findings.md` (kontra-bukti, kesalahan sumber `25`/`29`, risiko transfer domain)
   - `research/batches/batch-e-theory/completion-report.md` (laporan penyelesaian ini)

Tidak ada perubahan pada `article-list.md`, `literature-leads.md`, `research-status.md`, `change-log.md`, `research/synthesis/*`, `methodology.md`, `system-pipeline.md`, `statistical-analysis.md`, `AGENTS.md`, `.agents/`, `latex/`, `web/`, `revisions/`, maupun PDF sumber. Tidak ada `git commit` atau `git push` yang dilakukan.

## 3. Metode dan Hasil Validasi Nyata

1. **Integritas File PDF & SHA-256 (`sha256sum articles/proposal/2[4-9]*` & PyMuPDF)**:
   - Seluruh 6 PDF terverifikasi `%PDF-`, jumlah halaman sesuai (`20, 31, 21, 19, 25, 41`), 0 halaman kosong, dan SHA-256 aktual cocok 100%.
   - Grafis tabel/diagram pada PDF IEEE Access (`24` Table 2 p. 11, `25` Table 21-22 p. 25, `27` Fig. 2-4 / Table 5 pp. 4, 6, `29` Fig. 1 p. 3, Table 7 p. 29, Fig. 10 p. 34) diinspeksi visual via render PNG.
2. **Paritas 1-ke-1, Keunikan ID, Bebas Em-Dash, dan Pencocokan Kutipan Per Halaman (`PyMuPDF` + `pdftotext -raw`)**:
   - `PARSED_PAPER_QUOTES=43`, `PARSED_CAND_QUOTES=43`
   - `DUP_EV=[]`, `DUP_CLM=[]`, `ONLY_IN_PAPER=set()`, `ONLY_IN_CAND=set()`, `PARITY_DIFFS=[]`
   - `QUOTE_MATCH_BOTH=43/43 FAILURES=[]` (seluruh 43 kutipan cocok pada halaman fisik 1-based yang diklaim di `PyMuPDF` dan `pdftotext -raw` dengan normalisasi spasi/ligatur/line-break).
   - `EMDASH_HITS=[]` (nol karakter `\u2014`).
   - Catatan pengecekan alat: modul Python `pypdf` tidak terpasang pada lingkungan lokal, sehingga ekstraksi dan pencocokan teks diaudit dengan `PyMuPDF` dan `pdftotext` (`poppler-utils`).
3. **Pemeriksaan Skrip Repositori & Git**:
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus`: `PASS` (`43` entri katalog & `43` PDF fisik, format check: `header_only`, exit code `0`).
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict`: `PASS` (scaffold `proposal` nonaktif dilewati; korpus `43` PDF `PASS`, exit code `0`).
   - `git diff --check`: exit code `0` (keluaran kosong).

## 4. Unknowns, Keterbatasan, dan Pertanyaan untuk Integrator / Koordinator

1. **Unknowns pada PDF Sumber**:
   - Angka persentase yang hilang pada placeholder `"only X% of MIL-based DL models"` di `Jalil & Zafra (2025, ID 29)` pp. 25-26 tidak diketahui dan tidak diinterpolasi.
   - Rincian protokol split (*speaker-dependent* vs *independent*) dari studi primer lama yang diringkas dalam tabel survei `24, 25, 27` tidak selalu tercantum dalam teks survei sehingga tidak boleh dikutip sebagai fakta eksperimental.
   - Apakah pada integrasi nanti BAB II akan memisahkan sub-bab `2.3` (teori MIL) ke posisi setelah `2.2` (fitur & SSL) atau sebelum `2.2` menjadi keputusan struktur Integrator; outline di `bab2-outline-and-glossary.md` memprioritaskan alur masalah SER -> fitur/SSL -> keterbatasan komputasi -> MIL sebagai solusi konseptual seleksi segmen.
2. **Pertanyaan & Permintaan Tindakan untuk Integrator / Koordinator**:
   - **Lead literatur primer**: Apakah koordinator ingin menambahkan PDF legal untuk `Foulds & Frank (2010)`, `Amores (2013)`, `Carbonneau et al. (2018)`, `El Ayadi et al. (2011)`, `Mirsamadi et al. (2017)`, `Aldeneh & Provost (2017)`, serta melengkapi `L13 IEMOCAP (Busso 2008)` dan `L71 Emo-DB (Burkhardt 2005)` sebelum penulisan prosa BAB II/III?
   - **Konfirmasi pembatasan `ID 25 (Dar & Delhibabu, 2024)`**: Apakah Integrator menyetujui kebijakan untuk melarang sitasi `ID 25` pada deskripsi/klasifikasi korpus SER (karena kekeliruan EmoDB/IEMOCAP/MSP-IMPROV pada pp. 4-5) dan membatasinya hanya pada definisi umum, kebutuhan *lightweight models*, serta ketimpangan bahasa?
   - **Skema `Claim ID` & `Evidence ID` gabungan**: Batch E mengikuti pola `ev-<firstauthor>-<article-id>-<nn>` dan `CLM-SER-<article-id>-<nn>` tanpa bentrok; mohon pastikan Integrator menyelaraskan skema nama folder `24–29` dan integrasi ke `research/synthesis/evidence-matrix.md` setelah seluruh batch A-E selesai.
