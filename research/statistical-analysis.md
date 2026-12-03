# Statistical Analysis Plan (`N = 5` Exploratory Within-Prospect Design)

Dokumen ini adalah otoritas kanonis tunggal untuk rencana analisis data eksperimen *Context Ablation* berskala eksploratori (`N = 5` perusahaan prospek independen, `35` email utama). Desain eksperimen, rubrik 1-5, batas waktu evaluator 15-30 menit, dan protokol audit klaim ditetapkan pada [methodology.md](methodology.md); rumusan masalah (`RQ1-RQ3`), tujuan, dan batas klaim ditetapkan pada [research-requirements.md](research-requirements.md).

> **Perubahan Prinsip Inti (Finalisasi Prompt 6C, `2026-12-03`)**: Karena unit eksperimental independen hanya **5 perusahaan prospek (`N = 5`)**, rencana analisis utama adalah **analisis deskriptif ordinal dan perbandingan arah berpasangan *within-prospect***, **bukan** pemodelan CLMM/GLMM konfirmatori yang dipaksakan. Lima prospek bukan 35 sampel independen, dan banyaknya rating evaluator atau jumlah klaim atomik tidak menambah jumlah perusahaan independen (`ev-burkner-04`, `ev-bolker-05`). Landasan model inferensial dari tahap 6B (CLMM, GLMM, koreksi Holm ID `91`/`87`, ICC ID `65`) dipertahankan secara transparan pada Bagian 7 sebagai **histori dan opsi kondisional**, bukan syarat keberhasilan penelitian.

## 1. Hierarki Unit Observasi & Prinsip Anti-Pseudoreplikasi

1. **Unit kasus independen**: `prospect` (`N = 5` perusahaan prospek).
2. **Unit output**: `message` (`35` email utama = `5` prospek x `7` kondisi `E0-E6`, `1` generasi valid/sel).
3. **Unit observasi kualitas**: `rating` ordinal `1-5` oleh evaluator praktisi kompeten pada konstruksi terkait (sekitar `35-105` rating per dimensi tergantung jumlah evaluator kompeten dan skema *full* vs *partial overlap*).
4. **Unit observasi faktualitas**: `claim_unit` hasil dekomposisi atomik dari `35` email, masing-masing berlabel 3 kelas independen pada `verdict_full` dan `verdict_prompt`.

**Larangan keras anti-pseudoreplikasi**:
- Dilarang memperlakukan `35` email, `70-105` rating, atau ratusan `claim_unit` seolah-olah `N` perusahaan independen.
- Dilarang mengandalkan rata-rata (*mean*) atau simpangan baku (*SD*) skor Likert 1-5 seolah skala ordinal berjarak interval seragam (`ev-liddell-01`, `ev-liddell-03`, `ev-burkner-01`).

## 2. Rencana Analisis Utama: Deskriptif Ordinal & Profil Kasus (`RQ1`)

Seluruh hasil rating dari evaluator yang kompeten dilaporkan secara transparan pada skala ordinal aslinya tanpa memaksakan asumsi metrik:

1. **Tabel rating individual mentah**: sajikan seluruh skor ordinal `1-5` per `(prospect_id, condition_id, evaluator_id)` untuk `Relevance` (utama) dan dimensi sekunder yang aktif, beserta penyebut aktual dan *missingness* (bila ada).
2. **Distribusi kategori per kondisi (`E0-E6`)**: frekuensi dan proporsi masing-masing kategori `1`, `2`, `3`, `4`, `5`, serta proporsi rating tinggi (`skor >= 4`) dengan penyebut aktual.
3. **Median dan *Interquartile Range* (IQR) per kondisi**:
   - **Konvensi median saat jumlah observasi genap**: laporkan secara eksplisit aturan yang dipakai (konvensi standar: titik tengah dua nilai urut tengah untuk ringkasan posisi ordinal, disertai pelaporan langsung **dua nilai tengah** atau distribusi kategori lengkap agar jarak antar-kategori `3` dan `4` tidak ditafsirkan sebagai skala interval metrik).
