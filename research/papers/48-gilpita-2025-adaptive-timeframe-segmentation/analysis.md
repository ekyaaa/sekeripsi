# Paper Analysis

## Research Problem & Objective

Penulis berupaya mengadaptasi model audio ringan pralatih `YAMNet` (dirancang untuk cuplikan tetap `0.96 s`) ke tugas SER tingkat kalimat dengan durasi bervariasi serta kondisi derau dan reverberasi (PDF p. 1-2). Metode *Standard Timeframe Segmentation* (STS) dengan overlap tetap menghasilkan jumlah jendela yang berubah-ubah, meninggalkan ujung audio yang tidak terpakai pada kalimat pendek, dan membutuhkan overlap sangat tinggi (`85%`) untuk akurasi optimal sehingga melambungkan jumlah jendela dan FLOPs. Tujuannya adalah menurunkan error rate dan biaya FLOPs per kalimat melalui skema segmentasi *Adaptive Timeframe Segmentation* (ATS) berjumlah jendela tetap $W$ (PDF p. 1-3).

## Methodology & Experimental Setup

- **Backbone & Transfer Learning**: `YAMNet` (berbasis `MobileNet v1`, pretrained AudioSet 521 kelas, input tetap `0.96 s` = `N = 15,360` sampel @ 16 kHz -> log-Mel spectrogram `64` mel bins x `96` time steps). Lapisan klasifikasi akhir diganti/di-fine-tune untuk 7 emosi Emo-DB; kedalaman lapisan YAMNet dipangkas pada 5 konfigurasi $K \in \{40, 52, 64, 76, 82\}$ dengan biaya teoretis per timeframe berturut-turut `30.9`, `43.9`, `56.9`, `66.6`, dan `73.0` MFLOPs (dirujuk dari studi sebelumnya [17], PDF p. 2, 4). Detail mekanisme agregasi prediksi dari $W$ jendela ke prediksi tingkat kalimat **Not reported** secara eksplisit dalam persamaan.
- **Formulasi Segmentasi (100% Deterministik / Rule-Based, BUKAN Learned Selection)** (PDF p. 2-3, Eq. 1-6, Fig. 1):
  - **STS (Baseline)**: $W_s = \lfloor \frac{L_s - N}{(1 - OF) N} + 1 \rfloor$ dengan $OF \in \{0.50, 0.75, 0.80, 0.85\}$.
  - **ATS (Usulan)**: Menetapkan jumlah jendela konstan $W_s = W$ ($W \in \{3, 4, 5, 6, 7, 8, 9\}$) per kalimat dan mendistribusikannya **secara seragam dari sampel pertama hingga sampel terakhir**:
    - $OF_s = 1 - \frac{L_s - N}{N(W - 1)}$ (Eq. 4)
    - $\Delta T_s = \frac{L_s - N}{W - 1}$ (Eq. 5)
    - $y_{sk}[n] = x_s[n - \lfloor (k - 1) \cdot \Delta T_s + 0.5 \rfloor]$ (Eq. 6).
  - **Sifat Seleksi & Posisi**: Beroperasi **pra-backbone sebagai preprocessing geometris murni** (identik secara matematis dengan *dynamic chunking* `05` Lin & Busso 2023). Tidak ada skor kepentingan, tidak ada attention, tidak ada MIL, tidak ada pembelajaran parameter seleksi, dan tidak ada *content-aware discard*. Untuk kalimat sangat panjang ($L_s > W \cdot N$), nilai $OF_s < 0$ secara geometris melewatkan celah seragam antar jendela tanpa melihat isi akustik; pada konfigurasi optimal `W = 8` pada Emo-DB, `99.91%` sampel audio tetap terpakai (hanya `0.09%` tidak terpakai, Table I p. 4).
