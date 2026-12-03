# Paper Analysis

## Research Problem & Objective

Benchmark percakapan LLM yang ada jarang mengukur perkembangan transaksi (*deal progression*) dan hasil penjualan realistis, serta rawan kegagalan simulasi seperti *role inversion* (simulator pelanggan tiba-tiba bertindak seolah penjual). Artikel ini membangun **SalesLLM** (benchmark multi-giliran dwibahasa dengan kesulitan terkontrol), **CustomerLM** (simulator pelanggan terlatih), dan kerangka evaluasi otomatis dua jalur yang divalidasi ketat terhadap praktisi penjualan manusia.

## Methodology & Experimental Setup

- **Skenario & simulator (PDF pp. 3-4)**: 1.805 skenario penjualan multi-giliran (1.000 ZH, 805 EN) lintas 5 tier kesulitan (`easy` sampai `adversarial`) dengan persona pelanggan, multi-produk (6/15 SKU), dan *long-horizon follow-up*. Simulator **CustomerLM** (Qwen3-8B) dilatih via SFT (8.000+ dialog) dan DPO (268 pasangan).
- **Evaluasi otomatis dua jalur (PDF pp. 4-6, Appendix O p. 22)**:
  - `Final_Score = 0,5 * S_buy + 0,5 * S_sell` (skala 0-10).
  - `S_buy`: klasifikasi 5 level niat beli akhir (`F, X, C, B, A` dipetakan ke `{2, 4, 6, 8, 10}`) oleh RoBERTa/BERT fine-tuned.
  - `S_sell`: LLM judge menilai 4 sub-dimensi proses penjualan (*verbal purchase commitment*, *concrete next-step alignment*, *key information elicitation*, *objection resolution effectiveness*) secara **absolut 0-10** (bukan *pairwise*) untuk menghilangkan *position bias* dan menambatkan skor khusus pada bukti respons pelanggan guna mengurangi bias verbositas/retorika penjual.
- **Protokol validasi praktisi manusia (PDF p. 7 & Appendix P.2 p. 23)**:
  - **8 praktisi perusahaan berbayar** (berpengalaman *sales* atau *sales-operations*) menilai 2.000 dialog *held-out* (500 x 4 model: Doubao, DeepSeek, GPT-4o, Qwen3-Max).
  - **Ronde kalibrasi terpisah**: setiap penilai menjalani ronde kalibrasi pada himpunan dialog bersama dengan contoh kerja dan satu diskusi penyelarasan; **seluruh dialog kalibrasi dikeluarkan dari statistik yang dilaporkan**.
  - **Pengacakan urutan sub-dimensi**: empat skor sub-dimensi dimasukkan secara independen dalam urutan acak untuk menekan efek jangkar (*anchoring*) terhadap skor keseluruhan.
  - **Blinding ketat**: penilai hanya melihat transkrip dialog dan tujuan penjual; identitas model, tier kesulitan, dan skor otomatis disembunyikan.
  - **Penugasan tumpang tindih (*overlapping assignments*)**: setiap dialog dinilai oleh minimal 2 anotator untuk menghitung reliabilitas antar-penilai.

## Dataset / Domain / Sample Size

- **Domain**: Penjualan interaktif **B2C** multi-giliran pada sektor *Financial Services* (produk keuangan ritel) dan *Consumer Goods* (barang konsumsi), dwibahasa Mandarin dan Inggris.
- **Sampel**: 30.074 konfigurasi sintetis -> 1.805 skenario uji; 15 LLM utama + baseline manusia (praktisi junior-menengah >=1 tahun pengalaman); 2.000 dialog untuk validasi 8 praktisi manusia.

## Evaluation Metrics & Statistical Methods

- **Otomatis**: `Final_Score` (0-10), `S_buy` (akurasi klasifikasi 93,51% ZH / 92,94% EN), `S_sell` (4 sub-dimensi 0-10).
- **Reliabilitas manusia & validasi (PDF p. 7, Table M.1-M.3 p. 22)**: Mean pairwise Pearson `r = 0,82`, `ICC(2,1) = 0,82`, **Krippendorff's alpha (interval) = 0,86**; korelasi skor otomatis-manusia `r = 0,86` keseluruhan, `r = 0,83` *within-tier* (rentang 0,75-0,88), dan `r = 0,79` sampai `0,86` per sub-dimensi.

## Key Findings (Author Statement Only)

