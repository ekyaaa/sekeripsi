# Kontrak metode Phase 7B

Versi 7B.1 · `PROPOSED`. Rancangan penelitian setelah seminar. Baca [metodologi kanonis](../../methodology.md), [matriks](experiment-matrix.md), [keputusan](decision-register.md) dan [analisis](../../statistical-analysis.md).

## 1. Input, scorer dan target

Satu utterance berlabel emosi adalah satu bag; chunk valid adalah instance. Sinyal masuk mono float32 16 kHz. Selector minimum menerima 34 fitur DSP per chunk: 26 mean/std MFCC, 3 RMS (mean/std/max), 2 ZCR (mean/std), dan 3 F0/voiced (fraksi voiced, mean/std F0 voiced). Ikuti [fitur pilot](../technical-smoke-test/scripts/features.py) dengan frame 400 sampel dan hop 160 sampel. Input ekstraktor adalah bagian valid dan bila panjangnya <400, isi nol kanan untuk satu frame. Padding fitur tidak mengubah budget waveform. Fit standardisasi per dimensi pada chunk valid dari train saja; gunakan skala 1 jika SD <1e−6. Gunakan MLP per instance, 34 → 64 ReLU (dropout 0,1 saat training), lalu attention skalar 64 → 32 tanh → 1. Skor `s_i` dinormalisasi per bag pada loss, dan dipilih secara keras pada inferensi. Istilah MIL merujuk struktur bag/instance dan supervisi lemah dari label utterance melalui teacher. L1 tidak mempelajari classifier CE internal, dan label bag tidak disalin sebagai label chunk.

Teacher dan encoder akhir memakai bobot frozen yang sama (Mode A). Untuk chunk i, `e_i=E(x_i) ∈ R^1024`, `m=(Σe_i)/N`. Fit head teacher multinomial ber-L2 `h1` pada mean embedding chunk train. Untuk `N>1`, target utama **cached LOO satu komponen**:

```text
u_i = CE(h1((N m − e_i)/(N−1)), y) − CE(h1(m), y)
σ = std_pop(u)
z_i = (u_i − mean(u)) / σ jika σ ≥ 1e−4; z_i = 0 bila σ < 1e−4
q = softmax(z / 0,7); a = softmax(s)       [hanya instance valid]
L1 = Σ_b w(y_b) KL(q_b || a_b) / Σ_b w(y_b)
```

Ambang stabilitas dan suhu adalah default usulan. Simpan utilitas bertanda sebelum standardisasi. Bag datar memberi target uniform; tie deterministik pada pemilihan. Keluarkan bag N=1 dari kedua objective selector pada kontras L1−L0, karena ranking tidak dapat diidentifikasi; tetap latih/evaluasi head downstream pada kasus tersebut. Gunakan bobot `w(y)=1/n_train(y)` dari bag eligible pada partisi fitting yang sama untuk CE-only dan KL-only, dengan normalisasi jumlah bobot sesuai objective. N=1 tidak menghasilkan LOO. L0 memakai `CE(g(Σ softmax(s)_i φ(x_i)), y)` dengan classifier internal train-only, scorer dan fitur identik. Bandingkan kedua prosedur supervisi secara utuh; classifier internal CE memang melekat pada L0.

LOO di ruang embedding meringankan pembentukan target dan mengukur selisih loss terhadap satu himpunan chunk. Transfer ke crop waveform sekali forward diuji secara empiris; mean embedding dan representasi crop dapat berbeda. Interaksi/redundansi antarsegmen dan teacher error membatasi interpretasi utilitas. Audit utility negatif/datar, teacher accuracy dan cakupan semua bag, stabilitas ranking lintas seed, top/bottom, recall kelas low-arousal, posisi/tail dan versi tanpa fitur posisi/durasi bila L3/L4 dijalankan. Pertahankan contoh yang salah diklasifikasi teacher. Waveform LOO atau sampled subset utility hanya diagnostik; waveform LOO memerlukan N+1 forward per utterance per pembuatan target sebelum biaya cross-fit.

### Kandidat replikasi Phase 6B

