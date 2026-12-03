# Statistical Analysis Plan

Dokumen ini adalah otoritas kanonis untuk rencana analisis statistik, estimand, ukuran efek, reliabilitas penilai, power analysis, dan batas interpretasi hasil penelitian. Desain eksperimen dan definisi variabel ditetapkan di [methodology.md](methodology.md).

Seluruh rencana analisis pada dokumen ini berstatus `PROPOSED` sampai studi pilot selesai, struktur efek acak diverifikasi terhadap data pilot, dan protokol akhir dikunci sebelum eksperimen utama dimulai.

## 1. Statistik Deskriptif

- Distribusi frekuensi dan proporsi skor ordinal 1 sampai 5 per kondisi (`E0` sampai `E6`) untuk setiap dimensi evaluasi manusia.
- Median dan interquartile range (IQR) per kondisi dan per dimensi.
- Ringkasan deskriptif audit klaim faktual: jumlah klaim per pesan, jumlah pesan tanpa klaim, serta proporsi `supported`, `contradicted`, dan `not found` untuk *factual support* dan *faithfulness*.
- Ringkasan deskriptif opsional untuk panjang prompt (token), panjang output, estimasi biaya, dan latensi generasi per kondisi.

## 2. Inter-Rater Agreement dan Reliabilitas

- Estimasi kesepakatan antar evaluator praktisi untuk rating ordinal menggunakan **ordinal Krippendorff's alpha** atau **generalized weighted kappa**, disertai justifikasi pemilihan metrik dan confidence interval.
- Untuk audit dekomposisi dan anotasi klaim faktual/faithfulness, laporkan kesepakatan antar anotator manusia pada sampel validasi.

## 3. Pemodelan Utama untuk Rating Ordinal (`PROPOSED`)

- **Model utama**: Cumulative Link Mixed Model (CLMM) karena outcome kualitas pesan berskala ordinal (1 sampai 5) dan tidak mengasumsikan jarak interval antar tingkat skor sama secara otomatis.
- **Efek tetap (*fixed effect*)**: `context_configuration` (tujuh tingkat: `E0` sampai `E6`, dengan `E1` sebagai acuan untuk kontras terencana).
- **Struktur efek acak (*random effects*)**:
  - `prospect` sebagai random effect (blok pengukuran berulang).
  - `evaluator` dimodelkan sesuai desain dan jumlah penilai; jika jumlah evaluator sangat sedikit (misalnya 2 sampai 3 praktisi), pertimbangkan memodelkan `evaluator` sebagai fixed effect dengan catatan eksplisit mengenai batas generalisasi ke populasi penilai.
  - `message` sebagai random effect apabila satu pesan dinilai berulang oleh beberapa evaluator.
  - `run` dimodelkan bila terdapat beberapa pengulangan generasi per kondisi-prospek.
- **Finalisasi pasca-pilot**: struktur akhir random effects ditentukan setelah analisis data pilot untuk mencegah pseudoreplikasi sekaligus menjaga stabilitas estimasi.
- **Diagnostik model wajib**: pemeriksaan asumsi *proportional odds*, konvergensi optimasi, *identifiability*, dan kecocokan model (*goodness-of-fit*).

## 4. Hierarki Pengujian Hipotesis dan Planned Contrasts (`PROPOSED`)

### 4.1 Primary Omnibus Test (`Relevance`)
- Menguji pengaruh konfigurasi konteks (`E0` sampai `E6`) terhadap distribusi rating ordinal `Relevance` menggunakan CLMM dan **Likelihood Ratio Test (LRT)** yang membandingkan model dengan `context_configuration` terhadap model nested tanpa `context_configuration` (dengan struktur random effect yang identik), apabila model memenuhi persyaratan diagnostik dan konvergensi.
- `H0`: Tidak terdapat pengaruh `context_configuration` (`E0` sampai `E6`) terhadap distribusi rating ordinal `Relevance` dalam model.
- `H1`: Setidaknya satu konfigurasi konteks menghasilkan distribusi rating ordinal `Relevance` yang berbeda secara sistematis.

### 4.2 Primary Planned Contrasts (`Relevance`)
Enam perbandingan terencana pada outcome utama `Relevance` (bukan hipotesis sekunder):
1. `E1 vs E0`: full context vs baseline
2. `E1 vs E2`: kontribusi marginal Campaign Context
3. `E1 vs E3`: kontribusi marginal Company Context
4. `E1 vs E4`: kontribusi marginal Contact Context
5. `E1 vs E5`: kontribusi marginal ICP Context
6. `E1 vs E6`: kontribusi marginal Buying Signal Context