- **Pelatihan & Validasi**: Adam optimizer, `20` epoch, early stopping pada split validasi. **Subject-independent 10-fold CV** pada 10 aktor Emo-DB (`7` aktor train, `2` aktor val, `1` aktor test), diulang `10` kali untuk menghitung mean & SD (PDF p. 4).
- **Hardware, Runtime, & Kode**: Spesifikasi CPU/GPU, latensi wall-clock, RTF, Peak RAM, dan repositori kode resmi **Not reported**.

## Dataset / Domain / Sample Size

- **Emo-DB (Berlin Emotional Speech Database)**: `528` sampel unik (7 duplikat rekaman kalimat identik oleh aktor yang sama dihapus dari `535` asli), `10` aktor (5 pria, 5 wanita), `7` emosi.
- **Augmentasi 54x**: `13` level SNR (`3 dB` sampai `39 dB`, step `3 dB`) x `4` kondisi (`AWGN`/`MUSAN` x `tanpa`/`dengan` reverberasi RIR `RT60 = 0.5 s`) + `2` kondisi tanpa noise = `54 x 528 = 28,512` sampel kalimat total (verifikasi silang Table I: `ATS W=3 -> 85,536 / 3 = 28,512` kalimat!).

## Evaluation Metrics & Statistical Methods

- **Metrik Kualitas**: Hanya **Probability of error / misdetection (%)** (rata-rata dan SD dari 10 pengulangan 10-fold CV; ekuivalen `1 - WA`). **Tidak** melaporkan `UAR`, `Macro F1`, maupun akurasi per kelas.
- **Metrik Efisiensi**: Murni **FLOPs teoretis per kalimat** = $\overline{W}_s \times \text{MFLOPs/timeframe}(K)$ menggunakan angka MFLOPs dari ref [17] (PDF p. 4-5, Fig. 2). **Nol pengukuran runtime aktual (CPU maupun GPU).**
- **Uji Statistik**: t-test antar 10 pengulangan (`p = 0.017` untuk `ATS W=8, K=76` vs `STS OF=0.85, K=64`; `p < 0.001` untuk `ATS W=8, K=76` vs `STS OF=0.75, K=76`, PDF p. 5).

## Key Findings (Author Statement Only)

- (PDF p. 4-5, Table I): Pada Emo-DB teraugmentasi (`28,512` kalimat), `STS OF=0.50` menghasilkan rata-rata `4.34 [2.15]` jendela/kalimat (`8.22%` sampel tidak terpakai), `STS OF=0.85` menghasilkan `13.19 [7.15]` jendela/kalimat (`2.49%` tidak terpakai), sedangkan `ATS W=8` menjaga tepat `8.00 [0.00]` jendela/kalimat dengan hanya `0.09%` sampel tidak terpakai.
- (PDF p. 1, 4-5, Table II, Fig. 2): Konfigurasi terbaik `ATS (W=8, K=76)` mencapai error rate `24.60% [0.58]` vs konfigurasi terbaik `STS (OF=0.85, K=64)` sebesar `25.30% [0.61]` -> reduksi relatif error `2.76%` (`p = 0.017`) dan reduksi biaya komputasi teoretis `~29%`.
- (PDF p. 1, 4-5, Table II): Dibandingkan baseline kompleksitas setara (`STS OF=0.75, K=76`, error `27.19% [0.74]`), `ATS (W=8, K=76)` mencapai reduksi relatif error `9.5%` (`p < 0.001`).
- (PDF p. 5-6, Fig. 3): `ATS` mengungguli `STS` secara konsisten pada seluruh rentang SNR (`3-39 dB`) dan mencapai pengurangan error relatif `~30%` dibandingkan sistem fitur manual + logistic regression dari ref [14] (`35.23%`).

## Explicit Limitations

Author statement:
- (PDF p. 6): Hanya dievaluasi pada satu korpus berbahasa Jerman yang direkam di laboratorium (Emo-DB dengan augmentasi sintetis); perluasan ke korpus multibahasa/spontan serta **integrasi mekanisme untuk memfokuskan model pada wilayah ucapan yang secara emosional menonjol** dinyatakan secara eksplisit sebagai *future work*.

