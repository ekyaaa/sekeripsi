# Batch B Critical Findings, Risks & Decisions (`03`, `34`, `35`, `36`)

Dokumen ini merangkum kontra-bukti, kelemahan metodologis dalam literatur yang ditelaah, risiko desain terhadap selector `B5`, pertanyaan yang belum terjawab, serta pemisahan tegas antara **item yang dapat dimitigasi/diperbaiki** dan **blocker**.

---

## 1. Kontra-Bukti & Temuan Kritis dari Full-Text Review

1. **Ketiadaan Bukti *Hard Top-K* & Efisiensi CPU pada Seluruh Fondasi MIL Batch B (`ev-ilse-03-05`, `ev-mao-34-09`, `ev-mao-35-09`, `ev-mao-36-11`)**:
   - Baik Ilse (2018) maupun seluruh trilogi Mao (2019, 2020, 2022) memproses **100% instance** saat pelatihan maupun inferensi.
   - Tidak ada satu pun dari keempat paper yang melaporkan *latency*, RTF, FLOPs, atau penggunaan RAM CPU/GPU.
   - Mao (2022, `36`) bahkan memperbesar biaya pelatihan (re-training DCNN penuh lintas iterasi) dan memproses ratusan segmen overlap 10-30 ms saat inferensi.
   - **Konsekuensi**: Batch B menyediakan fondasi matematis *soft attention MIL* dan bukti heterogenitas temporal segmen, tetapi **bukan** bukti bahwa *hard top-K* pra-backbone berhasil menjaga akurasi atau menghemat CPU. Klaim efisiensi dan *trade-off* hanya boleh datang dari eksperimen pilot/utama serta audit pembanding pra-backbone di batch lain (mis. `01` Zhao 2026, `04` Mustaqeem 2020, `14` MelTrim).

2. **Risiko Keterbatasan Fitur Akustik Ringan Manual (`ev-mao-34-08`, `ev-mao-35-02`)**:
   - Pada Mao (2019), `SegCNN` (log-Mel) mengungguli `SegMLP` (384 fitur perseptual IS09) pada CASIA SD (`94.31%` vs `89.54%`), CASIA SI (`54.12%` vs `50.47%`), dan IEMOCAP SI (`64.53%` vs `61.74%` UA).
   - Mao (2020) juga berkonjektur bahwa fitur mentah (MFCC, energi, pitch) kurang terikat pada tugas emosi dibanding *learned embeddings* CNN.
   - **Risiko terhadap `B5`**: Jika selector `B5` memakai fitur akustik terlalu miskin, peringkat attention bisa lemah atau hanya meniru energi (arousal tinggi), sehingga gagal mengungguli `B2` (random) atau `B3` (energy) saat disambungkan ke `Emotion2Vec+ Large` frozen.

3. **Cacat & Keterbatasan Metodologis pada Literatur Mao (`34`, `35`, `36`) yang Wajib Tidak Ditiru**:
   - **Pewarisan label naif (SIL)** pada `34` dan `35` (`ev-mao-34-03`, `ev-mao-35-03`) menimbulkan *label noise* serius yang diakui sendiri oleh Mao di `36` (`ev-mao-36-01`).
   - **Pemotongan pada durasi rata-rata + *unmasked zero-padding*** pada `35` (`ev-mao-35-05`): memotong IEMOCAP pada `4.55 s` membuang ekor utterance panjang dan zero-padding tanpa mask mencemari normalisasi attention.
   - **Evaluasi speaker-dependent** pada `36` (`ev-mao-36-07`) dan CASIA di `35`: 10-fold stratified CV tingkat utterance membocorkan identitas penutur antar-fold (terbukti di `34` bahwa akurasi CASIA turun >40 pp dari SD `94.31%` ke SI `53.78%`).
   - **Ambiguitas nested/second CV** pada `34` dan `35` (`ev-mao-35-07`): deskripsi *"10-fold leave-two-speaker-out"* pada 10 penutur IEMOCAP di `34` dan *"second cross-validation"* di `34`/`35` tidak memaparkan isolasi kebocoran secara penuh.
   - **Inkonsistensi angka internal pada preprint `36`**: Table V (PDF p. 10) mencetak `DSL-BDSL` CASIA = `96.67%`, bertentangan dengan `95.61%` pada Tables II, III, dan IV (`α = 0`).