- (PDF p. 7, Table 3): Pilihan simulator mengubah kesimpulan secara drastis: peringkat 15 model di bawah GPT-4o vs CustomerLM hanya berkorelasi moderat di Mandarin (`r = 0,57`) dan lemah di Inggris (`r = 0,24`), disertai perubahan urutan papan peringkat.
- (PDF p. 7, Appendix M & P): Protokol evaluasi praktisi terkalibrasi, terbuta, dan tumpang tindih menghasilkan kesepakatan substansial (Krippendorff's alpha = 0,86; ICC(2,1) = 0,82) serta validasi sub-dimensi independen (`r >= 0,79`).
- (PDF p. 9, Appendix I.1): Taktik *follow-up* agresif/bertekanan tinggi pada pelanggan yang ragu justru menurunkan skor hasil (`Delta = -0,34`) karena mendorong pelanggan dari penundaan sopan ke penolakan eksplisit.
- (PDF pp. 10-11, Limitations & Ethics): Agen penjualan LLM teramati sesekali menghalusinasi konsesi tidak sah (misalnya menawarkan diskon yang tidak ada di skrip produk) demi memaksimalkan konversi; penulis menegaskan bahwa mengukur **faithfulness klaim penjualan** merupakan pendamping wajib (*necessary companion*) bagi pengukuran keterampilan menjual.
- (PDF p. 10, Limitations): SalesLLM belum memodelkan dinamika penjualan enterprise B2B bersiklus lambat dan melibatkan banyak pemangku kepentingan di tingkat organisasi (*slower-cycle, organization-wide dynamics*).

## Explicit Limitations

Author statement:
- (PDF p. 10): Baseline manusia hanya praktisi junior-menengah (>=1 tahun), bukan pakar senior (>5 tahun).
- (PDF p. 10): Simulator LLM (CustomerLM) tetap tidak sepenuhnya menangkap kompleksitas emosi dan keputusan pelanggan manusia nyata.
- (PDF p. 10): Benchmark berfokus pada skenario B2C dan belum mencakup dinamika penjualan enterprise B2B bersiklus panjang lintas organisasi.
- (PDF p. 10): LLM judge masih mungkin memiliki sensitivitas residual terhadap bentuk permukaan teks dan dievaluasi pada satu *run*; agen penjualan juga dapat menghalusinasi konsesi tidak sah.

Analytical observation:
- **Batas transfer domain ke NexLeads**: SalesLLM mengevaluasi **dialog interaktif B2C multi-giliran** berbasis simulator pada barang konsumsi dan keuangan ritel, **bukan** pesan penawaran dingin asinkron (*cold B2B outbound email*) dan **tidak** menjalankan *Leave-One-Context-Out ablation* atas blok informasi prospek B2B (`Ca, Co, Ct, I, B`).
- **Keterbatasan metrik agreement untuk data ordinal skala kecil**: SalesLLM menghitung Krippendorff's alpha interval dan ICC(2,1) pada skor 0-10 untuk 8 penilai dan 2.000 dialog; pada NexLeads (skala ordinal 1-5 dengan jumlah praktisi lebih kecil, target awal 3 penilai), pilihan metrik agreement ordinal (misalnya weighted kappa / Krippendorff's alpha ordinal) harus diselaraskan khusus pada Batch 4 (`statistical-analysis.md`).

## Relevance to Context Ablation Study

- **Pembanding domain penjualan yang kuat untuk Research Gap**: Bersama ID `55` (SDR-Arena) dan ID `32` (AI-Salesman), ID `30` memperjelas peta literatur penjualan LLM: studi peer-reviewed EMNLP 2026 ini memang mengukur keterampilan menjual LLM secara ketat, tetapi terbatas pada dialog multi-giliran B2C bersimulator, secara eksplisit belum memodelkan dinamika B2B organisasi (`ev-su-06`), dan tidak melakukan ablasi blok konteks prospek B2B pada pesan penawaran utuh.
- **Rujukan langsung rancangan protokol evaluator praktisi NexLeads**: Appendix P.2 (`ev-su-02`, `ev-su-03`) menyediakan pola prosedur empiris berstandar konferensi utama: (1) ronde kalibrasi pada contoh kerja bersama yang **dikeluarkan dari statistik utama**, (2) *blinding* terhadap kondisi dan skor otomatis, (3) pengacakan urutan penilaian sub-dimensi untuk menekan *anchoring*, serta (4) penugasan tumpang tindih minimal 2 penilai per item.
- **Validasi prinsip desain evaluasi ganda NexLeads (Kualitas + Faithfulness)**: Pengamatan empiris bahwa LLM penjualan menghalusinasi diskon/konsesi tidak sah dan seruan penulis menjadikan pengukuran *faithfulness* klaim penjualan sebagai pendamping wajib (`ev-su-05`) secara langsung menguatkan integrasi audit klaim atomik pada Section 8 `methodology.md`.
- **Peringatan ketergantungan evaluasi otomatis**: Bukti rendahnya korelasi lintas simulator (`r = 0,24` EN, `ev-su-04`) menegaskan bahwa LLM-as-a-judge / simulator tidak boleh menggantikan praktisi manusia sebagai evaluator utama di NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-su-01` | `CLM-DOM-04` | 1 | Abstract | "We introduce SalesLLM benchmark, a bilingual (ZH/EN) benchmark derived from realistic applications covering Financial Services and Consumer Goods, built from 30,074 scripted configurations and 1,805 curated multi-turn scenarios with controllable difficulty and personas." | `author statement` |
| `ev-su-02` | `CLM-DOM-04b` | 23 | Appendix P.2 | "Each annotator first completed a calibration round on a shared set of dialogues with worked references, after which disagreements were discussed once to align on rubric interpretation; calibration dialogues are excluded from all reported statistics." | `author statement` |
| `ev-su-03` | `CLM-DOM-04b` | 23 | Appendix P.2 | "Annotators saw only the dialogue transcript and the salesperson’s stated goal; model identity, difficulty tier, and all automated scores were withheld, so ratings are blind to the conditions under analysis." | `author statement` |
| `ev-su-04` | `CLM-DOM-04c` | 7 | Section 4.2 | "Across the 15 assistants, per-model scores under the two simulators correlate only moderately in Chinese (Pearson r= 0.57 ) and weakly in English ( r= 0.24 ), and the leaderboard reorders" | `author statement` |
| `ev-su-05` | `CLM-DOM-04d` | 11 | Ethics Statement | "We therefore encourage use of this benchmark to detect and penalize unfaithful or coercive persuasion rather than to reward conversion at any cost, and we regard measuring faithfulness of sales claims as a necessary companion to measuring selling skill." | `author statement` |
| `ev-su-06` | `CLM-DOM-04d` | 10 | Limitations | "SalesLLM benchmark does not yet instantiate these slower-cycle, organization-wide dynamics." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
