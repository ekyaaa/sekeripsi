# Paper Analysis

## Research Problem & Objective

Penelitian ini mengangkat celah evaluasi pada personalisasi generatif dua pihak (*two-party generative personalization*), yaitu situasi ketika pengirim menyusun pesan untuk mendorong aksi penerima yang memiliki tujuan independen, berbeda dari benchmark personalisasi LLM satu pihak (*one-party*) seperti LaMP dan PersonaLens. Tujuannya adalah membangun kerangka evaluasi otomatis berskala besar dan dapat diulang (**SDR-Arena**) serta korpus publik (**SDR-Bench**) berbasis skenario penjualan enterprise B2B untuk mengukur kemampuan LLM dan agen *deep-research* merekonstruksi argumen penjualan (*pitch points*) yang secara historis menghasilkan respons atau transaksi berhasil hanya dari konteks pra-kejadian.

## Methodology & Experimental Setup

- **Formulasi tugas (back-testing historis)**: Setiap instance berupa tuple `(S, C, P, t)` (penjual, calon pelanggan, produk, timestamp historis). Agen menghasilkan himpunan 3 *pitch points* atomik (`O_hat`) dalam format JSON (Box 2, PDF p. 15) menggunakan pandangan web publik `W_t` yang dibatasi tanggal secara ketat via *Historical Internet Simulator* (Bright Data SERP API dengan `search_start_date`/`search_end_date`, PDF p. 5).
- **Model & konfigurasi (PDF pp. 5-6)**: 6 LLM (Claude Sonnet 4.6, GPT-4o, GPT-4o-mini, GPT-5.4, GPT-5.4-mini, Qwen2.5-72B) dalam mode `Direct` (tanpa web search) dan `+Search`, ditambah 2 agen *deep-research* berbasis Qwen2.5-72B (STORM dan ODR).
- **Jenis manipulasi konteks (penting dibedakan dari Leave-One-Context-Out)**:
  1. **Search vs Direct ablation** (PDF pp. 7-8): Menyalakan vs mematikan alat pencarian web pada model yang sama.
  2. **Add-one-in report injection** (PDF p. 8, Table 3): Menyuntikkan laporan riset terkurasi dari 50 pertanyaan pakar SDR ke Qwen-2.5-72B dan Claude Sonnet 4.6 secara aditif dalam 4 varian (`+ Customer`, `+ Seller`, `+ Product`, `+ All`) relatif terhadap baseline tanpa laporan (rata-rata 3 run). Ini adalah desain **add-one-in** berbasis 3 kategori besar, bukan Leave-One-Context-Out antar blok konteks B2B halus (`Ca, Co, Ct, I, B`) dengan `P` tetap.
- **Tugas diskriminatif pembanding (PDF p. 9)**: Forced-choice N=5 (1 email sukses vs 4 email gagal pada industri yang sama) untuk menguji apakah *plateau* hanya artefak pencocokan ke satu pemenang historis `V*`.
- **Probe kebocoran pre-training (PDF p. 8)**: Membagi SDR-Bench sebelum vs sesudah 2024 relatif terhadap cutoff GPT-4o.

## Dataset / Domain / Sample Size

- **Domain**: Penjualan enterprise B2B berbahasa Inggris.
- **SDR-Bench (publik, PDF pp. 6, 13)**: 50.000 *customer success stories* dari 3.500 perusahaan global (disaring dari ~12.080 perusahaan B2B dengan pendapatan >$1B, ~7M halaman web, ~400k kandidat URL) lintas 22 industri. Evaluasi dilakukan pada sampel terstratifikasi 4 industri besar (Technology, Manufacturing, Energy, IT) plus sampel acak industri lain (ukuran pasti sampel evaluasi WCS tidak disebutkan eksplisit sebagai angka bulat di teks utama; 95% bootstrap CI dihitung dengan 1.000 resamples pada Table 9).
- **Private Enterprise Dataset (PDF pp. 6, 13, Table 6)**:
  - Fortune-100 Technology company (>$10B revenue): 609.191 email mentah -> 90.809 email outreach dari 124 SDR (2023-2025) dengan 13.236 sukses (menghasilkan sales call), plus 5.435 transkrip sales call.
  - Mid-sized Healthcare company (<$1B revenue): 48.150 email mentah -> 24.506 email outreach dari 3 SDR dengan 354 sukses.