Analytical observation:
- **Audit Angka `~29%` (Terverifikasi secara Matematis dari Table I & II)**:
  - Penyebutnya adalah **`STS OF = 0.85, K = 64`**: `13.19 jendela x 56.9 MFLOPs = 750.5 MFLOPs/kalimat`.
  - Pembilangnya adalah **`ATS W = 8, K = 76`**: `8.00 jendela x 66.6 MFLOPs = 532.8 MFLOPs/kalimat`.
  - Penghematan = `1 - (532.8 / 750.5) = 29.01%`.
  - **Keterbatasan krusial angka `29%`**: (1) Ini adalah **estimasi FLOPs teoretis**, bukan pengurangan latensi CPU, bukan RTF, dan bukan RAM; (2) penghematan muncul karena membandingkan terhadap baseline yang sangat redundan (`85%` overlap = `13.19 x 0.96 s = 12.66 s` audio per kalimat Emo-DB yang rerata hanya `2.78 s`); bahkan `ATS W = 8` sendiri memproses `8 x 0.96 s = 7.68 s` audio per kalimat (`~2.76x` durasi asli `B0`!), dan `1.84x` lebih mahal FLOPs dibanding `STS OF = 0.50` (`4.34 x 66.6 = 289.0 MFLOPs`).
- **Tumpang Tindih Konsep dengan `05` Lin & Busso (2023)**: Rumus Eq. (4)-(5) memetakan kalimat ke jumlah jendela tetap dengan overlap dinamis secara matematis identik dengan *dynamic chunking* Lin & Busso (Interspeech 2020 / TAFFC 2023), meskipun `48` tidak menyitasi Lin & Busso.
- **Keterbatasan Evaluasi**: Hanya 1 korpus (`528` kalimat asli), tidak melaporkan UAR/Macro F1 (meski Emo-DB tidak seimbang antar 7 kelas), tidak menjelaskan agregasi antar-jendela, dan tidak melaporkan spesifikasi hardware maupun runtime.

## Critical Appraisal

`48` Gil-Pita et al. (2025) adalah teknik *deterministic uniform stride resampling* yang berguna untuk mengadaptasi encoder ber-input pendek tetap seperti `YAMNet (0.96 s)` agar tidak membuang ujung kalimat pendek atau membengkakkan overlap di kalimat panjang. Namun paper ini **bukan** seleksi segmen berbasis kepentingan emosi, **bukan** *hard pruning* pengurang durasi input di bawah durasi asli utterance (`B0`), dan **tidak** mengukur performa CPU end-to-end. Pengakuan eksplisit penulis di Sec. V (p. 6) bahwa pemfokusan pada wilayah emosional menonjol adalah *future work* menjadi bukti primer bahwa `48` tidak menyelesaikan masalah seleksi segmen berbasis konten emosi.

## Implications for Proposed Study

- **Batas Klaim & Novelty terhadap `B5` (`PROPOSED`)**: `48` tidak menggugurkan `B5`. `48` bersifat *rule-based uniform spacing* yang memproses `100%` (bahkan `> 2.7x` secara tumpang tindih pada `W = 8`) durasi Emo-DB pada `YAMNet` yang di-fine-tune, sedangkan `B5` bertujuan melakukan *learned weakly supervised hard top-K pruning* (`< 1.0x` durasi `B0`) pra-backbone pada `Emotion2Vec+ Large` *frozen* dengan pengukuran latensi CPU end-to-end.
- **Posisi Baseline (Phase 4 Decision)**: `48` **bukan** kandidat `B7` (*learned contiguous pre-selection*, yang berasal dari `01` Zhao 2026). Bila ingin diuji sebagai pembanding efisiensi cakupan seragam tanpa pembelajaran, cukup sebagai **adaptasi baseline deterministik terpisah** (*uniformly spaced $K$ chunks* tanpa learning), dan tidak boleh dilabeli sebagai reproduksi asli `48` (karena `48` menggunakan `YAMNet` + fine-tuning + `W = 8` overlapping penuh).
- **Kesesuaian dengan Temuan Phase 5A**: Table I `48` secara independen mengonfirmasi bahwa pada Emo-DB, pemotongan fixed-window menghasilkan proporsi tinggi kalimat `< 3 s`, selaras dengan audit fisik Phase 5A (`65.42%` Emo-DB `<= 3 s`) dan mempertegas bahwa *overlap* berlebihan justru membengkakkan beban komputasi (*overlap tax*).

