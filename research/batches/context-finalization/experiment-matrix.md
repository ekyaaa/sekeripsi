# Matriks eksperimen dan registry kondisi

Versi 7B.1 · `PROPOSED`. Definisi sampling dan head ada di [kontrak metode](method-contract.md). Gunakan kunci kondisi `scorer / policy / head / budget / seed`; Stage B0 pada Phase 6B adalah nama audit, sedangkan B0 pada tabel lama adalah full utterance.

| Registry | Scorer dan policy | Pemetaan historis / peran |
| --- | --- | --- |
| B0_FULL_H0 / B0_FULL_HA | Full, head0 / head_aug_contig_v2 | B0 / B0_head_aug (head baru untuk HA); kontrol efisiensi primer RQ2 pakai HA |
| B1_ALL_INDEPENDENT | Semua chunk, embedding rata-rata | B1; kontrol fragmentasi, normalisasi per input dan agregasi. B1 historis head1; untuk kontras baru nyatakan head eksplisit |
| RMS_UNRESTRICTED / RMS_CONTIG | RMS valid, top-K bebas / window jumlah RMS terbesar | B3; B3_stitch, B3_contig. Tahap classifier tetap dilatih |
| RANDOM_UNRESTRICTED / RANDOM_CONTIG | Uniform subset / uniform window, 5 seed | B2; pilot stitch hanya seed 11 |
| MIL_A_CE | L0, CE bag, scorer 34; policy kontigu pada kontras L1−L0 | Adaptasi B5 Phase 6; kondisi lama unstitched |
| TA_MIL_MIN | L1, 34 + cached LOO + KL | Metode RQ1; target berbeda dari hybrid B5 Phase 6B |
| CTXMIL_HYBRID_PILOT | Hybrid + 174 + self-attention + KL/rank, pilihan policy eksplisit | B5_optB (unrestricted) / B7_optB (kontigu) Phase 6B; referensi replikasi |
| UNIFORM | Indeks merata / window terpusat | B_uniform; sebut policy dan kondisi budget |
| BOTTOM_K | Skor learned terbawah / window jumlah skor terendah dengan tie kronologis | B5-bottom historis; kontrol negatif |
| CLUSTER_K | Klaster fitur ringan dan representatif unik dengan budget K | B4 sekunder; adaptasi Mustaqeem, laporkan duplikat/klaster kosong |
| ORACLE_CACHED | Ranking berbasis y dan embedding train/dev | B6 audit Stage B0, diagnostik offline; B6 pada Phase 4B adalah rencana regressor yang berbeda |
| CONTIG (sufiks policy) | Window K dari scorer yang sama | B7 Phase 6 berupa chunk independen, B7 Phase 6B single crop; sebut versi |

| Tahap | Kontras dan kontrol | Kedudukan |
| --- | --- | --- |
| M1 | TA_MIL_MIN vs RMS_CONTIG pada CREMA-D holdout ALL; w=1 s, r=0,50, exact cap, `head_aug_contig_v2`, frozen E. Pooled Macro-F1 berpasangan, seed 17/42/73; RMS deterministik | Satu estimand primer dan satu evaluasi holdout setelah unlock |
| M2 | L1−L0 pada data, scorer, weight kelas, budget dan head yang sama. RMS, RANDOM, UNIFORM, BOTTOM mempertahankan policy/cap; B0/B1 referensi tanpa pengurangan | Minimum sekunder; ablation supervisi dan audit ranking |
| M3 | TA_MIL_MIN serta RMS_CONTIG terhadap B0_FULL_HA dan satu sama lain, kualitas dan timing uncached pada audio sama; head0 full sebagai patokan historis | Sekunder RQ2; CPU proxy, ringkasan per durasi dan stratum |
| M4 | Dipilih sebelum evaluasi: subset identik independent vs raw single-forward; same scorer kontigu vs unrestricted dengan cap yang sama pada 1<K<N; head0/shared/matched pada crop yang sama | Minimum sekunder RQ3, utamakan L1 dan RMS; efek head dilaporkan sebagai prosedur adaptasi |
| M5 | Emo-DB holdout jika disetujui, M1 dan kontrol inti dalam class universe terpisah; per speaker dan pooled | Pendukung deskriptif, G=2 |
| M6 | Raw vs crossfade pada subset nonadjacent yang sama; natural-K/no-tail, budget/jendela terpilih; dev-only L2–L5. K=N dan N=1 sebagai kontrol parity | Sensitivitas atau diagnostik, sesuai waktu dan ketercukupan subset |
| M7 | Waveform LOO/sampled subsets, varian auxiliary CE, CLUSTER_K/ORACLE_CACHED, model lain; korpus panjang restricted dan VPS bila akses/izin tersedia | Opsional; tidak menentukan kelayakan proposal |

## Ladder development

| Level | Perubahan | Pembanding yang dikontrol |
| --- | --- | --- |
| L0 | 34, MLP attention, bag CE | Replikasi konsep Opsi A dengan policy/head baru; arsip Phase 6 tetap historis |
| L1 | 34, scorer sama, OOF cached LOO dan KL | L1−L0 menguji supervisi; class weighting setara |
| L2 | Target hybrid, KL tetap | L2−L1 menguji target; logp/cos satu per satu bila perlu |
| L3 | 174 fitur, MLP sepadan | L3−L2 menguji representasi; kapasitas berubah, sensitivitas sejajar parameter bila feasible |
| L4 | Contextual self-attention dengan fitur 174, target/loss tetap | L4−L3 menguji interaksi; catat parameter, latency, ablation tail/posisi |
| L5 | Tambah pairwise logistic pada konfigurasi development terpilih | Kontras dengan konfigurasi yang persis sama tanpa rank; replay hybrid_KL_rank historis dilabeli terpisah |

Bandingkan rung bertetangga pada inner-validation speaker-disjoint, cap, waktu training dan seed yang dicatat. Untuk L5, kandidat dasar boleh dipilih dari L2–L4 dengan skor Macro-F1 rata-rata antar-seed, tie ke rung lebih sederhana; laporkan hasil development sebagai eksploratif. L1 tetap primer. Bekukan daftar variasi, failure rules dan protokol setelah pembahasan pembimbing. Beban minimum mengutamakan satu dataset utama, satu budget, dua scorer learned, satu head bersama dan pengukuran runtime terpilih; pertahankan random ≥5 seed sebagai kontrol kualitas. [Statistik](../../statistical-analysis.md), [traceability](rq-traceability.md).
