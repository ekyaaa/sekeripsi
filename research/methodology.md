# Metodologi eksperimen teacher-aligned

Versi Phase 7B.1 · `PROPOSED`. [Kontrak lengkap](batches/context-finalization/method-contract.md), [registry dan matriks](batches/context-finalization/experiment-matrix.md), [rencana analisis](statistical-analysis.md).

## 1. Desain minimum

TA_MIL_MIN belajar ranking akustik 34 fitur per chunk melalui MLP attention skalar. Bag adalah utterance, instance adalah chunk, label hanya di tingkat utterance. Teacher h1 dilatih pada mean embedding dari backbone frozen; selisih CE setelah satu embedding dikeluarkan menjadi utility bertanda. Distribusi posisi dari utility yang distandardisasi dan bertemperatur menjadi target KL student. Bandingkan L1 dengan CE-only L0 pada scorer/DSP/weight kelas/policy/head/budget sama untuk menguji prosedur supervisi. Ladder opsional memisah target hybrid, 174 fitur, self-attention dan pairwise logistic. CtxMIL-Distill (6B) adalah referensi pilot; Opsi A CE-only (6A) adalah baseline historis dan sumber konfigurasi L0. [Kontrak](batches/context-finalization/method-contract.md), [rekomendasi 7A](batches/option-b-literature/methodology-recommendation.md).

## 2. Dataset, split dan provenance

| Korpus | Peran usulan | Data dan batas |
| --- | --- | --- |
| CREMA-D | Primer, 6 kelas asli (ANG, DIS, FEA, HAP, NEU, SAD); intended sebagai konstruk usulan | 7.442 total, 7.435 setelah keluarkan 1 silent dan 3 pasang duplikat lintas label; dev 4.491/55 penutur, holdout 2.944/36. SHA-256 distribusi resmi cocok pada 4.491/4.491 dev; ukuran seluruh file cocok, satu alias nama pada holdout, hash konten holdout belum dicek. Intended vs VoiceVote dev 45,4% agreement, bukan batas performa. |
| Emo-DB | Pendukung deskriptif, 7 kelas asli (ANG, BOR, DIS, FEA, HAP, NEU, SAD) | 535/10 penutur; dev 429/8, holdout 106/2. |
| IEMOCAP / MSP-IMPROV | Opsional jika akses sah dan timeline mencukupi | Restricted `PENDING`; audit label, sesi/speaker dan dukungan durasi. IEMOCAP dikelompokkan per sesi. |
| Kandidat Indonesia | Di luar kontrak inti | Butuh relevansi label emosi, akses, dukungan durasi dan ID grup. |

Pertahankan lock seed 20261211 dan [laporan split](batches/mil-pilot/dataset-split-report.md), [metadata split](batches/mil-pilot/split-lock.json), [manifest eksklusi](batches/design-alignment/crema-d-exclusion-manifest.csv). CREMA-D memakai urutan penutur shuffle deterministik dan modulo 5 (fold 0–2 dev, 3–4 holdout). Emo-DB memakai dua penutur pertama dari shuffle deterministik untuk holdout, sisanya dev. Kunci kelas dan tujuan intended/perceived sebelum tes; jangan mencampur kedua konstruk. Potential upstream overlap tidak terselesaikan oleh downstream split.

## 3. Cross-fit dan tuning

Split sebelum chunking dan augmentasi. Di outer-train, pisahkan inner-val penutur. Teacher menghasilkan OOF target pada subfold inner-train yang tidak ia pakai fit; h1 inner-val dilatih pada inner-train saja. Scaler DSP fit inner-train. Validasi mengendalikan regularisasi/epoch; setelah lock, refit hanya pada dev dan cross-fit ulang. Catat teacher/scaler/head provenance, dukungan kelas, speaker lineage dan dukungan fold. Jangan membuka holdout untuk fit, target atau pilihan konfigurasi. L1 adalah metode estimand primer, seed learned 17/42/73; random memakai setidaknya lima seed. [Prosedur](batches/context-finalization/method-contract.md).

## 4. Budget, policy dan classifier

1 s nonoverlap dan r=0,50 nominal, `N=ceil(L/W)`, `K=min(N,max(1,ceil(rN)))`. Exact cap `B=L−(N−K)W` adalah panjang valid minimum dari semua window K kontigu. Pilih jendela dengan jumlah skor maksimum (tie indeks paling awal) dan potong dari awal ke B. Learned, RMS dan random memakai panjang valid B dan panjang tensor max(B,400) untuk setiap utterance, crop policy dan head sama. N=1/K=N bypass; kontrol raw concat K=N bit-exact sebelum padding. Primary ALL dengan strata eligibility terpisah. Laporkan raw/natural-K, no-tail dan variasi budget/jendela yang dibatasi sesuai [kontrak](batches/context-finalization/method-contract.md).

`head_aug_contig_v2` dilatih dari full + uniform contiguous exact-cap crop train-only. Head0 full-only sebagai uji drop-in dan matched per metode sebagai uji adaptasi. B0_FULL_HA memakai head primer. Kontrol B1 independent dan B0 memeriksa pipeline full vs terfragmentasi. RMS kontigu pembanding utama; random, uniform dan bottom memberi konteks diagnostik. Uji policy temporal pada subset yang sama untuk independent vs concat serta raw vs crossfade, dan pada scorer serta sampel setara untuk kontigu vs unrestricted. [Matriks](batches/context-finalization/experiment-matrix.md).

## 5. Risiko dan validasi

Transfer proksi cached ke crop bisa gagal, tail cap bisa membuang informasi, kelas/penutur dapat memberi shortcut, dan biaya DSP bisa menghapus speedup. Audit signed utility, teacher error, rank stability, kesesuaian sampel serta recall per kelas; pertahankan hasil negatif. Metrik utama kualitas Macro-F1; ukur latency/RAM dari inference uncached pada proxy, dengan holdout terkunci sampai protokol disepakati. [Kontrol teknis](system-pipeline.md), [statistik](statistical-analysis.md), [keputusan](batches/context-finalization/decision-register.md).
