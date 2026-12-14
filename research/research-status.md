# Research Status & Validation Backlog

Pembaruan terakhir **2026-12-14**, Phase 7A pada baseline `a59dae3`. Scientific readiness **`READY_FOR_PHASE_7B_CONDITIONAL`**. Baca [completion report](batches/option-b-literature/completion-report.md) untuk audit korpus dan batas bukti.

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :--- |
| PDF fisik terverifikasi | **69** | 43 PUBLIC_ALLOWED dan 26 LOCAL_ONLY. [Manifest](corpus-access.json) |
| Entri katalog | **69** (38 Utama, 31 Pendukung) | 69/69 tersedia. [Katalog](../articles/proposal/article-list.md) |
| Telaah full-text | **69/69 COMPLETE** | 49 historis, 20 Batch H. |
| Kepemilikan review | **8 batch** | A–G historis dan H (`option-b-literature`). [Assignment](parallel-review-assignment.md) |
| Bukti terverifikasi | **409 VERIFIED, 0 PENDING** | Termasuk 35 baris baru; kutipan fisik diverifikasi pypdf dan pdftotext. [Matriks bukti](synthesis/evidence-matrix.md) |
| Kandidat P0 | **14/14 historis; 9/9 Batch H COMPLETE** | Delapan seed Batch H dan satu pembanding temporal baru yang dipromosikan. |
| Audit fisik dataset (Phase 5A) | **`2` korpus penuh diukur fisik + `2` terbatas metadata + `2` ditolak** | `Emo-DB` (`535` WAV) & `CREMA-D` (`7.442` WAV) `PHYSICALLY_AUDITED_FULL`; `IEMOCAP` & `MSP-IMPROV` `METADATA_ONLY_RESTRICTED`; `E-SERAVD` & `IndoWaveSentiment` `REJECTED_AS_PRIMARY_BENCHMARK` |
| Lead unik L01–L102 | **102** | 43 PDF_ACQUIRED, 26 PDF_LOCAL_ONLY, 8 PENDING_RIGHTS, 6 PENDING_FULLTEXT, 19 EXCLUDED. [Katalog lead](literature-leads.md) |
| **Pilot 6B (historis, development-only)** | `OPTION_B_PARTIAL_SUCCESS_READY_FOR_SUPERVISOR_FRAMING_DECISION` | P1 pass proxy, P2 speedup dibanding B0, P3 parsial, P4 recovery. RMS kontigu matched memberi point estimate lebih tinggi pada kedua korpus dan latensi lebih rendah. Gain vs A +11,79 pp (CREMA-D, kontigu) dan +6,39 pp (Emo-DB, stitched nonkontigu). [Rekonsiliasi pilot](batches/option-b-literature/pilot-6b-reconciliation.md) |
| **Verdict Ilmiah Phase 6 (Pilot Opsi A, Historis)** | **P1: `PASS_ON_PROXY`; P2-full: `PASS_SPEEDUP_ON_MULTI_CHUNK_PROXY_WITH_B3_AND_QUALITY_CAVEAT`; P3: `FAIL_VS_B3_RMS_BASELINE`; P4: `FAIL_DOMINATED_BY_CHUNKING_CONTEXT_LOSS`; Next: `OPTIONS_B_OR_C_REQUIRED_AFTER_OPTION_A_PILOT`** | Opsi A standar **NO-GO** (`CREMA-D B5 0,6776` vs `B3 0,6770`; `Emo-DB B5 0,8376` vs `B3 0,8589`; `B0->B1` `-15,1 pp` CREMA-D). Detail: [batches/mil-pilot/gate-evaluation-and-decision-memo.md](batches/mil-pilot/gate-evaluation-and-decision-memo.md) |
| **Publikasi publik** | **`NOT_READY`** | 15 PDF LOCAL_ONLY historis tracked; 11 PDF LOCAL_ONLY Batch H hanya di disk dan di-ignore checkout ini. Jalur Pages belum memakai public-mode end-to-end. [Audit](batches/option-b-literature/completion-report.md) |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold tetap nonaktif hingga Phase 4 & persetujuan pembimbing |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih |

## 2. Daftar Keputusan & Open Decisions (`DECIDED` / `PROPOSED` / `PENDING`)

Seluruh judul, metode, dataset, baseline, dan parameter eksperimen **belum dikunci (`PROPOSED`/`PENDING`)**; rekomendasi keputusan, jalur kontinjensi (Opsi A/B/C), dan patch untuk 4 dokumen kanonis dirangkum di [batches/gap-validation/decision-memo.md](batches/gap-validation/decision-memo.md) menunggu persetujuan pengguna dan pembimbing:

