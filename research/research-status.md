# Research Status & Validation Backlog

Pembaruan terakhir: **2026-12-10** (pasca **Incremental P0 Full-Text Review & Phase 4 Readiness** atas 3 P0 terakhir `47` MSMF-MIL, `48` Gil-Pita ATS, dan `49` Zhang Two-Stage MIL -> seluruh **`14/14` P0 `COMPLETE`**, **`49/49` PDF `COMPLETE`**, **`374/374` `VERIFIED`**).

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :--- |
| PDF fisik terverifikasi di `articles/proposal/` | **`49`** | `34` `PUBLIC_ALLOWED` + `15` `LOCAL_ONLY` (`33`–`36`, `39`–`49`); `0` SHA-256 drift, `0` corrupt, `pypdf_readable` (`research/corpus-access.json`) |
| Entri katalog di `articles/proposal/article-list.md` | **`49`** (`29` Utama, `20` Pendukung) | 100% `[x]` sinkron 1-ke-1 dengan disk; penulis ke-3 ID `17` (*Avinash Kumar Sharma*) sudah disinkronkan |
| Folder telaah full-text di `research/papers/` (di luar `_template/`) | **`49` dari `49`** | **`49` `COMPLETE`**, **`0` `PARTIAL`**, **`0` `UNREVIEWED`** |
| Batch review terintegrasi (`research/batches/`) | **`7` batch (`batch-a` sampai `batch-g`) + `dataset-feasibility` + `recovery` + `p0-incremental`** | Manifest assignment [`research/parallel-review-assignment.md`](parallel-review-assignment.md) lengkap (`1` owner/ID untuk `49/49` PDF) |
| Baris bukti di [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) | **`374` total (`374` `VERIFIED`, `0` `PENDING`)** | `374/374` lulus verifikasi verbatim independen dual-engine (`pypdf` + `pdftotext`), `0` collision ID, `0` mismatch paritas `analysis.md` |
| Cakupan kandidat P0 (`14` total) | **`14/14` lokal (`14` `COMPLETE`, `0` `PARTIAL`, `0` `PENDING_FULLTEXT`)** | `01-07, 33-36, 47, 48, 49` seluruhnya `COMPLETE`; klaim top-K 30% (`47`), angka 29% (`48`), & posisi pasca-encoder (`49`) teraudit penuh ([novelty-delta.md](batches/p0-incremental/novelty-delta.md)) |
| Audit fisik dataset (Phase 5A) | **`2` korpus penuh diukur fisik + `2` terbatas metadata + `2` ditolak** | `Emo-DB` (`535` WAV) & `CREMA-D` (`7.442` WAV) `PHYSICALLY_AUDITED_FULL`; `IEMOCAP` & `MSP-IMPROV` `METADATA_ONLY_RESTRICTED`; `E-SERAVD` & `IndoWaveSentiment` `REJECTED_AS_PRIMARY_BENCHMARK` |
| Total kandidat unik di [literature-leads.md](literature-leads.md) (`L01`–`L76`) | `76` | `34` `PDF_ACQUIRED`, `15` `PDF_LOCAL_ONLY`, `9` `PENDING_RIGHTS`, `5` `PENDING_FULLTEXT` (non-P0), `13` `EXCLUDED` |
| **Verdict Ilmiah Phase 4** | **`READY_FOR_GAP_REVIEW_CONDITIONAL`** | Seluruh `14/14` P0 & gate literatur lokal **PASS**; bersyarat karena akses fisik `IEMOCAP/MSP-IMPROV`, `POTENTIAL_OVERLAP` EmoBox, CPU smoke test `NOT_RUN`, & belum terujinya *ranking transfer* / *context-loss* ([p0-incremental/readiness-report.md](batches/p0-incremental/readiness-report.md)) |
| **Verdict Publikasi Publik (Terpisah)** | **`NOT_READY`** | `14` PDF `LOCAL_ONLY` sudah sempat ter-push di `origin/main` (`f2fd134`), `15` PDF `LOCAL_ONLY` (`33-36, 39-49`) ada di tree lokal, `deploy-pages.yml` (`build:ci`) belum mengaktifkan `--public-mode` end-to-end, & `gh-pages` memuat aset lama |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold tetap nonaktif hingga Phase 4 & persetujuan pembimbing |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih |

## 2. Daftar Keputusan & Open Decisions (`DECIDED` / `PROPOSED` / `PENDING`)

Seluruh judul, metode, dataset, baseline, dan parameter eksperimen **belum dikunci** dan menunggu review Phase 4 serta persetujuan pembimbing:

| Kategori | Item | Status | Keterangan & Referensi Audit |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Pengesahan resmi proposal oleh pembimbing tetap `PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Tidak diubah pada tahap recovery; belum disahkan pembimbing. |
| Metode usulan (`B5`) | Lightweight masked scalar attention MIL (`Ilse` Eq. 8/9 adaptasi multiclass CE) + *hard top-K* -> `Emotion2Vec+ Large` frozen | `PROPOSED` | Kontrak matematis kandidat & uji pilot tersedia di [batches/batch-b-mil/batch-summary.md](batches/batch-b-mil/batch-summary.md); wajib ablasi fitur ringan vs micro-CNN log-Mel (`34`) & uji transfer ranking. |
| Pembanding (`B0`–`B7`) | `B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering, `B6` signed LOO regressor, kandidat `B7` learned contiguous & opsional `B_uniform` | `PROPOSED` | Open decision Phase 4 (dari Batch A + P0 Incremental): naikkan `B4` (`04` budget-matched) ke inti, pertimbangkan `B7` (*learned contiguous*, konsep `01`), opsional `B_uniform` (konsep `48`/`05`), serta kontrol negatif `B5-bottom-K` ([novelty-delta.md](batches/p0-incremental/novelty-delta.md)). |
| Chunking & Budget | Durasi awal `3 s` (`PROPOSED`) **terbukti secara fisik kolaps (`65,4%-83,2% N=1`)** pada Emo-DB & CREMA-D; `ov=50%` memicu *overlap tax* (`> 1,0x B0`) | `PROPOSED` / `PENDING` | Open decision Phase 4: revisi grid ke `w_c in {1.0, 1.5, 2.0} s` non-overlap + stratifikasi panjang utterance (`<= 3 s` vs `> 3 s`), serta pertimbangkan korpus lebih panjang (`IEMOCAP`). |
| Audit Dataset | `CREMA-D` (`7.442` WAV, `91` spk, ODbL v1.0) & `Emo-DB` (`535` WAV, `10` spk) `PHYSICALLY_AUDITED_FULL`; `IEMOCAP` & `MSP-IMPROV` `METADATA_ONLY_RESTRICTED` | **`COMPLETE_CONDITIONAL` (Phase 5A)** | Ditemukan 1 berkas silent (`1076_MTI_SAD_XX.wav`) & 3 pasang duplikat SHA-256 lintas label di CREMA-D; `E-SERAVD` (`31`) & `IndoWaveSentiment` (`32`) ditolak sebagai benchmark utama ([dataset-audit.md](batches/dataset-feasibility/dataset-audit.md)). |
| Audit Checkpoint | `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba9`, FunASR License v1.1, `embed_dim: 1024`, 9 kelas) | `PARTIAL` (dokumen resmi diaudit; **CPU smoke test `NOT_RUN`**) | `02` Ma (2024) adalah `emotion2vec` base (~90M), bukan `Plus Large`; `POTENTIAL_OVERLAP` EmoBox pada IEMOCAP/CREMA-D/Emo-DB -> larangan klaim *zero-shot*, wajib Mode A (`extract_embedding=True` + head per fold); pilot CPU `torch`/`funasr` menunggu Phase 5B ([checkpoint-audit.md](batches/dataset-feasibility/checkpoint-audit.md)). |
| Evaluasi & Statistik | `Macro F1`, `UAR`, `p50/p95 latency`, `RTF`, `Peak RSS`, `Segment Reduction Rate`, `input_vs_B0_ratio`, audit faithfulness | `PROPOSED` / `PENDING` | Open decision Phase 4 ([statistical-protocol-proposal.md](batches/batch-f-statistics/statistical-protocol-proposal.md)): *speaker-clustered paired bootstrap* pada CREMA-D ($G = 91$) vs *per-fold paired bootstrap* + $K_{\text{Bonferroni}}$ pada IEMOCAP ($G = 5$); putuskan pemakaian $\Delta$ + 95% CI + Pareto vs TOST formal (butuh PDF TOST & margin pra-test). |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal resmi, persetujuan pembimbing | `PENDING` | Tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi Sebelum Pilot & Publikasi

1. **Jalankan Phase 4 (`04_RESEARCH_GAP_VALIDATION.md`) secara bersyarat**: Seluruh `14/14` P0 telah diaudit full-text (nol P0 paywalled tersisa). Putuskan paket dataset akhir, revisi grid durasi chunk (`1.0 / 1.5 / 2.0 s` non-overlap), komposisi baseline (`B0-B6` + `B7` contiguous + opsional `B_uniform` + kontrol negatif `B5-bottom-K`), protokol statistik (`CREMA-D` $G=91$ vs `IEMOCAP` $G=5$), serta rumusan batas klaim novelty tanpa klaim absolut/zero-shot.
2. **Tindakan Akses Dataset Pengguna (Opsional/Direkomendasikan)**:
   - Ajukan formulir rilis akademik resmi **IEMOCAP** (`sail.usc.edu/iemocap/`) dan opsional EULA **MSP-IMPROV** (UT Dallas) jika ingin benchmark berdurasi menengah-panjang dan korpus eksternal non-EmoBox.
3. **Jalankan Pilot Teknis CPU (`Phase 5B`, pasca-Phase 4)**: Pasang `torch` CPU + `funasr`/`modelscope` di virtualenv privat, inspeksi `state_dict` `Emotion2Vec+ Large`, ukur `Peak RSS` (`<= 4 GB`), latensi 5 tahap + *break-even* `K` (sekuensial vs batched) + durasi input aktual MIL (menggantikan estimasi *unpadded* simulasi Phase 5A), dan uji *ranking transfer* & *context-loss* (`B5 top-K` vs `B2/B3/B4/B7/B5 bottom-K`).
4. **Remediasi Publikasi Publik (Tindakan Manual Pengguna sebelum Push/Deploy Publik)**: Backup lalu `git rm --cached` seluruh `15` PDF `LOCAL_ONLY` (`33-36, 39-49`), tambahkan pola ignore privat, bersihkan riwayat Git `main` (termasuk `f2fd134` yang sudah ter-push) & branch `gh-pages` (atau ubah visibilitas repo menjadi privat), serta integrasikan `--public-mode` ke `.github/workflows/deploy-pages.yml` ([p0-incremental/readiness-report.md](batches/p0-incremental/readiness-report.md)).
