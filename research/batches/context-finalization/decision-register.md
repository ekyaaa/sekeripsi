# Register keputusan Phase 7B

Versi 7B.1. Status adalah kewenangan keputusan, bukan hasil uji. [Register Phase 4B](../design-alignment/decision-register.md) tetap merekam konteks historis.

| ID | Keputusan / default | Status | Pemilik keputusan | Dasar dan alternatif | Gate |
| --- | --- | --- | --- | --- | --- |
| P7B-01 | Pivot SER dan learned audio selection | DECIDED | Pengguna | D01 Phase 4B | Dasar draft |
| P7B-02 | Opsi B arah kerja; A baseline historis; C fallback | DECIDED | Pengguna | Mandat dan [Phase 7A](../option-b-literature/completion-report.md) | Dasar draft |
| P7B-03 | Konsolidasi konteks Phase 7B | DECIDED | Pengguna | Mandat Phase 7B | Lingkup kerja saat ini |
| P7B-04 | Judul teacher-aligned tanpa wajib CtxMIL; varian contextual atau fallback evaluatif bersyarat | PROPOSED | Pembimbing dan pengguna | [Konteks](research-context-final.md) | Diskusi judul resmi |
| P7B-05 | RQ1 L1 vs RMS, CREMA-D ALL, cap/head/policy sama | PROPOSED | Pembimbing | [Kontra-bukti pilot](../option-b-literature/pilot-6b-reconciliation.md); head0/matched sekunder | Pra-test |
| P7B-06 | 34 DSP, cached LOO OOF, KL-only; ladder L2–L5 eksploratif | PROPOSED | Pembimbing | [Rekomendasi 7A](../option-b-literature/methodology-recommendation.md); hybrid untuk replikasi | Pra-test |
| P7B-07 | w=1 s, r=0,50, minimum window cap dan crop awal; head_aug_contig_v2 full+uniform crop | PROPOSED | Pembimbing | [Kontrak](method-contract.md); natural-K/no-tail dan head historis sensitivitas | Pra-test |
| P7B-08 | CREMA-D intended primer, Emo-DB deskriptif; split historis; cross-fit dan refit train-only | PROPOSED | Pembimbing dan pengguna | [Split](../mil-pilot/dataset-split-report.md); perceived endpoint terpisah jika disetujui | Pra-test |
| P7B-09 | Satu kontras primer, clustered paired CI 95%, sekunder eksploratif; CPU proxy | PROPOSED | Pembimbing | [Statistik](../../statistical-analysis.md); opsi Holm jika keluarga disepakati | Pra-test |
| P7B-10 | Ambang praktis serta margin bila NI/TOST diadopsi | PENDING | Pembimbing | Butuh justifikasi, dukungan jumlah klaster dan rujukan lokal tambahan bila diadopsi | Pra-test untuk klaim tersebut |
| P7B-11 | Judul resmi, pengesahan rancangan dan data administrasi | PENDING | Pembimbing dan institusi | [Outline](proposal-outline.md); konfirmasi nama prodi, pembahas, jadwal | Pengesahan, bukan kendala diskusi |
| P7B-12 | Sesuaikan protokol final lalu otorisasi holdout | PENDING | Pengguna dan pembimbing | Verifikasi manifest, lineage dan semua keputusan pra-test | Evaluasi final saja |
| P7B-13 | Akses IEMOCAP/MSP-IMPROV dan izin benchmark VPS | PENDING | Pengguna dan pemilik data/layanan | [Metodologi](../../methodology.md); dapat memakai CREMA-D dan proxy tanpa tambahan itu | Opsional |
| P7B-14 | Instruksi menulis Phase 8 dan gate proyek | PENDING | Pengguna; pengesahan sesuai pembimbing | [Handoff](phase-8-handoff.md) | Aktivasi naskah |
| P7B-15 | Remediasi akses/riwayat/aset dan audit public-mode | PENDING | Pengguna | [Preflight](preflight-report.md), [audit publikasi](../p0-incremental/readiness-report.md) | Publikasi terpisah |

## Resolusi perbedaan dengan catatan lama

- D02/D03/D09/D10 Phase 4B merekam Opsi A, judul lama, konfigurasi B5/B7 dan head1. Untuk usulan baru gunakan P7B-04–07; B7 adalah policy dan harus diberi label independent atau single crop. D14 pernah menandai provenance mirror pending; Phase 6 menguji SHA dev dan ukuran semua file, bukan SHA holdout.
- Statistik awal menyebut G=91/10 sebagai ukuran korpus penuh. Usulan holdout memakai G=36/2; development historis G=55/8.
- 7A merekomendasikan head bersama dengan uniform crop untuk rancangan baru. 6B memakai uniform stitched; v2 mendapat label baru dan angka historis tetap milik head lama.
- Angka 0,9015 Emo-DB adalah nonkontigu matched dan angka parameter 36.999/37.064 mengikuti audit kode. Alasan pemulihan pipeline dan reproduksi tetap dibatasi di [errata](../option-b-literature/pilot-6b-reconciliation.md). Contoh Proposal 2 mengelompokkan metode di 3.2, sedangkan scaffold lokal memisah 3.2–3.5; outline mengikuti scaffold yang diaudit dan mencatat konfirmasi bila diperlukan.
