# NexLeads Research Workspace (Single Source of Truth)

Direktori `research/` adalah sumber kebenaran kanonis untuk keputusan arah penelitian, arsitektur sistem pendukung, desain eksperimen, rencana analisis statistik, sintesis gap, dan pemetaan bukti literatur.

Prinsip alur data repositori:

```text
articles/proposal/*.pdf (bukti ilmiah) + research/*.md (keputusan & rancangan) -> latex/<doc-slug>/*.tex -> web/
```

PDF fisik di `articles/proposal/` merupakan sumber bukti ilmiah, sedangkan dokumen Markdown di `research/` merupakan sumber keputusan dan rancangan penelitian. Keduanya tidak saling menggantikan.

## Urutan Baca Wajib untuk AI Agent

1. [research-requirements.md](research-requirements.md): otoritas judul kerja, identitas peneliti, keputusan mengikat (`N = 5` eksploratori), ruang lingkup, 3 rumusan masalah, tujuan, ekspektasi kerja, batasan, dan expected outputs.
2. [business-logic.md](business-logic.md): otoritas alur pipeline pendukung minimum 11 tahap NexLeads, aturan ICP/WSM pra-freeze, artefak penelitian, dan non-goals aplikasi.
3. [methodology.md](methodology.md): otoritas alur eksperimen, taksonomi 6 blok konteks (`I` criteria-only), matriks kondisi ablation (`E0-E6`), kontrol anti-leakage, sampling 5 prospek & 10 skema data, protokol evaluasi praktisi 15-30 menit, *dry-run* internal, dan audit klaim dua kerangka.
4. [statistical-analysis.md](statistical-analysis.md): otoritas rencana analisis statistik deskriptif ordinal berpasangan (`N = 5`), kesepakatan antar-penilai kondisional, ringkasan audit klaim, opsi inferensial kondisional, dan batas interpretasi.
5. [synthesis/research-gap.md](synthesis/research-gap.md): otoritas sintesis tematik 44 full-text, pembanding terdekat, kontra-bukti, dan posisi *research gap* eksploratori.
6. [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md): otoritas pemetaan keputusan/klaim ke artikel PDF, halaman fisik 1-based, kutipan verbatim, status verifikasi, dan status pemakaian aktif vs kondisional.
7. [research-status.md](research-status.md): status korpus literatur, status naskah, daftar keputusan `DECIDED`/`PROPOSED`/`PENDING`, kesiapan bertingkat, dan daftar tindakan terbuka.
8. [../articles/proposal/article-list.md](../articles/proposal/article-list.md): katalog korpus literatur PDF yang dilindungi (ID `01` sampai `91`).

## Peta Otoritas File

| File | Otoritas Kanonis | Catatan |
| :--- | :--- | :--- |
| [research-requirements.md](research-requirements.md) | Judul, scope, 3 RQ, tujuan, ekspektasi, batasan | Satu-satunya definisi kanonis judul dan scope |
| [business-logic.md](business-logic.md) | Pipeline pendukung minimum 11 tahap & non-goals | Bukan objek evaluasi SaaS end-to-end |
| [methodology.md](methodology.md) | Taksonomi, E0-E6, dataset N=5, evaluasi 15-30 mnt, audit klaim | Menautkan analisis ke `statistical-analysis.md` |
| [statistical-analysis.md](statistical-analysis.md) | Deskriptif ordinal berpasangan N=5, agreement, opsi kondisional | Menautkan desain ke `methodology.md` |
| [synthesis/research-gap.md](synthesis/research-gap.md) | Sintesis 44 full-text, gap sempit, & pembanding terdekat | Berbasis 44 PDF lokal terverifikasi |
| [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md) | Pemetaan klaim ke PDF fisik, halaman, dan kutipan | 202 baris `VERIFIED`, 0 `PENDING` |
| [papers/](papers/) | Catatan telaah full-text per artikel korpus | 44 folder terverifikasi; templat di [papers/_template/](papers/_template/) |
| [templates/](templates/) | Templat kosong *Datasheet*, form CSV rating, & lembar audit klaim | Kosong (tanpa data eksperimen fiktif) |
| [research-status.md](research-status.md) | Status progres, kesiapan bertingkat, & item terbuka | Sumber daftar item `DECIDED`/`PROPOSED`/`PENDING` |
| [search-log.md](search-log.md) | Catatan provenance korpus, screening, & audit aktual | Tidak mencatat pencarian yang belum dilakukan |
| [change-log.md](change-log.md) | Riwayat migrasi dan perubahan substansial | Ringkas, tanpa duplikasi konteks lama |

## Konvensi Label Status

Status keputusan desain harus dibedakan secara tegas dari status bukti ilmiah:

- `DECIDED`: arah atau pilihan utama yang sudah ditetapkan pengguna saat ini (bukan klaim persetujuan administratif dosen).
- `PROPOSED`: rancangan kerja metodologis/teknis yang masih perlu ditinjau, diuji lewat pilot, atau disetujui.
- `VERIFIED`: bukti artikel yang telah diperiksa langsung pada berkas PDF fisik lokal di `articles/proposal/` beserta halaman fisik 1-based dan kutipan verbatim.
- `PENDING`: aspek yang belum ditentukan, belum disepakati dengan mitra/pembimbing, atau belum ditelaah full-text.
