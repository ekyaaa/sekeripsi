# Paper Analysis

## Research Problem & Objective

Penelitian ini mengkaji secara sistematis sensitivitas statistik, keandalan, interpretabilitas, dan biaya tenaga kerja dari lima metode evaluasi manusia (*human evaluation*) pada sistem percakapan terbuka, guna memberikan panduan berbasis bukti mengenai kapan evaluasi berpasangan (*pairwise*) atau penilaian skala absolut (*single-model Likert*) lebih tepat digunakan.

## Methodology & Experimental Setup

- **Model yang dibandingkan (PDF pp. 3-4)**: Empat varian model percakapan (`BB3B`, `BB3B-M0`, `BB90M`, `Reddit3B`) yang membentuk tiga kontras terisolasi:
  1. `Length` (`BB3B` vs `BB3B-M0`, beda panjang respons minimum),
  2. `Size` (`BB3B` vs `BB90M`, beda kualitas halus akibat ukuran parameter),
  3. `Fine-tuning` (`BB3B` vs `Reddit3B`, beda karakter percakapan).
- **Lima metode evaluasi (PDF pp. 2-4)**: `PW-Turn` (pilihan berpasangan per giliran + justifikasi teks bebas, urutan acak), `PW-Dialog` (Acute-Eval pada percakapan manusia-bot), `PW-Dialog self-chat`, `SM-Turn` (penilaian biner per giliran), dan `SM-Dialog` (skala **Likert 1 sampai 5** di akhir percakapan).
- **Kontrol bias & kualitas anotator (PDF p. 4, Appendix B pp. 13-14)**:
  - Tes *onboarding* wajib (4 pasangan uji jelas, maksimal 2 percobaan) sebelum mengerjakan tugas utama.
  - Pengecualian retroaktif seluruh anotasi dari pekerja yang gagal cek kualitas.
  - Pengumpulan data seluruh 4 model dijalankan secara simultan pada hari/jam kerja yang sama (Senin-Jumat 9AM-6PM EST) untuk mencegah pergeseran populasi pekerja antarhari (*pool drift*).
  - Pembatasan 1 percakapan per pekerja per pasangan model dan pengacakan urutan respons.

## Dataset / Domain / Sample Size

- **Domain**: Percakapan *open-domain chit-chat* berbahasa Inggris (berbasis dataset BlendedSkillTalk / Persona-Chat).
- **Anotator**: Pekerja *crowdworker* Amazon Mechanical Turk (AS); tidak memakai praktisi domain bisnis.

## Evaluation Metrics & Statistical Methods

- **Metrik evaluasi (PDF pp. 3-4)**: Tiga dimensi kualitas percakapan (`Preference`, `Humanness`, `Interestingness`) yang ditampilkan berdampingan pada antarmuka single-model.
- **Statistik**: Win rates berpasangan, uji signifikansi binomial / t-test pada skor Likert, serta analisis standar deviasi antar-chunk (Table 8) dan korelasi antar giliran (Appendix C.4).

## Key Findings (Author Statement Only)

- (PDF pp. 1, 7, Table 3): Tidak ada satu metode evaluasi manusia yang terbaik secara universal. `PW-Dialog` paling sensitif pada perbedaan `Length` (77-85% dibanding `SM-Dialog` 58-65%), `SM-Dialog` (skala Likert 1-5) mencapai sensitivitas tertinggi pada perbedaan kualitas halus `Size` (60-66% dibanding `PW-Dialog` 56-61% dan `PW-Turn` 49-55%), dan `PW-Turn` unggul pada `Fine-tuning` (85-93%).
- (PDF pp. 2, 13): Skala Likert (*single-model*) rentan terhadap *per-annotator bias*, pergeseran distribusi anotasi lintas waktu (*drift*), dan *sequential effects* (efek jangkar dari item pertama yang dilihat), tetapi jauh lebih efisien dibanding *pairwise* ketika membandingkan banyak kondisi/model karena rating kondisi baru dapat dibandingkan tanpa mengulang seluruh pasangan lama.
- (PDF p. 7): Perbandingan berpasangan berdampingan (*side-by-side*) membuat perbedaan panjang respons jauh lebih mencolok sehingga memperkuat **bias panjang (*length bias*)** jika penilai cenderung menyukai teks yang lebih panjang.
- (PDF p. 6): Penyajian beberapa pertanyaan metrik secara berdampingan (*side-by-side*) pada antarmuka single-model membantu penilai membedakan satu dimensi evaluasi dari dimensi lainnya.
- (PDF p. 14, Table 5 & p. 20, Table 8): Metode gabungan SM-Turn/SM-Dialog membutuhkan 4,39 jam kerja/model dibanding 5,73 jam/pasangan/metrik (`PW-Turn`) dan 6,03 jam/pasangan/metrik (`PW-Dialog`), tetapi SM-Dialog menunjukkan variabilitas antar-chunk lebih tinggi (SD 14-16% vs 6-9% pada PW-Dialog self-chat).
- (PDF p. 12, Appendix A): Meninjau literatur bahwa pakar terlatih (*trained experts*) cenderung memiliki tingkat kesepakatan (*agreement*) dan sensitivitas lebih tinggi dibanding *crowdworkers*, meskipun lebih sulit direkrut; di sisi lain, baik *crowdworkers* maupun pakar tetap belum tentu identik dengan pengguna organik target akhir.

