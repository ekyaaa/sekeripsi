# Paper Analysis

## Research Problem & Objective

Penelitian halusinasi dan *faithfulness* di NLG sebelumnya tidak memiliki kerangka formal lintas tugas yang konsisten maupun instruksi anotasi manusia yang dapat direplikasi. Artikel ini memformalkan **Attributable to Identified Sources (AIS)** untuk mengukur secara ketat apakah informasi yang disampaikan teks keluaran model didukung secara akurat oleh sumber rujukan tertentu (`P`), sekaligus menguji kelayakan, reliabilitas, dan variasi desain protokol anotasi manusianya pada tiga tugas NLG.

## Methodology & Experimental Setup

- **Definisi formal AIS (Definitions 1-8, PDF pp. 6-11)**:
  - **Attribution**: penggunaan dokumen sumber secara akurat untuk mendukung teks yang dihasilkan, diuji melalui pertanyaan **"According to `P`, `E(c, s)`"** pada waktu interpretasi `t`, di mana `E(c, s)` adalah *explicature* (parafrasa proposisional mandiri dari kalimat `s` dalam konteks linguistik `c`).
  - **Pembedaan dari Factuality (PDF p. 5)**: AIS **sengaja menghindari klaim kebenaran absolut dunia nyata (*factuality*)**; AIS mengukur apakah sumber `P` mendukung pernyataan `s`, sedangkan kualitas/kepercayaan sumber (`source quality`) dan dimensi lain seperti *fluency* atau *relevance* dievaluasi secara terpisah.
  - **Batas jangkauan AIS (PDF pp. 11, 33)**: Hanya berlaku bagi proposisi deklaratif mandiri; **tidak berlaku untuk pertanyaan tanpa presuposisi maupun kalimat perintah/permintaan (*imperatives: commands and requests*)**.
- **Protokol anotasi manusia dua tahap (PDF pp. 13-17)**:
  - *Stage 1 (Interpretability)*: Anotator melihat teks output + konteks percakapan **tanpa melihat dokumen sumber `P`** untuk memastikan ambiguitas rujukan tidak "dimaafkan" secara tak sadar karena melihat sumber (p. 15).
  - *Stage 2 (AIS)*: Bila *interpretable*, sumber `P` ditampilkan; anotator menerapkan uji *"according to P"* (standar akurasi jurnalistik: jika sedikit saja detail melenceng, terpotong konteks pentingnya, atau tak didukung, maka **Not fully attributable**).
  - *Flag*: Menandai item rusak atau sumber yang terlalu samar/kurang konteks agar dipisahkan dari perhitungan skor.
  - *Pelatihan & kontrol mutu*: 5 anotator per item (dari 9 anotator penuh waktu); pilot 50-100 item dengan **justifikasi tertulis wajib** -> tinjauan pola error -> adjudikasi *edge cases* untuk memperbarui pedoman -> audit internal per *sprint* (Table 8).
- **Ablasi desain anotasi pada 200 ringkasan CNN/DM (Section 5.7, pp. 28-32)**: Membandingkan desain asli (2 tahap, biner, full-output) terhadap `A1` (tanpa tahap interpretability), `A2` (Likert 5 poin), dan `A3` (anotasi per kalimat).

## Dataset / Domain / Sample Size

- **Domain**: Tiga tugas NLG berbahasa Inggris (4 dataset, 200 sampel/model): Conversational QA (`QReCC`, `Wizard of Wikipedia`), Summarization (`CNN/DailyMail`), dan Table-to-Text (`ToTTo`).
- **Anotator**: 9 anotator terlatih penuh waktu (5 rating/item) + validasi konsensus pakar (2 co-author) pada 50 sampel QReCC dan 50 sampel CNN/DM.

## Evaluation Metrics & Statistical Methods

- **Metrik**: Persentase `Flag`, `Int` (interpretable), dan `AIS` (attributable di antara yang interpretable) berdasarkan konsensus mayoritas; IAA dengan **Krippendorff's alpha**, *Pairwise Agreement* (PA), dan F1 terhadap konsensus; uji perbedaan antar model (`p < 0,01`) dan uji McNemar pada ablasi desain (Table 15).

## Key Findings (Author Statement Only)

- (PDF pp. 18-21, Tables 3-7): Protokol AIS membedakan secara tajam model tanpa bukti (`T5-FT no Evidence`: AIS 21,8-25,2%) dari model dengan bukti (`87,2-87,9%`), serta model ekstraktif (`99,4%`) dari abstraktif (`87,2%`). Reliabilitas antar-anotator pada dimensi AIS mencapai **Krippendorff's alpha 0,69 (CNN/DM), 0,74 (ToTTo), 0,76 (QReCC), dan 0,79 (WoW)** dengan PA `0,88-0,92`.
- (PDF p. 23, Table 9): Waktu anotasi menurun drastis setelah pilot seiring internalisasi pedoman (mis. QA: 375 detik di pilot dengan justifikasi -> 73 detik di produksi).
- (PDF pp. 23-24, Table 7 & 10): Pakar cenderung lebih ketat (*critical*) dibanding *crowd annotator* pada kasus rujukan entitas samar (mis. nama belakang saja vs nama lengkap) atau bahasa samar.
- (PDF p. 27, Section 5.5.6 & Table A.19): AIS berhasil dipisahkan dari relevansi/kualitas lain; respons yang tidak relevan terhadap pertanyaan tetap dapat berlabel AIS bila seluruh informasinya didukung sumber.
- (PDF pp. 29-31, Section 5.7): Anotasi per kalimat (`A3`) menambah ~1 menit/item dan sedikit menaikkan kesulitan yang dirasakan, tetapi memberikan **granularitas lebih tajam** tanpa menurunkan kualitas; uji McNemar menunjukkan tidak ada perbedaan signifikan akurasi terhadap pakar lintas `A1`, `A2`, `A3` (`p >= 0,343`).

