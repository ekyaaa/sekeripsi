# Batch F Critical Findings, Risks & Decisions (`20`–`23`, `37`, `40`)

Dokumen ini merangkum kontra-bukti, risiko inferensi statistik, gap literatur yang belum tercakup dalam 6 PDF Batch F, serta pemisahan item yang dapat diperbaiki vs blocker.

---

## 1. Kontra-Bukti & Temuan Kritis dari Full-Text Review

1. **Overclaim di Literatur SER Terkait Konsentrasi Attention (`37` vs `20` & `21`)**:
   - Leygue et al. (2025) menulis di Abstract bahwa *"15 percent of frames capture 80 percent of emotion cues"* (`ev-leygue-37-01`), padahal pengukuran aktual di Section 4.3 hanyalah **kurva kumulatif massa bobot softmax** (`ev-leygue-37-06`) **pasca-encoder** (`W2V-BERT 2.0` 600M + `DeBERTa v3`), tanpa satu pun eksperimen ablasi/erasure/hard-pruning dan tanpa satu pun pengukuran *latency*/RAM.
   - Berdasarkan Jain & Wallace (`20`) dan Liu et al. (`21`), massa bobot softmax yang pekat tidak membuktikan kausalitas maupun kecukupan subset (karena fitur ber-attention tertinggi bisa saja tidak mengubah output saat diacak atau justru menekan prediksi, $\Delta C < 0$).
   - **Risiko bagi tesis kita**: Jangan mengutip Leygue (`37`) sebagai bukti bahwa 85% segmen audio aman dibuang sebelum backbone! Gunakan `37` hanya sebagai motivasi bahwa bobot attention SER tidak sekadar mencerminkan energi (`ρ = 0.20 ± 0.13`, `ev-leygue-37-05`) dan sebagai referensi *masked pooling* (`ev-leygue-37-03`).

2. **Batas Matematis *Clustered Inference* pada IEMOCAP (5 Sesi)**:
   - Dokumen `research/statistical-analysis.md` mengusulkan *clustered paired bootstrap* / *paired permutation* yang menghormati klaster penutur/sesi. Namun analisis teknis atas `22` (`ev-dror-22-03`, `ev-dror-22-07`, `ev-dror-22-08`) dan `23` (`ev-bergkirkpatrick-23-04`) menunjukkan bahaya jika diterapkan secara naif pada **IEMOCAP 5-fold LOSO**:
     - Dengan hanya **$G = 5$ sesi independen**, permutasi tanda klaster eksak memiliki paling banyak $2^5 = 32$ kombinasi -> $p_{\min,\text{two-sided}} = 2/32 = 0.0625 > 0.05$!
     - Resampling bootstrap atas 5 klaster hanya memiliki 126 multiset unik sehingga estimasi ekor 95% CI sangat kasar/bias.
     - Memperlakukan 10 penutur IEMOCAP sebagai klaster independen tetap melanggar independensi karena tiap pasang penutur berada dalam 1 sesi dialog diadik yang sama.
   - **Konsekuensi**: *Speaker-clustered paired bootstrap* adalah pilihan ideal pada korpus berpenutur banyak (mis. **CREMA-D** dengan 91 aktor), sedangkan pada **IEMOCAP (5 sesi)** protokol wajib memadukan pelaporan deskriptif 5 fold + *per-fold paired utterance bootstrap* dengan analisis replikabilitas $K_{\text{Bonferroni}}$ (`ev-dror-22-08`), dengan pengakuan eksplisit atas keterbatasan $G = 5$.

3. **Kekosongan Rujukan Primer di Korpus Lokal untuk Dua Metode Statistik Kunci**:
   - **Uji *Non-Inferiority* / *Equivalence* (TOST)**: Tidak satu pun dari `20`–`23`, `37`, `40` membahas teori uji *non-inferiority* (margin $\Delta_{\text{NI}}$, satu sisi CI, TOST).
   - **Teori *Clustered Bootstrap* & Pengukuran *Latency* Berulang**: `22` dan `23` mengidentifikasi pelanggaran i.i.d. (`ev-dror-22-01`) dan CV fold dependence (`ev-dror-22-07`), tetapi keduanya berasal dari **NLP** (resampling kalimat i.i.d.) dan tidak membahas formulasi *cluster bootstrap* maupun analisis *tail latency* (`p50`/`p95`) berulang pada CPU.

4. **Risiko Salah Tafsir Non-Signifikansi & Penyalahgunaan Terminologi**:
   - `p >= 0.05` pada test set kecil (mis. Emo-DB 535 utterance atau 1 fold IEMOCAP) **bukan** bukti bahwa `B5` setara dengan `B1`/`B0` (`ev-bergkirkpatrick-23-04`).
   - Dilarang menggunakan kata **"signifikan"** secara kasual di naskah untuk arti "besar/berarti" tanpa uji statistik (`ev-dror-22-06`).
   - Dilarang menyamakan **Weighted F1** dengan **Weighted Accuracy (WA)** (`ev-schuller-40-02`).

5. **Batas Generalisasi Lintas Domain**:
   - Berg-Kirkpatrick et al. (`23`, `ev-bergkirkpatrick-23-06`) membuktikan bahwa $p \approx 0.05$ pada satu domain dapat jatuh hingga `48%` kesesuaian (setara lempar koin) saat domain bergeser. Ini membatasi klaim bahwa hasil signifikan di IEMOCAP otomatis berlaku pada korpus/bahasa lain atau audio nyata aplikasi Luna/EVA.

