# Status penelitian dan backlog

Pembaruan 2026-12-14 · Phase 7B · baseline `acc5361`. [Completion](batches/context-finalization/completion-report.md), [register](batches/context-finalization/decision-register.md).

| Gate | Status dan kondisi |
| --- | --- |
| Arah penelitian | `DECIDED` pengguna: pivot SER, Opsi B teacher-aligned dan konsolidasi Phase 7B. |
| Kesiapan draft privat | `READY_FOR_PHASE_8_DRAFT_CONDITIONAL`. RQ, rancangan, outline dan bukti tersedia. Phase 8 memuat draf BAB I–IV atas arahan pengguna. Usulan jadwal Januari–April 2027 mengikuti rentang empat bulan dari proposal sebelumnya. |
| Persetujuan akademik | `PENDING`. Judul, metode, label, estimand, margin bila relevan, pengesahan dan jadwal resmi dibahas dengan pembimbing. |
| Evaluasi akhir | `PENDING`. Holdout terkunci. Usulan CREMA-D 36 penutur primer, Emo-DB dua penutur pendukung deskriptif. IEMOCAP/MSP-IMPROV pending akses. |
| Publikasi | `NOT_READY`. 15 PDF LOCAL_ONLY historis tracked dan aset lama terdeteksi pada gh-pages; public-mode belum teruji. [Preflight](batches/context-finalization/preflight-report.md). |

## Inventaris dan hasil historis

- Korpus Phase 7B 69 PDF lokal, 38 Utama dan 31 Pendukung, 43 PUBLIC_ALLOWED/26 LOCAL_ONLY, 58 PDF tracked. 69 folder telaah lengkap, 409 bukti VERIFIED dan 0 PENDING. Status P0 dari Phase 7A: 14/14 historis dan 9/9 Batch H complete; FastSHAP P1 pending full-text. [Preflight](batches/context-finalization/preflight-report.md), [katalog lead](literature-leads.md), [korpus](corpus-access.json).
- Phase 5A mengaudit dua korpus penuh, dua restricted via metadata, dan dua kandidat ditolak sebagai sumber primer. Phase 5B menemukan `PASS_ON_PROXY` dan keterbatasan di VPS shared; loader aman dan 162.140.185 parameter checkpoint terukur. [5A](batches/dataset-feasibility/completion-report.md), [5B](batches/technical-smoke-test/completion-report.md).
- Phase 6A Opsi A: pass proxy dan speedup multi-chunk terhadap B0, nilai tambah atas RMS tidak bertahan, dan kualitas turun pada pipeline independent. Next saat itu `OPTIONS_B_OR_C_REQUIRED_AFTER_OPTION_A_PILOT`. [Memo 6A](batches/mil-pilot/gate-evaluation-and-decision-memo.md).
- Phase 6B Opsi B: `OPTION_B_PARTIAL_SUCCESS_READY_FOR_SUPERVISOR_FRAMING_DECISION`. Head matched kontigu RMS lebih cepat dan memiliki point estimate lebih tinggi pada dua dev corpus. Nilai terbaik Emo-DB 0,9015 pada learned stitched nonkontigu. [Errata](batches/option-b-literature/pilot-6b-reconciliation.md).
- Phase 7A `READY_FOR_PHASE_7B_CONDITIONAL`: Zhao dan SCSampler membatasi klaim kebaruan. [Laporan 7A](batches/option-b-literature/completion-report.md).

## Berikutnya

Tinjau [brief](batches/context-finalization/supervisor-brief.md), [kontrak](batches/context-finalization/method-contract.md) serta [handoff](batches/context-finalization/phase-8-handoff.md) untuk keputusan desain, akses, jadwal dan otorisasi berikutnya. Draf LaTeX proposal tersedia untuk konsultasi dengan status belum disahkan. Penyiapan publikasi memerlukan keputusan terpisah atas akses, riwayat Git dan aset Pages.