## Explicit Limitations

Author statement:
- (PDF pp. 16, 32-33): (1) Desain utama memakai penilaian biner pada **keseluruhan output** (satu span tak didukung membuat seluruh output tidak AIS) dan tidak membedakan sub-kelas jenis error (*contradiction* vs *missing evidence*); (2) tidak berlaku bagi pertanyaan tanpa presuposisi dan **kalimat perintah/permintaan (*imperatives*)**, serta masih terbuka untuk sistem hibrida yang mencampurkan tujuan informatif dan persuasif/menghibur; (3) membaca sumber panjang merupakan bottleneck utama dan metrik otomatis sederhana (n-gram/NLI) belum andal untuk teks abstraktif.

Analytical observation:
- **Batas transfer ke email B2B pendek**: Email penawaran B2B adalah **teks hibrida informatif-persuasif** yang mencampurkan klaim faktual (tentang prospek/produk/penjual), hipotesis kebutuhan berkualifikasi, dan CTA imperatif. Karena itu, AIS *full-output binary* tidak dapat dipakai mentah-mentah: satu klaim kecil tak didukung tidak boleh membuat keseluruhan email kehilangan lokalisasi error, dan kalimat perintah CTA murni harus dikeluarkan dari unit klaim faktual (tetapi presuposisi faktual yang terselip di dalam pertanyaan/CTA tetap harus diekstrak, sesuai catatan penulis pada p. 11!).

## Relevance to Context Ablation Study

- **Fondasi standar uji dukungan (*"According to source X, claim C"*) dan pemisahan dimensi**:
  - Uji *"According to `P`, `E(c, s)`"* pada waktu interpretasi `t` (`ev-rashkin-01`, `ev-rashkin-02`) menjadi acuan operasional langsung bagi kedua kerangka audit NexLeads: **"Menurut paket bukti penuh terverifikasi (per `retrieval_date`), apakah klaim ini didukung?"** (`verdict_full`) dan **"Menurut teks prompt kondisi `E0-E6` saja, apakah klaim ini didukung?"** (`verdict_prompt`).
  - Pemisahan tegas bahwa atribusi terlepas dari relevansi/kualitas (`ev-rashkin-05`) memperjelas mengapa pesan generik yang minim klaim (atau relevan rendah) tetap dapat memiliki proporsi atribusi tinggi sehingga audit klaim wajib dibaca berdampingan dengan skor `Relevance`/`Personalization` dari Bagian 7.
- **Justifikasi aturan CTA, pertanyaan retoris, dan presuposisi**: Pernyataan eksplisit bahwa AIS tidak berlaku untuk pertanyaan tanpa presuposisi atau *imperatives* (`ev-rashkin-04`, ditambah catatan presuposisi pada p. 11) secara langsung membenarkan aturan NexLeads: CTA imperatif murni bukan klaim faktual, **tetapi** klaim faktual yang tersirat (*presupposition*) di dalam CTA/pertanyaan tetap diekstrak dan diaudit!
- **Rujukan desain prosedur pelatihan & audit anotator manusia**: Pola pilot dengan justifikasi tertulis wajib -> tinjauan pola error -> penyelarasan *edge cases* -> audit berkala (`Section 4.2`), serta disiplin tidak memperlihatkan sumber saat menilai kejelasan/dekomposisi awal (`ev-rashkin-03`), langsung diadaptasi ke protokol validasi manusia pada Bagian 8 `methodology.md`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-rashkin-01` | `CLM-FAC-06` | 2 | Section 1 | "In this article, we develop a framework for the evaluation of attribution, by which we mean the accurate use of source documents to support generated text." | `author statement` |
| `ev-rashkin-02` | `CLM-FAC-06` | 5 | Section 2 | "First, we evaluate the quality of a system generated utterance with respect to given evidence source (a fundamentally different end goal); we utilize the notion of explicatures in defining attribution; finally, we avoid absolute judgments regarding “factuality” of utterances." | `author statement` |
| `ev-rashkin-03` | `CLM-FAC-06b` | 15 | Section 4.1.1 | "In our experiments we have found that not presenting the attributed source documents (P) at this stage is crucial for ensuring that evaluators are strict in their assessment of interpretability of the system output" | `author statement` |
| `ev-rashkin-04` | `CLM-FAC-06b` | 33 | Section 6 | "AIS is limited to propositions that can be judged with the “according to” framework. AIS is not applicable to questions (without presuppositions) or imperatives (commands and requests)." | `author statement` |
| `ev-rashkin-05` | `CLM-FAC-06c` | 27 | Section 5.5.6 | "In the resulting annotations, they would mark incoherent summaries or irrelevant conversational replies as AIS if they conveyed well supported information, appropriately disregarding other aspects of quality." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
