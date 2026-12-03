# Paper Analysis

## Research Problem & Objective

Artikel ini menangani keterbatasan metode evaluasi untuk *personalized text generation*: metrik berbasis referensi leksikal (BLEU, ROUGE) bergantung pada referensi per pengguna yang mahal dan gagal membedakan aspek personalisasi dari kualitas bahasa umum atau relevansi topik, sedangkan evaluasi manusia mahal dan tidak mudah dipakai ulang lintas sistem. Tujuannya adalah mengusulkan **AuPEL**, kerangka evaluasi otomatis berbasis LLM tanpa referensi yang memisahkan penilaian ke dalam tiga dimensi (*quality*, *relevance*, dan *personalization*), serta memvalidasi akurasi, konsistensi, sensitivitas, dan validitas konstruknya.

## Methodology & Experimental Setup

- **Formulasi tugas generasi**: `X_hat_t = G(U_t, Q)` dengan `U_t` berupa contoh tulisan lampau milik pengguna `t` dan `Q` berupa konteks langsung (*immediate context*, seperti judul ulasan + deskripsi produk, judul posting Reddit, atau subjek email Avocado).
- **Operasionalisasi tiga dimensi oleh LLM Evaluator (PDF pp. 3-4)**:
  - `Quality`: memilih respons yang lebih fasih dan kohesif tanpa diberi `Q` atau `U_t`.
  - `Relevance`: memilih respons yang lebih relevan terhadap `Q` saja.
  - `Personalization`: diformulasikan sebagai **author attribution** (`AA(X, t)`), memilih respons yang lebih mungkin ditulis oleh penulis yang sama dengan contoh `U_t`.
- **Protokol evaluasi otomatis**: Pairwise A/B comparison memakai `PaLM 2-IT-L` (default) diulang 40 kali per pasangan (20 urutan A-B dan 20 urutan B-A untuk mitigasi *order bias*), dirangkum menjadi Win/Tie/Loss lalu dikonversi menjadi **Elo rating** (K=4, inisialisasi 1.000, median dari 1.000 bootstrap rounds).
- **Desain eksperimen konteks (Section 5.4, PDF pp. 7-8)**: Menggunakan **swap-context ablation** pada generator T5-XXL fine-tuned:
  1. *Personal Context Swapped*: mengganti `U_t` dengan riwayat tulisan pengguna lain `U_t'`.
  2. *Immediate Context Swapped*: mengganti `Q` (judul/awal teks) dengan `Q'` dari kasus uji lain.
  Catatan penting: ini adalah **swap-context** (substitusi acak lintas kasus/pengguna) untuk menguji validitas diskriminan metrik evaluator, **bukan** Leave-One-Context-Out removal atas blok konteks terstruktur untuk mengukur kontribusi marginal informasi bisnis.
- **Evaluasi manusia pembanding (PDF p. 5)**: Anotator manusia terlatih berbayar (bukan target pengguna asli) menilai 250 test cases per dataset untuk 3 pasangan (GOLD vs XXL, GOLD vs XL, XL vs XXL), masing-masing 2 penilaian per kasus (rata-rata 6 menit/kasus).

## Dataset / Domain / Sample Size

Enam dataset publik/semi-publik berbahasa Inggris dengan split berbasis pengguna (85% train / 5% val / 10% test tanpa tumpang tindih pengguna; minimal 10 dokumen per pengguna, batas atas 100 dokumen, panjang >300 karakter; PDF pp. 4, 11):
- **Amazon Reviews** (4 kategori terpisah: Book, Movie, Clothing, Home; test set ~15k-16k contoh, rata-rata 95-126 kata).
- **Reddit Comments** (2007-2015; test set 21.495 contoh, rata-rata 91 kata).
- **Avocado Research Email Collection** (email internal perusahaan IT dari 279+ akun; 16.886 train, 211 val, 856 test, rata-rata 111 kata).
Catatan: Evaluasi pada Section 5.1 dan 5.2 menyebut "all five datasets" pada teks narasi untuk perbandingan manusia/akurasi, sementara Tabel 1, 6, 8, 9, dan 10-15 mencakup 6 dataset (termasuk Avocado email).

