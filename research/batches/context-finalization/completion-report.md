# Completion report — Phase 7B

Versi 7B.1 · 2026-12-14 · baseline/HEAD `acc53618b7cce2c707cb8d6a0497e98e969d9ef6`, `main`, origin/main setara saat fetch. **`READY_FOR_PHASE_8_DRAFT_CONDITIONAL`** untuk substansi draft privat. Satu rancangan utama, bukti yang dapat ditelusuri, dan outline Polinema tersedia. Persetujuan pembimbing dan protokol final `PENDING`, holdout `LOCKED`, publikasi `NOT_READY`.

[Judul usulan dan konteks](research-context-final.md) berfokus pada Teacher-Aligned MIL. Pilihan dokumentasi `PROPOSED` meliputi L1 34 fitur, cached LOO cross-fit dan KL-only; CtxMIL hybrid/kontekstual sebagai kandidat lanjutan. Estimand utama mean-seed Δ pooled Macro-F1 L1−RMS pada CREMA-D holdout, 1 s nonoverlap, r=0,50, cap valid exact, single crop, satu shared head `head_aug_contig_v2`. ALL adalah populasi primer dengan diagnostik per stratum. [Kontrak](method-contract.md), [matriks](experiment-matrix.md), [keputusan](decision-register.md).

Kontra-bukti dev tetap tercatat: RMS matched kontigu memberi point estimate lebih tinggi dan latency lebih rendah di kedua korpus. Perubahan desain baru pada cap dan head membatasi transfer angka Phase 6B. Risiko utama utility cached → crop, tail, label intended/perceived, dua penutur holdout Emo-DB dan overlap hulu. [Peta bukti](claim-evidence-map.md) membedakan temuan internal, hasil literatur dan inferensi desain.

## Pemeriksaan aktual

Perintah Python dijalankan dengan `PYTHONDONTWRITEBYTECODE=1` dalam venv audit yang telah tersedia. [Lingkungan, korpus dan hak akses](preflight-report.md).

| Pemeriksaan | Hasil |
| --- | --- |
| `git fetch origin`, status awal, divergence | Exit 0; main bersih saat mulai, 0/0 dengan origin/main |
| `python .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --check-corpus --json` | Exit 0; 69/69 terbaca, 38 Utama, 31 Pendukung, nol file hilang/ganda/rusak |
| `python .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict --json` | Exit 0; korpus lulus dan `no_active_documents`, tanpa prosa aktif yang diperiksa |
| `python research/batches/recovery/scripts/verify_evidence_matrix.py` | Exit 0; 409 VERIFIED, 0 PENDING, 69 PDF, nol collision, drift SHA, mismatch atau kegagalan pada pypdf/pdftotext |
| Audit inventaris dan SHA | 69 exact filenames, bytes, hashes dan page counts cocok dengan manifest; 69 folder dengan metadata/source/analysis. 43 PUBLIC_ALLOWED tracked, 15 LOCAL_ONLY historis tracked, 11 LOCAL_ONLY Batch H di-ignore. |
| Audit statis pilot | SHA-256 raw CPU 6B cocok dengan metadata, dan label kondisi/angka verifikasi memakai CSV, kode, laporan dan errata. Snapshot training/cache/prediksi privat tidak diverifikasi ulang. |
| Struktur proposal | DOCX Rev 3.1 + TOC Proposal 2 + scaffold dan preset diperiksa. Proposal tetap inactive/draft-template. |
| Audit akhir dokumentasi | `git diff --check` exit 0. Audit 21 berkas, 258 tautan path, 36 pemetaan bukti dan status index lulus. Verifikasi rumus cap untuk panjang 1–80.000 sampel pada empat rasio (320.000 kombinasi) lulus. Cakupan perubahan hanya dokumentasi riset. |
| NOT_RUN / N/A | Training, ekstraksi data, teacher inference, benchmark, evaluasi holdout, kompilasi LaTeX, build/sync web, paritas PDF aktif, deploy, commit dan push. |

## Berkas dan handoff

- Dua belas berkas baru dalam [paket Phase 7B](README.md): README, preflight, completion, konsolidasi konteks, decision register, method contract, experiment matrix, RQ traceability, claim evidence map, proposal outline, supervisor brief dan handoff.
- Dokumentasi kanonis diperbarui pada [requirements](../../research-requirements.md), [pipeline](../../system-pipeline.md), [metodologi](../../methodology.md), [statistik](../../statistical-analysis.md), [peta riset](../../README.md), [status](../../research-status.md), [changelog](../../change-log.md), [gap](../../synthesis/research-gap.md), dan anotasi [register Phase 4B](../design-alignment/decision-register.md).

Mulai pembahasan dari [brief pembimbing](supervisor-brief.md). [Handoff Phase 8](phase-8-handoff.md) merinci gate naskah dan checklist setelah instruksi terpisah. Publikasi memerlukan remediasi akses/riwayat/aset secara terpisah.