- **Koreksi multiplisitas primer**: terapkan prosedur **Holm** pada family enam primary planned contrasts ini sebagaimana ditetapkan sebelum pengumpulan data utama.
- **Aturan gatekeeping (`PENDING`)**: apakah interpretasi konfirmatori primary planned contrasts mensyaratkan hasil omnibus LRT signifikan (*hierarchical/gatekeeping rule*) atau dilaporkan bersama dengan koreksi Holm wajib diputuskan secara eksplisit sebelum eksperimen utama, bukan berdasarkan p-value hasil eksperimen.

### 4.3 Secondary Analyses dan Family Pengujian Sekunder (`PROPOSED` / `PENDING`)
- Mencakup analisis untuk `Personalization`, `Product-customer alignment`, `General message quality`, `Factual support`, dan `Faithfulness`.
- Family pengujian dan strategi koreksi multiplisitas untuk outcome sekunder dipisahkan dari family primer `Relevance` dan wajib dikunci sebelum pengumpulan data utama (`PENDING`).

## 5. Estimand dan Effect Size

Laporkan ukuran efek yang mudah ditafsirkan bersama confidence interval:
- **Odds ratio (OR)** dan 95% CI untuk setiap kontras terencana.
- **Probabilitas prediksi rating tinggi (skor 4 sampai 5)** per kondisi dan **selisih probabilitas (dalam percentage points)** beserta confidence interval.
- Jangan menafsirkan selisih skor rata-rata mentah seolah-olah skala Likert ordinal bersifat interval secara otomatis.

## 6. Analisis Data Audit Faktualitas dan Faithfulness

- Laporkan ringkasan deskriptif untuk kedua kerangka (*factual support* dan *faithfulness*), dengan memisahkan pesan tanpa klaim faktual (penyebut nol tidak diubah menjadi 100% atau 0%).
- Apabila jumlah klaim dan struktur data memadai, gunakan **mixed-effects binomial** (misalnya `supported` vs tidak) atau **mixed-effects multinomial** (`supported` / `contradicted` / `not found`) dengan memperhitungkan pengelompokan klaim per `message` dan `prospect` serta perbedaan jumlah klaim antar pesan.
- **Larangan pseudoreplikasi**: jangan menghitung klaim individual sebagai sampel perusahaan independen.

## 7. Power Analysis dan Penentuan Ukuran Sampel (`PENDING`)

- Ukuran sampel perusahaan utama dan jumlah pengulangan ditentukan melalui **simulasi berbasis data pilot** (5 sampai 10 perusahaan) dengan menetapkan ukuran efek minimum yang bermakna secara praktis (*minimum meaningful effect size*).
- Ukuran sampel akhir wajib dikunci sebelum eksperimen utama berjalan.
- Angka 30 perusahaan yang disebut dalam perencanaan awal semata-mata merupakan ilustrasi, bukan hasil perhitungan power analysis.

## 8. Rencana Fallback dan Integritas Analisis

- Apabila CLMM tidak konvergen atau tidak feasible pada data aktual (misalnya karena separasi sempurna atau ukuran kelompok acak yang terlalu kecil), terapkan alternatif metode berpasangan/hierarkis yang sesuai skala ordinal dan struktur ketergantungan data, yang kriterianya ditetapkan sebelum eksperimen utama dimulai (`PENDING`).
- **Larangan p-hacking**: dilarang mengganti metode analisis atau family koreksi hanya karena p-value tidak sesuai harapan.

## 9. Batas Interpretasi Hasil

- Hasil tidak signifikan secara statistik (`p >= alpha`) bukan bukti bahwa dua kondisi setara.
- Klaim **Minimum Effective Context (MEC)** bersifat opsional dan hanya dapat dibuat apabila dilakukan pengujian kombinasi konteks tambahan menggunakan desain **equivalence** atau **non-inferiority** dengan margin yang ditetapkan sebelum analisis.
- Konfigurasi full context (`E1`) tidak harus terbukti unggul agar penelitian valid; temuan bahwa penghilangan blok tertentu tidak menurunkan atau justru meningkatkan kualitas/faithfulness tetap merupakan hasil empiris yang sah.