## Explicit Limitations

Author statement:
- (PDF pp. 1-2, 8-9): Temuan terbatas pada percakapan *open-domain* berbasis *crowdworker*; penggabungan manfaat *pairwise* dan *single-model* masih menjadi masalah terbuka.
- (PDF p. 12): Baik *crowdworkers* maupun pakar terlatih tidak otomatis mewakili pengguna target organik yang sesungguhnya.

Analytical observation:
- **Batas transfer domain ke NexLeads**: Objek studi adalah dialog *chit-chat* multi-giliran dengan *crowdworkers* MTurk, bukan pesan tunggal (*single-shot*) email penawaran B2B yang dievaluasi oleh praktisi penjualan/BD. Karena itu, rekomendasi sensitivitas metode dari ID `29` diadaptasi secara prinsipil ke desain email B2B, bukan dipindahkan secara mekanis.
- **Perlakuan statistik data Likert**: Artikel ini masih mengandalkan uji parametrik (t-test) pada skor Likert tanpa pemodelan regresi ordinal campuran (CLMM), yang justru menjadi fokus perbaikan metodologis NexLeads (akan diverifikasi rinci pada Batch 4).

## Relevance to Context Ablation Study

- **Justifikasi terukur memilih rating ordinal 1-5 vs pairwise pada 7 kondisi (`E0-E6`)**:
  - Dengan 7 kondisi per prospek, perbandingan berpasangan penuh memerlukan `C(7,2) = 21` pasangan per prospek (3 kali lebih banyak dari 7 pesan *single-model*) dan tetap berisiko memperkuat **length bias** (`ev-smith-04`), padahal dalam ablasi konteks panjang pesan dapat berubah alami ketika blok konteks dihilangkan.
  - Penilaian absolut skala ordinal 1-5 berskala linier `O(K)`, dapat membedakan beberapa dimensi sekaligus dalam satu antarmuka (`ev-smith-06`), dan terbukti kompetitif pada perbedaan kualitas halus (`Size`, Table 3).
- **Daftar risiko evaluasi absolut yang wajib dimitigasi protokol NexLeads**:
  - ID `29` secara eksplisit memperingatkan kelemahan skala Likert: *per-annotator bias*, *drift* lintas waktu, *sequential/anchoring effects*, dan variabilitas antar-penilai (`ev-smith-02`, `ev-smith-03`). Protokol NexLeads memitigasinya lewat: (a) rubrik berjangkar 1-5 terdefinisi tajam + ronde kalibrasi, (b) pengacakan urutan pesan dan pembagian sesi untuk menekan *sequential effects* dan *drift*, (c) pengumpulan seluruh kondisi `E0-E6` dalam jendela waktu simultan, dan (d) pemodelan efek evaluator secara eksplisit dalam CLMM (`statistical-analysis.md`).
- **Pemilihan praktisi domain vs crowdworker & batas klaim**: Mendukung pelibatan praktisi B2B terlatih demi kesepakatan dan sensitivitas lebih tinggi (`ev-smith-05`), sembari menegaskan batasan jujur bahwa praktisi pengirim tetap bukan prospek penerima organik di lapangan.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-smith-01` | `CLM-DOM-03` | 1 | Abstract | "In this work we compare five different crowdworker-based human evaluation methods and find that different methods are best depending on the types of models compared, with no clear winner across the board." | `author statement` |
| `ev-smith-02` | `CLM-DOM-03b` | 2 | Section 2 | "Likert scoring suffers from weaknesses such as potential per-annotator bias (Kulikov et al., 2019) and drift in the distribution of errors over time (See et al., 2019), but is more efficient than pairwise comparisons in that new models’ ratings can be compared to those of older models without having to re-collect those older models’ ratings." | `author statement` |
| `ev-smith-03` | `CLM-DOM-03b` | 13 | Appendix A | "Another common difficulty is related to sequential effects (Stewart et al., 2005), where the annotator can be influenced by the first model they evaluate, causing difficulties in using an absolute scale." | `author statement` |
| `ev-smith-04` | `CLM-DOM-03b` | 7 | Section 4.3 | "viewing responses from both models side-by-side makes the length differences between them much more evident, especially when comparing two entire conversations as in PW-Dialog." | `author statement` |
| `ev-smith-05` | `CLM-DOM-03c` | 12 | Appendix A | "Compared to employing crowdworkers, while model comparison results can agree between the two types of annotators, there can be vastly different sensitivity and win rates (Welleck et al., 2020), with the experts having more agreement and higher resulting sensitivity." | `author statement` |
| `ev-smith-06` | `CLM-DOM-03c` | 6 | Section 4.2 | "We hypothesize that the juxtaposition of all three evaluation questions side-by-side in the UI of the SM-Turn and SM-Dialog crowdworker task (Figure 4) may aid workers in distinguishing among these three metrics and rating models differently on them." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
