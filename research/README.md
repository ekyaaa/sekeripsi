# Peta Otoritas & Navigasi Konteks Penelitian (`research/`)

Direktori ini adalah *Single Source of Truth* (SSOT) berbentuk Markdown untuk seluruh keputusan arah penelitian, rancangan eksperimen, rencana evaluasi dan statistik, pelacakan literatur, dan status validasi skripsi D4 Teknik Informatika Politeknik Negeri Malang.

## 1. Rantai Otoritas Satu Arah

```text
articles/proposal/*.pdf (bukti ilmiah terverifikasi)
        +
research/*.md (keputusan & rancangan penelitian)
        ->
latex/<doc-slug>/*.tex + references.bib + citations-evidence.json (hanya saat aktif)
        ->
web/ (pratinjau web interaktif hasil sinkronisasi deterministik)
```

- **PDF lokal (`articles/proposal/`)** adalah satu-satunya sumber bukti ilmiah yang sah untuk sitasi naskah.
- **Markdown (`research/`)** adalah sumber tunggal untuk keputusan arah riset, arsitektur pipeline, protokol eksperimen, dan status validasi.
- **LaTeX (`latex/proposal/`)** saat ini berstatus `inactive` (scaffold kosong) dan belum berisi naskah BAB I sampai IV substantif.
- **Website (`web/`)** adalah lapisan turunan otomatis dan menampilkan *empty state* selama nol dokumen LaTeX aktif.

## 2. Urutan Baca Kanonis

Untuk Phase 7B, mulai dari [penyelesaian Phase 7A](batches/option-b-literature/completion-report.md), [matriks pembanding](batches/option-b-literature/closest-work-matrix.md) dan [errata pilot](batches/option-b-literature/pilot-6b-reconciliation.md). Opsi B adalah arah kerja pilihan pengguna. Korpus Phase 7A terdiri dari 69 PDF COMPLETE dengan 409 bukti VERIFIED, termasuk 20 PDF dan 35 bukti baru.

Baca dokumen dalam urutan berikut agar tidak terjadi tafsir ganda:

1. [research-requirements.md](research-requirements.md): arah pivot, identitas akademik, judul kerja sementara, masalah, rumusan masalah, tujuan, hipotesis kerja, non-goals, dan definisi status.
2. [system-pipeline.md](system-pipeline.md): alur teknis pipeline SER yang diusulkan, pemisahan training vs inference, kontrol backbone beku, serta peran aplikasi Luna/EVA sebagai motivasi deployment semata.
3. [methodology.md](methodology.md): kandidat dataset, protokol chunking, formulasi MIL dan pembanding selector, baseline `B0-B6`, variasi budget, kontrol benchmark CPU, protokol split anti-leakage, serta matriks risiko.
4. [statistical-analysis.md](statistical-analysis.md): metrik kualitas dan efisiensi, unit analisis anti-pseudoreplikasi, perbandingan berpasangan, interval kepercayaan, non-inferiority yang harus ditetapkan di awal, dan pelaporan hasil negatif.
5. [synthesis/research-gap.md](synthesis/research-gap.md) dan [batches/gap-validation/decision-memo.md](batches/gap-validation/decision-memo.md): sintesis gap tervalidasi Phase 4 berbasis bukti lintas batch (`49/49` PDF, `14/14` P0, `374/374` `VERIFIED`), pembanding terdekat, kontra-bukti, batas klaim, opsi kontribusi A/B/C, kriteria Go/No-Go pilot, dan rekomendasi patch kanonis (seluruh keputusan tetap `PROPOSED` menunggu persetujuan pengguna/pembimbing).
6. [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md): matriks bukti verbatim per halaman PDF fisik 1-based terintegrasi dari seluruh batch review (A-G) dengan verifikasi dual-engine `pypdf` + `pdftotext`.
7. [literature-leads.md](literature-leads.md): master katalog kandidat literatur terdeduplikasi (`PDF_ACQUIRED`, `PDF_LOCAL_ONLY`, `PENDING_RIGHTS`, `PENDING_FULLTEXT`, `EXCLUDED`) dan pertanyaan audit.
8. [pdf-acquisition-report.md](pdf-acquisition-report.md), [corpus-access.json](corpus-access.json), dan [parallel-review-assignment.md](parallel-review-assignment.md): laporan akuisisi PDF legal, SHA-256, manifest hak akses (`PUBLIC_ALLOWED` vs `LOCAL_ONLY`), cakupan `G1`–`G8`, dan kepemilikan review per ID.
9. [research-status.md](research-status.md), [batches/gap-validation/decision-memo.md](batches/gap-validation/decision-memo.md), [batches/design-alignment/decision-register.md](batches/design-alignment/decision-register.md) (kontrak pilot: [pilot-contract.md](batches/design-alignment/pilot-contract.md); koreksi: [methodology-corrections.md](batches/design-alignment/methodology-corrections.md)), [batches/technical-smoke-test/cpu-feasibility-report.md](batches/technical-smoke-test/cpu-feasibility-report.md) (Phase 5B), [batches/mil-pilot/completion-report.md](batches/mil-pilot/completion-report.md) (Phase 6 Opsi A historis), **[batches/mil-pilot-option-b/option-b-gate-evaluation-and-decision-memo.md](batches/mil-pilot-option-b/option-b-gate-evaluation-and-decision-memo.md)** (Phase 6B Opsi B: [option-b-quality-and-diagnostics-report.md](batches/mil-pilot-option-b/option-b-quality-and-diagnostics-report.md), [option-b-cpu-efficiency-report.md](batches/mil-pilot-option-b/option-b-cpu-efficiency-report.md)), serta [batches/p0-incremental/readiness-report.md](batches/p0-incremental/readiness-report.md): ringkasan historis sebelum Batch H (`49/49` PDF, `14/14` P0 `COMPLETE`, `374/374` `VERIFIED`), verdict Phase 6B (`OPTION_B_PARTIAL_SUCCESS_READY_FOR_SUPERVISOR_FRAMING_DECISION`), status publikasi terpisah (`NOT_READY`), dan backlog validasi.
10. [search-log.md](search-log.md) dan [change-log.md](change-log.md): catatan provenance pencarian dan log perubahan substansial.

## 3. Definisi Label Status

Pisahkan secara tegas antara status keputusan rancangan dan status bukti ilmiah:

| Label | Makna |
| :--- | :--- |
| `DECIDED` | Keputusan kerja yang ditetapkan pengguna (misalnya arah pivot ke SER), **bukan** bukti pengesahan dosen pembimbing, penguji, atau institusi. |
| `PROPOSED` | Usulan rancangan awal (judul kerja, arsitektur selector, dataset, baseline, metrik, budget, RQ, hipotesis) yang belum diuji dan belum disahkan pembimbing. |
| `PENDING` | Item yang belum tersedia, belum diaudit, atau belum dikonfirmasi (akses dataset, audit checkpoint, pembahas, jadwal resmi, verifikasi full-text paper). |
| `VERIFIED` | Khusus bukti ilmiah yang dibaca langsung dari PDF fisik di `articles/proposal/` dengan nomor halaman fisik 1-based dan kutipan verbatim yang tervalidasi. |

## 4. Aturan Kerja Riset

- Dilarang menyitasi atau mengklaim temuan dari artikel yang belum memiliki PDF fisik di `articles/proposal/`.
- Dilarang memperlakukan ringkasan Consensus atau daftar [literature-leads.md](literature-leads.md) sebagai bukti primer.
- Dilarang mengklaim kebaruan (*novelty*) sudah terbukti sebelum penelusuran full-text dan perbandingan dengan studi terdekat selesai.
- Dilarang mengarang angka performa, parameter checkpoint, distribusi durasi dataset, atau hasil eksperimen.
- Setiap templat kosong eksperimen disimpan di [templates/](templates/), dan templat catatan telaah paper disimpan di [papers/_template/](papers/_template/).