| Kategori | Item | Status | Keterangan & Referensi Audit |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Pengesahan resmi proposal oleh pembimbing tetap `PENDING`. |
| Arah pengembangan | **Opsi B dipilih pengguna** | `DECIDED` (arah kerja) | Persetujuan pembimbing, kekuatan bukti, judul, loss, dataset dan hipotesis tetap `PROPOSED`/`PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Tidak diubah pada tahap recovery; belum disahkan pembimbing. |
| Metode usulan | CtxMIL-Distill kandidat arah B, Opsi A baseline pilot historis, Opsi C fallback evaluatif | `PROPOSED` | Teacher target, arsitektur, loss dan kondisi utama akan dibahas berdasarkan [rekomendasi](batches/option-b-literature/methodology-recommendation.md). |
| Pembanding (`B0`–`B7`) | Inti D4 (`PROPOSED`): `B0`, `B1`, `B2` (random >=5 seed), `B3` (RMS), `B4` (clustering adaptation), `B5` (+ kontrol negatif `B5-bottom-K`), `B7` (contiguous adaptation); opsional `B_uniform` & diagnostik `B6` (LOO) | `PROPOSED` | Seluruh baseline memakai split SI, Mode A frozen head, & budget aktual setara; `B4`/`B7`/`B_uniform` dilabeli *adaptation*, bukan reproduksi ([decision-memo.md](batches/gap-validation/decision-memo.md) Sec. 4.3). |
| Chunking & Budget | Grid non-overlap `w_c in {1.0, 1.5, 2.0} s` (bukan produk Cartesian penuh); `3,0 s` hanya historis/stratum panjang; `ov = 50%` ablasi; `r = 0,50` utama, `0,25` stress test (K=1 mayoritas), `0,75` eksploratif; kontiguitas B5 vs B7 hanya pada `1 < K < N` (Emo-DB 76,45%, CREMA-D 88,23% pada `1,0 s, r = 0,50`) | `PROPOSED` / `PENDING` | Koreksi Phase 4B: [methodology-corrections.md](batches/design-alignment/methodology-corrections.md) C1-C4; [eligibility-audit.csv](batches/design-alignment/eligibility-audit.csv). |
| Paket Dataset | Tier 1: `CREMA-D` (7.442 file, 7.435 bersih pasca eksklusi 7 berkas terhitung, `91` spk) + `Emo-DB` (`535`, `10` spk); Tier 2: `IEMOCAP` (menunggu rilis); Tier 3: `MSP-IMPROV`; `31` & `32` ditolak | `PROPOSED` / `PENDING` | Manifest eksklusi: [crema-d-exclusion-manifest.csv](batches/design-alignment/crema-d-exclusion-manifest.csv); provenance mirror CREMA-D `PENDING`. |
| Audit Checkpoint | `emotion2vec/emotion2vec_plus_large` (HF commit `6c303ba9`, FunASR License v1.1, `embed_dim: 1024`, `162,14M` param aktual / `12` blok, 9 kelas) | **`VERIFIED_TECHNICAL` (Phase 5B P1: `PASS_ON_PROXY` / `PARTIAL` shared VPS)** | Diskrepansi `~300M` terselesaikan (`162,14M` param + `1,30 GB` dead `last_optimizer_state`); stock `AutoModel` OOM di 4 GB 0-swap -> wajib loader aman `weights_only=True`; batching `BATCHING_SAME_LENGTH_BUCKET_ONLY`; `POTENTIAL_OVERLAP` EmoBox tetap berlaku (wajib Mode A, tanpa *zero-shot*). Detail: [batches/technical-smoke-test/checkpoint-audit.md](batches/technical-smoke-test/checkpoint-audit.md) & historis [batches/dataset-feasibility/checkpoint-audit.md](batches/dataset-feasibility/checkpoint-audit.md). |
| Evaluasi & Statistik | Macro-F1, UAR, recall, p50/p95, RTF, RSS/cgroup HWM, sampel aktual dan Pareto | `PROPOSED` / `PENDING` | Unit inferensi mengikuti penutur/sesi aktual di split akhir. Head primer dan margin praktis perlu disepakati. [Patch usulan](batches/option-b-literature/canonical-patch-proposal.md) |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal resmi, persetujuan pembimbing | `PENDING` | Tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi Sebelum Pilot & Publikasi

1. **Konfirmasi desain dan framing Phase 7B**. Tinjau [patch usulan](batches/option-b-literature/canonical-patch-proposal.md), estimand bersama dan kontras minimum. [Decision register Phase 4B](batches/design-alignment/decision-register.md) merekam pilihan pilot historis.
2. **Tindakan Akses Dataset Pengguna (Paralel dengan Pilot)**:
   - Ajukan formulir rilis akademik resmi **IEMOCAP** (`sail.usc.edu/iemocap/`) dan opsional EULA **MSP-IMPROV** (UT Dallas) agar korpus berdurasi menengah-panjang (`mean 4,5 s`) dan korpus eksternal non-EmoBox tersedia untuk eksperimen penuh.
3. **Pengesahan pembimbing dan validasi akhir**. Keputusan framing, judul dan metode final tetap pending. Holdout CREMA-D fold 3–4 dan dua penutur Emo-DB tetap terkunci. Gunakan [rekonsiliasi pilot](batches/option-b-literature/pilot-6b-reconciliation.md) saat menyusun batas klaim.
4. **Remediasi Publikasi Publik (Tindakan Manual Pengguna sebelum Push/Deploy Publik)**: Backup lalu `git rm --cached` seluruh `15` PDF `LOCAL_ONLY` (`33-36, 39-49`), tambahkan pola ignore privat, bersihkan riwayat Git `main` (termasuk `f2fd134` yang sudah ter-push) & branch `gh-pages` (atau ubah visibilitas repo menjadi privat), serta integrasikan `--public-mode` ke `.github/workflows/deploy-pages.yml` ([p0-incremental/readiness-report.md](batches/p0-incremental/readiness-report.md)).
