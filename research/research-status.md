# Research Status & Validation Backlog

Pembaruan terakhir: **2026-12-10** (pasca **Recovery Terpadu Phase 2B-3H & Readiness Gate Phase 4** mencakup seluruh `7` batch `batch-a` sampai `batch-g`, perbaikan `14` baris Batch A, intake 3 paper primer dataset `44-46`, dan audit fisik dataset Phase 5A).

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :--- |
| PDF fisik terverifikasi di `articles/proposal/` | **`46`** | `34` `PUBLIC_ALLOWED` + `12` `LOCAL_ONLY` (`33`–`36`, `39`–`46`); `0` SHA-256 drift, `0` corrupt, `pypdf_readable` (`research/corpus-access.json`) |
| Entri katalog di `articles/proposal/article-list.md` | **`46`** (`26` Utama, `20` Pendukung) | 100% `[x]` sinkron 1-ke-1 dengan disk; penulis ke-3 ID `17` (*Avinash Kumar Sharma*) sudah disinkronkan |
| Folder telaah full-text di `research/papers/` (di luar `_template/`) | **`46` dari `46`** | **`46` `COMPLETE`**, **`0` `PARTIAL`**, **`0` `UNREVIEWED`** |
| Batch review terintegrasi (`research/batches/`) | **`7` batch (`batch-a` sampai `batch-g`) + `dataset-feasibility` + `recovery`** | Manifest assignment [`research/parallel-review-assignment.md`](parallel-review-assignment.md) lengkap (`1` owner/ID untuk `46/46` PDF) |
| Baris bukti di [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) | **`338` total (`338` `VERIFIED`, `0` `PENDING`)** | `338/338` lulus verifikasi verbatim independen dual-engine (`pypdf` + `pdftotext`), `0` collision ID, `0` mismatch paritas `analysis.md` |
| Cakupan kandidat P0 (`14` total) | **`11` lokal (`11` `COMPLETE`, `0` `PARTIAL`), `3` `PENDING_FULLTEXT`** | `01, 02, 03, 04, 05, 06, 07, 33, 34, 35, 36` `COMPLETE`; `L07, L28, L43` tetap paywalled (OpenAlex `is_oa: false`, arXiv `0`) |
| Audit fisik dataset (Phase 5A) | **`2` korpus penuh diukur fisik + `2` terbatas metadata + `2` ditolak** | `Emo-DB` (`535` WAV) & `CREMA-D` (`7.442` WAV) `PHYSICALLY_AUDITED_FULL`; `IEMOCAP` & `MSP-IMPROV` `METADATA_ONLY_RESTRICTED`; `E-SERAVD` & `IndoWaveSentiment` `REJECTED_AS_PRIMARY_BENCHMARK` |
| Total kandidat unik di [literature-leads.md](literature-leads.md) (`L01`–`L76`) | `76` | `34` `PDF_ACQUIRED`, `12` `PDF_LOCAL_ONLY`, `7` `PENDING_RIGHTS`, `10` `PENDING_FULLTEXT`, `13` `EXCLUDED` |
| **Verdict Ilmiah Phase 4** | **`READY_FOR_GAP_REVIEW_CONDITIONAL`** | Memenuhi semua gate ilmiah lokal; bersyarat karena `3` P0 paywalled, akses `IEMOCAP/MSP-IMPROV`, `POTENTIAL_OVERLAP` EmoBox, & CPU smoke test `NOT_RUN` ([readiness-report.md](batches/recovery/readiness-report.md)) |
| **Verdict Publikasi Publik (Terpisah)** | **`NOT_READY`** | Gate fail-closed sudah diimplementasikan di `sync_docs.py` (`--public-mode`), namun `9` PDF `LOCAL_ONLY` (`33-36, 39-43`) masih ter-track di riwayat Git `main`, `3` PDF `LOCAL_ONLY` baru (`44-46`) ada di disk, & `gh-pages` memuat aset lama |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold tetap nonaktif hingga Phase 4 & persetujuan pembimbing |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih |

## 2. Daftar Keputusan & Open Decisions (`DECIDED` / `PROPOSED` / `PENDING`)

Seluruh judul, metode, dataset, baseline, dan parameter eksperimen **belum dikunci** dan menunggu review Phase 4 serta persetujuan pembimbing:

| Kategori | Item | Status | Keterangan & Referensi Audit |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Pengesahan resmi proposal oleh pembimbing tetap `PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Tidak diubah pada tahap recovery; belum disahkan pembimbing. |
| Metode usulan (`B5`) | Lightweight masked scalar attention MIL (`Ilse` Eq. 8/9 adaptasi multiclass CE) + *hard top-K* -> `Emotion2Vec+ Large` frozen | `PROPOSED` | Kontrak matematis kandidat & uji pilot tersedia di [batches/batch-b-mil/batch-summary.md](batches/batch-b-mil/batch-summary.md); wajib ablasi fitur ringan vs micro-CNN log-Mel (`34`) & uji transfer ranking. |
| Pembanding (`B0`–`B6`) | `B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering, `B6` signed LOO regressor | `PROPOSED` | Open decision Phase 4 (dari Batch A): menaikkan `B4` (clustering `04`) ke pembanding inti & menambahkan pembanding *learned contiguous pre-selection* budget-matched (`01` Zhao 2026). |
| Chunking & Budget | Durasi awal `3 s` (`PROPOSED`) **terbukti secara fisik kolaps (`65,4%-83,2% N=1`)** pada Emo-DB & CREMA-D; `ov=50%` memicu *overlap tax* (`> 1,0x B0`) | `PROPOSED` / `PENDING` | Open decision Phase 4: revisi grid ke `w_c in {1.0, 1.5, 2.0} s` non-overlap + stratifikasi panjang utterance (`<= 3 s` vs `> 3 s`), serta pertimbangkan korpus lebih panjang (`IEMOCAP`). |
| Audit Dataset | `CREMA-D` (`7.442` WAV, `91` spk, ODbL v1.0) & `Emo-DB` (`535` WAV, `10` spk) `PHYSICALLY_AUDITED_FULL`; `IEMOCAP` & `MSP-IMPROV` `METADATA_ONLY_RESTRICTED` | **`COMPLETE_CONDITIONAL` (Phase 5A)** | Ditemukan 1 berkas silent (`1076_MTI_SAD_XX.wav`) & 3 pasang duplikat SHA-256 lintas label di CREMA-D; `E-SERAVD` (`31`) & `IndoWaveSentiment` (`32`) ditolak sebagai benchmark utama ([dataset-audit.md](batches/dataset-feasibility/dataset-audit.md)). |
| Audit Checkpoint | `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba9`, FunASR License v1.1, `embed_dim: 1024`, 9 kelas) | `PARTIAL` (dokumen resmi diaudit; **CPU smoke test `NOT_RUN`**) | `02` Ma (2024) adalah `emotion2vec` base (~90M), bukan `Plus Large`; `POTENTIAL_OVERLAP` EmoBox pada IEMOCAP/CREMA-D/Emo-DB -> larangan klaim *zero-shot*, wajib Mode A (`extract_embedding=True` + head per fold); pilot CPU `torch`/`funasr` menunggu Phase 5B ([checkpoint-audit.md](batches/dataset-feasibility/checkpoint-audit.md)). |
| Evaluasi & Statistik | `Macro F1`, `UAR`, `p50/p95 latency`, `RTF`, `Peak RSS`, `Segment Reduction Rate`, `input_vs_B0_ratio`, audit faithfulness | `PROPOSED` / `PENDING` | Open decision Phase 4 ([statistical-protocol-proposal.md](batches/batch-f-statistics/statistical-protocol-proposal.md)): *speaker-clustered paired bootstrap* pada CREMA-D ($G = 91$) vs *per-fold paired bootstrap* + $K_{\text{Bonferroni}}$ pada IEMOCAP ($G = 5$); putuskan pemakaian $\Delta$ + 95% CI + Pareto vs TOST formal (butuh PDF TOST & margin pra-test). |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal resmi, persetujuan pembimbing | `PENDING` | Tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi Sebelum Pilot & Publikasi

1. **Jalankan Phase 4 (`04_RESEARCH_GAP_VALIDATION.md`) secara bersyarat**: Putuskan paket dataset akhir, revisi grid durasi chunk (`1.0 / 1.5 / 2.0 s` non-overlap), komposisi baseline (`B0-B6` + *learned contiguous*), protokol statistik (`CREMA-D` $G=91$ vs `IEMOCAP` $G=5$), serta rumusan batas klaim novelty terhadap 3 P0 paywalled (`L07, L28, L43`).
2. **Tindakan Akses Pengguna (Opsional/Direkomendasikan)**:
   - Ajukan formulir rilis akademik **IEMOCAP** (`sail.usc.edu/iemocap/`) dan opsional EULA **MSP-IMPROV** (UT Dallas) jika ingin benchmark berdurasi menengah-panjang dan korpus eksternal non-EmoBox.
   - Bila tersedia akses perpustakaan kampus, unduh legal PDF `L07` (MSMF-MIL), `L43` (Zhang 2026), dan `L28` (Gil-Pita 2025) sebagai `LOCAL_ONLY` sebelum finalisasi BAB II.
3. **Jalankan Pilot Teknis CPU (`Phase 5B`, pasca-Phase 4)**: Pasang `torch` CPU + `funasr`/`modelscope` di virtualenv privat, inspeksi `state_dict` `Emotion2Vec+ Large`, ukur `Peak RSS` (`<= 4 GB`), latensi 5 tahap + *break-even* `K` (sekuensial vs batched), dan uji *ranking transfer* (`B5 top-K` vs `B2/B3/B5 bottom-K`).
4. **Remediasi Publikasi Publik (Tindakan Manual Pengguna sebelum Push/Deploy Publik)**: Backup lalu `git rm --cached` `9` PDF `LOCAL_ONLY` lama (`33-36, 39-43`), tambahkan pola ignore privat untuk `12` PDF `LOCAL_ONLY` (`33-36, 39-46`), bersihkan riwayat Git/aset lama `gh-pages`, dan aktifkan `--public-mode` saat build publik ([readiness-report.md](batches/recovery/readiness-report.md)).
