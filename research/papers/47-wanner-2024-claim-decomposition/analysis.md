# Paper Analysis

## Research Problem & Objective

Pendekatan evaluasi dukungan faktual berbasis dekomposisi (seperti FActScore dan WiCE) mengasumsikan secara implisit bahwa dekomposisi klaim berlangsung lengkap dan koheren, lalu mengatribusikan seluruh skor akhir kepada model generator teks. Artikel ini menguji secara empiris seberapa sensitif FActScore terhadap pilihan metode dekomposisi, merancang metrik evaluasi kualitas dekomposisi (**DecompScore**), serta mengusulkan strategi dekomposisi berbasis logika Russellian dan semantik neo-Davidsonian (`D_R-ND`).

## Methodology & Experimental Setup

- **Enam metode dekomposisi yang dibandingkan (Table 1, PDF pp. 3-5)**:
  1. `D_FActScore` (`D_FS`, 7 statis + 1 dinamis contoh dari Min et al., 2023) dan `D_FS2` (1 statis + 1 dinamis),
  2. `D_WiCE` (6 statis contoh Kamoi et al., 2023),
  3. `D_Chen et al.` (instruksi Chen et al., 2023c + contoh Min et al.),
  4. `D_PredPatt` (`D_PP`, *shallow semantic parsing* berbasis Trankit UD v2 + penulisan ulang kalimat dengan `gpt-3.5-turbo-instruct`),
  5. `D_CoNLL-U` (prompt LLM + *dependency parse* CoNLL-U),
  6. `D_R-ND` (contoh dekomposisi manual penulis menjadi predikat unari/binari ala Russellian & neo-Davidsonian).
- **Model & validator (PDF pp. 6, 13)**: Dekomposisi memakai `gpt-3.5-turbo-instruct` (`temperature = 0,7`, `max_tokens = 512`, korelasi `r > 0,97` terhadap `text-davinci-003` Min et al.); validasi **DecompScore** (apakah sub-klaim didukung oleh *kalimat aslinya*) dan **FActScore** (apakah sub-klaim didukung Wikipedia) memakai `Inst-LLAMA` (+ retrieval + NPM untuk FActScore). Tidak ada *length penalty* pada DecompScore.
- **Tiga kriteria kualitas dekomposisi (Figure 1, PDF pp. 1, 3-4)**:
  1. *Coverage*: seberapa lengkap informasi kalimat tercakup oleh sub-klaim (tidak menghilangkan klaim).
  2. *Coherence*: apakah setiap sub-klaim benar-benar didukung/di-entail oleh kalimat asli (tidak menambah informasi baru yang tidak diklaim teks asli).
  3. *Atomicity*: seberapa terpisah informasi di tiap sub-klaim (tanpa *incremental nesting* seperti contoh FActScore yang menumpuk sub-klaim tumpang tindih).

## Dataset / Domain / Sample Size

- **Domain**: Biografi tokoh berbahasa Inggris yang statis dari korpus FActScore Min et al. (2023).
- **Sampel**: 500 biografi x 12 `LM_SUBJ` = 6.000 dokumen (diperlakukan statis tanpa modifikasi untuk mengisolasi efek metode dekomposisi).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `DecompScore` (rata-rata jumlah sub-klaim per biografi yang didukung oleh kalimat aslinya; berkorelasi Pearson `r = 0,9978` dengan NLI RoBERTa-large entailment, Appendix C p. 18), `# Subclaims`, `% Subclaims Supported` (koherensi), dan `FActScore (%)` sebelum vs sesudah menyaring sub-klaim yang tidak koheren dengan kalimat asli.

## Key Findings (Author Statement Only)

- (PDF pp. 6-7, Fig. 2-3 & Tables 2-4): Pada korpus biografi yang **persis sama**, pilihan metode dekomposisi mengubah jumlah sub-klaim lebih dari dua kali lipat (`20,2` pada `D_WiCE` vs `43,5` pada `D_R-ND`) dan menggeser FActScore secara nyata (macro-average `24,1%` pada `D_PredPatt`, `33,0%` pada `D_R-ND` dan `D_WiCE`, `35,3%` pada `D_FActScore`; pada GPT-4 berkisar `35,6%` sampai `56,1%`).
- (PDF pp. 6-7): Metode `D_FActScore` dan `D_Chen` cenderung menghasilkan sub-klaim **inkremental/bersarang** (*incrementally add information*) sehingga tidak benar-benar atomik dan menyulitkan lokalisasi error. Selain itu, contoh *in-context* lebih menentukan hasil dekomposisi daripada redaksi instruksi.
- (PDF p. 7 & Tables 5-6): Menyaring keluar sub-klaim yang tidak didukung kalimat aslinya (koherensi) menaikkan FActScore pada 80 dari 84 kasus karena menghapus "halusinasi dekomposer" agar tidak salah diatribusikan ke model generator (rata-rata 4 sub-klaim/biografi dihapus dari `D_PredPatt`, 1,2 dari `D_R-ND`, 0,2 dari `D_WiCE`).
- (PDF pp. 7-9): **FActScore yang lebih tinggi tidak otomatis menandakan dekomposisi lebih baik** (`D_R-ND` meraih DecompScore tertinggi `42,3` tetapi FActScore lebih rendah `33,0%` dibanding `D_FS` `35,3%` karena pemecahan lebih tajam menyingkap error tersembunyi). Analisis kualitatif juga menunjukkan seluruh metode otomatis masih melewatkan sebagian sub-klaim manual.

