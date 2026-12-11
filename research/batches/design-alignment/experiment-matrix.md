# Experiment Matrix (Phase 4B, `PROPOSED`)

Bukan produk Cartesian penuh. Pilot kecil development-only mendahului final. Estimasi beban hanya menghitung jumlah panggilan backbone dari korpus aktual (data: [eligibility-audit.csv](eligibility-audit.csv)); **waktu per panggilan belum diketahui** (smoke test `NOT_RUN`), sehingga jam komputasi tidak diestimasi.

## 1. Skala Korpus (terhitung)

| Korpus | Utterance | Chunk total B1 pada `w_c = 1,0 / 1,5 / 2,0 s` (`mean N * n`) |
| :--- | :---: | :---: |
| CREMA-D bersih | 7.435 | `3,06 / 2,17 / 1,89` x 7.435, sekitar 22,7k / 16,1k / 14,1k |
| Emo-DB | 535 | `3,26 / 2,39 / 1,87` x 535, sekitar 1,7k / 1,3k / 1,0k |

Pembulatan dari `mean_N` pada audit; angka tepat tersedia di CSV.

## 2. Matriks

| Level | Faktor | Kondisi | Fold | Seed | Panggilan backbone (basis cache, per lebar chunk) |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Pilot 5B** (teknis) | durasi sintetis 1..12 s, B0, B1, subset uniform K | 6 durasi x 3 kebijakan x `R >= 5` | n/a | n/a | beberapa ratusan panggilan |
| **Pilot 6 minimum** (development) | `w_c = 1,0 s`, `r = 0,50`; B0, B1, B2, B3, B4, B5, B5-bottom-K, B7, B_uniform | 9 kondisi | CREMA-D fold 0 sampai 2; Emo-DB LOSO 8 | B2: 5; B5: 3 | embedding B1 di-cache sekali (kualitas): 1 pass seluruh chunk pada fold development; subset memakai lookup. B0: 1 pass utterance |
| **Pilot 6 diperluas** | tambah `w_c = 1,5 s`; `r = 0,25` (ranking/K=1) | +2 kondisi budget | sama | sama | +1 pass B1 untuk 1,5 s |
| **Final minimum** (setelah persetujuan) | `w_c in {1,0; 1,5}`, `r in {0,50; 0,25}` + kontrol `r = 1,00`; seluruh baseline inti | 9 x 2 x 3 | CREMA-D 5 fold; Emo-DB 10 LOSO | B2: >= 5; B5: >= 3 | B1 cache: CREMA-D sekitar 38,8k (1,0 + 1,5 s) chunk; Emo-DB sekitar 3,0k |
| **Final extended** | + `w_c = 2,0 s`, `r = 0,75` (stratum `N >= 4`), overlap 50% (satu lebar), IEMOCAP bila tersedia | terbatas | sama | sama | + sekitar 14,1k + 1,0k chunk |

Jumlah panggilan backbone untuk **kualitas** dihemat oleh cache embedding B1 (ekuivalen karena pemanggilan per-chunk deterministik; berlaku hanya bila batching tidak mengubah keluaran numerik, diverifikasi pada P2-technical). **Latency/RTF/RAM** diukur tanpa cache pada subset terdefinisi (misal sampel stratifikasi durasi per fold), bukan seluruh korpus.

## 3. Beban Training Selector

- B5: satu model per (fold, `w_c`, seed): ringan (MLP pada fitur ringan); biaya ekstraksi fitur dihitung sekali per (korpus, `w_c`).
- B4: K-means per bag (tanpa training global; parameter K ikut budget).
- B7: tanpa training tambahan (memakai skor B5).
- B6 (opsional): membutuhkan leave-one-out per chunk train: `sum(N)` panggilan tambahan pada train split dari cache; hanya bila Opsi B aktif.

## 4. Kontras Primer (dikunci sebelum test; `PROPOSED`)

Keluarga kualitas (Holm-Bonferroni, `m = 4`) pada `w_c`, `r` utama yang dipilih di validation: B5 vs B2, B5 vs B3, B5 vs B4, B5 vs B7 (stratum eligible). Efisiensi (keluarga terpisah, estimasi + CI): B5 vs B0 dan B5 vs B1 pada rezim durasi terdefinisi. Diagnostik (tidak dalam keluarga): B5 top-K vs bottom-K, soft vs hard, B0 vs B1.

## 5. Failure Mode yang Dirancang untuk Ditangkap

Kolaps attention ke seragam (entropi mendekati `log N`), transfer ranking gagal, bias high-arousal (recall sadness/neutral), overhead selector melebihi penghematan pada bag pendek, bocor padding, pilihan B5 yang ternyata selalu kontigu, K=1 mayoritas pada `r = 0,25`.

## 6. Prioritas Kerja

1. P1 dan P2-technical (tanpa model terlatih).
2. Pilot 6 minimum pada development.
3. Putuskan Opsi A/B/C bersama pembimbing.
4. Baru final minimum.
