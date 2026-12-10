# Batch B Completion Report (`batch-b-mil`)

## 1. Metadata Eksekusi & Audit Git

- **Tanggal eksekusi**: `2026-12-09`
- **Repository lokal**: `/home/mashupsoat/College/Skripsi/sekeripsi`
- **Branch aktif**: `main` (catatan worktree: `git worktree list` menunjukkan entri `/home/mashupsoat/College/Skripsi/sekeripsi-batch-b [review/batch-b]` berstatus `prunable`; worker tetap mengeksekusi secara bersih di workspace aktif tanpa melakukan `reset`, `clean`, `stash`, `checkout`, `commit`, `merge`, atau `push`)
- **Commit baseline**: `8d5b2924652e95e2fcb573bb1a733da678f7c051` (`feat: add new article for citation`)
- **Status awal working tree**: Bersih (`git status --short` kosong sebelum penulisan output Batch B)
- **Otoritas assignment**:
  - Assignment awal Batch B (`03`, `34`, `35`, `36`): **4/4 `COMPLETE`**
  - Manifest final 02B (`research/parallel-review-assignment.md`): **`BLOCKED` (tidak ditemukan secara lokal pada commit `8d5b292`)**. Worker tidak mengambil alih ID artikel dari batch lain.
- **Status keseluruhan Batch B**: **`PARTIAL`** (seluruh 4 artikel inti selesai penuh dan terverifikasi; tambahan potensial dari manifest 02B menunggu ketersediaan `research/parallel-review-assignment.md`).

---

## 2. Daftar Artikel Ditugaskan, Integritas PDF & Status

| Article ID | Exact PDF Filename (`articles/proposal/`) | SHA-256 Aktual (Cocok Report) | Hal. PDF | Versi & Scope Lisensi | Status | Jumlah Bukti `VERIFIED` | Folder Output |
| :---: | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| `03` | `03 - Ilse (2018) - Attention-based Deep Multiple Instance Learning.pdf` | `ec7645cd55e48d692817f0f6994648b4bd2c4e8b9a76b159cd06779541177e4a` (Ya) | 10 | `publishedVersion` (PMLR v80, CC BY 4.0, `PUBLIC_CC`; tanpa berkas Appendix terpisah) | `COMPLETE` | 10 | `research/papers/03-ilse-2018-attention-mil/` |
| `34` | `34 - Mao (2019) - Deep Learning of Segment-Level Feature Representation with MIL.pdf` | `4e1f0bfc05e7c8d7b11541dd0a38ae0df9ee8e9f517210fb3af2890b28e3ee44` (Ya) | 5 | `publishedVersion` (Interspeech 2019, ISCA Copyright, `LOCAL_ONLY`) | `COMPLETE` | 9 | `research/papers/34-mao-2019-segment-mil-ser/` |
| `35` | `35 - Mao (2020) - Advancing MIL with Attention Modeling for Categorical SER.pdf` | `5572218644fd648ddbab3fe19dfa3a20097b81cc280606aab20d50818d6f6c2c` (Ya) | 5 | `submittedVersion` (`arXiv:2008.06667v1`, `LOCAL_ONLY`) | `COMPLETE` | 9 | `research/papers/35-mao-2020-mil-attention-ser/` |
| `36` | `36 - Mao (2022) - Enhancing Segment-Based SER by Iterative Self-Learning.pdf` | `91dc502cd3e3d7ffb361060831cc191359dd156310bae387da32841104fe42f2` (Ya) | 12 | `submittedVersion` (`arXiv:2103.16456v1`, judul preprint *Deep Self-Learning*, `LOCAL_ONLY`) | `COMPLETE` | 11 | `research/papers/36-mao-2022-segment-self-learning-ser/` |
| *(02B manifest)* | `research/parallel-review-assignment.md` | N/A | - | File tidak ada pada baseline `8d5b292` | `BLOCKED` | 0 | - |