## Explicit Limitations

Author statement:
- (PDF p. 9): Metrik berbasis dekomposisi hanya dapat mengevaluasi informasi yang **secara eksplisit diklaim** dalam teks, bukan informasi relevan yang sengaja/tidak sengaja dihilangkan (*omission*).
- (PDF p. 9): Terbatas pada domain biografi tokoh monolingual bahasa Inggris dan memakai validator LLM (`Inst-LLAMA`), tanpa validasi skala besar oleh anotator manusia lintas domain.
- (PDF p. 9, Ethics): **Menggunakan LLM untuk memecah klaim dapat memperkenalkan kesalahan faktual baru**; bahkan setelah penyaringan koherensi (*DecompScore filtering*), kesalahan dekomposisi tetap dapat tersisa.

Analytical observation:
- **Batas transfer ke email B2B pendek**: Dekomposisi ultra-atomik ala `D_R-ND` (misalnya memecah tanggal menjadi bulan, hari, tahun terpisah dan lokasi menjadi kota + provinsi terpisah seperti contoh manual Hitchcock di Table 8 p. 19) berisiko menimbulkan **over-fragmentation / ledakan klaim trivial** pada email B2B pendek dan menggelembungkan penyebut proporsi. Dalam email B2B, unit klaim harus menyeimbangkan atomisitas (memecah kalimat campuran tanpa *incremental nesting*) dengan keutuhan modifikator verifiabel (sejalan prinsip *molecular/verifiable claims* pada ID `35` & `44`).

## Relevance to Context Ablation Study

- **Bukti empiris wajibnya mengunci satu protokol dekomposisi & mengaudit koherensi dekomposisi**:
  - Karena FActScore bergeser signifikan akibat perubahan metode dekomposisi pada teks yang identik (`ev-wanner-01`, `ev-wanner-02`), NexLeads wajib **mengunci satu aturan dekomposisi tertulis yang seragam di seluruh kondisi `E0-E6`** (serta versi model/prompt jika LLM digunakan sebagai asisten awal) agar selisih antar kondisi bukan artefak dekomposisi.
  - Rekomendasi penyaringan koherensi terhadap kalimat asli (`ev-wanner-03`) dan peringatan bahwa LLM dekomposer dapat menciptakan error baru (`ev-wanner-04`) langsung mendasari langkah wajib **verifikasi kesetiaan dekomposisi (*decomposition coherence check*) oleh anotator manusia** sebelum tahap pemberian *verdict*, serta larangan *incremental subclaim duplication* (tidak mengulang klaim induk dan sub-klaimnya secara bertumpuk).
- **Keterkaitan dengan unit analisis yang sama untuk agreement**: Menunjukkan bahwa *inter-annotator agreement* atas *verdict* (`supported`/`contradicted`/`not found`) hanya bermakna apabila anotator menilai **himpunan unit klaim yang sama** setelah tahap dekomposisi dikonsolidasi/divalidasi.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-wanner-01` | `CLM-FAC-05` | 2 | Section 1 | "Since claim decomposition determines the number and scope of each evaluated subclaim, any analysis or resulting metric will be inherently tied to the decomposition method." | `author statement` |
| `ev-wanner-02` | `CLM-FAC-05` | 7 | Section 8.2 | "Even though all decomposition methods are run on the same set of static biographies, they differ in FACTScore and number of subclaims generated (averaged over LMSUBJ : Figure 2, per LMSUBJ : Table 4). This finding indicates that FACTScore is sensitive to the method of decomposition that is used." | `author statement` |
| `ev-wanner-03` | `CLM-FAC-05b` | 7 | Section 8.2 | "To ensure that decompositions have high coherence, we recommend that subclaims produced by a decomposition method that are not supported by the original claim be filtered out (giving full coherence by construction)." | `author statement` |
| `ev-wanner-04` | `CLM-FAC-05b` | 9 | Ethics Statement | "Using LLMs to decompose a claim into subclaims can introduce new factual errors. Despite attempts to remove such errors (for example, by filtering out subclaims that are not supported by the original claim according to DECOMPSCORE), errors can still persist." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