L2 memakai `0,5 Z(LOO) + 0,3 Z(log p_h1(y|e_i)) + 0,2 Z(cos(e_i,E(x_full)))`. Logp mengevaluasi head mean pada chunk tunggal, cosine mengukur kemiripan embedding. Terapkan guard standardisasi konsisten pada ladder, dokumentasikan jika replikasi historis mempertahankan guard lama. Fitur 174 = 34 awal + 34 delta mean bag + 34 z-score bag + 4 posisi/jarak tengah/fraksi valid/logN + 34 delta kiri + 34 kanan. L4 menguji interaksi konteks (titik awal d_model 64, empat heads); arsitektur penuh 6B tercatat 36.999/37.064 parameter menurut 6/7 kelas, termasuk komponen classifier internal. L5 menguji KL vs tambahan logistic ranking pada arsitektur/utility tetap. Referensi 6B memakai KL berbobot kelas, `0,3·mean[clip(u_i−u_j,0,3)·softplus(−(s_i−s_j))]` pada pasangan valid dengan gap >0,15, tanpa bobot kelas eksplisit pada term pasangan dan dengan koefisien CE 0. Bag tanpa pasangan memberi term nol. `u` pada term historis adalah target hybrid. Ini distilasi distribusi posisi, bukan distilasi probabilitas kelas. [Rekonsiliasi implementasi](../option-b-literature/pilot-6b-reconciliation.md).

## 2. Pemisahan data dan dataflow

```mermaid
flowchart TD
  A["Partition penutur dan kunci holdout"] --> B["Inner-train: DSP 34, chunk embedding E 1024"]
  B --> C["Fold teacher: fit h1 di subfold lain, hitung target OOF"]
  B --> D["Fit scaler DSP pada inner-train"]
  C --> E["Fit student dengan KL pada distribusi posisi"]
  D --> E
  E --> F["Inner-val: early stop dan pemilihan development"]
  F --> G["Kunci konfigurasi; refit dev-only dengan OOF baru"]
  G --> H["Fit head bersama pada full + crop dari train saja"]
  I["Inferensi: waveform mono 16 kHz → chunk"] --> J["DSP dan scorer → hard window dengan cap"]
  J --> K["Frozen E sekali forward → embedding 1024"]
  K --> L["Head bersama → label utterance"]
  H --> L
```

1. Pada setiap outer-train, pisahkan inner-train dan inner-val berdasarkan penutur sebelum chunking. Pertahankan semua turunan audio pada split asal. Development menilai konfigurasi melalui fold yang telah dicatat; holdout akhir tetap terkunci.
2. Default tiga subfold penutur deterministik pada inner-train (seed 20261211; catat manifest dan support). Untuk setiap subfold target, fit scaler embedding dan `h1` pada speaker subfold lainnya saja; pakai L2 teacher tetap `10^-2` untuk mencegah tuning melalui subfold target. Jalankan h1 pada mean embedding OOF untuk membuat utility. Teacher encoder frozen dan cache berisi input/embedding train berprovenance; tidak ada fitting lintas fold pada cache. Gabungkan utility OOF dengan kunci utterance unik, tanpa duplikasi atau celah. Scaler DSP student fit inner-train; h1 inner-val fit seluruh inner-train dan tidak belajar dari inner-val. Label inner-val boleh dipakai untuk evaluasi dan target loss validasi.
3. Early stopping L0/L1 memakai loss validasi masing-masing. Pilih L2 downstream pada representasi train/inner-val yang sesuai. Pemilihan perbandingan development memakai Macro-F1 seed-mean pada budget/head identik. Setelah konfigurasi disepakati, tetapkan epoch refit per varian/seed dari median best epoch development (bulatkan ke bilangan terdekat, 0,5 ke atas), kunci hyperparameter dan L2 dari dev, fit student pada seluruh dev dengan subfold OOF baru dan scaler dev-only, lalu fit head downstream pada seluruh dev. Tuning dan target holdout tidak ada dalam jalur ini. Laporkan ownership fold speaker, counts dan class support, seeds, scaler/target lineage serta fingerprint checkpoint; gunakan data development saja untuk mengulang partisi deterministik bila support fitting kurang. Jika tidak ada assignment dengan support yang sah, tahan kontras terkait dan laporkan, tanpa memasukkan speaker validasi/test atau mengganti kelas diam-diam.
4. Online menerima keseluruhan utterance. Jika N=1 atau K=N, lewati ekstraksi fitur selector dan ranking untuk policy crop. Jika tidak, hitung DSP untuk semua chunk; tambahan 174 hanya bagi varian kontekstual yang diuji. Score, pilih crop, lalu satu forward E dan classifier. Kondisi independent merata-ratakan embedding tiap item terpilih. Inferensi memakai scaler/head beku, tanpa utility, y, gradient, full embedding tambahan atau cache fitur/skor/embedding. Profil biaya offline teacher terpisah.

