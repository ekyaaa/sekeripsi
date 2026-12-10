# Batch F Completion Report (`batch-f-statistics`)

## 1. Metadata Eksekusi & Audit Git

- **Tanggal eksekusi**: `2026-12-09` / `2026-12-10`
- **Repository lokal**: `/home/mashupsoat/College/Skripsi/sekeripsi`
- **Branch aktif**: `main` (catatan worktree: `git worktree list` menunjukkan entri `/home/mashupsoat/College/Skripsi/sekeripsi-batch-f [review/batch-f]` berstatus `prunable`; worker mengeksekusi secara bersih hanya pada file kepemilikan Batch F tanpa melakukan `reset`, `clean`, `stash`, `checkout`, `commit`, `merge`, atau `push`)
- **Commit baseline**: `8d5b2924652e95e2fcb573bb1a733da678f7c051` (`feat: add new article for citation`)
- **Otoritas assignment**:
  - Assignment awal Batch F (`20`, `21`, `22`, `23`, `37`, `40`): **6/6 `COMPLETE`**
  - Manifest final 02B (`research/parallel-review-assignment.md`): **`BLOCKED` (tidak ditemukan secara lokal pada baseline `8d5b292`)**. Worker tidak mengambil alih ID artikel milik batch lain.
- **Status keseluruhan Batch F**: **`PARTIAL`** (seluruh 6 artikel inti selesai penuh dan terverifikasi; tambahan potensial dari manifest 02B menunggu ketersediaan `research/parallel-review-assignment.md`).

---

## 2. Daftar Artikel Ditugaskan, Integritas PDF & Status

| Article ID | Exact PDF Filename (`articles/proposal/`) | SHA-256 Aktual (Cocok Report) | Hal. PDF | Versi & Scope Lisensi | Status | Jumlah Bukti `VERIFIED` | Folder Output |
| :---: | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| `20` | `20 - Jain (2019) - Attention is not Explanation.pdf` | `3750735a8bfd5f7d960a7cdb1bbdf6e16ac34cf0d449cf5c4bc45e3c3549e607` (Ya) | 14 | `publishedVersion` (NAACL-HLT 2019, CC BY 4.0, `PUBLIC_CC`) | `COMPLETE` | 8 | `research/papers/20-jain-2019-attention-not-explanation/` |
| `21` | `21 - Liu (2022) - Rethinking Attention-Model Explainability Faithfulness Violation Test.pdf` | `a55e2d705583bd418aa7a7b36460839a9f21c3c484f8024ddb772cedcbac3da1` (Ya) | 18 | `publishedVersion` (ICML 2022 PMLR v162, CC BY 4.0, `PUBLIC_CC`) | `COMPLETE` | 8 | `research/papers/21-liu-2022-attention-faithfulness-violation/` |
| `22` | `22 - Dror (2018) - The Hitchhikers Guide to Testing Statistical Significance in NLP.pdf` | `e3b6e07cf7e404443e4b516db9b2a72c5d24a38285a9a6691ed2e3b01b02235b` (Ya) | 10 | `publishedVersion` (ACL 2018, CC BY 4.0, `PUBLIC_CC`) | `COMPLETE` | 8 | `research/papers/22-dror-2018-statistical-significance-nlp/` |
| `23` | `23 - Berg-Kirkpatrick (2012) - An Empirical Investigation of Statistical Significance in NLP.pdf` | `19b5c26e5728857156f2416a43c6e9d10354fe9dde702b69cd65c38756222aee` (Ya) | 11 | `publishedVersion` (EMNLP-CoNLL 2012, CC BY-NC-SA 3.0, `PUBLIC_CC`) | `COMPLETE` | 7 | `research/papers/23-berg-kirkpatrick-2012-statistical-significance-nlp/` |
| `37` | `37 - Leygue (2025) - Explainable SER Through Attentive Pooling.pdf` | `6f622a730ffc9cdaf81820ee8670d6c1341db84bf054d5ba2b432740d670e5f8` (Ya) | 6 | `acceptedVersion` (HAL `cea-05109144v3`, CC BY 4.0, `PUBLIC_CC`; p. 1 sampul HAL, p. 2-6 makalah) | `COMPLETE` | 7 | `research/papers/37-leygue-2025-explainable-ser-attentive-pooling/` |
| `40` | `40 - Schuller (2009) - The INTERSPEECH 2009 Emotion Challenge.pdf` | `452f9411098d4bfda025f59d2e237d274dc4eddb6e34c9e68e53c54f8b73e9f1` (Ya) | 4 | `publishedVersion` (Interspeech 2009, ISCA Copyright, `LOCAL_ONLY`) | `COMPLETE` | 7 | `research/papers/40-schuller-2009-interspeech-emotion-challenge/` |
| *(02B manifest)* | `research/parallel-review-assignment.md` | N/A | - | File tidak ada pada baseline `8d5b292` | `BLOCKED` | 0 | - |

- **Total bukti verbatim `VERIFIED` (`author statement`)**: **`45`** (`ev-jain-20-01`..`08`, `ev-liu-21-01`..`08`, `ev-dror-22-01`..`08`, `ev-bergkirkpatrick-23-01`..`07`, `ev-leygue-37-01`..`07`, `ev-schuller-40-01`..`07`).
- **Total klaim analitis terpisah (`inference`)**: **`6`** (`INF-F-01`..`INF-F-06`).

---

## 3. Metode Validasi & Hasil Aktual

Seluruh pemeriksaan berikut telah dijalankan secara nyata (`EXIT=0`):

