# Research Status & Validation Backlog

Pembaruan terakhir: **2026-12-10** (pasca integrasi **Phase 3H: Integrate batch evidence & validate canonical research context** untuk 6 batch yang tersedia: `batch-a` sampai `batch-f`).

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :--- |
| PDF fisik terverifikasi di `articles/proposal/` | `43` | `34` `PUBLIC_CC` + `9` `LOCAL_ONLY` (`33`–`36`, `39`–`43`: khusus lokal, jangan publish ke repo/web publik); `0` SHA-256 drift, `0` corrupt |
| Entri katalog di `articles/proposal/article-list.md` | `43` (`24` Utama, `19` Pendukung) | 100% `[x]` sinkron 1-ke-1 dengan disk (catatan perbaikan minor Phase 4: penulis ke-3 ID `17` adalah Avinash Kumar Sharma) |
| Folder telaah full-text di `research/papers/` (di luar `_template/`) | `38` dari `43` | `35` `COMPLETE`, `3` `PARTIAL` (`01`, `04`, `05`: 14 kutipan perlu ekstraksi ulang verbatim), `5` `PENDING` belum ditelaah (`11`, `30`, `31`, `32`, `39` menunggu Batch G) |
| Batch review terintegrasi (`research/batches/`) | `6` batch (`batch-a` sampai `batch-f`) | `batch-g`, `dataset-feasibility` (`audit/dataset`), dan manifest 02B (`research/parallel-review-assignment.md`) belum tersedia lokal |
| Baris bukti di [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) | `288` total (`274` `VERIFIED`, `14` `PENDING`) | `274` lulus verifikasi verbatim independen (`pdftotext` + `normalize_text`, 0 collision ID); `14` baris Batch A diturunkan ke `PENDING` |
| Cakupan kandidat P0 (`14` total) | `11` lokal (`8` `COMPLETE`, `3` `PARTIAL`), `3` `PENDING_FULLTEXT` | `02, 03, 06, 07, 33, 34, 35, 36` `COMPLETE`; `01, 04, 05` `PARTIAL` (perlu perbaikan kutipan verbatim); `L07, L28, L43` masih paywalled |
| Total kandidat unik di [literature-leads.md](literature-leads.md) (`L01`–`L76`) | `76` | `34` `PDF_ACQUIRED`, `9` `PDF_LOCAL_ONLY`, `10` `PENDING_RIGHTS`, `10` `PENDING_FULLTEXT`, `13` `EXCLUDED` |
| Readiness Verdict Phase 3H | **`PARTIAL`** | Belum `READY_FOR_GAP_REVIEW` (lihat [batches/integration/completion-report.md](batches/integration/completion-report.md)) |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold tetap nonaktif hingga Phase 4 & persetujuan pembimbing |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih |

## 2. Daftar Keputusan & Open Decisions (`DECIDED` / `PROPOSED` / `PENDING`)

Seluruh judul, metode, dataset, baseline, dan parameter eksperimen **belum dikunci** dan menunggu review Phase 4 serta persetujuan pembimbing:

| Kategori | Item | Status | Keterangan & Referensi Audit |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Pengesahan resmi proposal oleh pembimbing tetap `PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Tidak diubah pada Phase 3H; belum disahkan pembimbing. |
| Metode usulan (`B5`) | Lightweight masked scalar attention MIL (`Ilse` Eq. 8/9 adaptasi multiclass CE) + *hard top-K* -> `Emotion2Vec+ Large` frozen | `PROPOSED` | Kontrak matematis kandidat & uji pilot tersedia di [batches/batch-b-mil/batch-summary.md](batches/batch-b-mil/batch-summary.md); perlu ablasi fitur ringan vs micro-CNN log-Mel (`34`) & uji transfer ranking. |
| Pembanding (`B0`–`B6`) | `B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering, `B6` signed LOO regressor | `PROPOSED` | Open decision Phase 4 (dari Batch A): menaikkan `B4` (clustering) ke pembanding inti & menambah pembanding *learned contiguous pre-selection* budget-matched (`01` Zhao 2026). |
| Chunking & Budget | Durasi awal `3 s` (`PROPOSED`) ditantang oleh `05` (`1.0 s`) & `41` (`3 s` truncation turun `3.69-4.78 pp`) | `PROPOSED` / `PENDING` | Open decision Phase 4: perluas grid RQ3 (`1.0, 1.5, 2.0, 3.0 s`) setelah `audit/dataset` mengukur distribusi durasi & `%` bag $N = 1$. |
| Audit Dataset | IEMOCAP (USC SAIL terbatas), CREMA-D (ODbL v1.0), Emo-DB (CC0/CC BY), MSP-IMPROV (EULA), ID (opsional) | **`PENDING` (`audit/dataset` belum dijalankan)** | Audio belum diaudit; `39` (CREMA-D) & `31`/`32` (ID) belum ditelaah (menunggu Batch G); paper primer `L13` IEMOCAP & `L71` Emo-DB belum ada di disk. |
| Audit Checkpoint | `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba9`, FunASR License v1.1, `embed_dim: 1024`, 9 kelas) | `PARTIAL` (dokumen resmi diaudit di Batch C; pilot CPU `PENDING`) | **Temuan kritis Batch C**: (1) `02` Ma (2024) adalah paper `emotion2vec` base (~90M), bukan `Emotion2Vec+ Large`; (2) risiko kontaminasi hulu `EmoBox` pada head 9-kelas -> wajib Mode A (`extract_embedding=True` + head per fold) & larangan test set cross-corpus EmoBox (`240`/korpus); (3) diskrepansi parameter README `~300M` vs `config.yaml` (`depth:8 + prenet_depth:4`) perlu inspeksi `state_dict` & profil `2 vCPU / 4 GB RAM`. |
| Evaluasi & Statistik | `Macro F1`, `UAR`, `p50/p95 latency`, `RTF`, `Peak RSS`, `Segment Reduction Rate`, audit faithfulness (`Sufficiency`, `Comprehensiveness`, `Violation`) | `PROPOSED` / `PENDING` | Open decision Phase 4 (dari [batches/batch-f-statistics/statistical-protocol-proposal.md](batches/batch-f-statistics/statistical-protocol-proposal.md)): gunakan *per-fold paired bootstrap* + $K_{\text{Bonferroni}}$ pada IEMOCAP ($G = 5$ sesi) vs *speaker-clustered paired bootstrap* pada CREMA-D ($G = 91$); putuskan apakah H1 memakai $\Delta$ + 95% CI + kurva Pareto atau *non-inferiority* formal (butuh PDF TOST & margin pra-test). |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal resmi, persetujuan pembimbing | `PENDING` | Tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi Sebelum Phase 4 & Penulisan Proposal

1. **Perbaiki `14` baris `PENDING` Batch A (`01`, `04`, `05`)**: Ekstrak ulang kutipan verbatim persis dari PDF fisik untuk `6` baris `01` Zhao (2026), `7` baris `04` Mustaqeem (2020), dan `1` baris lintas halaman `05` Lin & Busso (2023), serta sinkronkan paritas `analysis.md` (`ev-zhao-01-12/13`, `ev-mustaqeem-04-09`).
2. **Jalankan Batch G (`11, 30, 31, 32, 39`) & `audit/dataset`**: Lengkapi telaah 5 PDF tersisa (terutama `11` Martinez-Lucas dan `39` CREMA-D) dan ukur distribusi durasi utterance serta `%` bag $N = 1$ pada kandidat korpus.
3. **Selesaikan Manifest 02B & Backlog P0 Paywalled (`3` dari `14` P0)**: Konfirmasi `research/parallel-review-assignment.md`; putuskan perolehan legal atau pencatatan batas akses permanen untuk `L07` MSMF-MIL, `L28` Gil-Pita 2025, `L43` Zhang 2026, serta `L13` IEMOCAP dan `L71` Emo-DB.
4. **Tangani Blocker Publikasi (`9` PDF `LOCAL_ONLY`) & Tooling (`pypdf`)**: Pastikan `33`–`36` dan `39`–`43` tidak ikut dipublikasikan ke repo/GitHub Pages publik, dan pasang `pypdf` di Python 3.14 sebelum aktivasi LaTeX `--strict`.
5. **Jalankan Pilot Teknis CPU (`2 vCPU / 4 GB RAM`)**: Inspeksi `state_dict` `Emotion2Vec+ Large`, profil 5 tahap latency & `Peak RSS` (verifikasi tidak OOM dan hitung *break-even duration*), serta uji diagnostik ranking transfer (`B5 top-K` vs `B2` vs `B3` vs `B5 bottom-K`).
