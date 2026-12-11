# Methodology Corrections (Phase 4B, `PROPOSED`)

Setiap koreksi memuat kondisi sebelum, sesudah, alasan, dasar (bukti `E`, audit `A`, derivasi `D`), dan dampak pada eksperimen. Tidak ada hasil historis yang diubah diam-diam.

## C1. Kontiguitas hanya berbeda pada `1 < K < N`

- **Sebelum**: decision memo Sec. 4.2 dan 5 menyebut `N >= 3` (khususnya `w_c = 1,0 s`) sebagai syarat menguji B5 (non-kontigu) vs B7 (kontigu).
- **Sesudah**: ruang keputusan berbeda hanya bila `1 < K < N`. `N >= 3` perlu tetapi tidak cukup. Stratum didefinisikan dari `(N, K)` saja, sebelum test: `N1`, `K_eq_N`, `K1_lt_N`, `eligible_1_lt_K_lt_N`.
- **Dasar `D`**: untuk `K = 1` himpunan terpilih selalu kontigu. Untuk `K = N` tidak ada pemangkasan. Hasil terukur ([eligibility-audit.csv](eligibility-audit.csv), dihasilkan skrip [scripts/eligibility_audit.py](scripts/eligibility_audit.py)):

| Korpus | `w_c` | `r` | % eligible `1<K<N` |
| :--- | :---: | :---: | :---: |
| Emo-DB (535) | 1,0 | 0,50 | 76,45 |
| Emo-DB | 1,0 | 0,25 | 9,16 |
| Emo-DB | 1,0 | 0,75 | 34,58 |
| Emo-DB | 1,5 | 0,50 | 34,58 |
| Emo-DB | 2,0 | 0,50 | 9,16 |
| CREMA-D bersih (7.435) | 1,0 | 0,50 | 88,23 |
| CREMA-D bersih | 1,0 | 0,25 | 1,13 |
| CREMA-D bersih | 1,0 | 0,75 | 16,84 |
| CREMA-D bersih | 1,5 | 0,50 | 16,84 |
| CREMA-D bersih | 2,0 | 0,50 | 1,13 |

- **Dampak**: uji B5 vs B7 hanya bermakna pada `w_c = 1,0 s, r = 0,50` (dan `r = 0,75` pada stratum kecil). `r = 0,25` menjadi uji ranking (K=1), bukan uji kontiguitas. Wajib dilaporkan: proporsi eligible, proporsi pilihan B5 yang ternyata kontigu, proporsi B5 dan B7 memilih subset identik, hasil full-corpus berdampingan dengan stratum eligible. Stratum tidak boleh didefinisikan dari keberhasilan B5.
- **Catatan**: pada `w_c = 1,5 s` CREMA-D hanya 16,84% eligible, sehingga kontras B5 vs B7 pada lebar ini bersifat sekunder.

## C2. Konstruksi bag, rounding, tail, mask

- **Sesudah** (diimplementasikan di [scripts/bag_budget.py](scripts/bag_budget.py), 25 uji lulus):
  - Sample rate 16 kHz. `w = round-half-up(w_c * sr)` sebagai integer sampel; `h = floor(w * (1 - ov))`, dengan `0 < h <= w`.
  - `N = 1` jika `L <= w`, selain itu `N = 1 + ceil((L - w) / h)` (aritmetika integer).
  - Chunk terakhir (tail) dipertahankan dengan `valid_len` tercatat; tidak ada audio dibuang diam-diam (diuji: jumlah `valid_len` = `L` pada non-overlap; cakupan union = `L` pada overlap). Tail sangat pendek (misal 1 sampel) tetap sah sebagai chunk; kebijakan gabung-tail hanya ablasi, tidak default.
  - `K = min(N, max(1, ceil(r * N)))`.
  - Mask `m_i = 1` untuk chunk valid, `0` untuk padding batch. Logit di-set `-inf` sebelum softmax dan sebelum top-K. Skor `NaN`/`inf` ditolak (error), tidak diam-diam diganti.
  - Tie: skor turun, indeks naik. Indeks terpilih diurutkan kronologis.
- **Dampak**: hasil terdeterminasi lintas run; kasus tepi (L tepat kelipatan, `L < w`, `N = 1`, ties, input invalid) memiliki uji otomatis.

## C3. Budget: K sama tidak berarti durasi sama