4. **Visualisasi inti**:
   - **Heatmap `5 x 7` (`prospect x condition`)**: menampilkan skor atau ringkasan pasangan rating per sel sehingga pola lintas kondisi dan heterogenitas antar-prospek terlihat langsung tanpa menyembunyikan variasi kasus.
   - **Profil per kasus (5 profil prospek)**: grafik garis/titik deskriptif terpisah per prospek melintasi `E0-E6`.
5. **Outcome sekunder kualitas pesan (`Personalization`, `Product-customer alignment`, `General message quality`)**:
   - Dirangkum secara **deskriptif ringan** (distribusi kategori, median/IQR, profil kasus) hanya untuk dimensi yang benar-benar ditanyakan dan hanya dari evaluator yang berstatus kompeten pada dimensi tersebut (mis. skor HR yang hanya menilai `General message quality` dilaporkan terpisah di dimensi tersebut dan tidak pernah dicampur ke `Relevance`). Tidak ada empat pengujian hipotesis wajib.

## 3. Rencana Analisis Utama: Enam Perbandingan Berpasangan *Within-Prospect* (`RQ2`)

Untuk menjawab RQ1 (`E1 vs E0`) dan RQ2 (`E1 vs E2`, `E1 vs E3`, `E1 vs E4`, `E1 vs E5`, `E1 vs E6`) secara proporsional pada `N = 5`, analisis berfokus pada **perbandingan arah berpasangan (*paired direction*)** pada outcome utama `Relevance` (dan deskriptif opsional pada dimensi sekunder aktif):

1. **Tingkat pasangan `(prospect, evaluator)`**:
   - Hanya dibentuk ketika **evaluator kompeten yang sama** menilai kedua email (`E1` dan `E_k`) milik prospek yang sama (dijamin oleh aturan penugasan blok prospek utuh pada [methodology.md](methodology.md) Bagian 6.3).
   - Catat arah pasangan:
     - **`win` (`E1 > E_k`)**: skor `E1` lebih tinggi daripada `E_k` (indikasi penghilangan blok menurunkan `Relevance`).
     - **`tie` (`E1 = E_k`)**: skor `E1` sama dengan `E_k`.
     - **`loss` (`E1 < E_k`)**: skor `E1` lebih rendah daripada `E_k` (indikasi penghilangan blok justru meningkatkan `Relevance`).
   - Laporkan **matriks paired direction lengkap** per `(prospect, evaluator)` beserta besarnya perpindahan kategori ordinal (mis. `+1`, `+2`, `0`, `-1` langkah kategori, tanpa menafsirkan langkah sebagai interval metrik seragam).
2. **Ringkasan lintas 5 prospek dengan bobot setara per prospek**:
   - Agar satu prospek yang dinilai 3 evaluator tidak mendominasi prospek yang dinilai 1-2 evaluator, setiap prospek diberi **bobot setara (`1` kasus)** pada ringkasan lintas kasus:
     - **`positive (win)`**: mayoritas ketat rating berpasangan kompeten pada prospek tersebut menunjukkan `E1 > E_k` (dan tidak ada arah berlawanan yang menandingi).
     - **`negative (loss)`**: mayoritas ketat rating berpasangan kompeten menunjukkan `E1 < E_k`.
     - **`tie (all-tie)`**: seluruh rating berpasangan kompeten pada prospek tersebut bernilai seri (`E1 = E_k`).
     - **`mixed`**: tidak ada mayoritas tunggal karena evaluator berbeda memberikan arah berlawanan (mis. satu `win` dan satu `loss`) atau seri tidak menyeluruh; **ketidaksepakatan antar evaluator wajib ditampilkan eksplisit sebagai `mixed`, bukan dibuang atau dirata-rata paksa**.
   - Laporkan selalu dua penyebut: **jumlah prospek berpasangan aktual** (maks. `5`) dan **jumlah pasangan rating kompeten aktual** per kontras.
3. **Larangan pemeringkatan absolut blok**: Jangan menyusun peringkat absolut kepentingan blok konteks (mis. mengklaim *"blok X lebih penting daripada blok Y"*) dari selisih 1 kasus atau selisih 1 langkah ordinal; pertahankan profil per kasus secara terbuka.

