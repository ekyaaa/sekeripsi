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

Mulai dari [paket Phase 7B](batches/context-finalization/README.md) dan [brief pembimbing](batches/context-finalization/supervisor-brief.md). Opsi B adalah arah kerja pilihan pengguna. Spesifikasi penelitian berikut berstatus `PROPOSED`.

1. [Research requirements](research-requirements.md) — judul kerja, RQ, kontribusi dan lingkup.
2. [Pipeline](system-pipeline.md) dan [metodologi](methodology.md) — teacher offline, inference online, dataset, split, head dan sample cap. [Kontrak metode](batches/context-finalization/method-contract.md) merinci algoritme, [matriks](batches/context-finalization/experiment-matrix.md) memetakan kondisi.
3. [Statistik](statistical-analysis.md) dan [traceability](batches/context-finalization/rq-traceability.md) — ΔF1 primer, 36/2 penutur holdout dan protokol CPU.
4. [Gap](synthesis/research-gap.md), [delta kebaruan](batches/option-b-literature/novelty-delta.md), [peta klaim](batches/context-finalization/claim-evidence-map.md) dan [matriks bukti](synthesis/evidence-matrix.md) — framing dan bukti. [Preflight Phase 7B](batches/context-finalization/preflight-report.md) memisahkan 69 PDF lokal dan 58 tracked di baseline.
5. [Katalog lead](literature-leads.md), [akuisisi](pdf-acquisition-report.md), [akses PDF](corpus-access.json), [assignment](parallel-review-assignment.md) dan [search log](search-log.md) — provenance.
6. **Referensi historis** — [gap Phase 4](batches/gap-validation/decision-memo.md), [keputusan Phase 4B](batches/design-alignment/decision-register.md) dan [kontrak pilot](batches/design-alignment/pilot-contract.md); [5A](batches/dataset-feasibility/completion-report.md), [5B](batches/technical-smoke-test/completion-report.md), [Opsi A 6A](batches/mil-pilot/completion-report.md), [Opsi B 6B](batches/mil-pilot-option-b/README.md) dan [errata 7A](batches/option-b-literature/pilot-6b-reconciliation.md).
7. [Status](research-status.md), [register 7B](batches/context-finalization/decision-register.md), [change log](change-log.md) dan [handoff Phase 8](batches/context-finalization/phase-8-handoff.md).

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