- **Validasi manusia & studi lapangan (PDF pp. 9-10, 14)**:
  - Validasi ekstraksi ground-truth: 3 anotator pada 30 success stories (152 poin: TP 138, FP 11, FN 3).
  - Validasi Coverage Judge: 3 anotator blinded pada 20 success stories x 5 agen = 100 respons.
  - Studi lapangan 1 (usability): 12 SDR profesional pada 200+ prospek aktif menggunakan Claude Sonnet 4.6.
  - Studi lapangan 2 (gold-standard overlap): SDR senior (>=10 tahun pengalaman) dari 5 perusahaan menyusun strategi referensi independen untuk 30 produk x 5 prospek.

## Evaluation Metrics & Statistical Methods

- **Ekstraksi ground-truth nuggets (`V*`)**: GPT-4o mengekstrak triad `Product/Service -> Specific Pain Point -> Value Proposition/Mechanism` disertai kutipan bukti dari artefak historis (validasi manusia: Precision 0,92, Recall 0,97, F1 0,95; PDF p. 14).
- **Weighted Coverage Score (WCS)**: LLM Coverage Judge menilai cakupan tiap nugget `pp_i` pada skala 0-5, lalu dinormalisasi `WCS = (sum s_i / 5N) * 100%` (PDF p. 5).
- **Statistik**: Bootstrap 95% CI (1.000 resamples, Table 9), Spearman rank correlation (judge vs manusia; diskriminasi vs WCS), Pearson r (WCS vs overlap strategi pakar SDR), dan akurasi forced-choice N=5. Tidak menggunakan pemodelan ordinal campuran (CLMM) maupun audit klaim atomik faithfulness pada teks output yang dihasilkan.

## Key Findings (Author Statement Only)

- (PDF p. 7, Table 1 & Table 2): Claude Sonnet 4.6 mencapai WCS tertinggi 55,8% pada SDR-Bench (25,0% perbaikan relatif atas peringkat kedua GPT-5.4-mini di 44,63%), 60,89% pada email Healthcare, 61,33% pada email Tech, dan 42,85% pada transkrip call; namun semua keluarga model termasuk agen deep-research STORM (42,51%) dan ODR (33,53%) tetap tertahan pada *personalization plateau* (~50% cakupan).
- (PDF p. 8): Menghapus web search hanya mengubah WCS kurang dari 1 poin pada GPT-5.4 (44,32 -> 43,95), GPT-5.4-mini (44,63 -> 44,10), dan Qwen-2.5-72B (36,84 -> 35,67), bahkan menaikkan GPT-4o (35,42 -> 38,15); hanya Claude yang turun tajam tanpa search (-17,96 poin di Healthcare, -7,07 di Tech, 55,80 -> 49,88 di SDR-Bench).
- (PDF p. 8): Probe memorisasi pre- vs post-2024 menunjukkan selisih WCS sangat kecil (STORM 0,42 vs 0,43; GPT-4o 0,36 vs 0,36).
- (PDF p. 8, Table 3): Laporan riset terkurasi pakar menaikkan WCS pada Qwen Direct/Search (`+5,3` / `+3,3`) dan Claude Direct/Search (`+7,0` / `+6,6`). Namun laporan **+ Customer saja** justru datar atau negatif di 3 dari 4 konfigurasi (`-2,5`, `-3,6`, `+0,9`, `-2,4`), sedangkan `+ Seller` (`+5,2`, `+1,8`, `+5,9`, `+1,1`) dan `+ Product` (`+5,5`, `+2,8`, `+5,7`, `+1,7`) mendorong hampir seluruh peningkatan, dan `+ All` memberi kenaikan paling konsisten.
- (PDF p. 9, Table 4): Pada tugas diskriminatif N=5 (tebakan acak 20%), Claude Sonnet 4.6 hanya mencapai 45,8%, GPT-5.4 40,5%, STORM 36,2%, ODR 32,2%; peringkat berkorelasi kuat dengan WCS (Spearman rho = 0,97 pada email, p < 0,001; rho = 0,84 pada story, p ~ 0,01).
- (PDF p. 10): LLM Coverage Judge berkorelasi Spearman rho = 0,7435 (p < 0,0001) dengan 3 anotator manusia, mempertahankan urutan model, dan lebih konservatif. Di studi lapangan, hanya 48,2% pitch point dari Claude Sonnet 4.6 memenuhi kriteria pemahaman pain point dan siap pakai tanpa penulisan ulang; korelasi WCS dengan strategi emas SDR senior mencapai Pearson r = 0,816.
- (PDF pp. 6-7, 13-14, Fig. 3): Analisis 34.000 email enterprise menemukan 10 strategi personalisasi SDR, dengan tiga terbanyak: Industry (25,2%), Lead persona (16,4%), dan Lead activity (13,7%), diikuti Relationship (13,4%), Firmographics (13,1%), None (6,1%), Event (5,6%), Technology (5,5%), Geography (0,7%), dan Buying-group activity (0,2%).

