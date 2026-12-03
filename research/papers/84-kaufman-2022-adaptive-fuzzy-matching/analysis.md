# Paper Analysis

## Research Problem & Objective

Menggabungkan entitas lintas dataset secara akurat ketika hanya tersedia satu bidang teks pengenal yang penuh salah ketik, singkatan, dan variasi tanda baca tanpa kolom pengenal sekunder lengkap.

## Methodology & Experimental Setup

Menghitung vektor fitur dari beragam metrik jarak string (Levenshtein, LCSTR, Jaro-Winkler, Jaccard, cosine), melatih random-forest meta-learner awal, lalu menjalankan iterasi human-in-the-loop di mana manusia mengoreksi pasangan kandidat teratas sehingga model belajar secara adaptif dari kasus sulit.

## Dataset / Domain / Sample Size

Tiga aplikasi: (1) pencocokan nama organisasi donor kampanye ke amicus curiae (AS), (2) >600.000 catatan pinjaman PPP dengan salah ketik nama kota terhadap ~30.000 kota, dan (3) pencocokan nama individu.

## Evaluation Metrics & Statistical Methods

Match precision per pita skor keyakinan (0,95-1,0; 0,90-0,95; dll.), AUROC, dan false-positive rate (FPR) berbasis validasi manusia.

## Key Findings (Author Statement Only)

- (PDF p. 2-3): Tidak ada satu metrik jarak string tunggal yang selalu unggul: Levenshtein gagal pada penghilangan kata tambahan ('JP Morgan' vs 'JP Morgan Chase'), Jaro-Winkler lemah pada typo awal, dan cosine lemah pada nama parsial.
- (PDF p. 4-5): Pada pencocokan nama organisasi, HITL AFSM mencapai presisi 88,0% pada keyakinan 0,95-1,0, mengungguli Jaccard (85,0% pada 0,95-1,0; turun ke 53,0% pada 0,9-0,95) dan Jaro-Winkler (76,3%).
- (PDF p. 3 fn. 2, p. 5): Algoritma fuzzy gagal ketika galat tidak tertangkap oleh metrik jarak string atau ketika banyak pasangan bukan-duplikat (true negatives) memiliki string yang sangat mirip (contoh: 'N. HOLLYWOOD' vs 'W HOLLYWOOD').

## Explicit Limitations

Author statement:
- (PDF p. 3 fn. 2): Performa buruk saat galat tidak terwakili metrik jarak string atau saat terdapat banyak true negatives berstring sangat mirip.
- (PDF p. 4-5): Bahkan pada pita keyakinan tertinggi (0,95-1,0) pada data organisasi, masih tersisa ~12% kesalahan (presisi 88,0%), sehingga tidak dapat menggantikan pemeriksaan manusia pada ambang kritis.

Analytical observation:
- Berfokus pada penggabungan satu kolom teks (tanpa atribut bisnis multi-kolom seperti domain web, alamat, atau sektor industri) pada domain ilmu politik/administrasi AS, sehingga di NexLeads berfungsi sebagai bukti komplementer bagi fuzzy candidate generation dan peninjauan manual ambang ragu.

## Relevance to Context Ablation Study

Melengkapi ID 83 (Gschwind et al., 2019) untuk Tahap 5 Entity Resolution (business-logic.md): membuktikan bahwa tidak cukup mengandalkan satu metrik string fuzzy saja, dan pasangan kandidat berstring sangat mirip namun berbeda entitas (true negatives seperti cabang/anak usaha atau nama perusahaan mirip) mewajibkan verifikasi lintas atribut (domain/lokasi/industri) dan tinjauan manusia pada kasus ambigu.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-kaufman-01` | `CLM-PIPE-12` | 3 | Section 2 | "we design and implement a human-in-the-loop (HITL) algorithm called Adaptive Fuzzy String Matching (AFSM) for combining string matching methods into a metalearner." | `author statement` |
| `ev-kaufman-02` | `CLM-PIPE-12b` | 3 | Section 2 (fn. 2) | "when common string errors cannot be identified by existing string-distance measures, and second, when there are many true negative matches that have very similar strings." | `author statement` |
| `ev-kaufman-03` | `CLM-PIPE-12c` | 6 | Section 4 | "By leveraging the complementary advantages of human coders and computer models, this method is robust to a diverse set of string errors and requires no additional training data in applying it to new domains." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