4. **Asumsi Teoretis Ilse (2018) yang Tidak Berlaku Penuh pada Audio SER (`ev-ilse-03-01`, `ev-ilse-03-07`, `ev-ilse-03-09`)**:
   - Ilse terbatas pada MIL **biner** dan asumsi **independen/tanpa urutan** (*i.i.d.*), sementara audio SER adalah **multiclass**, mengandung campuran emosi (*impure*, `ev-mao-36-02`), dan memiliki ketergantungan prosodi lintas waktu.
   - Bobot attention hanyalah *proxy* (`ev-ilse-03-07`), bukan probabilitas ground-truth segmen dan bukan bukti kausal.

5. **Risiko Overlap Berlebihan & Mode Collapse Self-Training (`ev-mao-36-05`, `ev-mao-36-06`, `ev-mao-36-09`)**:
   - Overlap terlalu rapat (hop 10 ms) menciptakan homogenitas antar-segmen yang menurunkan generalisasi pada korpus kecil (`ev-mao-36-09`).
   - Pseudo-labeling tanpa jangkar label awal (`BDSL`, `GSL`) kolaps ke distribusi seragam (`ev-mao-36-05`), sedangkan *hard pseudo-labeling* (`HDL`) menimbulkan osilasi kuat (`ev-mao-36-06`).

---

## 2. Pemisahan Item Dapat Diperbaiki vs Blocker

### A. Item yang Dapat Diperbaiki / Dimitigasi di Desain & Pilot (`Fixable / Actionable`)

| ID | Risiko / Isu | Dasar Evidence | Usulan Keputusan / Mitigasi (`PROPOSED`) |
| :---: | :--- | :--- | :--- |
| `FIX-01` | Ketidaksesuaian MIL biner -> multiclass SER | `ev-ilse-03-03`, `ev-ilse-03-09`, `ev-mao-36-02` | Gunakan *embedding-level scalar attention MIL* (Ilse Eq. 8 & 9) dengan *multiclass categorical cross-entropy* (bukan Bernoulli/max), tanpa mengasumsikan hanya 1 chunk emosional per bag. |
| `FIX-02` | Bocornya bobot attention ke zero-padding & pemotongan utterance panjang | `ev-mao-35-05`, `ev-ilse-03-05` | Proses seluruh *candidate chunks* tanpa *truncate-at-mean*, dan terapkan masking biner $m_i$ ($-\infty$ pra-softmax) dengan unit test verifikasi $a_i = 0$ untuk seluruh padding. |
| `FIX-03` | Train-inference gap (soft attention -> hard top-K) & cross-backbone mismatch | `ev-ilse-03-07`, `ev-ilse-03-08`, `ev-mao-34-08` | Jalankan uji diagnostik pilot (`B5 top-K` vs `B5 bottom-K` vs `B2 random` vs `B3 energy` vs `B6 LOO`) + korelasi peringkat Spearman/NDCG@$K$ pada *validation fold* sebelum mengunci arsitektur selector. |
| `FIX-04` | Kapasitas fitur akustik manual terlalu rendah dibanding spektrogram | `ev-mao-34-08`, `ev-mao-35-02` | Masukkan ablasi fitur ringan (handcrafted MFCC/F0/RMS/ZCR vs micro-CNN log-Mel berbiaya rendah) di pilot dengan pengukuran `feature_ms + selector_ms` yang transparan. |
| `FIX-05` | Bias kelas high-arousal & kolaps distribusi pada `neutral`/`sadness` | `ev-mao-34-04`, `ev-mao-36-02` | Evaluasi wajib memakai `UAR`, `Macro F1`, *per-class recall*, dan inspeksi entropi bobot attention $H(a)$ per kelas emosi. |
| `FIX-06` | Homogenitas antar-chunk akibat overlap ekstrem | `ev-mao-36-09` | Uji variasi *stride/overlap* terkontrol (mis. 0% vs 50% pada chunk kandidat) di RQ3; hindari overlap mikro ala 90%+. |
| `FIX-07` | Kebocoran penutur/sesi seperti pada Mao (`36`) | `ev-mao-36-07` | Pertahankan aturan ketat `methodology.md`: split *speaker/session-independent* sebelum chunking; seluruh fitting (scaler, selector `B5`, target LOO `B6`, head classifier) terisolasi pada *train split*. |

### B. Blocker Eksplisit (`BLOCKED` / Menunggu Tindakan Integrator atau Pengguna)