## Explicit Limitations

Author statement:
- (PDF p. 5): WCS bersifat *lower bound* karena hanya memberi kredit pada argumen yang cocok dengan satu pemenang historis `V*` dan tidak dapat mengamati hasil kontrafaktual dari strategi alternatif yang tidak terkirim.
- (PDF p. 10): Bukti hanya berasal dari outreach penjualan berbahasa Inggris pada kumpulan perusahaan enterprise terbatas sehingga belum tentu tergeneralisasi ke bahasa lain atau konteks non-enterprise.
- (PDF p. 10): Ekstraksi ground-truth dan penilaian cakupan masih bergantung pada LLM judge sehingga residual bias model dapat tersisa meski sudah divalidasi terhadap manusia.
- (PDF p. 10): WCS hanya mengukur cakupan konten argumen berdasarkan ELM dan secara sengaja tidak menangkap penyampaian stilistik (*stylistic delivery*) maupun kualitas percakapan multi-turn.

Analytical observation:
- **Status publikasi**: Masih preprint arXiv v2 (6 Oct 2026), belum terverifikasi peer-review jurnal/konferensi.
- **Tidak ada audit faithfulness/halusinasi klaim output**: WCS adalah metrik *recall* terhadap nugget historis; metrik ini tidak secara langsung mendekomposisi seluruh klaim faktual pada pesan keluaran model untuk mengukur tingkat klaim kontradiktif atau tidak didukung (*not found* / *unfaithful*) terhadap konteks prompt.
- **Unit output bukan pesan outreach utuh**: Agen hanya diminta mengeluarkan 3 *pitch points* JSON (Box 2), bukan pesan penawaran lengkap yang siap dikirim.
- **Manipulasi konteks masih kasar dan aditif**: Eksperimen Table 3 hanya menguji 3 paket laporan besar (Customer, Seller, Product) secara add-one-in, tanpa memisahkan kontribusi marginal blok prospek/strategi secara halus (Campaign, Company, Contact, ICP, Buying Signals) dan tanpa desain Leave-One-Context-Out.

## Relevance to Context Ablation Study