- **Total bukti verbatim `VERIFIED` (`author statement`)**: **`39`** (`ev-ilse-03-01`..`10`, `ev-mao-34-01`..`09`, `ev-mao-35-01`..`09`, `ev-mao-36-01`..`11`).
- **Total klaim analitis terpisah (`inference`, bukan pernyataan penulis)**: **`6`** (`INF-B-01`..`INF-B-06`).

---

## 3. Metode Validasi, Hasil Aktual & Kompatibilitas Verifier

Seluruh pemeriksaan di bawah telah dijalankan secara nyata terhadap 16 file keluaran Batch B dan korpus PDF lokal (`EXIT=0` pada seluruh cek):

1. **Verifikasi integritas berkas PDF (`03`, `34`, `35`, `36`)**:
   - Alat: `pypdf` (`PdfReader`), `pdftotext -layout`, `pdftoppm` (150 DPI) + inspeksi visual halaman kunci (`03` p. 3-4, `34` p. 2, `35` p. 3, `36` p. 3), serta `hashlib.sha256`.
   - Hasil aktual: 4/4 PDF memiliki header `%PDF-`, jumlah halaman sesuai katalog (`10`, `5`, `5`, `12`), lapisan teks terekstrak pada 100% halaman, dan SHA-256 100% cocok dengan `research/pdf-acquisition-report.md`.
   - Catatan teknis `pypdf`: Halaman pada `36` memunculkan peringatan non-fatal `Exceeded 5000 form XObject invocations while extracting text; further form content is skipped` (elemen grafik vektor plot); teks utama tetap terekstrak utuh dan lolos verifikasi quote.
2. **Verifikasi verbatim quote per halaman 1-based, paritas tabel, & keunikan ID**:
   - Alat: Skrip audit Python yang mem-parsing langsung keempat `analysis.md` dan `research/batches/batch-b-mil/evidence-candidates.md`, lalu memanggil `verify_quote_in_pdf` dari `.agents/skills/citation-evidence-verifier/scripts/verify_citations.py` (`pypdf`).
   - Hasil aktual (`EXIT=0`):
     - Total quote terverifikasi: **`39/39 PASS`** (`0 FAIL`) dengan rincian mode cocok `27 exact`, `6 normalized`, `6 compact`.
     - Paritas `analysis.md` vs `evidence-candidates.md`: **100% PASS** (`10` untuk `03`, `9` untuk `34`, `9` untuk `35`, `11` untuk `36`).
     - Keunikan ID: **`39` unik `Evidence ID`** (`ev-ilse-03-01`..`10`, `ev-mao-34-01`..`09`, `ev-mao-35-01`..`09`, `ev-mao-36-01`..`11`) dan **`39` unik `Claim ID`** (`CLM-SER-03-01`..`CLM-SER-36-11`), `0` duplikat.
     - Pemeriksaan kebersihan prosa (em-dash `U+2014`): `0` temuan pada seluruh 16 file.
   - Status kompatibilitas ID dengan `verify_citations.py`: **Kompatibel penuh** (diaudit langsung di `verify_citations.py`: `evidence_ids` diterima sebagai string non-kosong tanpa regex yang menolak `ev-<firstauthor>-<article-id>-<nn>`). Tidak ada modifikasi pada `.agents/`.