- **Sebelum**: budget dilaporkan sebagai `r` atau `K`.
- **Sesudah**: laporan wajib per kondisi: `r` nominal, `K/N` realisasi, sampel valid terpilih, sampel padded (`K * w`), durasi unik (union interval; relevan saat overlap), total audio yang diproses termasuk overlap, jumlah item encoder, jumlah forward call, overhead selector.
- **Kontrol kontras utama**: kontras antar selector memakai bentuk input padded identik (`K` item berdimensi `w`) dan dilaporkan selisih sampel valid. Analisis sensitivitas: (i) mengecualikan bag yang salah satu selector-nya memilih tail pendek, (ii) kurva kualitas terhadap sampel valid. Exact duration matching tidak dijanjikan; sisa selisih dilaporkan.
- **Dampak**: mencegah klaim "budget setara" hanya karena `K` sama.

## C4. Koreksi interpretasi simulasi `unpadded` Phase 5A

- **Sebelum**: kolom `backbone_input_unpadded_s` dan `input_vs_B0_unpadded_ratio` pada [chunk-budget-simulation.csv](../dataset-feasibility/chunk-budget-simulation.csv) dan komentar kode `audit_dataset.py` menyebut "unpadded lower bound".
- **Sesudah**: formula `min(K * w, L)` (non-overlap) adalah batas atas durasi berdasarkan jumlah chunk. Bukan estimasi rata-rata pemilihan aktual dan bukan batas atas penghematan. Pada overlap, formula yang sama tetap bound berbasis `K * w`, bukan hasil seleksi. Batas yang benar dihitung dari panjang aktual tiap kandidat: `[jumlah K chunk terpendek, jumlah K chunk terpanjang]` (fungsi `valid_budget_bounds`; uji `test_old_unpadded_formula_is_only_a_bound`).
- **Contoh terukur** (`w_c = 1,0 s, r = 0,50`): CREMA-D bersih valid-min/B0 = 0,5405, valid-max/B0 = 0,7446; Emo-DB 0,4977 dan 0,6718. Rentang antara min dan max dapat dicapai oleh pemilihan aktual.
- **Tindakan**: berkas CSV historis tidak diubah. Komentar menyesatkan pada `audit_dataset.py` tidak diedit pada fase ini (skrip bagian dari artefak historis); koreksi dicatat di sini dan errata di decision memo. Hasil pilot wajib memakai subset aktual.

## C5. Kontrak B7 dan classifier/aggregation

- **Sebelum**: B7 diuraikan sebagai learned contiguous window dengan dua varian.
- **Sesudah**: B7 minimal = selector B5 yang sama; pilih blok `K` indeks berurutan dengan jumlah skor maksimum (sliding window; seri ke start paling awal). Setiap chunk di blok diproses dengan preprocessing, padding, jumlah item, aggregation, head, dan kebijakan batching yang identik dengan B5. Label: `same-scorer contiguous constraint`, adaptasi konsep `01` (tanpa kode resmi), bukan reproduksi. Satu waveform kontigu panjang adalah baseline terpisah dengan biaya dan konteks backbone berbeda.
- **Head**: B0 dilatih pada representasi full-utterance (head B0 berbeda bobotnya). Kontras primer B1 sampai B7 memakai satu head frozen per fold yang dilatih train-only pada embedding B1 (semua chunk), diterapkan konsisten pada semua strategi chunk. Retraining per metode (selector diterapkan juga saat training head) adalah eksperimen pelengkap. "Arsitektur sama" tidak boleh ditulis sebagai "head identik".
- **B0 vs B1**: mengukur efek gabungan fragmentasi, normalisasi per input (`F.layer_norm`), dan agregasi. Tidak mengisolasi layer norm saja; kontrol diagnostik tambahan (misal normalisasi tingkat utterance diterapkan pada chunk) opsional.

## C6. Kontrak training MIL dan tiga evaluasi terpisah