- **Pembanding terdekat (risiko tumpang tindih novelty tertinggi di Batch 1)**: Artikel ini secara langsung menguji personalisasi generatif LLM pada domain B2B sales dan bahkan menjalankan ablasi pencarian web serta injeksi laporan konteks. Oleh karena itu, NexLeads **tidak boleh** mengklaim sebagai studi pertama tentang personalisasi LLM atau pengaruh konteks di penjualan B2B.
- **Pembeda berbasis bukti yang sah**: NexLeads berbeda pada empat dimensi konkret: (1) objek evaluasi berupa **pesan penawaran B2B utuh**, bukan 3 pitch points JSON; (2) desain **Leave-One-Context-Out** terkontrol atas 5 blok operasional halus (`Ca, Co, Ct, I, B`) dengan `P` tetap pada *frozen snapshot* terverifikasi, bukan add-one-in 3 laporan kasar (`Customer/Seller/Product`); (3) evaluasi primer menggunakan **blinded repeated-measures practitioner human evaluation** berskala ordinal (diusulkan CLMM) lintas dimensi kualitas pesan, bukan LLM-judged historical nugget recall (WCS); dan (4) **audit klaim atomik ganda** (*factual support* vs *faithfulness*) pada teks keluaran.
- **Implikasi langsung bagi desain NexLeads (pendukung dan kontra-bukti)**:
  - Temuan Table 3 bahwa `+ Customer` sendirian datar/negatif sampai `+ Product` dan `+ Seller` disertakan **mendukung** keputusan rancangan NexLeads untuk mempertahankan blok `P` (Product) dan identitas pengirim minimum sebagai elemen tetap di seluruh kondisi `E0-E6`.
  - Sekaligus, temuan bahwa informasi pelanggan yang tidak terarah dapat membuat model sekadar mengulang profil prospek menjadi **peringatan/kontra-bukti** bahwa penambahan konteks (misalnya `E1`) tidak otomatis mengungguli konfigurasi terablasi; analisis harus terbuka terhadap efek nol maupun negatif.
  - Taksonomi 10 strategi SDR pada Fig. 3 / Appendix A.2.2 memvalidasi secara empiris bahwa dimensi `Co` (Industry, Firmographics, Technology, Geography), `Ct` (Lead persona), dan `B` (Event, Lead activity, Buying-group activity) nyata dipakai praktisi B2B, sembari menegaskan bahwa `Ca` (Campaign) dan `I` (ICP) adalah blok operasional spesifik rancangan NexLeads yang belum diuji terpisah dalam ID `55`.
  - Mekanisme pembatasan waktu *Historical Internet Simulator* memperkuat urgensi kontrol *frozen snapshot* dan pencegahan *temporal/outcome leakage* di NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-srivastava-01` | `CLM-NEAR-01` | 1 | Abstract | "We introduce SDR-Arena, a framework for benchmarking two-party generative personalization at scale, and SDR-Bench, a public corpus of 50,000 customer success stories across 22 industries and 3500 enterprises." | `author statement` |
| `ev-srivastava-02` | `CLM-NEAR-01` | 1 | Abstract | "An ablation shows the cause is retrieval, not reasoning: models improve substantially given the facts a human researcher would gather, but rarely find them through web search alone." | `author statement` |
| `ev-srivastava-03` | `CLM-NEAR-01b` | 4 | Section 2.2 | "A pitch point, as introduced in Section 1, is an atomic argument that links a product capability to a specific need or pain point of the prospect through a concrete value proposition" | `author statement` |
| `ev-srivastava-04` | `CLM-CTX-06` | 5 | Section 2.4 | "Restricting results to time t ensures that an agent’s pitch points uses only context available to a human researcher at the time of the original interaction, and never on the not-yet-published record of the deal’s success." | `author statement` |
| `ev-srivastava-05` | `CLM-TAX-01` | 6 | Section 3 | "The three most common strategies were: (i) industry-based personalization, tailoring content to sector-specific trends and pain points; (ii) persona-based personalization, adapting the value proposition to the recipient’s organizational role; and (iii) activity-based personalization, leveraging behavioral signals such as webinar attendance or prior engagement." | `author statement` |
| `ev-srivastava-06` | `CLM-CTX-05` | 8 | Section 4.2 | "Reports about the seller and the product account for almost the entire improvement, whereas the customer-only report is flat-to-negative in three of four configurations (Table 3), despite customer research being the part of the task that most resembles classical personalization." | `author statement` |
| `ev-srivastava-07` | `CLM-NEAR-01c` | 10 | Section 5 (Limitations) | "Finally, the WCS measures argument-content coverage grounded in the ELM and deliberately does not capture stylistic delivery or multi-turn conversational quality." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
