# Paper Analysis

## Research Problem & Objective

Benchmark faktualitas sebelumnya (TruthfulQA, FActScore, LongFact) bersifat statis, rentan kontaminasi data, berfokus pada domain sempit seperti biografi, dan memakai penilaian biner yang memaksa klaim ambigu menjadi `Supported` atau `Unsupported`. Artikel ini merancang pipeline **VERIFY** (berbasis verifiabilitas + label 3 kelas termasuk `Undecidable`) dan benchmark dinamis **FactBench** dari percakapan pengguna nyata (*in-the-wild*) untuk mengukur faktualitas LLM secara lebih realistis.

## Methodology & Experimental Setup

- **Definisi konstruk (PDF pp. 1, 4-5, 18)**:
  - **Factuality**: konsistensi keluaran LLM terhadap fakta dunia nyata (*consistency with real-world facts*), dibedakan secara eksplisit dalam prompt A.14.2 (p. 17) dari **Faithfulness** (*stay consistent and truthful to the provided source in the user prompt*).
  - **Verifiability**: pernyataan dapat diverifikasi bila memberi informasi cukup untuk menuntun pencarian bukti, dibagi atas *context-independent* (objektif langsung) dan *context-dependent* (butuh konteks tambahan).
- **Pipeline VERIFY (backbone `Llama3-70B-Instruct`, PDF pp. 4-5)**:
  1. *Unit Extraction & Labeling*: Memecah respons menjadi unit konten berkategori (`Fact`, `Claim`, `Instruction`, `Data Format`, `Meta Statement`, `Question`, `Other`); hanya `Fact` dan `Claim` diteruskan.
  2. *Unit Decontextualization*: Merevisi minimal pronomina/rujukan samar agar unit berdiri sendiri (*molecular units*) tanpa menambah informasi baru.
  3. *Interactive Query Generation & Retrieval*: 5 iterasi pemurnian kueri Google Search via SerperAPI.
  4. *CoT Final Judgment*: Mengklasifikasikan unit sebagai `Supported`, `Unsupported`, atau `Undecidable` secara ketat berbasis bukti (menolak mengandalkan memori parametrik model bila bukti eksternal nihil).
- **Rumus metrik (PDF p. 5 Eq. 1 & p. 14 Eq. 2-3)**:
  - *Hallucination Score*: `H(R) = (|US| + alpha * |UD|) / sqrt(|V|)`, dengan `alpha = 0,5` dan penyebut `sqrt(|V|)` yang tumbuh sublinier agar kesalahan tetap terdeteksi pada respons panjang.
  - *Factual Precision* (diadopsi dari Min et al., 2023): `f(R_M) = (1 / |U|) * sum_{u in U} I[u is supported by K]`, diagregasi *macro-average* antar respons yang tidak menolak menjawab: `F(M) = E_{p in P}[f(M_p | M_p responds)]`. Penulis **secara eksplisit menolak menghitung factual recall berbasis ambang `K`** (p. 14).

## Dataset / Domain / Sample Size

- **Domain**: Interaksi pengguna-LLM dunia nyata (*in-the-wild*) berbahasa Inggris dari LMSYS-Chat-1M (294.333 prompt unik -> 382 klaster -> 1.000 prompt lintas 150 topik: 532 Hard, 332 Moderate, 136 Easy).
- **Validasi manusia (PDF pp. 8-9, 13)**:
  - Evaluasi alignment: 40 prompt x 4 model = 160 respons -> 4.467 unit, masing-masing dinilai independen oleh 2 dari 3 anotator manusia (Google Search).
  - Audit `Undecidable`: 570 unit dari 100 respons dinilai 2 anotator (agreement 85,5%).
  - Audit recall ekstraksi: 48 respons dinilai 3 anotator manusia secara menyeluruh (A.5).

## Evaluation Metrics & Statistical Methods

- **Metrik**: `Factual Precision` (FP), `Hallucination Score` (HS), `Accuracy`, `Balanced Accuracy`, `Pearson r`, `Spearman rho`, `Cohen's Kappa`, dan `Refusal Rate` (dengan klasifikasi jenis penolakan oleh GPT-4-Turbo).
- **Reliabilitas manusia (PDF p. 8)**: Kesepakatan *Independence* 82,6% (Cohen's Kappa = `0,53`), kesepakatan *Factuality* (`Factual` vs `Other`) 85,9% (Cohen's Kappa = `0,57`).

## Key Findings (Author Statement Only)