---

## 2. Pemisahan Item Dapat Diperbaiki vs Blocker

### A. Item yang Dapat Diperbaiki / Dimitigasi (`Fixable / Actionable`)

| ID | Risiko / Isu | Dasar Evidence | Usulan Mitigasi (`PROPOSED`) |
| :---: | :--- | :--- | :--- |
| `FIX-F1` | Overclaim attention sebagai bukti kausal emosi | `ev-jain-20-03`, `ev-liu-21-01`, `ev-leygue-37-06` | Posisikan attention `B5` sebagai *learned ranking score* pragmatis; buktikan utilitasnya melalui `Sufficiency` (top-$K$ vs random vs bottom-$K$), `Comprehensiveness`, korelasi LOO, dan rasio pelanggaran polaritas. |
| `FIX-F2` | Salah pilih uji parametrik (t-test) untuk `Macro F1`/`UAR` | `ev-dror-22-02`, `ev-bergkirkpatrick-23-02` | Gunakan *non-parametric paired bootstrap* (berbasis statistik cukup per unit/klaster, $B \ge 10{,}000$) dan *approximate randomization*; jangan pakai paired t-test untuk `Macro F1`/`UAR` atau 5 fold CV. |
| `FIX-F3` | Pseudoreplikasi chunk, seed random, dan repeated latency | `ev-dror-22-01`, `ev-schuller-40-01` | Kunci hierarki unit di [statistical-protocol-proposal.md](statistical-protocol-proposal.md): chunk bukan unit sampel; agregasikan $R$ repetisi latensi per utterance (median); laporkan variansi seed `B2` secara terpisah. |
| `FIX-F4` | Jumlah klaster sesi terlalu kecil ($G = 5$) di IEMOCAP | `ev-dror-22-03`, `ev-dror-22-07`, `ev-dror-22-08` | Gunakan pelaporan 5-fold + *per-fold paired bootstrap* + $K_{\text{Bonferroni}}$ pada IEMOCAP, dan gunakan *speaker-clustered paired bootstrap* pada korpus dengan banyak penutur (mis. CREMA-D, $G = 91$). |
| `FIX-F5` | Inflasi Type I error akibat banyak baseline & budget | `ev-dror-22-05` | Pisahkan *primary confirmatory contrasts* (dikoreksi Holm-Bonferroni) dari *exploratory budget sweeps* (estimasi $\Delta$ + 95% CI + kurva Pareto tanpa klaim p-value eksploratif). |
| `FIX-F6` | Kebingungan metrik `WA` vs `Weighted F1` & bias kelas mayoritas | `ev-schuller-40-02`, `ev-schuller-40-06`, `ev-leygue-37-02` | Laporkan `Macro F1` dan `UAR` sebagai metrik primer berdampingan, `WA` (accuracy) hanya pelengkap, wajib sertakan per-class Precision/Recall/F1 dan confusion matrix. |

### B. Blocker Eksplisit (`BLOCKED` / Menunggu Integrator atau Pengguna)

| ID | Blocker | Dampak | Tindakan yang Diperlukan |
| :---: | :--- | :--- | :--- |
| `BLK-F1` | **Manifest 02B `research/parallel-review-assignment.md` tidak tersedia secara lokal** pada commit baseline `8d5b292` | Tidak dapat mengonfirmasi apakah ada artikel tambahan untuk Batch F di luar `20`–`23`, `37`, `40`. Worker tidak mengambil alih ID batch lain. | Integrator/pengguna menyediakan `research/parallel-review-assignment.md` dan mengonfirmasi kelengkapan assignment Batch F. |
| `BLK-F2` | **Belum ada PDF primer untuk uji *non-inferiority* / TOST & *clustered bootstrap*** di korpus lokal | Jika BAB II/III mengadopsi uji *non-inferiority* formal (untuk H1) atau menurunkan teori *cluster bootstrap*, sitasi wajib memenuhi *Strict PDF-Only Gate*. | Integrator memutuskan apakah H1 cukup dievaluasi via **effect size + 95% CI + kurva Pareto** (tanpa klaim non-inferiority formal), atau melakukan akuisisi PDF OA legal untuk metode TOST/non-inferiority (mis. Lakens 2017 *CC BY 4.0*) dan *cluster bootstrap* sebelum penulisan BAB III. |
| `BLK-F3` | **Penentuan margin *non-inferiority* $\Delta_{\text{NI}}$ belum bisa dikunci** (dan dilarang ditetapkan sembarang) | Uji *non-inferiority* formal belum dapat dijalankan sebelum audit dataset, variabilitas baseline `B0`/`B1`, dan persetujuan pembimbing selesai. | Tetapkan (atau putuskan untuk tidak menggunakan *non-inferiority* formal) **sebelum melihat test set**, setelah hasil `audit/dataset` dan pilot di *validation split* tersedia. |
| `BLK-F4` | **Status redistribusi `LOCAL_ONLY` pada artikel `40` (Schuller 2009)** | PDF `40` (ISCA Copyright, free-to-read non-CC) tidak boleh dipublikasikan ke GitHub publik / GitHub Pages tanpa izin. | Integrator/pengguna memastikan filter eksklusi `LOCAL_ONLY` atau repositori privat sebelum publikasi/deploy. |
