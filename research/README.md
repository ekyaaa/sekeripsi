# NexLeads Research Workspace (Single Source of Truth)

Direktori `research/` adalah sumber kebenaran kanonis untuk keputusan arah penelitian, arsitektur sistem pendukung, desain eksperimen, rencana analisis statistik, sintesis gap, dan pemetaan bukti literatur.

Prinsip alur data repositori:

```text
articles/proposal/*.pdf (bukti ilmiah) + research/*.md (keputusan & rancangan) -> latex/<doc-slug>/*.tex -> web/
```

PDF fisik di `articles/proposal/` merupakan sumber bukti ilmiah, sedangkan dokumen Markdown di `research/` merupakan sumber keputusan dan rancangan penelitian. Keduanya tidak saling menggantikan.

## Urutan Baca Wajib untuk AI Agent

1. [research-requirements.md](research-requirements.md): otoritas judul kerja, identitas peneliti, ruang lingkup, rumusan masalah, tujuan, hipotesis ringkas, batasan, dan expected outputs.
2. [business-logic.md](business-logic.md): otoritas alur operasional NexLeads sebagai sistem pendukung, metode pendukung, konfigurasi bisnis, output operasional, dan definisi audit trail.
3. [methodology.md](methodology.md): otoritas alur eksperimen, taksonomi blok konteks, matriks kondisi ablation (E0 sampai E6), kontrol dataset, variabel, protokol human evaluation, dan audit faktualitas/faithfulness.
4. [statistical-analysis.md](statistical-analysis.md): otoritas rencana pemodelan statistik (CLMM), estimand, inter-rater agreement, planned contrasts, power analysis, dan batas interpretasi.
5. [synthesis/research-gap.md](synthesis/research-gap.md): otoritas kandidat research gap dan pemosisian terhadap penelitian terdekat.
6. [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md): otoritas pemetaan keputusan/klaim ke artikel PDF, halaman fisik 1-based, kutipan verbatim, dan status verifikasi.
7. [research-status.md](research-status.md): status korpus literatur, status naskah, serta daftar keputusan `PROPOSED`/`PENDING` dan ketidakpastian metodologis.
8. [../articles/proposal/article-list.md](../articles/proposal/article-list.md): katalog korpus literatur PDF yang dilindungi (ID `01` sampai `78`).

## Peta Otoritas File

| File | Otoritas Kanonis | Catatan |
| :--- | :--- | :--- |
| [research-requirements.md](research-requirements.md) | Judul, scope, RQ, tujuan, hipotesis, batasan | Satu-satunya definisi kanonis judul dan scope |
| [business-logic.md](business-logic.md) | Pipeline operasional NexLeads & sistem pendukung | Bukan objek evaluasi end-to-end |
| [methodology.md](methodology.md) | Taksonomi, kondisi E0-E6, dataset, kontrol, evaluasi | Menautkan analisis ke `statistical-analysis.md` |
| [statistical-analysis.md](statistical-analysis.md) | Model CLMM, estimand, power, fallback, guardrails | Menautkan desain ke `methodology.md` |
| [synthesis/research-gap.md](synthesis/research-gap.md) | Kandidat gap & pembanding penelitian terdekat | Status klaim gap menunggu verifikasi full-text |
| [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) | Pemetaan klaim ke PDF fisik, halaman, dan kutipan | Hanya bukti yang diperiksa langsung diberi `VERIFIED` |
| [papers/](papers/) | Catatan telaah full-text per artikel korpus baru | Gunakan templat di [papers/_template/](papers/_template/) |
| [research-status.md](research-status.md) | Status progres & daftar ketidakpastian terbuka | Sumber daftar item `PROPOSED`/`PENDING` |
| [search-log.md](search-log.md) | Catatan provenance korpus & pencarian aktual | Tidak mencatat pencarian yang belum dilakukan |
| [change-log.md](change-log.md) | Riwayat migrasi dan perubahan substansial | Ringkas, tanpa duplikasi konteks lama |

## Konvensi Label Status

Status keputusan desain harus dibedakan secara tegas dari status bukti ilmiah:

- `DECIDED`: arah atau pilihan utama yang sudah ditetapkan pengguna saat ini (bukan klaim persetujuan administratif dosen).
- `PROPOSED`: rancangan kerja metodologis/teknis yang masih perlu ditinjau, diuji lewat pilot, atau disetujui.
- `VERIFIED`: bukti artikel yang telah diperiksa langsung pada berkas PDF fisik lokal di `articles/proposal/` beserta halaman fisik 1-based dan kutipan verbatim.
- `PENDING`: aspek yang belum ditentukan, belum disepakati dengan mitra/pembimbing, atau belum ditelaah full-text.