### 3.1 Contoh Ilustratif Sintetis Matriks Paired Direction (`[SINTETIS - BUKAN HASIL AKTUAL]`)

> **Peringatan**: Seluruh angka di bawah adalah **contoh sintetis murni** untuk menunjukkan format tabel dan cara membaca `all-tie` vs `mixed`; belum ada eksperimen atau rating nyata.

Misalkan 2 evaluator kompeten (`EvA`, `EvB`) menilai kontras `E1 vs E3 (No Company)` pada `Relevance`:

| Prospek | Pasangan `EvA` (`E1` vs `E3`) | Pasangan `EvB` (`E1` vs `E3`) | Ringkasan Tingkat Prospek (Bobot Setara) |
| :---: | :--- | :--- | :--- |
| `P1` | `4 vs 3` -> `win` | `5 vs 3` -> `win` | `positive (win)` (2/2 win) |
| `P2` | `4 vs 4` -> `tie` | `3 vs 3` -> `tie` | `tie (all-tie)` (2/2 tie) |
| `P3` | `5 vs 4` -> `win` | `3 vs 4` -> `loss` | `mixed` (1 win, 1 loss; ketidaksepakatan dipertahankan) |
| `P4` | `4 vs 2` -> `win` | *(tidak ditugaskan)* | `positive (win)` (1/1 win; 1 evaluator) |
| `P5` | `3 vs 4` -> `loss` | `3 vs 4` -> `loss` | `negative (loss)` (2/2 loss) |
| **Ringkasan 5 Kasus** | 4/5 dinilai EvA | 4/5 dinilai EvB | **`2 positive, 1 negative, 1 all-tie, 1 mixed`** (`5/5` prospek, `9` pasangan rating kompeten) |

## 4. Kesepakatan Antar-Penilai (*Agreement*, Bersifat Kondisional)

Kesepakatan hanya dihitung pada subset email yang dinilai **secara independen** oleh minimal **2 evaluator kompeten pada konstruk yang sama** (`ev-tenhove-03`, `ev-vanbelle-07`):

1. **Lapisan deskriptif wajib pada subset tumpang tindih**:
   - Laporkan jumlah email overlap (`n_overlap`), jumlah pasangan penilai, **proporsi kesepakatan persis (`p_o`)**, dan **proporsi kesepakatan dalam 1 kategori (`p_within1`: `|y_1 - y_2| <= 1`)**, serta distribusi skor tiap penilai.
2. **Pilihan tambahan kondisional: Krippendorff's alpha (`ID 88`)**:
   - **Ordinal Krippendorff's alpha** untuk skor kualitas 1-5 dan **nominal Krippendorff's alpha** untuk label 3 kelas audit klaim (jika ada *spot-audit* anotator kedua independen) dapat dilaporkan **hanya apabila** ukuran overlap dan variasi kategori memadai (`ev-krippendorff-01..04`; dokumen metodologis institusional Penn ScholarlyCommons `2011.1.25`, bukan artikel jurnal).
   - Catat batas teknis wajib: (a) unit yang hanya dinilai 1 penilai (`m_u = 1`) otomatis dikeluarkan dari matriks koinsidensi (`ev-krippendorff-03`); (b) bila seluruh skor identik konstan, `D_e = 0` sehingga alpha tidak terdefinisi (`0/0`) dan wajib dilaporkan secara deskriptif melalui distribusi skor serta `p_o`/`p_within1` (sejalan peringatan *kappa paradox* pada populasi homogen di `ev-vanbelle-02..03`); (c) laporkan ukuran overlap, *missingness*, dan tingginya ketidakpastian estimasi pada `n_overlap` kecil.