3. **Verifikasi korpus & whitespace Git**:
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus` -> **`PASS` (`EXIT=0`)**, `43/43` PDF (`Utama 24/24`, `Pendukung 19/19`, `format check: pypdf_readable`, `0` missing/unlisted/empty/corrupt).
   - `PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict` -> **`PASS` (`EXIT=0`)**, scaffold nonaktif `proposal` dilewati, korpus `PASS` (`43` PDF).
   - `git diff --check` -> **`PASS` (`EXIT=0`)**, nol error whitespace; audit `git status --short` mengonfirmasi nol file kanonis bersama yang dimodifikasi oleh Batch B (teramati folder untracked milik batch paralel lain di workspace bersama; worker Batch B tidak menyentuh folder tersebut).

---

## 4. Daftar File yang Dibuat / Diubah (Audit File Ownership)

Seluruh perubahan hanya berada di dalam cakupan kepemilikan Batch B (0 file kanonis bersama, 0 PDF sumber, 0 file `.agents/`, `latex/`, `web/`, atau `revisions/` disentuh):

- `research/papers/03-ilse-2018-attention-mil/metadata.md`
- `research/papers/03-ilse-2018-attention-mil/source.md`
- `research/papers/03-ilse-2018-attention-mil/analysis.md`
- `research/papers/34-mao-2019-segment-mil-ser/metadata.md`
- `research/papers/34-mao-2019-segment-mil-ser/source.md`
- `research/papers/34-mao-2019-segment-mil-ser/analysis.md`
- `research/papers/35-mao-2020-mil-attention-ser/metadata.md`
- `research/papers/35-mao-2020-mil-attention-ser/source.md`
- `research/papers/35-mao-2020-mil-attention-ser/analysis.md`
- `research/papers/36-mao-2022-segment-self-learning-ser/metadata.md`
- `research/papers/36-mao-2022-segment-self-learning-ser/source.md`
- `research/papers/36-mao-2022-segment-self-learning-ser/analysis.md`
- `research/batches/batch-b-mil/batch-summary.md`
- `research/batches/batch-b-mil/evidence-candidates.md`
- `research/batches/batch-b-mil/critical-findings.md`
- `research/batches/batch-b-mil/completion-report.md`

---

## 5. Keterbatasan, Unknowns & Rekomendasi untuk Integrator

- **Unknowns yang tetap berstatus `Not reported` di sumber primer**:
  - `03` Ilse (2018): detail Appendix 6.3, 6.4, Figure 6, Tables 8-10 (tidak termasuk dalam PDF PMLR 10 hal.), serta implementasi batching/padding.
  - `34` Mao (2019): fungsi loss eksplisit DNN, penjelasan mekanisme *"10-fold leave-two-speaker-out"* pada 10 penutur IEMOCAP, isolasi *second CV*, serta seluruh metrik efisiensi komputasi.
  - `35` Mao (2020): nilai numerik dimensi attention fitur $D$, fungsi loss eksplisit, penanganan masking zero-padding, perbedaan terhadap VoR ISCA, serta efisiensi komputasi.
  - `36` Mao (2022/preprint 2021): perubahan pada VoR IEEE/ACM TASLP 2022 (*Iterative Self-Learning*), evaluasi *speaker-independent*, penyebab inkonsistensi Table V (`96.67` vs `95.61`), serta efisiensi komputasi.
- **Rekomendasi langkah berikutnya untuk Integrator**:
  1. Verifikasi manifest 02B (`research/parallel-review-assignment.md`) dan tentukan apakah ada ID tambahan (mis. survei MIL `28`/`29` atau `33` SEAEI-MIL) yang perlu ditambahkan ke Batch B atau sudah ditangani batch lain.
  2. Gabungkan 39 baris `VERIFIED` dari `research/batches/batch-b-mil/evidence-candidates.md` ke `research/synthesis/evidence-matrix.md` setelah rekonsiliasi ID lintas batch selesai.
  3. Pertemukan kontrak matematis kandidat Batch B (`batch-summary.md` Section 3) dengan hasil audit `01` Zhao (2026), `04` Mustaqeem (2020), `33` SEAEI-MIL, serta hasil audit distribusi durasi dataset (`audit/dataset`) sebelum memperbarui `system-pipeline.md` dan `methodology.md`.
  4. Terapkan mekanisme eksklusi/privasi untuk PDF `LOCAL_ONLY` (`34`, `35`, `36`) sebelum publikasi repositori/preview web publik.
