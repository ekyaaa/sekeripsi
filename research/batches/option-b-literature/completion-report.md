# Completion report — Phase 7A

**Verdict ilmiah `READY_FOR_PHASE_7B_CONDITIONAL`**. Delapan seed P0 dan satu pembanding temporal yang dipromosikan telah diperiksa. Dasar literatur cukup untuk membahas rancangan lanjutan dengan pembimbing. Kontribusi yang dipertahankan adalah pengujian nilai tambah teacher-aligned selection terhadap RMS dalam protokol SER pra-backbone yang adil. SCSampler dan Zhao sudah memberi preseden untuk ranking teacher dan learned contiguous selection. [Matriks pembanding](closest-work-matrix.md), [delta kebaruan](novelty-delta.md).

## Bootstrap dan gate

| Pemeriksaan | Hasil |
| --- | --- |
| Checkout | `main`, `a59dae3c67ba955224dd26da4eecbe3aa6b04064` pada awal audit. Workspace bersih. Fetch origin berhasil dan jarak HEAD dengan origin/main 0/0. |
| Tools | Poppler `pdftotext 26.08.0`. Python terisolasi di `/tmp/sekeripsi-phase7a-venv` dengan pypdf 6.21.2 dan fonttools untuk ekstraksi font. |
| H1 discovery/akuisisi | 28 kandidat disaring (22 seed dan enam lead penelusuran). 26 lead baru di katalog, dua dedup menggunakan L18/Gibier dan L46/Park. 20 acquired (9 PUBLIC_ALLOWED, 11 LOCAL_ONLY), satu P1 pending full-text (FastSHAP, salinan resmi belum terunduh utuh), tujuh excluded. P0 Batch H 9/9 full-text, termasuk Tatapudi & Suma dari pencarian kontra-bukti. P0 historis 14/14. |
| H2 telaah | Seluruh 20 PDF baru `COMPLETE`; 20 folder metadata/source/analysis; 35 bukti baru dalam format dan ID kanonis. Korpus aktual 49→69 PDF dan 374→409 VERIFIED. 0 PENDING evidence. |
| H3 integrasi | Katalog, hak akses, lead, assignment, gap, bukti, status dan changelog terintegrasi. Rekonsiliasi pilot dan patch usulan dibuat tanpa mengubah laporan/CSV hasil atau desain teknis kanonis. |

Pencarian menilai sumber primer pada shortlist terarah. Berkas Consensus asli tidak ditemukan sehingga audit judul/caption hanya sejauh koreksi yang dapat ditelusuri ke PDF. Data mentah, cache, weights serta prediksi privat tidak diperlukan untuk audit ini. SHA CPU raw CSV diverifikasi, hash prediksi privat dan reproduksi training di luar verifikasi. [Search log](../../search-log.md), [audit pilot](pilot-6b-reconciliation.md).

## Temuan yang menentukan

- **SCSampler (50)** menunjukkan ranking dari confidence classifier untuk memilih subset sebelum model aksi. **Zhao (01)** menunjukkan learned contiguous crop MFCC sebelum CNN SER. Keduanya menutup klaim luas tentang kebaruan komponen tersebut. Bukti yang terlihat memberi ruang pada kombinasi target teacher cached, waveform prerouting sebelum frozen SSL, dan pengujian CPU matched-budget/head. `ev-korbar-50-01`, `ev-zhao-01-03`.
- **Kelly & Chockler (57)** dan **Hjuler (68)** memberi dasar untuk mengaudit transfer sufficiency/attribution antara classifier dan dataset. **Tatapudi & Suma (69)** menunjukkan bahwa crop/permutasi dapat digunakan dalam training SER untuk input terperturbasi. Rincian grouping actor/turunan augmentasi tidak dapat dipastikan dari hitungan per fold. Hasil tersebut belum menjelaskan efek seam pada satu subset dan encoder beku. `ev-kelly-57-01`, `ev-hjuler-68-01`, `ev-tatapudi-69-01`.
- **Kontra-bukti internal terkuat**. RMS kontigu dengan matched head memiliki skor Macro-F1 lebih tinggi dan latensi lebih rendah pada kedua korpus pendek. Gain 6B yang terlihat pada sebagian kontras head0/independen belum cukup untuk mengunci desain. Skor Emo-DB 0,9015 berasal dari policy stitched nonkontigu, sedangkan kontigu matched mendapat 0,8950. Selector tersimpan memiliki 36.999 atau 37.064 parameter tergantung jumlah kelas. [Rekonsiliasi pilot](pilot-6b-reconciliation.md).
- **Formulasi paling sederhana untuk dibahas**. Selector akustik 34 fitur dengan cached train-only teacher utility dan KL-only sebagai kandidat minimum, waveform crop kontigu dan head bersama. RMS kontigu mendapat budget sampel dan head yang sama. Uji fitur 174, self-attention dan pairwise logistic sebagai kontras berurutan. Kunci estimand, split cross-fit dan head sebelum evaluasi final. Fallback empiris Opsi C tersedia bila manfaat tidak bertahan. [Rekomendasi metode](methodology-recommendation.md), [patch kanonis](canonical-patch-proposal.md).

