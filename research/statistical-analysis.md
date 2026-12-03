# Statistical Analysis Plan

Dokumen ini adalah otoritas kanonis tunggal untuk rencana analisis statistik, estimand, ukuran efek, *inter-rater agreement* dan reliabilitas, pemodelan audit klaim, *simulation-based power analysis*, aturan fallback a priori, serta batas interpretasi hasil penelitian. Desain eksperimen, definisi variabel, rubrik 1-5, dan protokol audit klaim ditetapkan pada [methodology.md](methodology.md).

> **Status Dokumen (`PROPOSED`, diperbarui pasca-Prompt 6B, `2026-12-03`)**: Seluruh spesifikasi pemodelan, aturan *gatekeeping*, family koreksi multiplisitas, dan grid simulasi *power analysis* pada dokumen ini berstatus **`PROPOSED`**. Spesifikasi final dan ukuran sampel utama **belum dikunci** hingga finalisasi metodologi (Prompt 6C), studi pilot (5 sampai 10 prospek) selesai, diagnostik model pada data pilot dievaluasi, dan protokol akhir disetujui pembimbing sebelum eksperimen utama berjalan.
>
> **Disiplin Atribusi Literatur**: Dasar pemodelan ordinal/CLMM, interpretasi parameter, simulasi power, dan *agreement/reliability* ditopang oleh artikel lokal terverifikasi: Batch 4 (`62, 64, 66, 68, 76, 77`), Batch 5 (`65` ten Hove et al., 2024 untuk ICC desain tidak lengkap), serta Prompt 6B (`91` Holm 1979 primer & `87` Aickin & Gensler 1996 untuk koreksi *step-down* Holm dan *Holm-adjusted P values*; `88` Krippendorff 2011 dokumen metodologis institusional Penn ScholarlyCommons untuk Krippendorff's alpha; `89` Bolker et al. 2009 dan `90` Brooks et al. 2017 opsional untuk prinsip/perangkat lunak GLMM). Prosedur kondisional yang **belum** memiliki PDF lokal (uji nonparametrik fallback ekstrem Friedman 1937 / Wilcoxon 1945 dan TOST frequentist Lakens et al. 2018) tetap ditandai **`PENDING`** dan tidak diatribusikan ke korpus lokal.

## 1. Statistik Deskriptif

Sebelum inferensi, seluruh data eksperimen diringkas secara deskriptif pada skala yang sesuai jenis datanya:

- **Rating manusia ordinal (skala 1 sampai 5)** per kondisi (`E0` sampai `E6`) dan per dimensi (`Relevance`, `Personalization`, `Product-customer alignment`, `General message quality`):
  - Distribusi frekuensi dan proporsi untuk setiap kategori skor `1`, `2`, `3`, `4`, dan `5`, serta proporsi skor tinggi `P(Y >= 4)`.
  - Median dan *interquartile range* (IQR).
  - **Larangan interpretasi metrik**: jangan menafsirkan selisih rata-rata (*mean*) atau simpangan baku (*SD*) mentah skor Likert seolah-olah skala ordinal berjarak interval seragam, karena pola respons non-linear dan efek lantai/langit-langit mendistorsi mean, SD, dan jarak relatif antar kondisi (`ev-liddell-01`, `ev-liddell-03`, `ev-taylor-01`).
- **Audit klaim faktual dan faithfulness (`verdict_full` dan `verdict_prompt`)**:
  - Distribusi jumlah klaim verifiabel per pesan (`N_m`: median, IQR, min-maks), **proporsi pesan tanpa klaim (`ZeroClaimRate`)**, jumlah klaim tidak didukung per pesan (`Unsup_{m,k} = X_{m,k} + U_{m,k}`), jumlah kontradiksi per pesan (`X_{m,k}`), serta proporsi *extrinsic factual match* (lihat Bagian 7).
  - Ringkasan terpisah untuk **macro-average** (rata-rata proporsi per pesan dengan `N_m > 0`) dan **micro-average** (proporsi terpool tingkat klaim), dengan pesan `N_m = 0` dicatat `NA` pada proporsi (tidak pernah diberi `100%` atau `0%`).
- **Log operasional generasi (deskriptif opsional)**:
  - Ringkasan panjang prompt (token), panjang output (token/kata), latensi generasi, dan estimasi biaya API per kondisi (`E0-E6`). Metrik ini tidak dipakai sebagai ukuran efektivitas penjualan.

## 2. Hierarki Unit Observasi dan Rasional Pemilihan CLMM (`PROPOSED`)

### 2.1 Hierarki Data Eksperimen (Pencegahan Pseudoreplikasi)

Eksperimen *Leave-One-Context-Out* menghasilkan struktur data bertingkat (*hierarchical / crossed*) berikut:

1. **Tingkat prospek (`prospect`)**: unit eksperimental utama dan blok pengukuran berulang (*within-prospect*). Setiap prospek yang sama diuji pada seluruh 7 kondisi (`E0` sampai `E6`).
2. **Tingkat pesan (`message`)**: satu email penawaran utuh yang dihasilkan untuk kombinasi `(prospect, condition, run)`. Apabila jumlah pengulangan generasi `R_gen = 1`, terdapat tepat 7 pesan per prospek; bila `R_gen > 1`, terdapat `7 * R_gen` pesan per prospek.
3. **Tingkat rating (`rating`)**: satu baris penilaian ordinal 1 sampai 5 oleh seorang `evaluator` praktisi terhadap satu `message` pada satu dimensi kualitas (disimpan dalam format panjang / *long format*, `ev-burkner-04`).
4. **Tingkat unit klaim (`claim_unit`)**: satu klaim atomik verifiabel hasil dekomposisi dari satu `message`, yang menerima label 3 kelas independen pada `verdict_full` dan `verdict_prompt`.

> **Aturan anti-pseudoreplikasi**: Banyak rating dari beberapa evaluator atas pesan yang sama, beberapa `run` pada prospek yang sama, maupun banyak klaim atomik dalam satu pesan **bukan** observasi perusahaan independen. Seluruh model inferensial wajib memodelkan struktur pengelompokan yang relevan secara eksplisit (`ev-burkner-04`, `ev-taylor-02`).

### 2.2 Rasional CLMM Dibanding Model Metrik (LME / ANOVA / Rata-Rata Likert)

Pemilihan **Cumulative Link Mixed Model (CLMM)** sebagai model utama didasarkan pada empat bukti metodologis terverifikasi (dengan catatan batas transfer bahwa bukti empiris berasal dari psikologi, psikolinguistik, dan evaluasi NLG umum, lalu diadaptasi ke evaluasi pesan B2B NexLeads):

1. **Kesesuaian teoretis dengan skala Likert 1-5**: Skor 1-5 pada rubrik kualitas pesan merupakan kategorisasi terurut dari konstruk persepsi laten kontinu; model kumulatif adalah kelas model ordinal paling natural untuk proses kategorisasi tersebut tanpa memaksakan jarak interval seragam (`ev-burkner-01`, `ev-burkner-02`).
2. **Menghindari inflasi galat Tipe I dan distorsi ukuran efek**: Analisis data ordinal dengan model metrik (*t*-test, ANOVA, LME) memicu distorsi ukuran efek, penurunan daya deteksi, dan inflasi *false alarm* tajam (mis. 0,182 dibanding nominal 0,05 pada simulasi asimetri batas skala + varians laten tak sama, `ev-liddell-01`, `ev-liddell-02`). Merata-ratakan beberapa item atau rating menjadi skor gabungan **tidak** menyelesaikan bias ini dan bahkan dapat memperburuk *false alarm* (`ev-liddell-03`). Karena distorsi laten tidak selalu terlihat pada skor teramati, penggunaan model ordinal sejak awal adalah default yang paling aman (`ev-liddell-04`).
3. **Efisiensi *statistical power* pada evaluasi teks manusia**: Pada evaluasi manusia NLG bervarians tinggi dengan ukuran sampel terbatas, CLMM selalu mencapai *statistical power* lebih tinggi daripada *linear mixed-effects model* (LME), terutama untuk efek kecil dan varians tinggi; pada simulasi ID `66`, CLMM dengan 50 item menyamai *power* LME dengan 100 item (`ev-howcroft-01`, `ev-howcroft-02`, `ev-howcroft-03`).
4. **Pemisahan sinyal kondisi dari bias gaya respons penilai**: CLMM dengan *flexible thresholds* dan efek penilai serta item memulihkan lokasi laten secara linier sambil melepaskan diri dari pola respons non-linear penilai (*edge-biased*, *left/right-biased*, *centre-biased*; `ev-taylor-01`, `ev-taylor-02`, `ev-taylor-04`).

## 3. Spesifikasi Kandidat CLMM, Efek Acak, dan Diagnostik (`PROPOSED`)

### 3.1 Formulasi Umum, Link Function, dan Ambang (*Thresholds*)

Untuk rating ordinal `Y_{imr} in {1, 2, 3, 4, 5}` pada prospek `i`, pesan `m`, dan evaluator `r`, model kumulatif memodelkan probabilitas kumulatif:

```text
P(Y_{imr} <= k | X, Z) = g^{-1}(tau_k - eta_{imr}),   k = 1, 2, 3, 4
P(Y_{imr} = k | X, Z)  = P(Y_{imr} <= k) - P(Y_{imr} <= k - 1)
```

dengan `-inf = tau_0 < tau_1 < tau_2 < tau_3 < tau_4 < tau_5 = +inf`. Penggunaan tanda minus pada `- eta_{imr}` memastikan koefisien positif (`beta > 0`) berarti peluang lebih tinggi berada pada kategori skor yang lebih tinggi (`ev-gambarota-01`, `ev-burkner-02`).

- **Link function utama (`PROPOSED`)**: **Logit** (`g(p) = log(p / (1 - p))`, *cumulative logit / proportional odds*), karena merupakan link kanonis dan menghasilkan **cumulative odds ratio (OR)** yang lebih intuitif dikomunikasikan kepada praktisi dibanding selisih *z-score* probit (`ev-gambarota-01`).
- **Pemeriksaan sensitivitas link**: jalankan perbandingan dengan **link probit** (`Phi^{-1}(p)`) pada spesifikasi identik dan laporkan *log-likelihood* serta konsistensi arah/signifikansi kontras (`ev-burkner-05`).
- **Struktur ambang**: gunakan **`threshold = "flexible"`** (4 ambang bebas `tau_1..tau_4` tanpa paksaan simetri atau jarak seragam) sebagai default paling generalizable (`ev-taylor-04`).
- **Implementasi utama vs alternatif**:
  - **Utama**: *Maximum Likelihood* CLMM pada R `ordinal::clmm()` (dengan asumsi *equal latent variance* sebagai model lokasi primer karena secara komputasi sangat efisien dan memberi estimasi lokasi hampir identik dengan model distribusional saat varians laten tidak terlalu ekstrem, `ev-taylor-03`).
  - **Sensitivitas *unequal latent variance***: karena `ev-liddell-06` membuktikan model ordinal *equal variance* dapat mengalami bias dan inflasi *false alarm* jika varians laten antar kondisi sangat berbeda, jalankan pemeriksaan sensitivitas *location-scale* (mis. `brms` Bayesian CLMM dengan `disc ~ 0 + condition` atau `ordinal::clm(..., scale = ~ condition)` sebagai diagnostik) pada data pilot dan data utama.

### 3.2 Kandidat Struktur Efek Tetap dan Efek Acak (Finalisasi Pasca-Pilot)

Faktor eksperimental `condition` (`E0` sampai `E6`) dikodekan dengan **`E1` (Full Context) sebagai level referensi**, sehingga 6 koefisien kontras terhadap `E1` langsung memetakan estimand utama (`E1 vs E0` dan kontribusi marginal `E1 vs E2..E6`). Struktur efek acak ditentukan berdasarkan desain aktual pasca-pilot agar menghindari pseudoreplikasi sekaligus menjaga *identifiability*:

| Skenario Desain Aktual | Struktur Kandidat Prediktor Linear `eta` (`PROPOSED`) | Rasional & Batas Generalisasi |
| :--- | :--- | :--- |
| **Kandidat Utama A** (jumlah praktisi kecil, mis. `R_eval = 2-3`; setiap pesan dinilai oleh `>= 2` praktisi; `R_gen = 1`) | `condition + evaluator + (1 | prospect) + (1 | message)` | `prospect` memodelkan korelasi *within-prospect*; `message` mencegah pseudoreplikasi multi-rating pada pesan yang sama; **`evaluator` sebagai *fixed effect*** menghindari estimasi varians *random intercept* yang tidak stabil/singular pada 2-3 penilai (dengan catatan batas generalisasi: inferensi berlaku untuk panel praktisi terkalibrasi tersebut, bukan sampel acak dari seluruh populasi SDR). |
| **Kandidat B** (panel praktisi besar, mis. `R_eval >= 8-10` dari populasi praktisi; `R_gen = 1`) | `condition + (1 | prospect) + (1 | evaluator) + (1 | message)` | Memodelkan varians antar-penilai sebagai *random intercept* (`ev-burkner-04`, `ev-taylor-02`) sehingga memungkinkan generalisasi lebih luas lintas penilai bila jumlah penilai memadai. |
| **Kandidat C** (pengulangan generasi `R_gen > 1` per sel `prospect x condition`, sehingga *random slope* kondisi teridentifikasi) | `condition + evaluator + (1 + condition | prospect) + (1 | message)` *(atau `(1 | prospect) + (1 | prospect:condition) + (1 | message)` bila *maximal slope* tidak konvergen)* | Menangkap heterogenitas efek ablasi antar-prospek; **`run`** hanya dimasukkan bila beberapa pengulangan dilakukan pada kondisi-prospek yang sama dan teridentifikasi tanpa kolinearitas penuh dengan `message` (jika `R_gen = 1`, `message` identik dengan `prospect:condition`, sehingga *random slope* penuh tidak teridentifikasi). |
| **Kandidat D** (alternatif Bayesian regularisasi / *unequal variance*, `brms`) | `bf(rating ~ 1 + condition + evaluator + (1 | prospect) + (1 | message), disc ~ 0 + condition)` | Dipakai untuk pemeriksaan sensitivitas heterogenitas varians laten (`ev-liddell-06`) atau fallback saat ML `clmm` tidak konvergen/singular (`ev-burkner-04`). |

### 3.3 Diagnostik Model Wajib Sebelum Inferensi

Sebelum melaporkan p-value atau CI dari CLMM utama, seluruh diagnostik berikut wajib dijalankan dan dicatat:
1. **Konvergensi optimasi**: periksa `max.grad` (mendekati 0, mis. `< 1e-4`), angka kondisi matriks Hessian (`cond.H`, tidak sangat besar / tidak singular), dan status konvergensi iterasi pada `ordinal::clmm`.
2. **Identifiability & singularitas efek acak**: pastikan komponen varians `prospect` dan `message` tidak kolaps ke batas nol secara artifisial akibat *over-parameterization*.
3. **Pemeriksaan asumsi *proportional odds* (PO)**: evaluasi apakah efek `condition` seragam lintas keempat batas ambang `1|2`, `2|3`, `3|4`, `4|5` (`ev-gambarota-02`, `ev-gambarota-03`) melalui perbandingan *log-likelihood* / grafik *empirical cumulative log-odds* per ambang dan uji pelonggaran PO (*partial proportional odds* / `nominal_test` pada model tanpa *random effects* atau perbandingan dengan model *adjacent-category* `cs()` pada `brms`, `ev-burkner-03`).
4. **Pemeriksaan kecocokan (*goodness-of-fit*) dan heterogenitas skala**: bandingkan probabilitas prediksi kategori model terhadap proporsi teramati per kondisi (analog pemeriksaan visual/KL pada `ev-liddell-01`), dan cek apakah memasukkan efek skala (`disc`/`scale`) mengubah kesimpulan kontras lokasi secara material (`ev-liddell-06`, `ev-taylor-03`).

## 4. Estimand Formal, Effect Size, 95% CI, dan Disiplin Interpretasi (`PROPOSED`)

### 4.1 Estimand Primer dan Arah Kontras

Pada outcome utama `Relevance` (dan secara paralel pada tiga dimensi ordinal sekunder):
- **Estimand distribusi per kondisi**: vektor probabilitas kategori `P(Y = k | condition = E_c)` untuk `k = 1..5` dan probabilitas rating tinggi **`P(Y >= 4 | condition = E_c)`** untuk tiap `E_c in {E0..E6}`.
- **Estimand efek keseluruhan (`RQ1`)**: perbedaan distribusi ordinal antara konfigurasi penuh (`E1`) dan baseline tanpa konteks prospek (`E0`).
- **Estimand kontribusi marginal tiap blok (`RQ2`)**: perubahan distribusi ordinal `Relevance` ketika tepat satu blok konteks dihilangkan dari `E1`:
  - `E1 vs E2`: kontribusi marginal **Campaign Context (`Ca`)**
  - `E1 vs E3`: kontribusi marginal **Company Context (`Co`)**
  - `E1 vs E4`: kontribusi marginal **Contact Context (`Ct`)**
  - `E1 vs E5`: kontribusi marginal **ICP Context (`I`)**
  - `E1 vs E6`: kontribusi marginal **Buying Signal Context (`B`)**
- **Konvensi arah kontras yang wajib konsisten**: seluruh kontras dinyatakan sebagai **`E1 - E_k`** (atau rasio odds `E1 / E_k` untuk peluang memperoleh skor lebih tinggi `Y > j`):
  - `OR(E1 vs E_k) > 1` (dan `Delta P(Y >= 4) = P_{E1} - P_{E_k} > 0` dalam *percentage points*) berarti **`E1` lebih tinggi daripada `E_k`**, yaitu penghilangan blok tersebut **menurunkan** kualitas (kontribusi marginal blok positif).
  - `OR(E1 vs E_k) < 1` (dan `Delta P(Y >= 4) < 0`) berarti **`E_k` lebih tinggi daripada `E1`**, yaitu penghilangan blok justru **meningkatkan** kualitas (efek gangguan/beban konteks, temuan empiris sah).

### 4.2 Ukuran Efek, 95% CI, dan Agregasi Kondisional vs Marginal

Setiap kontras wajib dilaporkan lengkap (bukan sekadar p-value):
1. **Cumulative Odds Ratio (`OR = exp(beta_{E1 - E_k})`)** beserta **95% CI** pada skala logit (`ev-gambarota-01`).
2. **Probabilitas prediksi kategori** (`P(Y = 1..5)` dan **`P(Y >= 4)`**) per kondisi beserta **95% CI** (`ev-burkner-02`).
3. **Selisih probabilitas rating tinggi (`Delta P(Y >= 4)`) dalam *percentage points* (pp)** beserta **95% CI** (diperoleh melalui *delta method* / *parametric bootstrap* / sampel posterior).
4. **Pembedaan agregasi kondisional (*subject-specific*) vs marginal (*population-averaged*)**:
   - Koefisien `beta` dan `OR` langsung dari CLMM bersifat **kondisional pada efek acak prospek/pesan tertentu (`u = 0`)**.
   - Untuk pelaporan probabilitas prediksi `P(Y >= 4 | condition)` yang mewakili rata-rata populasi prospek (alih-alih prospek hipotetis dengan `u = 0`), hitung **probabilitas marginal (*population-averaged*)** dengan mengintegrasikan/merata-ratakan prediksi melintasi distribusi *random effects* `prospect`/`message` dan merata-ratakan secara seimbang melintasi panel `evaluator` (mis. melalui *marginal standardization* / *G-computation* pada `emmeans`/sampel posterior). Jelaskan secara eksplisit pada tabel hasil apakah nilai yang ditampilkan adalah estimasi kondisional atau marginal.

### 4.3 Larangan Pemeringkatan Blok Berdasarkan Estimasi Titik Semata

Dilarang menyimpulkan peringkat absolut antar blok konteks (misalnya mengklaim *"Company Context lebih penting daripada Buying Signal Context"*) semata-mata karena estimasi titik `OR(E1 vs E3) > OR(E1 vs E6)` tanpa memeriksa tumpang tindih/lebar 95% CI atau melakukan **kontras berpasangan langsung antar kondisi ablasi (`E_a vs E_b`)** yang dilabeli sebagai analisis eksploratori (atau dikoreksi multiplisitasnya secara terpisah).

## 5. Matriks Pengujian Hipotesis, Hierarki, dan Koreksi Multiplisitas (`PROPOSED`)

### 5.1 Pemetaan Lengkap RQ -> Outcome -> Unit -> Model/Uji -> Effect Size & CI -> Multiplicity Family

| RQ | Outcome | Tingkat & Status | Unit Analisis | Model / Uji Utama (`PROPOSED`) | Ukuran Efek & 95% CI | Family Multiplisitas (`PROPOSED` / `PENDING`) |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **RQ1** | `Relevance` (skala 1-5) | **Primary** (`PROPOSED`) | `rating` (nested dlm `message`, `prospect`; disilangkan dgn `evaluator`) | **CLMM logit** (*flexible thresholds*) + **Omnibus LRT** (model penuh vs model tanpa `condition`) + kontras terencana `E1 vs E0` | Cumulative `OR` (`E1 vs E0`), `P(Y >= 4)` per kondisi, `Delta P(Y >= 4)` (pp), semua dgn nominal 95% CI | **Family Primer (`Relevance`)**: 1 omnibus LRT + 6 primary planned contrasts (`E1 vs E0, E2..E6`) dgn **Holm** (`ev-holm-01..04`, `ev-aickin-01..05`) |
| **RQ2** | `Relevance` (skala 1-5) | **Primary** (`PROPOSED`) | `rating` | **CLMM logit** sama seperti RQ1; 5 kontras terencana `E1 vs E2..E6` (kontribusi marginal `Ca, Co, Ct, I, B`) | Cumulative `OR` (`E1 vs E_k`), `P(Y >= 4)`, `Delta P(Y >= 4)` (pp), semua dgn nominal 95% CI | Bagian dari **Family Primer (`Relevance`)** yang sama (total 6 kontras primer, dikoreksi Holm) |
| **RQ1, RQ2** | `Personalization` (skala 1-5) | **Secondary** (`PROPOSED`) | `rating` | **CLMM logit** identik strukturnya dengan `Relevance` + omnibus LRT + 6 kontras `E1 vs E0, E2..E6` | Cumulative `OR`, `P(Y >= 4)`, `Delta P(Y >= 4)` (pp) + 95% CI | **Family Sekunder 1 (`Personalization`)**: 6 kontras dgn Holm, terpisah dari family primer *(status: `PENDING` kunci pra-eksperimen)* |
| **RQ1, RQ2** | `Product-customer alignment` (skala 1-5) | **Secondary** (`PROPOSED`) | `rating` | **CLMM logit** + omnibus LRT + 6 kontras `E1 vs E0, E2..E6` | Cumulative `OR`, `P(Y >= 4)`, `Delta P(Y >= 4)` (pp) + 95% CI | **Family Sekunder 2 (`Alignment`)**: 6 kontras dgn Holm, terpisah dari family primer |
| **RQ1, RQ2** | `General message quality` (skala 1-5) | **Secondary** (`PROPOSED`) | `rating` | **CLMM logit** + omnibus LRT + 6 kontras `E1 vs E0, E2..E6` | Cumulative `OR`, `P(Y >= 4)`, `Delta P(Y >= 4)` (pp) + 95% CI | **Family Sekunder 3 (`General quality`)**: 6 kontras dgn Holm, terpisah dari family primer |
| **RQ3** | `Factual support` (`verdict_full`: `supported`, `contradicted`, `not found`) | **Secondary** (`PROPOSED`) | `claim_unit` (bersarang dlm `message`, `prospect`) & `message` (untuk `Unsup`, `ZeroClaimRate`) | **Minimum deskriptif berklaster** (`prospect` cluster bootstrap); **binomial GLMM** (`supported` vs non-supported, logit + Laplace) hanya bila syarat data terpenuhi (`ev-bolker-01..05`, `ev-brooks-01..05`) | Proporsi (*macro* & *micro*), `ZeroClaimRate`, selisih proporsi (*pp*) + 95% CI klaster; opsional `OR` (`supported` vs non-supported) bila GLMM layak | **Family Sekunder 4 (`Factual support`)**: 6 kontras `E1 vs E0, E2..E6` dgn Holm (bila inferensi GLMM dijalankan) |
| **RQ3** | `Context faithfulness` (`verdict_prompt`: `supported`, `contradicted`, `not found`) & *extrinsic factual match* | **Secondary** (`PROPOSED`) | `claim_unit` & `message` | **Minimum deskriptif berklaster** (`prospect` cluster bootstrap) + *extrinsic factual match*; **binomial GLMM** (`supported` vs non-supported) hanya bila data memenuhi (`ev-bolker-01..05`, `ev-brooks-01..05`) | Proporsi (*macro* & *micro*), `ZeroClaimRate`, proporsi *extrinsic match*, selisih proporsi (*pp*) + 95% CI klaster; opsional `OR` | **Family Sekunder 5 (`Faithfulness`)**: 6 kontras `E1 vs E0, E2..E6` dgn Holm (bila inferensi GLMM dijalankan) |
| **RQ4** | Rekomendasi pemanfaatan konteks | **Sintesis Empiris** | Lintas dimensi kualitas & audit klaim | Sintesis terpadu hasil estimand RQ1-RQ3 (bukan uji hipotesis tunggal baru); kontras antar blok `E_a vs E_b` (bila dilakukan) dilabeli **eksploratori** | Ringkasan profil efek & trade-off kualitas vs *faithfulness* beserta 95% CI (plus log token/biaya deskriptif opsional) | Analisis kontras antar-ablasi (`E_a vs E_b`) bersifat **eksploratori** (bila diuji, pakai koreksi Holm pada 10 pasangan eksploratori) |

### 5.2 Prosedur Koreksi Holm, Taraf Signifikansi, dan Pilihan Aturan Gatekeeping (`PENDING`, Wajib Dikunci Pra-Eksperimen)

- **Landasan terverifikasi prosedur *step-down* Holm (`ID 91` & `ID 87`)**:
  - Merujuk makalah primer Holm (1979, *Scand. J. Stat.* 6(2):65-70, `ev-holm-01..04`) dan eksposisi nilai-P teradjustasi Aickin & Gensler (1996, *AJPH* 86(5):726-728, `ev-aickin-01..05`), koreksi *step-down* Holm mengendalikan *family-wise error rate* (`FWER <= alpha`) untuk setiap kombinasi hipotesis nol yang benar berbasis ketidaksamaan Boole tanpa mengasumsikan independensi antarkontras (`ev-holm-01`, `ev-holm-02`) dan secara seragam lebih bertenaga daripada Bonferroni klasik (`ev-holm-03`, `ev-aickin-02`, `ev-aickin-03`).
  - **Aturan eksplisit untuk family 6 kontras primer `Relevance` (`m = 6`: `E1 vs E0, E2..E6`)**:
    1. Urutkan keenam p-value mentah menaik: `p_(1) <= p_(2) <= ... <= p_(6)` beserta hipotesis terkait `H_(1), ..., H_(6)`.
    2. Bandingkan secara berurutan dari `i = 1` hingga `6`: tolak `H_(i)` selama `p_(j) <= alpha / (6 - j + 1)` untuk seluruh `j <= i` (ambang berturut-turut pada `alpha = 0,05`: `0,05/6 = 0,00833`; `0,05/5 = 0,01000`; `0,05/4 = 0,01250`; `0,05/3 = 0,01667`; `0,05/2 = 0,02500`; `0,05/1 = 0,05000`); berhenti pada non-penolakan pertama dan terima seluruh hipotesis tersisa (Scheme 1, ID `91` p. 4).
    3. Secara ekuivalen, laporkan **Holm-adjusted P values** `q_i = min(1, max_{1 <= j <= i} (6 - j + 1) * p_(j))` dan tolak `H_(i)` jika dan hanya jika `q_i <= alpha` (`ev-aickin-05`, ID `87` p. 2).
  - **Batas interval kepercayaan**: sesuai pembuktian eksplisit Holm (`ev-holm-04`), prosedur *sequentially rejective* **tidak** dapat mempersempit *simultaneous confidence sets* melampaui batas Bonferroni klasik. Oleh karena itu, seluruh 95% CI per kontras pada tabel hasil dinyatakan secara transparan sebagai **nominal 95% CI** (tidak diklaim sebagai *simultaneous 95% confidence band*), sementara keputusan kontrol FWER mengacu pada `q_i <= 0,05`.
- **Usulan taraf signifikansi & interval**: `alpha = 0,05` (dua sisi) dan nominal **95% CI** untuk seluruh estimand primer dan sekunder (dikunci sebelum eksperimen utama).
- **Primary Omnibus Test (`Relevance`)**: membandingkan CLMM penuh (dengan `condition`) terhadap CLMM null (tanpa `condition`, struktur *random effects* identik) melalui **Likelihood Ratio Test (LRT)** (`H0`: tidak ada pengaruh `condition` terhadap distribusi ordinal `Relevance`; `H1`: setidaknya satu kondisi berbeda secara sistematis).
- **Dua kandidat aturan *gatekeeping* untuk dikunci sebelum eksperimen utama (`PENDING` untuk Prompt 6C)**:
  - **Opsi A (*Hierarchical Gatekeeping*, usulan konservatif)**: Interpretasi konfirmatori 6 primary planned contrasts (`E1 vs E0, E2..E6`, dikoreksi Holm pada `alpha = 0,05`) hanya dilakukan apabila Primary Omnibus LRT signifikan (`p < 0,05`); jika omnibus tidak signifikan, estimasi kontras tetap dilaporkan secara deskriptif beserta nominal 95% CI tanpa klaim konfirmatori.
  - **Opsi B (*Direct Holm Family Control*)**: Omnibus LRT tetap dilaporkan sebagai ringkasan efek global, namun 6 primary planned contrasts terkoreksi Holm (`alpha = 0,05`) diinterpretasikan langsung tanpa gerbang keras omnibus. Aickin & Gensler (`ev-aickin-04`) secara eksplisit mencatat bahwa ketika perbandingan kelompok spesifik menjadi target interpretasi, uji omnibus global (seperti F-test) kurang memberi arah dan berdaya lebih kecil saat hanya sebagian kelompok berbeda sehingga langsung ke prosedur Holm dapat lebih tajam, sedangkan Holm (`ev-holm-01`, `ev-holm-02`) menjamin FWER `<= alpha` untuk family 6 kontras terencana tersebut.
- **Disiplin kunci keputusan**: pilihan antara Opsi A dan Opsi B serta definisi family outcome sekunder (per dimensi vs gabungan lintas dimensi) wajib ditetapkan tertulis bersama pembimbing pada tahap finalisasi metodologi **sebelum data eksperimen utama dibuka**, tidak pernah berdasarkan p-value hasil eksperimen.

## 6. Protokol Inter-Rater Agreement dan Reliabilitas (`PROPOSED`)

Mengikuti panduan ID `77` (Vanbelle et al., 2024), penelitian ini memisahkan secara tegas dua konstruk yang sering dicampuradukkan:
- **Agreement (*kesepakatan*)**: seberapa dekat skor yang diberikan para penilai pada objek yang sama (`ev-vanbelle-07`).
- **Reliability (*reliabilitas*)**: kemampuan instrumen membedakan antar-objek dalam suatu populasi meski ada galat pengukuran, yang sangat bergantung pada heterogenitas populasi objek (`ev-vanbelle-01`).

Pada populasi pesan yang homogen (misalnya hampir semua pesan `E1` memperoleh skor 4-5 atau hampir semua `E0` memperoleh skor 1-2), *weighted kappa* dapat tampak kecil meskipun kesepakatan teramati tinggi (*kappa paradox*, `ev-vanbelle-02`). Karena itu, **distribusi kategori skor** dan pasangan metrik *unscaled + scaled* wajib selalu dilaporkan bersama (`ev-vanbelle-03`).

### 6.1 Rating Ordinal Praktisi (Skala 1-5, Empat Dimensi Kualitas)

- **Unit perhitungan *agreement***: tingkat `message` secara terpisah untuk masing-masing dari 4 dimensi (`Relevance`, `Personalization`, `Product-customer alignment`, `General message quality`), dihitung pada keseluruhan korpus uji dan dilaporkan pula ringkasan per kondisi untuk mendeteksi *kappa paradox*.
- **Pilihan metrik berdasarkan skema penugasan (*overlap design*)**:
  1. **Desain *full overlap* (direkomendasikan pada ronde kalibrasi/pilot dan pada eksperimen utama apabila beban penilai memungkinkan, yaitu seluruh `R_eval` praktisi menilai himpunan pesan yang sama)**:
     - **Distribusi skor**: tabel proporsi skor 1-5 per penilai dan keseluruhan.
     - **Metrik *unscaled agreement* (wajib minimal satu)**: proporsi kesepakatan eksak (`p_o`) dan **Mean Absolute Deviation (`MAD`)** (rata-rata jarak absolut antar pasangan penilai pada skala 1-5) beserta **95% Wald CI berbasis *delta method*** (catatan validitas asimtotik `N > 20` objek, `ev-vanbelle-04`).
     - **Metrik *scaled agreement***: **multi-observer linear weighted kappa dengan definisi *chance* 2 (`kappa_w2, linear`)** beserta **95% CI transformasi *Fisher-Z*** (`ev-vanbelle-04`), karena definisi *chance* 2 mengizinkan perbedaan gaya rating antar-praktisi (mis. praktisi lebih ketat vs lebih longgar).
     - **Metrik *reliability* & diagnostik gaya rating**: **multi-observer quadratic weighted kappa dengan definisi *chance* 2 (`kappa_w2, quadratic`, estimator ICC *two-way ANOVA*)** + 95% *Fisher-Z* CI, disertai pembandingan `kappa_w2` vs `kappa_w3` untuk mendiagnosis apakah ada perbedaan sistematis gaya rating antar praktisi (yang kemudian diserap oleh efek `evaluator` pada CLMM).
  2. **Desain *partial overlap* / penugasan tidak lengkap (apabila pada eksperimen utama setiap praktisi hanya menilai sebagian subset pesan, dengan tumpang tindih minimal 25-30% pesan berstrata lintas `E0-E6` dinilai oleh `>= 2` praktisi)**:
     - Pada subset tumpang tindih lengkap antar pasangan/panel tetap: laporkan pasangan `p_o`/`MAD` + *linear/quadratic weighted kappa* Def. 2 + 95% CI (`ev-vanbelle-04`).
     - Pada seluruh dataset tidak lengkap: laporkan **ICC untuk desain observasional tidak lengkap berbasis *Generalizability Theory*** (`ICC(Q, k_hat)` untuk konsistensi relatif dan `ICC(A, k_hat)` untuk kesepakatan absolut dengan rata-rata harmonik `k_hat` dan proporsi *nonoverlap* `q`) beserta **komponen varians dan 95% CI/CrI** (ten Hove et al., 2024, ID `65`, `ev-tenhove-01`, `ev-tenhove-02`, `ev-tenhove-04`), dipasangkan dengan **ordinal Krippendorff's alpha** (`alpha = 1 - D_o / D_e` dengan fungsi jarak kuadratik ordinal berbasis frekuensi rank, ID `88` Krippendorff 2011, `ev-krippendorff-01..04`) beserta **95% bootstrap CI**. Catatan penting Krippendorff (`88`, dokumen metodologis institusional Penn ScholarlyCommons `2011.1.25`, bukan artikel jurnal *peer-reviewed*): (a) unit yang hanya dinilai 1 praktisi (`m_u = 1`) otomatis tidak membentuk pasangan sehingga tidak masuk perhitungan (`ev-krippendorff-03`); (b) bila seluruh skor identik konstan, `D_e = 0` sehingga alpha tidak terdefinisi (`0/0`) dan wajib dilaporkan lewat distribusi skor serta `p_o`/`MAD`; dan (c) nilai alpha tetap bergantung pada prevalensi kategori sehingga selalu disajikan bersama metrik *unscaled* (`ev-vanbelle-02`, `ev-vanbelle-03`).
     - **Larangan penghitungan reliabilitas pada skor konsensus**: sesuai `ev-tenhove-03`, seluruh indeks ICC, *weighted kappa*, dan Krippendorff's alpha wajib dihitung **hanya dari penilaian independen asli**, tidak pernah dari skor hasil diskusi kalibrasi atau adjudikasi konsensus.
- **Penolakan ambang kaku Landis & Koch & aturan tindakan saat *agreement* rendah**:
  - Sesuai `ev-vanbelle-05`, interpretasi tidak boleh menggunakan label tetap Landis & Koch secara mekanis karena nilai kappa berubah drastis antara bobot nominal, linear, dan kuadratik serta mengabaikan lebar 95% CI.
  - **Kriteria operasional pilot (`PROPOSED`, dikunci pra-pilot)**: pemeriksaan kecukupan instrumen menggunakan **kombinasi metrik dan batas bawah 95% CI** (mis. `MAD <= 0,60` poin pada skala 1-5 serta batas bawah 95% CI *linear weighted kappa* tidak jatuh di zona ketidaksepakatan parah, dengan pemeriksaan matriks kebingungan `5 x 5` lintas kondisi).
  - **Aturan tindakan (*low-agreement remediation*)**:
    - *Pada tahap kalibrasi/pilot*: apabila ketidaksepakatan terkonsentrasi pada batas kategori tertentu (mis. 3 vs 4 pada `Relevance`), revisi deskriptor rubrik dan tambah contoh jangkar, lalu jalankan ronde kalibrasi ulang pada pesan baru; **dilarang** mengubah rating asli secara retrospektif agar tampak seragam.
    - *Pada tahap eksperimen utama*: rating asli tiap praktisi dipertahankan utuh (`methodology.md` Bagian 7.3); jika *agreement* ternyata rendah pada suatu dimensi, laporkan secara transparan beserta 95% CI dan jalankan **analisis sensitivitas *per-evaluator*** serta *leave-one-evaluator-out* untuk menguji apakah kesimpulan kontras `E1 vs E_k` stabil.

### 6.2 Anotasi Nominal 3 Kelas pada Audit Klaim (`verdict_full` & `verdict_prompt`)

- **Pemisahan tegas dari evaluasi dekomposisi**: Kesepakatan anotator atas label verifikasi (`supported`, `contradicted`, `not found`) **wajib dihitung pada himpunan unit klaim atomik yang identik** hasil Tahap 2 [methodology.md](methodology.md) Bagian 8.1 (`ev-wanner-01`). Kualitas dan kesepakatan dekomposisi klaim (apakah dua anotator mengekstrak jumlah/batasan klaim yang sepadan dan bebas sub-klaim tidak koheren, `ev-wanner-03`) diaudit dan dilaporkan secara terpisah.
- **Metrik nominal (sesuai `ev-vanbelle-06`)**: Karena ketiga label bersifat **nominal tak terurut**, tidak ada ukuran reliabilitas berbasis jarak ordinal; laporkan secara terpisah untuk `verdict_full` dan `verdict_prompt`:
  1. Distribusi frekuensi & proporsi kelas (`supported`, `contradicted`, `not found`) per anotator.
  2. Proporsi kesepakatan mentah (`p_o`) beserta 95% Wald/bootstrap CI.
  3. **Nominal weighted kappa** (`kappa_w2` nominal jika anotator tetap yang sama; `kappa_w3` nominal / Fleiss' kappa bila himpunan anotator bervariasi antar sampel) beserta 95% *Fisher-Z* atau bootstrap CI, dan **nominal Krippendorff's alpha** (`delta^2_{ck} = 0` bila `c = k`, `1` bila `c != k`, ID `88`, `ev-krippendorff-01..04`) beserta 95% bootstrap CI bila terdapat *partial overlap* / *missing ratings* (dengan pengecekan eksplisit kasus batas `D_e = 0` dan eksklusi otomatis unit `m_u = 1`).
  4. Matriks kebingungan `3 x 3` antar anotator untuk membedakan ketidaksepakatan kecil (`supported` vs `not found`) dari ketidaksepakatan kritis (`supported` vs `contradicted`).

## 7. Analisis Statistik Data Audit Faktualitas dan Faithfulness (`PROPOSED`)

Bagian ini menyelaraskan protokol audit klaim dua kerangka (`verdict_full` dan `verdict_prompt`) dengan prinsip kehati-hatian GLMM dari Bolker et al. (2009, ID `89`, `ev-bolker-01..05`) dan dokumentasi perangkat lunak opsional `glmmTMB` dari Brooks et al. (2017, ID `90`, `ev-brooks-01..05`). *(Catatan batas transfer: kedua rujukan tersebut berakar pada biostatistik/ekologi dan perangkat lunak R; penerapannya di sini adalah kaidah umum pemodelan data biner/hitungan berklaster, bukan validasi khusus audit klaim email B2B.)*

1. **Lapisan minimum wajib: pelaporan deskriptif lengkap & ketidakpastian berklaster (untuk `verdict_full` dan `verdict_prompt`)**:
   - Laporkan terpisah per kondisi (`E0-E6`): `N_m` (median, IQR, min-maks), **`ZeroClaimRate`** (proporsi pesan dengan `N_m = 0`), `Unsup_{m,k}` (`X_{m,k} + U_{m,k}`), `X_{m,k}`, serta proporsi ***extrinsic factual match*** (`verdict_full = supported` dan `verdict_prompt = not found` pada `E0`, `E2-E6`).
   - **Aturan penyebut nol**: pesan dengan `N_m = 0` tidak pernah diberi skor proporsi `100%` atau `0%`; dicatat `NA` pada proporsi dan diwakili melalui `ZeroClaimRate` serta hitungan tingkat pesan (`Unsup_{m,k}`).
   - **Pelaporan ganda *macro* vs *micro* dengan ketidakpastian berklaster**: laporkan keduanya (macro = bobot sama per pesan `N_m > 0`; micro = bobot sama per klaim `sum S / sum N`) beserta **95% CI *cluster bootstrap* pada tingkat `prospect`** (mengambil ulang seluruh blok prospek beserta pesan & klaimnya agar korelasi *within-prospect* dan *within-message* terjaga, menghindari inferensi anti-konservatif akibat mengabaikan klastering, `ev-brooks-02`). Metrik `F1@K` VeriScore **tidak dipakai** sebagai estimand utama karena bias panjang (`ev-song-03`).
2. **Model inferensial sekunder GLMM (kondisional jika data memenuhi, `PROPOSED`)**:
   - Mengingat 58% analisis GLMM di literatur digunakan secara tidak tepat (`ev-bolker-03`), kompleksitas GLMM harus dibatasi a priori berdasarkan kecukupan level acak (`>5-6` level per *random effect*) dan kejadian per kondisi (`>10-20` observasi informatif; `ev-bolker-05`), serta menghindari PQL yang bias pada data biner (ID `89` p. 4) dan menghindari LRT untuk menguji *fixed effects* pada GLMM sampel kecil-menengah (`ev-bolker-04`).
   - **Tingkat klaim (`claim_unit`, bersarang dalam `message` dan `prospect`)**:
     - **Binomial GLMM** (link `logit`, estimasi Laplace atau Bayesian) **hanya untuk kontras biner satu-per-satu** (`is_supported`: `supported` vs non-supported [`not found + contradicted`]; tidak memodelkan 3 kelas nominal sekaligus dalam satu binomial GLMM) dengan prediktor `condition` (referensi `E1`) dan efek acak `(1 | prospect) + (1 | message)`. Pemodelan terpisah untuk `contradicted` hanya dijalankan apabila jumlah kejadian `contradicted` mencukupi lintas kondisi tanpa *separation*.
     - Alternatif satu model 3 kelas serempak (**multinomial mixed-effects** via `brms` `categorical()`) hanya dipertimbangkan secara opsional bila ketiga kelas memiliki kecukupan kejadian di seluruh kondisi.
   - **Tingkat pesan (`message`, mencakup pesan dengan `N_m = 0`)**:
     - Apabila model hitungan dijalankan untuk `Unsup_{m,k}`, mulai dari **mixed-effects Poisson** dengan `(1 | prospect)` dan wajib periksa **overdispersi** karena mengabaikan overdispersi menyempitkan CI dan menaikkan *false positives* (`ev-brooks-01`); beralih ke **negative binomial** (`nbinom2`) bila overdispersi nyata terdeteksi.
     - **Status paket `glmmTMB` (ID `90`)**: `glmmTMB` berstatus **kandidat perangkat lunak opsional** di samping `lme4`/`brms`, **bukan** kewajiban memakai model *zero-inflated*. Brooks et al. (`ev-brooks-05`) menegaskan bahwa model *zero-inflated* sering tidak memperbaiki kecocokan dan model terlalu kompleks rawan gagal konvergen (*non-positive-definite Hessian* / *singular convergence*, `ev-brooks-04`), sementara aproksimasi Laplace dapat lemah bila informasi per level efek acak sedikit (`ev-brooks-03`). Model yang gagal konvergen dilarang dipakai untuk inferensi atau perbandingan model (`ev-brooks-04`).
3. **Fallback kejadian langka / sparsitas / separasi (`PROPOSED`)**:
   - Apabila kejadian `contradicted` atau `not found` jarang (mis. 0 kejadian pada kondisi tertentu sehingga ML binomial GLMM mengalami *complete/quasi-complete separation* atau gagal konvergen, `ev-brooks-04`), terapkan urutan fallback a priori: (1) **Bayesian binomial mixed model (`brms`)** dengan prior regularisasi lemah (`normal(0, 2.5)` pada log-odds), atau (2) langsung bertumpu pada **lapisan minimum deskriptif eksak + selisih proporsi (*risk difference*, pp) dengan 95% CI *cluster bootstrap* tingkat `prospect`**.
4. **Usulan Penyederhanaan Analisis Audit Klaim (`PROPOSED`, untuk dipertimbangkan & dikunci pada Prompt 6C)**:
   - Mengacu peringatan kompleksitas GLMM (`ev-bolker-02`, `ev-bolker-05`, `ev-brooks-05`) dan skala skripsi dengan satu LLM serta `N` prospek moderat, diusulkan untuk **mempertahankan CLMM pada `Relevance` sebagai tulang punggung konfirmatori utama**, sementara pada **audit klaim (RQ3)** cukup menetapkan: (a) **pelaporan deskriptif terstruktur lengkap (`verdict_full` & `verdict_prompt`, *macro* & *micro*, `ZeroClaimRate`, *extrinsic factual match*) + 95% CI *cluster bootstrap* tingkat `prospect`** sebagai keluaran wajib, dan (b) **maksimal 1 binomial GLMM sekunder sederhana** (`supported` vs non-supported) per kerangka bila syarat kecukupan kejadian & konvergensi terpenuhi, tanpa memaksakan model *zero-inflated* atau multinomial kompleks.
5. **Disiplin interpretasi bebas jebakan pesan kosong**:
   - Seluruh estimand `Factual support` dan `Faithfulness` wajib dibaca berdampingan dengan `Relevance` dan `Personalization` agar kondisi minim klaim/generik (mis. `E0`) tidak keliru disimpulkan sebagai kondisi terbaik hanya karena jarang menghasilkan klaim yang salah (`ev-min-03`, `ev-bayat-05`, `ev-rashkin-05`).

## 8. Studi Pilot (5-10 Prospek) dan Rencana Simulation-Based Power Analysis (`PROPOSED` / `PENDING`)

> **Peringatan Penguncian Sampel**: Ukuran sampel akhir (`N_prospect`, jumlah pengulangan `R_gen`, dan skema *overlap* evaluator) **BELUM DIKUNCI**. Angka **30 prospek** dan **3 evaluator praktisi** yang disebut pada dokumen perencanaan awal semata-mata merupakan **asumsi perencanaan awal**, bukan hasil perhitungan *power analysis*.

### 8.1 Alur 6 Langkah Simulasi Power Pasca-Pilot

Mengadaptasi kerangka simulasi Monte Carlo ID `64` (`ev-gambarota-04`, `ev-gambarota-05`) dan evaluasi NLG berbasis CLMM ID `66` (`ev-howcroft-02`, `ev-howcroft-03`, `ev-howcroft-05`), penentuan ukuran sampel utama dilaksanakan setelah studi pilot pada **5 sampai 10 prospek** (x 7 kondisi = 35 sampai 70 pesan pilot):

1. **Ekstraksi parameter empiris dari pilot**:
   - Distribusi kategori baseline pada `E1` (`prob0 = (p_1, p_2, p_3, p_4, p_5)`) -> dikonversi ke ambang `tau_1..tau_4` (`ev-gambarota-04`).
   - Komponen varians `sigma_prospect` (dan `sigma_message` bila diestimasi), kisaran selisih sistematis antar evaluator (`delta_evaluator`), tingkat *missingness* / `insufficient_context_flag`, serta estimasi waktu evaluasi per pesan (untuk menghitung batas beban kerja praktisi).
   - Evaluasi kebisingan rating pilot: sesuai `ev-howcroft-04`, perbaikan kejelasan rubrik dan kalibrasi pilot berpotensi menurunkan varians antar-penilai dan menaikkan *power* secara langsung sebelum menambah sampel.
2. **Penetapan *Minimum Meaningful Effect Size* (MMES) bersama praktisi & pembimbing**:
   - MMES ditetapkan sebelum simulasi pada skala yang bermakna secara operasional penjualan (mis. penurunan `P(Y >= 4)` pada `Relevance` sebesar 10 sampai 15 *percentage points* ketika satu blok konteks penting dihilangkan, lalu diterjemahkan ke `beta = log(OR)` terhadap `prob0` pilot).
3. **Pembangkitan data simulasi berstruktur hierarkis NexLeads**:
   - Simulasikan variabel laten `Y*_{imr} = eta_{condition} + delta_{evaluator} + u_{prospect,i} + v_{message,m} + eps_{imr}` (dengan `eps ~ Logistic(0, 1)`), potong pada ambang `tau_1..tau_4` menjadi skor 1-5, terapkan pola *overlap* evaluator dan skenario *missingness* (mis. 0% dan 5%).
4. **Pemasangan CLMM dan pengujian lengkap (termasuk koreksi Holm)**:
   - Pada setiap replikasi (`nsim >= 1.000` untuk grid awal; `>= 2.000` untuk kandidat final), pasang model CLMM target, jalankan omnibus LRT dan 6 kontras terencana `E1 vs E0, E2..E6` dengan koreksi **Holm**, lalu catat konvergensi dan status penolakan `H0`.
5. **Analisis sensitivitas lintas skenario**:
   - Evaluasi kurva power pada variasi: (a) jumlah prospek `N_prospect`, (b) jumlah pengulangan generasi `R_gen = 1 vs 2`, (c) skema *full overlap* (3 praktisi menilai semua pesan) vs *partial overlap*, (d) varians `prospect` (estimasi pilot, `0,75x`, dan `1,5x` sebagai skenario konservatif karena pilot `N = 5-10` memiliki ketidakpastian estimasi varians yang lebar), dan (e) tiga tingkat MMES.
6. **Keputusan trade-off daya uji vs beban praktisi & biaya**:
   - Pilih kombinasi `(N_prospect, R_gen, overlap)` yang mencapai target *power* (usulan `>= 80%` pada MMES target untuk kontras individual terkoreksi Holm) sekaligus menjaga total beban baca praktisi tetap realistis (menghindari kelelahan penilai yang justru menaikkan *noise* rating) dan dalam batas anggaran API/waktu penelitian.

### 8.2 Contoh Skenario Grid Simulasi Power (`[ILUSTRASI SINTETIS - BUKAN DATA PILOT DAN BUKAN PENENTUAN N FINAL]`)

Tabel berikut semata-mata **ilustrasi parameter sintetis** untuk memetakan ruang simulasi yang akan dijalankan setelah parameter empiris pilot tersedia (tidak ada angka power hasil eksekusi yang diklaim di sini):

| Dimensi Skenario Simulasi | Skenario Optimis (Sintetis) | Skenario Moderat (Sintetis) | Skenario Konservatif (Sintetis) | Catatan Pertimbangan |
| :--- | :--- | :--- | :--- | :--- |
| Distribusi baseline `E1` (`prob0`, skor 1-5) | `(0,05; 0,10; 0,25; 0,35; 0,25)` (`P >= 4 = 60%`) | `(0,05; 0,15; 0,30; 0,30; 0,20)` (`P >= 4 = 50%`) | `(0,10; 0,20; 0,35; 0,25; 0,10)` (`P >= 4 = 35%`) | Diperbarui dari proporsi aktual pilot (`E1`) |
| Target MMES (`E1 vs E_k`) | `OR = 2,50` (~`+20 pp` pada skor 4-5) | `OR = 2,00` (~`+15 pp` pada skor 4-5) | `OR = 1,75` (~`+12 pp` pada skor 4-5) | Ditetapkan bersama praktisi & pembimbing |
| SD *random intercept* `prospect` (skala logit) | `0,50` | `0,80` | `1,20` | Diperbarui dari pilot + inflasi konservatif |
| SD *random intercept* `message` (skala logit) | `0,25` | `0,40` | `0,60` | Mengukur variabilitas antar pesan |
| Efek sistematis `evaluator` (3 praktisi, logit) | `(-0,20; 0,00; +0,20)` | `(-0,40; 0,00; +0,40)` | `(-0,60; 0,00; +0,60)` | Diperbarui dari kalibrasi/pilot |
| Grid ukuran sampel & beban evaluasi | `N = 20, 30, 40, 50, 60` prospek; `R_gen = 1 vs 2`; `3` praktisi (*full* vs *partial overlap*) | Sama | Sama | Contoh beban: `30` prospek x `7` kondisi x `1` run = `210` pesan/praktisi (full overlap); `50` prospek = `350` pesan/praktisi |
| *Missingness* rating | `0%` | `3%` acak | `5%` acak | Untuk menguji ketahanan terhadap data hilang |
| Koreksi multiplisitas dalam simulasi | Holm atas 6 kontras primer (`alpha = 0,05`) | Sama | Sama | Power dihitung **pasca-koreksi Holm**, bukan p-value mentah |

## 9. Aturan Fallback A Priori dan Integritas Analisis (`PROPOSED`)

> **Larangan *p-hacking* dan pemilihan berbasis hasil**: Seluruh kriteria pemicu fallback di bawah ini wajib dikunci **sebelum data eksperimen utama dianalisis**. Dilarang mengganti model, link function, family koreksi, atau aturan fallback hanya karena p-value tidak sesuai harapan.

| Pemicu Diagnostik Objektif (Pra-Inferensi) | Langkah Fallback Terurut (A Priori) | Dampak terhadap Estimand & Catatan Bukti |
| :--- | :--- | :--- |
| **1. *Non-convergence* atau *singular fit* pada `ordinal::clmm()`** (Hessian singular, `max.grad` besar, atau varians acak kolaps) | (1a) Sederhanakan *random slopes* (kembali ke `(1 | prospect) + (1 | message)` dan pastikan `evaluator` sebagai *fixed effect*); (1b) bila masih gagal, beralih ke **Bayesian CLMM (`brms`)** dengan prior regularisasi lemah (mis. `normal(0, 2.5)` pada `b`, `student_t(3, 0, 2.5)` pada `sd`) dan cek `Rhat <= 1,01` serta `ESS > 1.000` (`ev-burkner-04`). | Menjaga estimand skala ordinal (`OR` & probabilitas prediksi kategori) tetap utuh; interval ketidakpastian dinyatakan sebagai 95% credible interval (CrI). |
| **2. Pelanggaran asumsi *Proportional Odds* (PO)** yang substansial pada `condition` | (2a) Periksa dulu apakah pelanggaran dipicu varians laten heterogen -> pasang **location-scale CLMM** (`brms` dengan `disc ~ 0 + condition`, `ev-liddell-06`, `ev-burkner-01`); (2b) jika efek tetap bervariasi antar ambang, pasang **partial proportional odds** (relaksasi hanya pada kondisi melanggar, `ev-gambarota-03`, sambil memeriksa ketiadaan probabilitas prediksi negatif, `ev-burkner-03`) atau **adjacent-category multilevel model** dengan `cs(condition)` di `brms` (`ev-burkner-03`). | Estimand bergeser dari satu *cumulative OR* tunggal menjadi profil probabilitas prediksi kategori `P(Y = 1..5)` dan `P(Y >= 4)` (atau *adjacent-category odds ratio* per transisi kategori), yang tetap terinterpretasi jernih. |
| **3. Jumlah level pengelompokan kecil** (mis. hanya 2-3 praktisi) | Sudah ditangani sejak spesifikasi awal dengan memodelkan `evaluator` sebagai **fixed effect** (Kandidat Utama A pada Bagian 3.2), bukan *random intercept*. | Membatasi generalisasi statistik pada panel praktisi terkalibrasi yang berpartisipasi (wajib dinyatakan eksplisit pada batasan studi). |
| **4. Kategori kosong, sparsitas ekstrem, atau *complete separation*** pada sel kondisi x skor | (4a) Gunakan **Bayesian ordinal multilevel (`brms`)** dengan prior regularisasi lemah sehingga skala 1-5 tetap dipertahankan; (4b) apabila tetap tidak teridentifikasi karena suatu kategori tidak teramati di seluruh kondisi, gabungkan kategori ekstrem yang kosong secara transparan (mis. 1-2) dan laporkan distribusi 1-5 asli secara deskriptif. | Mengurangi jumlah ambang yang diestimasi hanya jika benar-benar kosong; perubahan aturan dicatat lengkap pada log analisis. |
| **5. Kegagalan total seluruh model ordinal hierarkis** (fallback ekstrem terakhir) | Uji nonparametrik berpasangan **Friedman** (omnibus lintas `E0-E6`) diikuti 6 uji **Wilcoxon *signed-rank*** berpasangan (`E1 vs E0, E2..E6`) dengan koreksi Holm pada skor ringkasan per prospek *(kandidat rujukan Friedman 1937 / Wilcoxon 1945 masih `PENDING`, belum ada PDF lokal)*. | **Kehilangan informasi & perubahan estimand (lihat tabel perbandingan di bawah)**: hanya digunakan sebagai pilihan terakhir bila semua alternatif ordinal gagal. |

### Perbandingan Alternatif Ordinal vs Fallback Ekstrem Nonparametrik (Friedman / Wilcoxon)

| Aspek | Alternatif Ordinal Hierarkis (`brms` CLMM / `disc` / PPO / `acat`) | Fallback Ekstrem Nonparametrik (Friedman + Wilcoxon pada Ringkasan per Prospek) |
| :--- | :--- | :--- |
| **Penggunaan informasi data** | Mempertahankan seluruh rating individual lintas `evaluator` dan `message` tanpa agregasi paksa (`ev-burkner-04`). | Memaksa agregasi rating lintas evaluator/run menjadi satu nilai per `prospect x condition` (kehilangan variasi antar-penilai & penurunan *power*). |
| **Estimand** | Tetap pada distribusi kategori ordinal, *cumulative/adjacent OR*, serta `P(Y >= 4)` dan `Delta P` (pp) + 95% CI/CrI. | Bergeser menjadi uji beda peringkat distribusi ringkasan per prospek (*pseudomedian* / *rank-biserial correlation*), tidak menghasilkan probabilitas prediksi kategori 1-5. |
| **Kontrol efek evaluator** | Mengendalikan bias ketat/longgar tiap evaluator secara eksplisit (`ev-taylor-02`). | Tidak memodelkan perbedaan skala antar-evaluator (rentan jika ada *missingness* atau *partial overlap*). |
| **Kapan digunakan** | Pilihan utama fallback saat `ordinal::clmm` tidak konvergen, PO dilanggar, atau terjadi sparsitas. | **Hanya** pilihan terakhir bila seluruh model ordinal hierarkis (ML maupun Bayesian) tidak dapat diestimasi secara valid. |

## 10. Ilustrasi Pseudocode Implementasi R (`[ILUSTRASI IMPLEMENTASI - BELUM DIUJI]`)

> **Status Blok Kode**: Seluruh cuplikan R di bawah ini bersifat **ilustrasi konseptual untuk dokumentasi rancangan (`PROPOSED`)**, **belum pernah dijalankan**, dan **belum diuji terhadap data aktual**. Nama paket merujuk pada pustaka yang disebut dalam artikel terverifikasi (`ordinal`, `brms`, `weightagree`/`irrCAC`, `glmmTMB` opsional dari ID `90`) serta ekosistem standar R (`emmeans`, `lme4`, `irr`).

```r
# [ILUSTRASI IMPLEMENTASI - BELUM DIUJI PADA DATA AKTUAL]
# 1. CLMM utama untuk rating ordinal (Kandidat Utama A: evaluator sebagai fixed effect)
library(ordinal)
library(emmeans)

df_ratings$rating    <- ordered(df_ratings$rating, levels = 1:5)
df_ratings$condition <- relevel(factor(df_ratings$condition), ref = "E1")

fit_full <- clmm(
  rating ~ condition + evaluator + (1 | prospect) + (1 | message),
  data = df_ratings,
  link = "logit",
  threshold = "flexible"
)

fit_null <- clmm(
  rating ~ evaluator + (1 | prospect) + (1 | message),
  data = df_ratings,
  link = "logit",
  threshold = "flexible"
)

# Omnibus LRT & 6 primary planned contrasts (E1 vs E0, E2..E6) dengan koreksi Holm
anova(fit_null, fit_full)
emm_cond <- emmeans(fit_full, ~ condition)
contrast(emm_cond, method = "trt.vs.ctrl", ref = "E1", adjust = "holm")

# 2. Sensitivitas unequal latent variance & fallback Bayesian ordinal (brms)
library(brms)
fit_brm_scale <- brm(
  formula = bf(rating ~ 1 + condition + evaluator + (1 | prospect) + (1 | message)) +
            lf(disc ~ 0 + condition, cmc = FALSE),
  data = df_ratings,
  family = cumulative("logit"),
  prior = c(prior(normal(0, 2.5), class = "b"),
            prior(student_t(3, 0, 2.5), class = "sd"))
)
# Jika PO dilanggar substansial: beralih ke family = acat("logit") dengan cs(condition)

# 3. Inter-rater agreement & reliability (desain lengkap multi-observer, ID 77)
# Paket weightagree (Vanbelle et al., 2024) atau irrCAC:
# laporkan distribusi 1-5, p_o / MAD (95% Wald CI), linear weighted kappa Def. 2
# (95% Fisher-Z CI), dan quadratic weighted kappa Def. 2 (95% Fisher-Z CI).

# 4. Audit klaim berklaster (verdict_full & verdict_prompt terpisah)
library(lme4)
fit_claim_sup <- glmer(
  is_supported ~ condition + (1 | prospect) + (1 | message),
  data = df_claims_full,
  family = binomial(link = "logit")
)

# 5. Kerangka simulasi Monte Carlo power pasca-pilot (sketsa konseptual)
# for (sim in seq_len(nsim)) {
#   sim_df <- simulate_nexleads_clmm(n_prospect, tau_pilot, beta_mmes,
#                                    sd_prospect, sd_message, delta_eval)
#   m_full <- clmm(rating ~ condition + evaluator + (1 | prospect) + (1 | message),
#                  data = sim_df, link = "logit", threshold = "flexible")
#   p_adj  <- extract_holm_6_contrasts(m_full, ref = "E1")
#   reject_mat[sim, ] <- (p_adj < 0.05)
# }
# power_by_contrast <- colMeans(reject_mat, na.rm = TRUE)
```

## 11. Batas Klaim dan Opsi Minimum Effective Context (MEC)

1. **Ketidak-signifikan bukan bukti kesetaraan**: Hasil tidak signifikan (`p >= alpha` atau 95% CI mencakup `OR = 1`) hanya menunjukkan data belum cukup untuk membuktikan adanya perbedaan pada taraf uji tersebut; hasil ini **tidak boleh** ditafsirkan bahwa dua konfigurasi konteks setara atau bahwa blok yang dihilangkan pasti tidak berguna.
2. **Syarat ketat klaim *Minimum Effective Context* (MEC, opsional)**:
   - Desain inti *Leave-One-Context-Out* (`E0-E6`) mengestimasi kontribusi marginal penghilangan **satu blok** dari `E1`, bukan seluruh `2^5 = 32` kombinasi subset konteks.
   - Klaim MEC hanya sah apabila dilakukan (a) pengujian kombinasi blok tambahan di luar `E0-E6`, dan (b) pengujian formal dengan **margin ekivalensi / *non-inferiority* yang ditetapkan a priori**, baik melalui **Bayesian 95% HDI vs ROPE** (`ev-liddell-05`) maupun uji **equivalence / non-inferiority frequentist (TOST)** *(kandidat referensi TOST Lakens et al., 2018 masih `PENDING` di [search-log.md](search-log.md))*.
3. **Kenetralan terhadap keunggulan `E1`**: Konfigurasi full context (`E1`) tidak harus terbukti unggul pada semua dimensi agar penelitian valid; temuan bahwa penghilangan blok tertentu tidak menurunkan kualitas, meningkatkan kewajaran bahasa (`General message quality`), atau mengurangi risiko klaim tak terdukung merupakan hasil empiris sah.
4. **Batas validitas eksternal penilaian manusia**: Sebagaimana ditegaskan Taylor et al. (`ev-taylor-05`), pemodelan CLMM menghilangkan artefak penskalaan ordinal tetapi **tidak** mengubah persepsi subjektif praktisi menjadi ukuran objektif *reply rate*, rapat terjadwal, atau konversi penjualan lapangan aktual.