## 3. Geometri dan pencocokan sampel

Dengan `L>0` sampel, `W=16000`, `N=ceil(L/W)` dan `K=min(N,max(1,ceil(rN)))`; r utama 0,50. Chunk i (indeks 0) adalah interval setengah terbuka `[iW,min((i+1)W,L))`. Tail dipertahankan. Definisikan sebelum scoring:

```text
len(j) = min((j+K)W,L) − jW              untuk j=0,...,N−K
B = min_j len(j) = L − (N−K)W
j* = argmax_j Σ_{i=j}^{j+K−1} score_i    tie → j terkecil
crop(x,j*) = x[j*W : j*W+B]
tensor(x,j*) = pad_zero_right(crop, max(0,400−B))
```

Cap ini berlaku untuk semua kondisi kontigu yang dipasangkan (learned, RMS, uniform, random, bottom). Skor learned berupa logit mentah dengan aturan yang sama untuk seluruh varian; skor RMS adalah akar rerata kuadrat sampel waveform valid dari chunk, dihitung sebelum padding. Terapkan aturan tie setelah memastikan semua skor finite; laporkan kegagalan validasi input/score tanpa imputasi. Top-K individual invarian terhadap softmax, tetapi penjumlahan skor jendela tidak selalu invarian; raw-logit untuk Phase 7B adalah default pra-test, sejalan dengan skor pre-softmax yang dipakai Stage B2. Skor memanfaatkan chunk kandidat penuh dan sebagian ujung window dapat terpotong oleh cap. Karena cap bergantung pada panjang sebelum prediksi, tidak timbul evaluasi yang hanya memilih pasangan dengan panjang sama setelah seleksi. Dampaknya diperiksa melalui natural-K dan sensitivitas utterance tanpa tail; laporkan selisih kandidat yang dipilih dengan audio yang benar-benar dikirim.

| L (sampel) | N, K pada r=0,50 | Panjang window valid dari kiri | B | Crop jika terpilih window pertama / terakhir |
| --- | --- | --- | --- | --- |
| 18.000 | 2, 1 | 16.000 dan 2.000 | 2.000 | [0,2000) / [16000,18000) |
| 38.000 | 3, 2 | 32.000 dan 22.000 | 22.000 | [0,22000) / [16000,38000) |
| 56.000 | 4, 2 | 32.000, 32.000 dan 24.000 | 24.000 | [0,24000) / [32000,56000) |
| 16.120 | 2, 1 | 16.000 dan 120 | 120 | 120 sampel valid lalu 280 nol pada kedua kondisi |
| 12.000 | 1, 1 | 12.000 | 12.000 | utterance penuh, selector bypass |

Semua utterance valid dengan pasangan prediksi masuk estimand ALL, termasuk N=1 dan K=N. Analisis strata dipisah menjadi N=1, K=N>1, K=1<N, 1<K<N. Hanya stratum terakhir menguji constraint kontiguitas terhadap subset multichunk. Untuk K=N, raw concat kronologis nonoverlap identik bit-per-bit dengan audio preprocess sebelum padding; pengecekan parity prediksi perlu head/input yang identik. Untuk RQ3 kontigu vs unrestricted dengan B sama, ambil B sampel pertama dari concat kronologis raw subset; setiap subset K cukup panjang karena hanya satu chunk yang mungkin pendek. Untuk independent vs single-pass, bekukan subset serta potongan per chunk yang membentuk B (buang potongan kosong), encode potongan yang sama secara terpisah vs concat; 400 sampel minimum diterapkan per item sehingga panjang tensor dapat berbeda. Laporkan perbedaan dan sensitivitas tanpa item sub-minimum. Untuk raw vs cosine crossfade (default opsional 160 sampel pada seam nonadjacent, clamp hingga seperempat panjang kedua sisi valid dan lewati bila <8 sampel, mengikuti pilot), bekukan subset asli; crossfade dapat mengurangi durasi efektif. Sensitivitas panjang tensor memakai trim raw ke panjang xfade dan melaporkan bahwa trim mengubah cakupan sampel. Jangan memberi interpretasi efek seam murni dari batching, per-input normalization, panjang, subset atau head yang berbeda.