Pemilihan arah B berstatus `DECIDED` oleh pengguna. Pengesahan pembimbing, judul, formulasi, split akhir dan hipotesis tetap `PROPOSED`/`PENDING`. Ketiadaan FastSHAP merupakan keterbatasan cakupan sekunder karena amortisasi dan removal sudah terwakili oleh L2X, Situ dan Covert. Tidak ada P0 yang belum diperoleh pada shortlist ini. Akses IEMOCAP dan validasi eksternal tetap pekerjaan terpisah. Phase 7A berhenti sebelum seminar/proposal generation dan sebelum holdout dibuka.

## Verifikasi yang dijalankan

| Pemeriksaan | Hasil |
| --- | --- |
| `verify_evidence_matrix.py` baseline | Exit 0. 374 VERIFIED, 49 PDF, tanpa hash failure, ID collision atau mismatch paritas. |
| `verify_evidence_matrix.py` pasca-intake | Exit 0. 409/409 VERIFIED, 69 PDF dan 69 folder review, tanpa kegagalan pypdf/pdftotext, mismatch paritas, collision atau SHA-256 drift. |
| `verify_citations.py --check-corpus` | Exit 0. 69/69 terbaca, 38/38 Utama, 31/31 Pendukung, nol file hilang, unlisted, kosong atau corrupt. |
| `verify_citations.py --strict` | Exit 0. Korpus lulus. Proposal inactive, nol dokumen dan sitasi aktif untuk diperiksa. |
| Audit struktur dan cakupan diff | `git diff --check`, audit referensi evidence, tautan batch, SHA raw CPU, status index dan path yang berubah. Scope terbatas pada PDF baru dan dokumentasi riset. |

Output pypdf pada beberapa PDF melaporkan warning internal terkait font/referensi objek atau limit XObject. Paritas dan pencocokan kutipan pada halaman relevan tetap lulus kedua engine. Figure 4 Triage (p. 7) dan Table 7 Tatapudi (p. 22) juga diperiksa secara visual. Ketiadaan perubahan LaTeX/web membuat rantai build naskah dan site tidak terpicu.

## Publikasi publik

**`NOT_READY`**. Kelima belas PDF LOCAL_ONLY historis tetap tracked di HEAD dan origin/main. Sebelas PDF LOCAL_ONLY baru tersedia privat secara lokal dan dikecualikan dari indeks dengan pola exact filename di `.git/info/exclude`; pola tersebut spesifik checkout ini. Sidik arsip cabang `origin/gh-pages` masih menunjukkan aset PDF. Workflow Pages masih memanggil `build:ci` tanpa jalur public-mode end-to-end yang teruji pada audit ini. Metadata hak pada [corpus manifest](../../corpus-access.json) dan lisensi NC/ND perlu dipertahankan. Klon baru mungkin memerlukan perolehan ulang legal file LOCAL_ONLY untuk mengulang verifikasi. Audit ini tidak mengubah riwayat, visibilitas atau deployment.

## Perubahan workspace

- [Batch H](README.md), 12 artefak; [assignment](assignment.md) menautkan seluruh folder review ID 50–69. [Akuisisi](acquisition-report.md) mencatat 20 filename PDF yang ditambahkan.
- [Katalog PDF](../../../articles/proposal/article-list.md), [manifest akses](../../corpus-access.json), [laporan akuisisi induk](../../pdf-acquisition-report.md), [lead](../../literature-leads.md), [log pencarian](../../search-log.md), dan [assignment induk](../../parallel-review-assignment.md).
- [Matriks bukti](../../synthesis/evidence-matrix.md), [gap kanonis](../../synthesis/research-gap.md), [status](../../research-status.md), [peta riset](../../README.md), dan [changelog](../../change-log.md).

Untuk pembahasan Phase 7B, tinjau [closest-work matrix](closest-work-matrix.md), [novelty delta](novelty-delta.md), [rekomendasi metodologi](methodology-recommendation.md), [rekonsiliasi pilot](pilot-6b-reconciliation.md), dan [usulan patch kanonis](canonical-patch-proposal.md).