1. **Verifikasi integritas PDF (`20`, `21`, `22`, `23`, `37`, `40`)**:
   - Alat: `pypdf` (`PdfReader`, pada ekstraksi awal), `pdftotext -layout`, dan `hashlib.sha256`.
   - Hasil aktual: 6/6 PDF ber-header `%PDF-`, jumlah halaman sesuai katalog (`14`, `18`, `10`, `11`, `6`, `4`), lapisan teks terekstrak pada 100% halaman, dan SHA-256 100% cocok dengan `research/pdf-acquisition-report.md`.
2. **Verifikasi verbatim quote per halaman 1-based, paritas tabel, & keunikan ID**:
   - Pra-verifikasi menggunakan `verify_quote_in_pdf` (`pypdf`) dari `verify_citations.py`: **`45/45 PASS`** (`0 FAIL`).
   - Audit akhir pada 23 file Markdown tertulis menggunakan `pdftotext` + `normalize_text` dari `verify_citations.py`: **`45/45 PASS`** (`37 exact`, `2 normalized`, `6 compact`, `0 FAIL`).
   - Paritas 6 `analysis.md` vs `evidence-candidates.md`: **100% PASS** (`20`: 8, `21`: 8, `22`: 8, `23`: 7, `37`: 7, `40`: 7).
   - Keunikan ID: **`45` unik `Evidence ID`** (`ev-jain-20-01`..`ev-schuller-40-07`) dan **`45` unik `Claim ID`**, `0` duplikat internal, `0` bentrok lintas batch terhadap Batch B (`batch-b-mil`).
   - Kebersihan file: `0` em-dash (`U+2014`) dan `0` trailing whitespace pada seluruh 23 file Batch F.
3. **Verifikasi korpus & Git**:
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus` -> **`PASS` (`EXIT=0`, `43/43` PDF, `Utama 24/24`, `Pendukung 19/19`)** *(catatan lingkungan: pada interpreter Python 3.14 sesi akhir ini `pypdf` tidak terpasang sehingga mode cek jatuh ke `header_only`; integritas `pypdf` sudah terkonfirmasi saat ekstraksi awal).*
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` -> **`PASS` (`EXIT=0`, scaffold `proposal` nonaktif dilewati)**.
   - `git diff --check` -> **`PASS` (`EXIT=0`)**, `git diff --name-only` kosong (`0` file kanonis/tracked yang diubah). Tidak ada `commit`, `merge`, atau `push`.

---

## 4. Daftar File yang Dibuat (23 File, Khusus Kepemilikan Batch F)

Seluruh perubahan berada ketat di dalam kepemilikan Batch F (`0` file kanonis bersama, `0` PDF sumber, `0` file `research/statistical-analysis.md`, `.agents/`, `latex/`, `web/`, atau `revisions/` yang diubah):

- Paper notes (18 file):
  - `research/papers/20-jain-2019-attention-not-explanation/{metadata,source,analysis}.md`
  - `research/papers/21-liu-2022-attention-faithfulness-violation/{metadata,source,analysis}.md`
  - `research/papers/22-dror-2018-statistical-significance-nlp/{metadata,source,analysis}.md`
  - `research/papers/23-berg-kirkpatrick-2012-statistical-significance-nlp/{metadata,source,analysis}.md`
  - `research/papers/37-leygue-2025-explainable-ser-attentive-pooling/{metadata,source,analysis}.md`
  - `research/papers/40-schuller-2009-interspeech-emotion-challenge/{metadata,source,analysis}.md`
- Output Batch F (5 file):
  - `research/batches/batch-f-statistics/batch-summary.md`
  - `research/batches/batch-f-statistics/evidence-candidates.md`
  - `research/batches/batch-f-statistics/critical-findings.md`
  - `research/batches/batch-f-statistics/statistical-protocol-proposal.md`
  - `research/batches/batch-f-statistics/completion-report.md`

---

## 5. Keterbatasan, Unknowns & Pertanyaan untuk Integrator

- **Unknowns di sumber primer Batch F**:
  - `37` Leygue (2025): tidak melaporkan jumlah kelas emosi eksplisit Task 1, jumlah utterance test set, uji signifikansi, maupun *measured runtime* (`latency`/`RTF`/`RAM`); Table 1 vs Table 2 mencetak `Official baseline` berbeda (`0.32` vs `0.3293`).
  - `40` Schuller (2009): tidak membahas `Macro F1`, uji signifikansi, maupun efisiensi komputasi.
  - `20`–`23`: seluruhnya domain **NLP/VQA** (bukan SER audio), tidak membahas *clustered bootstrap* untuk klaster penutur, tidak membahas uji *non-inferiority* (TOST), dan tidak membahas *repeated CPU latency measurements*.
- **Pertanyaan untuk Integrator**:
  1. Apakah manifest `02B` (`research/parallel-review-assignment.md`) menugaskan artikel tambahan ke Batch F (mis. `07` Antoniou 2023)?
  2. Setelah `audit/dataset` mengonfirmasi korpus final (IEMOCAP 5 sesi vs CREMA-D 91 penutur vs Emo-DB 10 penutur), apakah Integrator menyetujui pemisahan metode inferensi per struktur klaster sesuai `statistical-protocol-proposal.md` Section 2?
  3. Untuk H1 (`B5` vs `B1`/`B0`), apakah penelitian cukup mengandalkan **effect size ($\Delta$) + 95% CI + kurva Pareto budget-quality-compute**, atau akan mengaktifkan uji **non-inferiority** formal (yang mengharuskan akuisisi PDF primer TOST/non-inferiority dan pra-spesifikasi margin $\Delta_{\text{NI}}$ bersama pembimbing sebelum *test set*)?
  4. Bagaimana penanganan privasi/eksklusi berkas `LOCAL_ONLY` (`40` Schuller 2009) sebelum publikasi repositori/preview web publik?