- **Rumus**: `h_i = phi(x_i)`; skor skalar atau gated; softmax bertopeng atas instance valid; `z = sum_i a_i h_i`; cross-entropy utterance. Tidak ada label emosi chunk turunan dari label utterance (`E` `ev-mao-36-01`).
- **Evaluasi dipisahkan**: (a) head internal soft vs hard pooling (hard: pooling hanya atas top-K dengan renormalisasi `a_i / sum_{j in S} a_j`; dilaporkan sebagai varian terpisah), (b) transfer ranking ke backbone: top-K, random, bottom-K, plus B3/B4/B7, (c) utilitas kontekstual diagnostik dengan leave-one-out bila feasible (hanya train/val).
- **Batas klaim**: attention bukan probabilitas kebenaran label chunk dan bukan bukti kausal (`E` `ev-jain-20-01`, `ev-liu-21-01`). Backbone tidak boleh dipanggil pada chunk yang dibuang saat deployment. Embedding cache sah untuk eksperimen kualitas yang ekuivalen, tidak sah untuk latency, RTF, atau RAM.
- **Fitur ringan**: kombinasi MFCC/F0/RMS/ZCR tidak disebut GeMAPS (`E` `ev-eyben-12-*` mensyaratkan set resmi). F0 unvoiced = 0 dengan flag voiced terpisah. `NaN`/`inf` ditolak. Scaler train-only.
- **Opsi B**: dipicu hanya oleh hasil pilot. Bila teacher dipakai: target dari train-only dengan cross-fitting; signed utility bukan ground truth emosi chunk; tidak dimasukkan langsung ke NDCG tanpa definisi relevansi nonnegatif (misal `max(0, u_i)` atau peringkat). LOO tidak dilakukan pada test untuk tuning.

## C7. CREMA-D 7.435 adalah turunan, bukan fakta awal

- **Sebelum**: memo menulis 7.435 klip bersih sebagai paket dataset.
- **Sesudah**: 7.435 = 7.442 dikurangi 7 berkas yang terdeteksi pada audio lokal: 1 all-zero (`1076_MTI_SAD_XX`) dan 6 berkas dari 3 pasang SHA-256 identik lintas label. Dibuktikan oleh [crema-d-exclusion-manifest.csv](crema-d-exclusion-manifest.csv) (dihasilkan skrip, hash, tanpa audio). Berkas asli tidak dihapus. Metadata `summaryTable.csv` menunjukkan label persepsi pada pasangan tersebut bervariasi (misal `1017_IWW_ANG` vote suara `N`, `1017_IWW_FEA` vote suara `F`), jadi eksklusi seluruh enam berkas adalah pilihan konservatif `PROPOSED`.
- **Belum diverifikasi (`PENDING`)**: provenance mirror Hugging Face terhadap distribusi resmi, label intended vs label persepsi, dan keberadaan duplikat pada versi resmi. Emo-DB 535 diverifikasi ulang saat pilot.

## C8. Split, anti-leakage, dan lineage

- Pisahkan penutur/sesi sebelum chunking dan augmentasi. Scaler, selector, head, B4 clustering, target B6 hanya dilatih train. Hyperparameter hanya pada validation. Manifest fold mencatat seed, group, dukungan kelas, dan hash. Duplikat lintas split diperiksa dengan SHA-256 (pada CREMA-D sudah dieksklusi).
- Development-only: speaker/fold yang digunakan pemilihan metode dikunci sebelum pilot; sisanya holdout terkunci. Data yang dipakai tuning tidak boleh disebut test yang tidak tersentuh (pilot-contract Sec. 7).
- `POTENTIAL_OVERLAP` EmoBox/Emo-262 dipertahankan: keanggotaan korpus bukan bukti overlap sampel; head baru dan split penutur tidak menghapus paparan backbone. Hanya klaim perbandingan relatif pada backbone frozen. MSP-IMPROV `NO_OVERLAP_FOUND_WITHIN_AUDITED_SOURCES` bukan jaminan.

## C9. Statistik dan batas klaim

- Statistik berpasangan atas prediksi out-of-fold, klaster penutur/sesi. CREMA-D: speaker-cluster paired bootstrap, metrik non-aditif dihitung ulang dari kontingensi agregat; CI kondisional pada model/fold yang dilatih, tidak menangkap variasi training. Emo-DB: deskriptif LOSO + exact paired sign-flip (G=10, daya rendah; asumsi exchangeability dijelaskan). IEMOCAP: G=5, inferensi konservatif, bukan generalisasi populasi penutur. Seed random tidak diperlakukan sebagai replikasi independen (agregasi per utterance sebelum uji).
- Latency: median per utterance dari `R` repetisi sebagai agregasi; request-level `p95` dilaporkan terpisah dan diberi label.
- "Setara" dan "non-inferior" tidak dipakai bila hanya `p >= 0,05` atau CI memuat nol. Pilot bukan hasil konfirmatori.
