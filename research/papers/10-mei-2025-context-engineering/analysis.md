# Paper Analysis

## Research Problem & Objective

Penelitian tentang cara menyediakan, memproses, dan mengelola informasi kontekstual bagi LLM berkembang pesat namun terfragmentasi di berbagai sub-bidang (prompt engineering, RAG, memory systems, tool use, dan multi-agent systems). Survei ini bertujuan memperkenalkan dan memformalkan disiplin **Context Engineering** melalui taksonomi terpadu yang memisahkan *Foundational Components* dari *System Implementations*, sekaligus mengidentifikasi celah evaluasi dan arah riset masa depan.

## Methodology & Experimental Setup

Ini merupakan **survei literatur sistematis naratif** (bukan eksperimen empiris primer) yang mensintesis lebih dari 1.400 artikel riset (terdaftar pada PDF pp. 59-166) ke dalam formulasi matematis dan taksonomi dua tingkat:
- **Formalisasi konteks (Section 3.1, PDF pp. 8-9)**: Konteks `C` bukan string statis tunggal, melainkan himpunan komponen informasi terstruktur yang dirakit melalui fungsi orkestrasi `C = A(c_1, c_2, ..., c_n)` dengan `A = Concat o (Format_1, ..., Format_n)`, terdiri atas 6 jenis komponen sistemik: `c_instr` (instruksi/aturan sistem), `c_know` (pengetahuan eksternal terstruktur/RAG), `c_tools` (definisi alat), `c_mem` (memori interaksi sebelumnya), `c_state` (keadaan dinamis pengguna/dunia/agen), dan `c_query` (permintaan langsung).
- **Optimasi konteks (Eq. 3-6, PDF p. 9)**: Dirumuskan sebagai pencarian fungsi pembentuk konteks `F = {A, Retrieve, Select, ...}` untuk memaksimalkan ekspektasi kualitas keluaran di bawah batas panjang `|C| <= L_max`, termasuk prinsip *information-theoretic optimality* `max I(Y*; c_know | c_query)` agar konteks yang dipilih maksimal informatif, bukan sekadar mirip secara semantik.
- **Prinsip penyusunan & kendala konteks yang diidentifikasi**:
  - *Dynamic Context Assembly* (Section 4.1.3, PDF pp. 15-16): memisahkan pemformatan berbasis templat, seleksi berbasis prioritas, serta verbalization/representasi data terstruktur.
  - *Fundamental Constraints* (Section 4.3.1, PDF pp. 23-24): kompleksitas atensi `O(n^2)`, fenomena **lost-in-the-middle** (bias posisi informasi di tengah konteks panjang), sifat **stateless** bawaan LLM antar sesi, *context window overflow*, dan *context collapse*.
  - *Component-Level vs System-Level Evaluation* (Section 6.1, PDF pp. 45-47): menekankan bahwa interaksi antar komponen dapat menimbulkan sinergi maupun interferensi, dan menciptakan masalah atribusi kegagalan (*attribution challenges*, Section 6.3.1, PDF p. 49).

## Dataset / Domain / Sample Size

- **Korpus survei**: >1.400 makalah ilmiah di bidang NLP, IR, agen LLM, RAG, sistem memori, dan evaluasi sistem AI (bukan studi empiris dengan sampel data primer).
- **Cakupan domain (pemeriksaan langsung PDF pp. 1-58)**: Domain aplikasi yang disorot mencakup QA, kode/rekayasa perangkat lunak, navigasi web (WebArena, Mind2Web), asisten umum (GAIA), riset ilmiah (Deep Research Bench), kesehatan, hukum, pendidikan, dan manajemen proses bisnis. Pencarian full-text pada seluruh 58 halaman teks utama memastikan **0 kemunculan** istilah `B2B`, `sales`, `outreach`, `ablation`, maupun `leave-one` sebagai benchmark atau protokol eksperimen.

## Evaluation Metrics & Statistical Methods

Tidak menjalankan analisis statistik primer. Pada Section 6 (PDF pp. 45-50), survei menelaah keterbatasan metrik statis (BLEU, ROUGE, perplexity) yang dinilai tidak memadai untuk menangkap perilaku sistem berbasis konteks yang kompleks, serta mencatat kebutuhan evaluasi multi-aspek (*correctness*, *relevance*, *clarity*, *robustness*) dan validasi independen di luar self-validation LLM semata.

## Key Findings (Author Statement Only)