- (PDF pp. 6-7, Table 1 & 2): Presisi faktual seluruh 7 LLM turun konsisten dari tier Easy ke Hard (mis. GPT-4o: 91,63% -> 80,72% -> 75,65%).
- (PDF pp. 7, 16, Figure 3 & Appendix A.13): Model lebih besar (`Llama3.1-405B`) tidak selalu lebih faktual dibanding `70B` (68,59% vs 70,07% pada Hard) karena lebih sering memakai kata sifat subjektif (`"solid"`, `"exclusive"`, `"well-known"`; 9,4% vs 7,5% unit subjektif) yang diklasifikasikan VERIFY sebagai `Undecidable`.
- (PDF p. 8, Figure 4 & Table 3): VERIFY unggul +15,7% pada *balanced accuracy* dan mencapai korelasi tertinggi dengan manusia (`Pearson 0,97` untuk Factual, `0,73` untuk Other; dibanding FActScore `0,90 / 0,29`, SAFE `0,95 / 0,60`, FactCheck-GPT `0,97 / 0,66`) karena tidak bergantung pada pengetahuan parametrik ketika bukti absen.
- (PDF p. 9, Table 4): Audit manual 570 unit `Undecidable` menemukan **57,0% sebenarnya faktual dan 43,0% tidak faktual** (dasar penetapan `alpha = 0,5`).
- (PDF p. 9, Figure 5): Gemini1.5-Pro menolak hampir 10% prompt Hard, dengan 25% penolakan bersifat tidak valid (*over-refusal*), menunjukkan perlunya melaporkan *refusal* bersamaan dengan presisi faktual.
- (PDF p. 13, Table 6): Recall ekstraksi unit VERIFY terhadap ekstraksi menyeluruh 3 manusia mencapai rata-rata **78,4%** (artinya ~21,6% informasi faktual masih terlewat oleh ekstraktor otomatis tunggal!).

## Explicit Limitations

Author statement:
- (PDF pp. 9-10): Pipeline memakai satu LLM tunggal (`Llama3-70B-Instruct`) untuk dekomposisi dan anotasi sehingga rentan bias model tunggal; tidak mengukur *factual recall* pada kueri terbuka; serta belum memverifikasi hubungan logis antarklaim (*response-wide coherence*).

Analytical observation:
- **Reliabilitas manusia moderat & kehilangan recall ekstraksi**: Cohen's Kappa anotator manusia pada unit in-the-wild baru mencapai `0,53` (independence) dan `0,57` (factuality), dan ekstraktor otomatis masih melewatkan ~21,6% informasi faktual (recall 78,4%). Ini mengonfirmasi bahwa otomatisasi ekstraksi/verifikasi tidak boleh diasumsikan sempurna tanpa validasi manusia.
- **Batas transfer ke NexLeads**: FactBench memakai pencarian web dinamis (Google Search via SerperAPI) untuk percakapan terbuka umum, sedangkan NexLeads menggunakan **korpus bukti beku terverifikasi (*frozen snapshot*)** tanpa akses web baru saat audit untuk mencegah *temporal leakage* dan perbedaan akses web antar kondisi `E0-E6`.

## Relevance to Context Ablation Study

- **Justifikasi label 3 kelas & aturan `not found != false`**: Bukti empiris Tabel 4 bahwa 57% unit `Undecidable` ternyata benar di dunia nyata (`ev-bayat-04`) dan pendekatan berbasis bukti ketat VERIFY (`ev-bayat-03`) secara langsung mengokohkan prinsip NexLeads bahwa: (1) klaim tanpa bukti pada rujukan diberi label `not found` (tidak jatuh ke memori parametrik model), dan (2) `not found` **tidak otomatis berarti salah di dunia nyata**.
- **Pemilahan klaim dapat diverifikasi vs non-klaim & bahaya kata sifat subjektif**: Taksonomi unit VERIFY (`Fact`/`Claim` vs `Instruction`/`Disclaimer`/`Question`, `ev-bayat-02`) serta temuan bahwa kata sifat marketing subjektif (`"solid"`, `"exclusive"`, `"well-known"`) memicu ledakan `Undecidable` (A.13) sangat relevan untuk menyusun aturan batas opini/klaim promosi pada email B2B di Section 8 `methodology.md`.
- **Argumen menolak metrik recall berbasis ambang jumlah unit tetap (`K`)**: Penegasan pada Appendix A.9 (`ev-bayat-05`) bahwa jumlah unit bukan indikator kualitas yang andal mendukung keputusan NexLeads melaporkan metrik audit klaim secara terurai berdampingan dengan `Relevance`/`Personalization` alih-alih menggabungkannya ke satu skor `F1@K` yang bias terhadap pesan panjang.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-bayat-01` | `CLM-FAC-02` | 1 | Abstract | "VERIFY considers the verifiability of LM-generated content and categorizes content units as Supported, Unsupported, or Undecidable based on Web-retrieved evidence." | `author statement` |
| `ev-bayat-02` | `CLM-FAC-02` | 5 | Section 4.2 | "Units such as Disclaimer and Question are typically non-verifiable, as they reflect conversation context rather than factual content. Therefore, only units labeled Fact or Claim are passed to the next step." | `author statement` |
| `ev-bayat-03` | `CLM-FAC-02b` | 8 | Section 7.3.2 | "In contrast, VERIFY adopts a stricter, evidence-grounded approach, labeling such cases as Undecidable. While this conservative approach may reduce overall accuracy, it enhances reliability." | `author statement` |
| `ev-bayat-04` | `CLM-FAC-02b` | 9 | Section 7.5 | "Across all models, 57% of Undecidable units were found to be factual and 43% not factual, with individual models showing similar patterns as shown in Table 4. Based on this finding, we set α = 0.5." | `author statement` |
| `ev-bayat-05` | `CLM-FAC-02c` | 14 | Appendix A.9 | "Moreover, the number of units is not a reliable quality indicator, as the content may still lack relevance or usefulness." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