## Relevance to SER Segment Selection Study

Pembanding P0 wajib pada kelompok `G4/G6`. Membuktikan secara tuntas melalui full-text bahwa (1) `ATS` adalah *rule-based uniform spacing* bukan seleksi berbasis konten/pembelajaran, dan (2) klaim `~29%` adalah estimasi FLOPs teoretis terhadap baseline redundant `85%`-overlap `STS`, bukan benchmark CPU maupun reduksi durasi di bawah `B0`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-gilpita-48-01` | `CLM-SER-48-01` | 1 | Abstract | "To address this, we propose a non-uniform adaptive timeframe segmentation strategy that divides each sentence into a fixed number of windows, regardless of its duration." | `author statement` |
| `ev-gilpita-48-02` | `CLM-SER-48-02` | 1 | Abstract | "Compared to the best-performing fixed-overlap baseline (85% overlap), our method achieves a 2.76% relative error rate reduction with 29% lower computational cost. When matched for complexity, it yields up to a 9.5% error reduction." | `author statement` |
| `ev-gilpita-48-03` | `CLM-SER-48-03` | 2 | Section II.A | "The model operates on audio inputs segmented into 0.96-second timeframes at a 16 kHz sampling rate. Each frame is transformed into a log-mel spectrogram with 64 mel frequency bins and 96 time steps." | `author statement` |
| `ev-gilpita-48-04` | `CLM-SER-48-04` | 3 | Section III | "We will equally distribute the windows along the sentence, so the first and last windows will get the first and last samples of the sentence." | `author statement` |
| `ev-gilpita-48-05` | `CLM-SER-48-05` | 3 | Section IV.A | "To reduce redundancy, repeated recordings of the same utterance by the same actor were removed, resulting in a refined “base database” of 528 unique samples." | `author statement` |
| `ev-gilpita-48-06` | `CLM-SER-48-06` | 4 | Section IV.A | "The number of retained layers in YAMNet was varied across five configurations: 40, 52, 64, 76, and 82. Correspondingly, the computational cost, measured in millions of floating-point operations per analyzed timeframe, increased with each configuration, amounting to 30.9, 43.9, 56.9, 66.6, and 73.0, respectively [17]." | `author statement` |
| `ev-gilpita-48-07` | `CLM-SER-48-07` | 4 | Section IV.A | "A subject-independent 10-fold cross-validation strategy was employed, where data from seven individuals were used for training, two for validation (to monitor performance and apply early stopping), and the remaining individual for testing." | `author statement` |
| `ev-gilpita-48-08` | `CLM-SER-48-08` | 5 | Section IV.B | "To further analyze the trade-off between accuracy and efficiency, Figure 2 illustrates the relationship between the computational cost —measured in floating point operations per sentence— and the classification error." | `author statement` |
| `ev-gilpita-48-09` | `CLM-SER-48-09` | 5 | Section IV.B | "The proposed method achieves a relative reduction of 2.76% in the probability of error while also reducing the computational cost by approximately 29%, demonstrating its effectiveness not only in terms of accuracy but also in efficiency." | `author statement` |
| `ev-gilpita-48-10` | `CLM-SER-48-10` | 6 | Section V | "Future work will explore extending this approach to multilingual and spontaneous speech datasets, as well as integrating mechanisms to further enhance the model's ability to focus on emotionally salient regions of speech." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-10