3. **Aturan integritas *agreement***:
   - **Tidak wajib** menghitung ICC, *weighted kappa*, dan Krippendorff's alpha sekaligus pada sampel sangat kecil.
   - Dilarang menghitung *agreement* dari rating tunggal (bila hanya 1 evaluator kompeten pada `Relevance`, nyatakan langsung *agreement tidak dapat dihitung*) atau dari skor hasil diskusi/konsensus (`ev-tenhove-03`).
   - Dilarang memperlakukan angka alpha atau `p_o` sebagai "sertifikat validitas" rubrik (`ev-vanbelle-05`).

## 5. Ringkasan Deskriptif Audit Factual Support & Context Faithfulness (`RQ3`)

Untuk `35` email (`5` prospek x `7` kondisi) yang diaudit oleh peneliti pada dua kerangka independen (`verdict_full` dan `verdict_prompt`; lihat [methodology.md](methodology.md) Bagian 7):

1. **Ringkasan per email `m`**:
   - Total klaim verifiabel `N_m`, jumlah `supported`, `contradicted`, `not_found` pada masing-masing kerangka, jumlah *extrinsic factual match* (`verdict_full = supported` dan `verdict_prompt = not_found`, `ev-adlakha-02`), `audit_coverage`, dan indikator `ZeroClaim_m = I[N_m = 0]`.
   - Proporsi `supported / N_m`, `contradicted / N_m`, `not_found / N_m` hanya dihitung saat `N_m > 0`; bila `N_m = 0`, dicatat **`NA`** (tidak pernah `100%` atau `0%`).
2. **Ringkasan per kondisi (`E0-E6`)**:
   - **`ZeroClaimRate(e)`** dan median/rentang `N_m` per kondisi (`ev-min-03`).
   - **Macro summary**: rata-rata proporsi dengan bobot setara antar email yang memiliki `N_m > 0`, selalu disertai penyebut aktual `|M_e^+| / 5`.
   - **Micro summary**: proporsi terpool tingkat klaim (`sum supported / sum N_m`), selalu disertai total penyebut `sum N_m` (bukan jumlah sampel prospek).
   - **Hitungan kesalahan absolut per email**: jumlah `contradicted` dan `not_found` per email across all 5 emails (termasuk `N_m = 0` bernilai 0 kesalahan).
   - **Tabel silang deskriptif dengan `Relevance`**: sajikan ringkasan audit klaim berdampingan dengan distribusi `Relevance` agar email generik tanpa klaim (`E0`) tidak keliru ditafsirkan terbaik (`ev-bayat-05`, `ev-rashkin-05`, `ev-song-05`).