## Evaluation Metrics & Statistical Methods

- **Accuracy (Agreement with Assumed Truth)**: Proporsi preferensi yang sejalan dengan asumsi peringkat `GOLD > T5-XXL > T5-XL` (95% CI, Fig. 1).
- **Consistency & Sensitivity**: 5.000 resampling acak pada ukuran sampel `N` dengan uji binomial (`p < 0,05`) atas rasio win-loss.
- **Generator-level**: Median Elo rating (1.000 bootstrap rounds, 95% CI pada Fig. 6) dan tabel Win/Loss/Tie head-to-head.
- **Kesepakatan anotator manusia**: Dilaporkan sebagai proporsi kesepakatan 0,65 (quality), 0,61 (relevance), dan 0,63 (personalization) (PDF p. 5; tidak dilaporkan koefisien chance-corrected seperti Krippendorff's alpha atau weighted kappa).

## Key Findings (Author Statement Only)

- (PDF p. 2, p. 6): AuPEL melampaui akurasi anotator manusia terlatih sebesar 13-22% terhadap *assumed truth* (`GOLD > XXL > XL`), dengan performa tertinggi pada dimensi personalisasi, diikuti relevansi dan kualitas; metrik berbasis referensi (BLEU, ROUGE) lebih rendah akurasinya dibanding manusia maupun AuPEL dan hanya menghasilkan skor tunggal.
- (PDF p. 6, Fig. 2): AuPEL mencapai konsistensi >90% mulai 75-100 kasus uji (vs manusia dan BLEU/ROUGE yang memerlukan hingga ~5x lebih banyak kasus); dimensi personalisasi menuntut jumlah kasus lebih besar daripada kualitas dan relevansi untuk konsistensi stabil.
- (PDF p. 7-8, Table 2): Skor Elo AuPEL mengurutkan ukuran model T5 secara monoton (`XXL > XL > Large > Base`) tanpa tumpang tindih 95% CI (Fig. 6), sementara BLEU, ROUGE-2, dan ROUGE-L keliru menempatkan T5-Large di bawah T5-Base.
- (PDF p. 8, Table 4 & p. 13, Tables 8-9): Pada swap-context ablation, menukar `U_t` menurunkan personalisasi (generator asli menang 68,3% agregat; 83,4% di Avocado email) sementara kualitas (53,6%) dan relevansi (56,2%) mendekati 50-50. Menukar `Q` menghancurkan relevansi (menang 96,4% agregat; 98,6% di Avocado email) dan turut menurunkan personalisasi (68,2% agregat; 70,6% di Avocado) karena judul/kalimat pembuka `Q` juga mengandung gaya tulis penulis.
- (PDF pp. 8-9, Fig. 3): Mengganti evaluator dari `PaLM 2-IT-L` ke model lebih kecil `PaLM 2-IT-S` menghasilkan hasil serupa untuk kualitas dan relevansi, tetapi menurunkan win rate tajam dan menaikkan tingkat seri (>30% ties) pada personalisasi.
- (PDF p. 11, p. 13, Table 7): Generator LLM zero-shot (`PaLM 2-S-IT`) menang 75,5% atas teks manusia (GOLD) pada dimensi kualitas, tetapi kalah jauh pada relevansi (28,3% win) dan personalisasi (8,6% win).

## Explicit Limitations

Author statement:
- (PDF p. 9): Keunggulan AuPEL atas penilai manusia tidak boleh ditafsirkan sebagai "superhuman performance of LLMs", karena penilai manusia bukanlah pengguna target (*target user*) dari tugas personalisasi tersebut.
- (PDF p. 9): Penilaian faktualitas umum seperti **hallucination checks** diakui penting tetapi secara eksplisit **bukan fokus** artikel ini.
- (PDF p. 9): Tiga dimensi (quality, relevance, personalization) tidak mencakup seluruh aspek kebaikan teks generatif.
- (PDF p. 8): Pada swap immediate context, judul atau kalimat pembuka `Q` juga membawa jejak gaya tulis penulis sehingga manipulasi `Q` turut menurunkan skor personalisasi (kontaminasi antar konteks).

Analytical observation:
- **Batas transfer konstruk ke B2B outreach (sangat krusial)**: AuPEL memodelkan personalisasi satu pihak sebagai *author attribution* (meniru gaya tulis pengguna `t` dari korpus lampau `U_t`). Pada pesan penawaran B2B (NexLeads), personalisasi adalah penyesuaian argumen dua pihak terhadap kebutuhan/sinyal *penerima* (perusahaan prospek dan kontak), bukan meniru gaya tulis penerima atau pengirim; oleh sebab itu prompt `AuPELPers` berbasis atribusi penulis tidak dapat dipindahkan langsung ke evaluasi outreach B2B.
- **Ketergantungan pada assumed truth (`GOLD > XXL > XL`)**: Dalam cold outreach B2B tidak ada satu teks `GOLD` unik dari penerima, dan Tabel 7 di makalah ini sendiri membuktikan LLM modern dapat melampaui teks manusia pada kualitas bahasa sehingga asumsi `GOLD > LLM` tidak berlaku universal.
- **Avocado Email bukan B2B sales outreach**: Dataset Avocado adalah email internal perusahaan yang memprediksi isi email berdasarkan subjek dan riwayat email pengirim, bukan penawaran komersial terstruktur dengan blok `Ca, Co, Ct, I, B`.
- **Risiko evaluator LLM**: Sensitivitas kuat terhadap kapasitas model evaluator (Section 5.5) memperkuat prinsip NexLeads bahwa LLM-as-a-judge hanya boleh menjadi pelengkap opsional dan tidak menggantikan evaluasi praktisi manusia.

## Relevance to Context Ablation Study

- **Pemisahan dimensi evaluasi**: Pemisahan formal antara `Quality`, `Relevance`, dan `Personalization` (serta bukti bahwa BLEU/ROUGE gagal memisahkan ketiganya) mendukung keputusan NexLeads menolak BLEU/ROUGE sebagai metrik utama dan memisahkan dimensi `Relevance`, `Personalization`, `Product-customer alignment`, dan `General message quality` dalam rubrik manusia.
- **Peringatan kebocoran antar blok konteks**: Bukti empiris Section 5.4 (PDF p. 8) bahwa `Q` (judul) membocorkan gaya penulis yang seharusnya milik `U_t` menjadi preseden langsung bagi kewajiban audit overlap/leakage lintas blok pada desain E0-E6 NexLeads.
- **Batas pembeda gap**: AuPEL bukan studi context ablation B2B (menggunakan swap-context satu pihak untuk validasi LLM judge, tanpa evaluasi praktisi B2B, dan secara eksplisit mengecualikan *hallucination checks*).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-wang-01` | `CLM-NEAR-02` | 1 | Abstract | "We present AuPEL, a novel evaluation method that distills three major semantic aspects of the generated text: personalization, quality and relevance, and automatically measures these aspects." | `author statement` |
| `ev-wang-02` | `CLM-NEAR-02b` | 3 | Section 3.3 | "Instead of enumerating these subjective aspects, we transform personalization evaluation into an author attribution problem, as it provides an objective measure of how likely a content was generated by a particular user." | `author statement` |
| `ev-wang-03` | `CLM-EVAL-01` | 6 | Section 5.1 | "In general, these reference-based metrics are less accurate than human raters in all three dimensions, which is consistent to the observations in prior work [8]. These metrics are also unable to distinguish the nuanced differences among quality, relevance, and personalization, as they can only produce a singular score." | `author statement` |
| `ev-wang-04` | `CLM-NEAR-02c` | 8 | Section 5.4 | "This is because the immediate contexts in our case are the titles or starting sentences of the reviews or emails, which also encodes the author’s writing styles. Swapping it with that of another author could also make the generated text less personalized." | `author statement` |
| `ev-wang-05` | `CLM-NEAR-02d` | 9 | Section 6 | "While AuPEL presents desirable advantages over human raters, it may not be taken as an evidence of “superhuman performance of LLMs.” This is because the human raters involved were not the target user of the personalization task" | `author statement` |
| `ev-wang-06` | `CLM-NEAR-02d` | 9 | Section 6 | "More generic factual assessments, such as hallucination checks, are critical issues of text generation but not the focus of this paper." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
