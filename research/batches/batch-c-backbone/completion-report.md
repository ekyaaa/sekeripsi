# Batch C Completion Report (`batch-c-backbone`)

## 1. Baseline Git & Scope Audit

- **Repository:** `/home/mashupsoat/College/Skripsi/sekeripsi`
- **Active Branch / Commit Baseline:** `main` @ `8d5b2924652e95e2fcb573bb1a733da678f7c051` (`feat: add new article for citation`)
- **Pre-work Working Tree State:** Clean (`git status --short` kosong); branch `review/batch-a..g`, `audit/dataset`, dan `review/integration` seluruhnya menunjuk ke `8d5b292` (entri worktree prunable).
- **Manifest 02B Status:** Berkas `research/parallel-review-assignment.md` **tidak tersedia** pada commit baseline `8d5b292`. Sesuai aturan kepemilikan file, Batch C mengeksekusi tepat 6 PDF assignment awal (`02, 07, 08, 09, 10, 42`) dan tidak mengambil alih ID batch lain.
- **File Ownership Compliance:** Seluruh penulisan dibatasi hanya pada 6 folder `research/papers/<ID>-<slug>/` dan `research/batches/batch-c-backbone/`. Nol modifikasi pada file kanonis bersama (`article-list.md`, `literature-leads.md`, `research-status.md`, `change-log.md`, `research/synthesis/*`, `methodology.md`, `system-pipeline.md`, `statistical-analysis.md`, `AGENTS.md`, `.agents/`, `latex/`, `web/`, `revisions/`) dan nol perubahan pada PDF sumber (`articles/proposal/`).

## 2. Status Assignment Artikel (6 / 6 `COMPLETE`)

| Article ID | Folder Paper (`research/papers/`) | Exact PDF Filename (`articles/proposal/`) | SHA-256 Lengkap (Terverifikasi) | Hal. Fisik | Scope Lisensi | Status | Jumlah Evidence `VERIFIED` |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `02` | `02-ma-2024-emotion2vec` | `02 - Ma (2024) - emotion2vec Self-Supervised Pre-Training for Speech Emotion Representation.pdf` | `5e6f3ad6a10b71b08150ee1ba2a6f6473e23b223263f59afa84794c43aadecac` | 14 | `PUBLIC_CC` (CC BY 4.0) | `COMPLETE` | `10` |
| `07` | `07-antoniou-2023-iemocap-reality-check` | `07 - Antoniou (2023) - Designing and Evaluating SER Systems Reality Check IEMOCAP.pdf` | `e627785d34773026feb2c93df2769ce4a1251bc9c81eb20c4b17b5945e17ef6f` | 5 | `PUBLIC_CC` (CC BY 4.0) | `COMPLETE` | `8` |
| `08` | `08-ma-2024-emobox` | `08 - Ma (2024) - EmoBox Multilingual Multi-corpus Speech Emotion Recognition.pdf` | `6e64320b71296de0a8cb6ca8dbf4f8b4edaf4e14da1d6d17a928d2282f8084b1` | 6 | `PUBLIC_CC` (CC BY 4.0) | `COMPLETE` | `9` |
| `09` | `09-wagner-2023-dawn-transformer-ser` | `09 - Wagner (2023) - Dawn of the Transformer Era in Speech Emotion Recognition.pdf` | `24c183a619321cf2ab4e519651cb54008134c2b358d2353421219bfa63a55b15` | 20 | `PUBLIC_CC` (CC BY-NC-SA 4.0) | `COMPLETE` | `8` |
| `10` | `10-pepino-2021-wav2vec2-ser` | `10 - Pepino (2021) - Emotion Recognition from Speech Using Wav2vec 2.0 Embeddings.pdf` | `18cae92c1d94329990ec906bfbca84466b973461914a79dd51614903c868b55c` | 5 | `PUBLIC_CC` (CC BY 4.0) | `COMPLETE` | `7` |
| `42` | `42-chen-2024-vesper` | `42 - Chen (2024) - Vesper Compact and Effective Pretrained Model for SER.pdf` | `a53f8137120497b617f3b8b7468992c2281b64937d2921a018826eda4952f7b2` | 14 | `LOCAL_ONLY` (arXiv non-excl.) | `COMPLETE` | `8` |
| **Total** | **6 folder (18 berkas)** | **6 PDF terverifikasi** | **0 mismatch, 0 duplikat** | **64** | **5 `PUBLIC_CC`, 1 `LOCAL_ONLY`** | **6 `COMPLETE`** | **`50`** |