Log N, K, stratum, label, durasi asli, jumlah sampel sumber unik sebelum/sesudah cap dan crossfade (termasuk sampel yang berkontribusi dalam overlap crossfade), panjang waveform sebelum/sesudah crossfade, panjang tensor termasuk padding, item/call backbone dan retention per utterance. Laporkan tail, distribusi dan kasus pemotongan berat. Bandingkan K dan durasi secara terpisah.

## 4. Head, random dan tuning

`head_aug_contig_v2` adalah satu multinomial logistic linear ber-L2 dengan scaler embedding bersama. Untuk setiap utterance partisi fitting, buat dua baris berbobot sama: `E(x_full)` dan `E(exact-cap crop)`. Pilih j uniform pada `0..N−K` dengan RNG seed 11 dan urutan ID train stabil; simpan indeks. Jika hanya satu window, kedua baris boleh identik, sehingga bobot total per utterance tetap sama. Validasi L2 pada full + uniform crop inner-val dengan resep yang sama dan partisi RNG terpisah; kandidat `{1e−4,1e−3,1e−2,1e−1}`, Macro-F1, tie L2 terkecil. Fit dev akhir dengan L2 pilihan development; bandingkan B0 dengan head bersama untuk RQ2. Pilot `head_aug` memakai full + uniform stitched, sehingga angka pilot tidak mengukur v2.

`head0` fit full-only untuk uji drop-in. `head_matched` fit pada representasi masing-masing kondisi dan seed dari partisi train yang sama. Semua head memakai arsitektur, aturan label, support, scaler train-only dan grid/aturan regularisasi yang sama dengan representasi masing-masing. Head bersama pada kontras temporal mengendalikan bobot meski terdapat distribution shift. Deterministic uniform memilih window yang start-nya paling dekat dengan pusat (tie indeks kecil); untuk unrestricted pilih indeks merata termasuk kedua ujung saat K≥2, pusat saat K=1. Random kontigu memilih window uniform, unrestricted memilih K indeks uniform tanpa replacement, urutkan kronologis. Seed usulan 11/23/37/53/71; learned 17/42/73 seluruhnya dilaporkan. Hindari best-seed reporting.

Default recipe L0/L1: AdamW, LR 0,001, weight decay 0,01, 50 epoch maksimal, patience 8, batch 32, adaptasi [Phase 6](../mil-pilot/scripts/mil_model.py). Jika dibutuhkan, bandingkan paling banyak LR {0,0005; 0,001} pada development dengan aturan sama untuk kedua varian; kunci sebelum test. Gunakan L1 sebagai metode estimand primer walaupun ladder menemukan kandidat lain; kandidat lanjutan dilaporkan terpisah. `r=0,25` stress (sering K=1), 0,75 eksploratif, 1 kontrol; 1,5/2 s sensitivitas terbatas, 3 s pembanding historis/stratum panjang, 0,5 s probe historis, overlap 50% hanya opsional. Tidak ada grid Cartesian.

## 5. Urutan praktis dan sumber daya

Sesudah seminar dan persetujuan protokol: bekukan partisi/manifest, jalankan kontrol geometri dan baseline pada development, fit dan audit L0/L1, pilih regularisasi/epoch, lalu selesaikan benchmark proxy dan kontras temporal minimum. Jalankan L2–L5 hanya sesuai waktu/pertanyaan yang tersisa; E frozen dapat di-cache untuk kualitas train/dev dengan provenance, dan simpulkan biaya CPU melalui jalur uncached. CREMA-D adalah prioritas, Emo-DB deskriptif, korpus restricted dan VPS produksi bersifat opsional atas akses/izin. Holdout dibuka setelah keputusan, manifest, matriks dan rencana statistik tercatat. [Matriks](experiment-matrix.md), [kontrol CPU](../../system-pipeline.md), [aturan statistik](../../statistical-analysis.md).
