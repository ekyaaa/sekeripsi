# Preflight dan audit evidence Phase 7B

Versi 7B.1 · audit 2026-12-14. `main` mulai bersih pada `acc53618b7cce2c707cb8d6a0497e98e969d9ef6`, cocok dengan baseline Phase 7A. `git fetch origin` melalui remote proyek selesai exit 0, `git rev-list --left-right --count HEAD...origin/main` = 0/0 setelah fetch. Laporan ini membedakan audit checkout dari isi riwayat. [Completion](completion-report.md).

## Korpus aktual

| Cakupan | Fisik lokal | Tracked HEAD/origin/main | Keterangan |
| --- | ---: | ---: | --- |
| PUBLIC_ALLOWED | 43 | 43 | Berlaku dengan kondisi atribusi/lisensi masing-masing |
| LOCAL_ONLY | 26 | 15 | ID 33–36 dan 39–49 historis masih tracked; 11 Batch H diabaikan secara exact filename dalam exclude lokal |
| Total | 69 | 58 | 38 Utama dan 31 Pendukung di katalog; 49 historis dan 20 Batch H |

Audit fisik mencocokkan filename eksak, ukuran, SHA-256, jumlah halaman, dan pasangan metadata/source/analysis pada 69 berkas terhadap manifest/katalog. Matriks memberi 409 VERIFIED/0 PENDING pada 69 folder dan dua mesin ekstraksi dengan paritas penuh. Status telaah COMPLETE historis merujuk [Phase 7A](../option-b-literature/completion-report.md) (P0 historis 14/14 dan Batch H 9/9); audit saat ini mengonfirmasi seluruh berkas dan baris evidence, tanpa menelaah ulang 69 paper. Tidak ada `BLOCKED_LOCAL_PDF` pada checkout ini. FastSHAP pending full-text dan dikecualikan dari sumber draft.

Checkout baru dari Git saja kemungkinan tidak memiliki 11 LOCAL_ONLY Batch H. Screenshot/abstrak, salinan dari mirror tak terverifikasi atau status COMPLETE historis tidak dapat menggantikan file fisik. Pulihkan melalui salinan legal privat atau kanal resmi sesuai [provenance Batch H](../option-b-literature/acquisition-report.md), cocokkan versi/hash, lalu jalankan ulang verifier. Gunakan ignore checkout yang sama sebelum menaruh salinan. [Manifest akses](../../corpus-access.json), [peta klaim](claim-evidence-map.md).

## Verifier, template dan gate

Python 3.12.13, pypdf 6.21.2, fonttools 4.69.1 dan Poppler pdftotext 26.08.0. Corpus check dan strict exit 0, dengan `no_active_documents`. Verifier matriks exit 0, nol kegagalan kutipan/hash, collision atau mismatch paritas. pypdf mengeluarkan diagnostik internal format/font pada beberapa PDF; status kecocokan aktual ditentukan hasil verifier dua mesin. [Rincian perintah](completion-report.md).

Baseline teknis DOCX Rev 3.1 Penelitian 2020–2021 dan layout dari Proposal 2, preset `polinema-penelitian-proposal`. TOC contoh PDF memuat BAB I Pendahuluan, II Landasan Teori, III Metodologi Penelitian, IV Jadwal Penelitian. Rev 3.1 memiliki struktur laporan tujuh bab, sehingga hanya menjadi acuan teknis. Scaffold proposal metadata inactive dan draft-template. [Audit template](../../../docs/proposal-template-audit.md), [outline](proposal-outline.md).

## Hak akses dan batas distribusi

`PUBLICATION_NOT_READY`. Ref `origin/gh-pages` yang ter-fetch (`9ac5c80`) masih memuat aset PDF lama dalam `pdfs/`, termasuk aset dari konteks sebelum pivot. Pemeriksaan nama eksak tidak menemukan kecocokan dengan 26 filename LOCAL_ONLY SER di direktori tersebut; pemeriksaan ini bukan audit lengkap hak dan konten aset Pages. `origin/main` masih memiliki 15 PDF LOCAL_ONLY historis. Workflow memanggil `build:ci`; jalur public-mode end-to-end belum teruji. Sebelum publikasi, pengguna perlu memilih jalur privat atau mengotorisasi audit/remediasi tracked history, aset Pages dan gate public-mode dengan backup. [Audit historis publikasi](../p0-incremental/readiness-report.md), [workflow](../../../.github/workflows/deploy-pages.yml).

Kesiapan draft privat kondisional. Judul resmi, keputusan pembimbing, protokol final, izin holdout dan izin publikasi memiliki gate terpisah. [Register](decision-register.md).