## 3. Audit Dokumentasi Resmi Checkpoint (Terpisah dari Bukti PDF)

- Diakses pada **2026-12-09** (hanya berkas metadata teks/JSON/YAML/Python; tanpa mengunduh `model.pt` dan tanpa pilot):
  - `emotion2vec/emotion2vec_plus_large` @ `6c303ba987b86b93193de93e34bb2b077a6bedc4`
  - `emotion2vec/emotion2vec_plus_base` @ `b318240bfe67db81a8c572ecb37ce9c3759b81c9`
  - `emotion2vec/emotion2vec_plus_seed` @ `7be9a30d52bdc793cc24e6f7d25358d6648927c1`
  - `emotion2vec/emotion2vec_base` @ `0c9a3152734f9d7a7a05b4ee6bfb3c109d288664`
  - `ddlBoJack/emotion2vec` @ `a0e606c668227ab0c01527e196a4acc42b1efad9`
  - `emo-box/EmoBox` @ `39c306b37302e6696d4622e23da2d32418a30491`
  - `modelscope/FunASR` (`funasr/models/emotion2vec/model.py` & `MODEL_LICENSE`) @ `a88f2d15366327d88924db50326fba7f29e9881a`
- Seluruh temuan teknis, diagram provenance, dan taksonomi risiko kontaminasi 4 tingkat terdokumentasi di [checkpoint-lineage-and-risk.md](checkpoint-lineage-and-risk.md).

## 4. Metode & Hasil Validasi

Validasi berikut dijalankan secara nyata pada langkah penutupan Batch C (lihat hasil aktual pada log verifikasi):

1. **Verifikasi Integritas PDF & Katalog:** Pemeriksaan `%PDF-`, jumlah halaman, `empty_pages = []`, dan SHA-256 cocok 100% (6/6) dengan `articles/proposal/article-list.md` dan `research/pdf-acquisition-report.md`.
2. **Verifikasi Kutipan Verbatim per Halaman Fisik 1-Based (dua mesin independen: `pymupdf` dan `pdftotext`, dengan logika `normalize_text` identik dengan `verify_citations.py`):**
   - `pymupdf`: **`50 / 50` LOLOS** (`46 exact`, `0 normalized`, `4 compact`, `0 fail`).
   - `pdftotext`: **`50 / 50` LOLOS** (`44 exact`, `2 normalized`, `4 compact`, `0 fail`).
   - Empat kecocokan `compact` (`ev-ma-02-07`, `ev-antoniou-07-06`, `ev-ma-08-05`, `ev-ma-08-06`) seluruhnya terverifikasi berasal dari pemutusan tanda hubung akhir baris pada PDF asli (`emotion-\nrelated`, `cross-\nvalidation`, `pre-\ntrained`).
   - Paritas 1-ke-1 antara 6 berkas `analysis.md` dan `evidence-candidates.md`: **50 / 50 identik**.
   - Keunikan ID: `50 / 50` `Evidence ID` (`ev-<firstauthor>-<article-id>-<nn>`) unik; `50 / 50` `Claim ID` (`CLM-SER-<article-id>-<nn>`) unik.
   - Kompatibilitas terhadap `verify_citations.py`: Format `ev-<firstauthor>-<article-id>-<nn>` kompatibel penuh (skrip `verify_citations.py` tidak membatasi pola regex khusus pada key `evidence-id`).
3. **Validator Korpus & Sitasi Repo:**
   - `verify_citations.py --check-corpus` -> **PASS** (`EXIT=0`, 43/43 PDF fisik, Utama 24/24, Pendukung 19/19).
   - `verify_citations.py --strict` -> **PASS** (`EXIT=0`, scaffold `proposal` nonaktif dilewati, korpus PASS).
4. **Cek Git & Diff Hygiene:** `git diff --check` lulus dengan exit code 0 (nol error whitespace/konflik, nol modifikasi berkas kanonis maupun PDF sumber; `git status --short` hanya menampilkan berkas untracked baru, termasuk folder milik batch paralel lain yang berjalan pada working copy bersama).