| ID | Blocker | Dampak | Tindakan yang Diperlukan |
| :---: | :--- | :--- | :--- |
| `BLK-01` | **Manifest 02B `research/parallel-review-assignment.md` tidak tersedia secara lokal** pada commit baseline `8d5b292` | Tidak dapat mengonfirmasi apakah ada artikel tambahan di luar 4 ID awal (`03`, `34`, `35`, `36`) yang ditugaskan ke Batch B (mis. `28` Fatima 2023, `29` Jalil 2025, `33` SEAEI-MIL, atau `37` Leygue 2025). Worker secara sadar **tidak** mengambil alih artikel batch lain. | Integrator / pengguna menyediakan atau menggabungkan `research/parallel-review-assignment.md`, lalu menugaskan ulang jika ada ID tambahan untuk Batch B. |
| `BLK-02` | **Status redistribusi `LOCAL_ONLY` pada `34`, `35`, `36`** (copyright ISCA / arXiv non-exclusive) | Berkas PDF `34`, `35`, `36` sudah ter-commit di `main` (`8d5b292`) tetapi tidak memiliki lisensi redistribusi Creative Commons; tidak boleh dipublikasikan ke GitHub publik / GitHub Pages tanpa izin pemegang hak cipta. | Pengguna/Integrator memastikan repositori publik atau pipeline deploy `web/` mengecualikan PDF `LOCAL_ONLY` (atau menggunakan repositori privat). |
| `BLK-03` | **Perbedaan versi preprint vs VoR pada `35` dan `36`, serta ketiadaan Appendix pada `03`** | `35` adalah `arXiv:2008.06667v1` (bukan VoR ISCA), `36` adalah `arXiv:2103.16456v1` (*Deep Self-Learning*, bukan VoR IEEE/ACM TASLP 2022 *Iterative Self-Learning*), dan `03` adalah main paper PMLR 10 hal. tanpa berkas Supplementary/Appendix terpisah. | Integrator mencatat batasan versi ini saat menyitasi di proposal (gunakan versi yang benar-benar diverifikasi di PDF lokal, jangan menyitasi klaim dari VoR/Appendix yang belum dibaca). |
| `BLK-04` | **Ketiadaan 2 P0 MIL SER paywalled (`L07` MSMF-MIL, `L43` Zhang 2026)** di korpus lokal | Memengaruhi audit final kebaruan (*novelty*) posisi seleksi top-K MIL lintas studi terbaru; Batch B belum bisa memastikan apakah mekanisme budget-aware/top-K MIL telah dieksplorasi secara pra-backbone pada dua paper tersebut. | Tetap tandai sebagai gap audit terbuka di fase Integrasi hingga PDF legal diperoleh atau dicatat eksplisit sebagai keterbatasan akses. |

---

## 3. Pertanyaan Belum Terjawab untuk Tahap Integrasi & Pilot

1. **Komparasi dengan `33` (SEAEI-MIL) & `01` (Zhao 2026) di batch lain**: Apakah `33` (SEAEI-MIL) melakukan seleksi instance sebelum atau sesudah encoder SSL/CNN, dan bagaimana perbandingannya dengan mekanisme *contiguous pre-selection* Zhao (`01`) terhadap kontrak MIL non-kontigu Batch B?
2. **Dukungan literatur untuk *budget-aware / sparse top-K training***: Karena Batch B (`03`, `34`, `35`, `36`) tidak memuat formulasi *differentiable/straight-through top-K* maupun regularisasi sparsity, apakah batch efisiensi/pruning (mis. `14` MelTrim, `15` SpeechPrune, `16` Someki, `38` Lee & Lee) menyediakan mekanisme *budget-aware training* yang relevan, atau cukup tetap menggunakan `B5-SoftTrain-HardInfer` sebagai baseline utama pilot?
3. **Distribusi panjang utterance dataset aktual**: Pada durasi chunk awal 3 detik (`PROPOSED`), berapa persentase bag dengan $N = 1$ pada IEMOCAP, CREMA-D, dan Emo-DB? (Tergantung hasil `audit/dataset`.)
4. **Protokol agregasi output `Emotion2Vec+ Large` frozen**: Apakah keluaran `Emotion2Vec+ Large` pada subset $K$ chunk akan diagregasi pada level *utterance embedding* 1024-dim + linear/MLP classifier terlatih pada *train split* (sehingga terbebas dari risiko kontaminasi head 9-kelas `EmoBox` yang dicatat pada audit HF), dan apakah bobot attention $a_i$ sebaiknya hanya dipakai untuk seleksi (agregasi uniform di downstream agar adil dengan `B1`–`B4`) atau diuji pula sebagai bobot agregasi terpisah?