- (PDF pp. 8-10, Section 3.1 & Table 1): Context Engineering membedakan dirinya dari prompt engineering klasik dengan memandang konteks sebagai rakitan modular `C = A(c_1, ..., c_n)` yang mencakup seleksi, pemformatan, orkestrasi, dan optimasi terhadap keterbatasan arsitektur LLM.
- (PDF p. 11, Section 3.2.1): Di luar biaya komputasi, LLM mengalami masalah reliabilitas serius berupa halusinasi, ketidaksetiaan terhadap konteks input (*unfaithfulness to input context*), dan sensitivitas terhadap variasi input.
- (PDF p. 24, Section 4.3.1): Bukti empiris menunjukkan bias posisi *lost-in-the-middle* (kinerja lebih baik bila informasi relevan berada di awal atau akhir input) serta sifat stateless bawaan LLM dan risiko *context collapse*.
- (PDF p. 49, Section 6.3.1): Metrik statis (BLEU, ROUGE, perplexity) gagal menilai sistem berbasis konteks yang kompleks, dan interdependensi antar komponen menimbulkan *attribution challenges* dalam mengisolasi sumber kegagalan.
- (PDF p. 51, Section 7.1.1 & 7.1.2): Pendekatan saat ini belum memiliki metode berprinsip untuk menentukan komposisi konteks optimal dan kuantifikasi redundansi informasi; selain itu terdapat kesenjangan fundamental antara kemampuan pemahaman konteks dan keterbatasan generasi teks panjang (*comprehension-generation gap*).

## Explicit Limitations

Author statement:
- (PDF p. 51): Context Engineering saat ini beroperasi tanpa landasan teoretis terpadu dan tanpa metode berprinsip untuk menentukan komposisi konteks optimal maupun mengukur redundansi dan interaksi antar komponen.
- (PDF p. 49): Interdependensi multi-komponen membuat isolasi kegagalan dan atribusi akar masalah menjadi sulit secara metodologis.

Analytical observation:
- **Status publikasi & sifat sumber sekunder**: Artikel ini adalah preprint arXiv v2 (Juli 2025) berupa survei tingkat tinggi; angka-angka empiris yang dikutip di dalam survei berasal dari sumber sekunder (makalah lain) sehingga tidak boleh disitasi sebagai hasil eksperimen primer Mei et al. (2025).
- **Taksonomi sistemik bukan taksonomi domain B2B**: Enam komponen `c_instr, c_know, c_tools, c_mem, c_state, c_query` merupakan taksonomi arsitektur sistem LLM secara umum, bukan dasar langsung bahwa enam blok kerja NexLeads (`P, Ca, Co, Ct, I, B`) adalah taksonomi baku literatur.
- **Tidak membahas ablasi konteks B2B**: Survei tidak menyediakan protokol *context ablation* (Leave-One-Context-Out) untuk pesan penawaran B2B maupun metrik evaluasi praktisi penjualan.

## Relevance to Context Ablation Study

- **Kerangka teoretis penyusunan konteks modular (adaptasi, bukan salinan baku)**: Formalisasi `C = A(c_1, ..., c_n)` menyediakan kerangka konseptual untuk memandang prompt NexLeads sebagai rakitan komponen terkontrol: instruksi tugas dan blok `P` berperan analog dengan `c_instr` / pengetahuan produk tetap, sementara `Ca, Co, Ct, I, B` merupakan sub-blok pengetahuan eksternal dan keadaan prospek (`c_know` / `c_state`) yang diadaptasi khusus untuk domain B2B (status adaptasi: `PROPOSED`, bukan taksonomi baku dari Mei et al.).
- **Justifikasi langsung bagi kontrol eksperimen NexLeads**:
  - Temuan *lost-in-the-middle* (PDF p. 24) mendasari keharusan mengunci **urutan blok** tetap lintas kondisi `E0-E6` dan menyadari potensi interaksi posisi bila panjang prompt berubah akibat penghilangan blok.
  - Sifat stateless bawaan dan sensitivitas variasi input (PDF pp. 11, 24) mendasari isolasi **sesi generasi independen** dan pembekuan templat prompt.
  - Masalah *unfaithfulness to input context* (PDF p. 11) mendasari dimasukkannya audit **faithfulness** di samping **factual support**.
  - Celah *optimal context composition*, *information redundancy quantification*, dan *attribution challenges* (PDF pp. 49, 51) mendukung relevansi pendekatan *component-level ablation* yang terisolasi pada NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-mei-01` | `CLM-CTX-02` | 8 | Section 3.1 | "Context Engineering re-conceptualizes the context C as a dynamically structured set of informational components, c1, c2, . . . , cn. These components are sourced, filtered, and formatted by a set of functions, and finally orchestrated by a high-level assembly function, A:" | `author statement` |
| `ev-mei-02` | `CLM-CTX-02b` | 11 | Section 3.2.1 | "Beyond computational constraints, LLMs demonstrate concerning reliability issues including frequent hallucinations, unfaithfulness to input context, problematic sensitivity to input variations, and responses that appear syntactically correct while lacking semantic depth or coherence" | `author statement` |
| `ev-mei-03` | `CLM-CTX-02c` | 24 | Section 4.3.1 | "Empirical evidence reveals the “lost-in-the-middle” phenomenon, where LLMs struggle to access information positioned in middle sections of long contexts, performing significantly better when relevant information appears at the beginning or end of inputs" | `author statement` |
| `ev-mei-04` | `CLM-CTX-02d` | 49 | Section 6.3.1 | "The inherent complexity and interdependencies of multi-component systems create attribution challenges where isolating failures and identifying root causes becomes computationally and methodologically intractable." | `author statement` |
| `ev-mei-05` | `CLM-CTX-02d` | 51 | Section 7.1.1 | "Current approaches lack principled methods for determining optimal context composition, leading to suboptimal resource utilization and performance degradation." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