## 5. Kegagalan, Keterbatasan, & Item `UNKNOWN`

- **Ketiadaan `pypdf` di Python environment:** `verify_citations.py` saat ini masih melewati verifikasi teks kutipan ketika `pypdf` belum terinstal (masih aman karena `latex/proposal` inactive, namun `pypdf` wajib diinstal sebelum aktivasi proposal).
- **Manifest 02B belum ada di commit `8d5b292`:** Jika Integrator menerbitkan `research/parallel-review-assignment.md` dengan ID tambahan untuk Batch C di kemudian hari, artikel tambahan tersebut perlu ditinjau menyusul.
- **`UNKNOWN` struktural yang tidak dapat diselesaikan dari dokumen publik:**
  1. Daftar sampel/split eksak `201h` EmoBox (`emotion2vec+ seed`) dan `160k h / 42,526h` (`emotion2vec+ large`) -> *actual test-sample overlap* tetap `UNKNOWN`.
  2. Jumlah parameter riil `model.pt` pada `emotion2vec_plus_large` (diskrepansi `config.yaml` `depth: 8, prenet_depth: 4` vs klaim `~300M` di README) -> `PENDING` inspeksi `state_dict` pada pilot.
  3. Konsumsi RAM aktual, latensi `p50/p95`, dan RTF pada `2 vCPU / 4 GB RAM` -> `PENDING` uji pilot.

## 6. Daftar Berkas Baru yang Dihasilkan Batch C (23 Berkas)

- `research/papers/02-ma-2024-emotion2vec/{metadata.md,source.md,analysis.md}`
- `research/papers/07-antoniou-2023-iemocap-reality-check/{metadata.md,source.md,analysis.md}`
- `research/papers/08-ma-2024-emobox/{metadata.md,source.md,analysis.md}`
- `research/papers/09-wagner-2023-dawn-transformer-ser/{metadata.md,source.md,analysis.md}`
- `research/papers/10-pepino-2021-wav2vec2-ser/{metadata.md,source.md,analysis.md}`
- `research/papers/42-chen-2024-vesper/{metadata.md,source.md,analysis.md}`
- `research/batches/batch-c-backbone/batch-summary.md`
- `research/batches/batch-c-backbone/evidence-candidates.md`
- `research/batches/batch-c-backbone/critical-findings.md`
- `research/batches/batch-c-backbone/checkpoint-lineage-and-risk.md`
- `research/batches/batch-c-backbone/completion-report.md`

## 7. Pertanyaan & Rekomendasi untuk Integrator

1. **Sinkronisasi `evidence-matrix.md`:** Integrasikan 50 baris `VERIFIED` dari `evidence-candidates.md` ke `research/synthesis/evidence-matrix.md` dengan mempertahankan pemisahan mutlak terhadap catatan teknis web-only di `checkpoint-lineage-and-risk.md`.
2. **Pembaruan `methodology.md` & `system-pipeline.md` (oleh Integrator setelah persetujuan):**
   - Pertimbangkan mengunci **Mode A** (`extract_embedding=True` + linear/MLP head per fold pada `Emotion2Vec+ Large` beku) sebagai protokol evaluasi utama dan **5-fold leave-one-session-out** pada IEMOCAP, dengan perbandingan relatif berpasangan (`B0/B1` vs `B2-B6`) sebagai klaim utama.
   - Tambahkan larangan eksplisit memakai test set *cross-corpus* tersaring EmoBox (`240` utt) dan larangan klaim *zero-shot* pada IEMOCAP/CREMA-D/EmoDB.
3. **Koordinasi dengan Dataset Agent (`audit/dataset`):** Prioritaskan audit kelayakan korpus eksternal di luar 32 dataset EmoBox (`MSP-IMPROV`, `IndoWaveSentiment`, `E-SERAVD`) serta audit proporsi bag 1-instance pada `EmoDB` dan `CREMA-D`.
4. **Kesiapan Git/Publish:** Pastikan PDF `42` (`LOCAL_ONLY`) tidak ikut di-push ke repositori publik saat integrasi/deploy, dan instal `pypdf` sebelum aktivasi naskah `latex/proposal/`.