3. **Tanpa model kompleks yang tidak proporsional**: GLMM binomial/multinomial/*zero-inflated* dan *cluster bootstrap CI* (yang tidak andal dengan hanya 5 cluster prospek) **tidak diperlukan** dan tidak menjadi syarat analisis RQ3.

## 6. Matriks Final: RQ -> Outcome -> Unit -> Penilaian -> Analisis -> Output -> Batas Interpretasi

*(Catatan: Rekomendasi pemanfaatan konteks adalah sintesis empiris dari RQ1-RQ3, bukan `RQ4` terpisah.)*

| RQ | Outcome | Unit Kasus & Observasi | Cara Penilaian | Analisis Utama (`N = 5`) | Output Utama | Batas Interpretasi |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **RQ1** | **Utama**: `Relevance` (1-5); **Sekunder opsional**: `Personalization`, `Alignment`, `General quality` (1-5) | Kasus: `5` prospek; Output: `35` email; Observasi: rating evaluator kompeten | Evaluasi praktisi *condition-blinded*, skala 1-5 berjangkar, batas 15-30 menit/orang | Deskriptif ordinal per kondisi (`E0-E6`): distribusi 1-5, proporsi `>= 4`, median/IQR, heatmap `5 x 7`, profil per prospek; plus *agreement* deskriptif (`p_o`, `p_within1`, opsional alpha ordinal) pada subset overlap | Tabel distribusi 1-5, tabel rating mentah, heatmap `5 x 7`, grafik profil 5 prospek, tabel overlap *agreement* | Berlaku spesifik pada 5 kasus, 1 produk, 1 LLM, 1 templat, & panel penilai; tidak mengukur konversi penjualan dan bukan generalisasi populasi |
| **RQ2** | **Utama**: perubahan `Relevance` (`E1` vs `E0, E2..E6`); **Sekunder opsional**: dimensi aktif lain | Pasangan `(E1, E_k)` oleh evaluator kompeten sama dalam 1 prospek (maks. `5` kasus berpasangan/kontras) | Rating independen pada blok prospek utuh (`E0-E6` untuk prospek sama dinilai evaluator sama) | Matriks arah berpasangan (`win / tie / loss`) per `(prospect, evaluator)` + ringkasan bobot setara lintas 5 prospek (`positive / negative / all-tie / mixed`) + penyebut aktual | Matriks *paired direction* 6 kontras, tabel ringkasan 5 prospek, catatan ketidaksepakatan (`mixed`) | Mengukur perubahan kontras *block-removal* pada 5 kasus; tidak mengestimasi interaksi penuh (`2^5`), tidak membuat ranking absolut blok, dan selisih kecil != blok tak berguna |
| **RQ3** | `Factual support` (`verdict_full`) & `Context faithfulness` (`verdict_prompt`): `supported`, `contradicted`, `not_found`, *extrinsic match*, `ZeroClaimRate` | Kasus: `5` prospek; Output: `35` email; Observasi: `claim_unit` atomik | Dekomposisi & verifikasi manual 2 kerangka oleh peneliti (opsional *spot-audit* anotator kedua independen) | Ringkasan per email (`N_m`, hitungan, proporsi/`NA`), agregasi *macro* & *micro* per kondisi + penyebut aktual, `ZeroClaimRate`, *extrinsic factual match*, & perbandingan deskriptif dgn `Relevance` | Tabel audit klaim per kondisi (*macro/micro* + `ZeroClaimRate`), tabel *extrinsic match*, tabulasi silang dgn `Relevance`, (opsional) *agreement* nominal *spot-audit* | Relatif terhadap *frozen snapshot* & prompt (bukan kebenaran absolut dunia nyata); `not_found != false`; jumlah klaim bukan sampel prospek independen; keterbatasan *single annotator* bila tanpa *spot-audit* |

## 7. Batas Inferensi Formal, Histori Desain 6B, & Opsi Kondisional

### 7.1 Mengapa Inferensi Formal Tidak Dipaksakan pada `N = 5`

- **CLMM, GLMM, Friedman/Wilcoxon, dan model Bayesian bukan syarat keberhasilan maupun prosedur default** pada rancangan `N = 5`.
- Bukti literatur korpus justru memperingatkan risiko *over-parameterization* pada jumlah klaster sangat kecil: Bolker et al. (`ev-bolker-05`) menyarankan kaidah minimal `>5-6` level per *random effect* dan `>10-20` sampel per level perlakuan untuk GLMM, dan Brooks et al. (`ev-brooks-04`, `ev-brooks-05`) memperingatkan model kompleks rawan gagal konvergen saat data tidak mengandung informasi cukup.
- **Ilustrasi matematis keterbatasan daya uji pada `N = 5`** *(ilustrasi teoretis semata, bukan hasil aktual dan bukan batas universal semua model)*: pada uji tanda (*sign test*) eksak dua sisi atas `N = 5` pasangan independen tanpa seri yang seluruhnya searah (`5 win, 0 loss`), nilai p minimum matematis adalah `2 / 2^5 = 0,0625` (tetap di atas `alpha = 0,05` bahkan sebelum koreksi multiplisitas 6 kontras).
- **Larangan janji *cluster bootstrap CI* pada `N = 5`**: dengan hanya 5 cluster prospek, *cluster bootstrap* tidak menghasilkan interval kepercayaan yang andal dan tidak dijanjikan pada rancangan ini.
- **Ketiadaan TOST / equivalence / MEC**: Desain ini tidak menjalankan TOST, tidak menguji *Minimum Effective Context* (MEC), dan tidak mengklaim "tidak ada efek" atau "blok setara" dari ketiadaan perbedaan besar/signifikan.

### 7.2 Aturan Ketat Apabila Pembimbing Meminta Uji Inferensial Formal (Opsi Kondisional)

Apabila pada konsultasi proposal dosen pembimbing secara eksplisit mensyaratkan uji statistik formal (atau memperluas ukuran sampel), keputusan tersebut wajib dibuat sebagai **keputusan metodologis terpisah sebelum eksperimen dijalankan**, dengan memenuhi syarat berikut:
1. Menetapkan secara tertulis: sumber referensi terverifikasi, asumsi model, unit pengelompokan tingkat `prospect`, estimand, batas sensitivitas/daya uji, dan aturan multiplisitas.
2. **Prosedur koreksi Holm (`ID 91` primer Holm 1979; `ID 87` Aickin & Gensler 1996)**:
   - Hanya digunakan apabila ada *family* pengujian hipotesis yang valid (tidak diperlukan untuk tabel deskriptif).
   - Jika diterapkan pada 6 kontras terencana (`E1 vs E0, E2..E6`), *family* 6 kontras harus ditetapkan sebelum melihat data, ambang *step-down* `alpha / (6 - i + 1)` atau *Holm-adjusted P values* `q_i` (`ev-holm-01..03`, `ev-aickin-05`) dipisahkan tegas dari uji omnibus global, kesimpulan non-signifikan dinyatakan sebagai **`gagal menolak H0`** (bukan `menerima H0`), dan interval kepercayaan per kontras wajib dilabeli **nominal 95% CI**, bukan *simultaneous confidence band* (`ev-holm-04`).
3. **Catatan histori rancangan 6B**: Spesifikasi lengkap CLMM (`62, 64, 66, 68, 76`), ICC desain tidak lengkap (`65`), *weighted kappa* (`77`), GLMM (`89, 90`), serta simulasi *power analysis* 6 langkah yang sempat disusun untuk rancangan lama (`N = 20-30` + pilot 5-10 prospek) terdokumentasi di riwayat Git dan [synthesis/evidence-matrix.md](synthesis/evidence-matrix.md), dan hanya diaktifkan kembali bila pengguna serta pembimbing secara sadar menyetujui perubahan skala penelitian beserta beban waktu mitranya.

## 8. Reproduksibilitas dari CSV & Batas Studi

- **Reproduksibilitas sederhana**: Seluruh tabel deskriptif, distribusi kategori 1-5, median/IQR, heatmap `5 x 7`, matriks *paired direction* `win/tie/loss`, ringkasan *agreement* `p_o`/`p_within1` (dan opsional Krippendorff's alpha), serta ringkasan *macro/micro* & `ZeroClaimRate` audit klaim dirancang agar dapat dihitung langsung dan direproduksi dari berkas CSV terstruktur (`human_ratings.csv`, `claim_annotations.csv`, `outreach_messages.csv`) menggunakan skrip Python/R ringkas atau spreadsheet teraudit pasca-eksperimen. Tidak ada skrip statistik yang dijalankan maupun angka hasil yang diproduksi pada tahap 6C.
- **Ringkasan jujur batas studi `N = 5`**:
  - **Alasan pemilihan**: menjaga kelayakan skripsi D4, kualitas verifikasi manual bukti prospek dan audit klaim pada 35 email, desain berpasangan *within-prospect*, serta kepatuhan pada batas beban mitra 15-30 menit per verifikator.
  - **Keterbatasan utama**: daya uji inferensial sangat terbatas, *purposive sampling* (bukan acak/representatif), potensi bias evaluator & ketidaksempurnaan *blinding*, 1 generasi per sel (tanpa pengukuran varians stokastik antargenerasi), serta keterikatan pada 1 produk software dan 1 versi LLM.
  - **Aturan eskalasi blocker**: Tidak ada penambahan `N` tanpa persetujuan pengguna, dan tidak ada hasil *power analysis* palsu. Apabila persyaratan akademik kampus ternyata mewajibkan studi konfirmatori berdaya uji tinggi, hal tersebut ditandai secara eksplisit sebagai **blocker yang memerlukan keputusan pembimbing dan pengguna** sebelum masuk tahap eksperimen.
