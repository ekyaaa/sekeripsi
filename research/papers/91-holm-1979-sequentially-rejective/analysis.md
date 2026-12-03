# Paper Analysis

## Research Problem & Objective

Merancang prosedur pengujian hipotesis ganda yang sederhana, bebas asumsi ketergantungan/distribusi bersama (seperti Bonferroni), namun memiliki daya uji (power) yang secara tegas lebih tinggi daripada prosedur Bonferroni klasik.

## Methodology & Experimental Setup

Konstruksi prosedur sequentially rejective berbasis ketidaksamaan Boole (Scheme 1), pembuktian matematis formal kontrol galat Tipe I untuk free combinations (Theorem 1), perluasan prosedur berbobot (Theorem 2), serta ilustrasi perbandingan daya uji terhadap Bonferroni klasik dan Dunnett.

## Dataset / Domain / Sample Size

Bukti teoretis dan contoh numerik parametrik (10 uji normal independen pada p. 67-68: peluang menolak 2 hipotesis sedang naik dari 0,439 menjadi 0,565; serta 9 perlakuan vs 1 kontrol pada p. 69).

## Evaluation Metrics & Statistical Methods

Multiple level of significance (FWER <= alpha untuk free combinations) dan peluang penolakan hipotesis salah (power).

## Key Findings (Author Statement Only)

- (PDF p. 2-4): Prosedur sequentially rejective Bonferroni (membandingkan p-value terurut R^(1) <= ... <= R^(n) dengan alpha/n, alpha/(n-1), ..., alpha/1 hingga non-penolakan pertama) menjamin FWER <= alpha untuk setiap kombinasi hipotesis nol yang benar (Theorem 1).
- (PDF p. 3, 5): Karena bertumpu pada ketidaksamaan Boole, prosedur ini berlaku fleksibel untuk model parametrik maupun non-parametrik apa pun tanpa restriksi jenis uji, dan memungkinkan peneliti hanya memasukkan himpunan hipotesis yang menarik secara a priori (seperti 6 kontras terencana vs satu kontrol).
- (PDF p. 4): Di luar kasus trivial, prosedur Holm memiliki peluang menolak hipotesis salah yang secara tegas lebih besar dibanding Bonferroni klasik sehingga semestinya menggantikan Bonferroni di seluruh penerapannya.
- (PDF p. 5): Keterbatasan penting yang ditegaskan Holm sendiri: prosedur sequentially rejective tidak dapat dipakai untuk mempersempit himpunan/interval kepercayaan simultan (simultaneous confidence sets) melampaui batas Bonferroni klasik.

## Explicit Limitations

Author statement:
- (PDF p. 4): Peningkatan daya uji dibanding Bonferroni relatif kecil bila seluruh hipotesis hampir benar (dekat H0), dan baru substansial bila sebagian hipotesis jelas salah.
- (PDF p. 5): Tidak dapat menghasilkan simultaneous confidence sets yang lebih sempit daripada Bonferroni klasik; untuk uji satu-sisi dengan implikasi logis diperlukan pemeriksaan tanda statistik uji.

Analytical observation:
- Makalah primer 1979 merumuskan aturan penolakan berurutan pada taraf alpha (Scheme 1) dan belum menuliskan notasi eksplisit adjusted p-values (q_i), yang kemudian diuraikan praktis oleh ID 87 (Aickin & Gensler, 1996); selain itu, lapisan OCR JSTOR 1979 memiliki cacat lokal sehingga verifikasi visual terhadap halaman cetak tetap wajib.

## Relevance to Context Ablation Study

Menutup secara penuh celah rujukan primer koreksi multiplisitas step-down Holm pada statistical-analysis.md Bagian 5: (1) memberikan bukti formal kontrol FWER <= alpha untuk family 6 kontras terencana E1 vs E0, E2..E6 (struktur banyak perlakuan vs satu kontrol/referensi E1 pada model CLMM) tanpa mengasumsikan independensi antarkontras; (2) bersama ID 87 (Aickin & Gensler, 1996) melengkapi aturan penolakan Scheme 1 sekaligus rumus Holm-adjusted p-value q_i; dan (3) mempertegas bahwa 95% CI tiap kontras dilaporkan sebagai nominal 95% CI (karena Holm tidak mempersempit simultaneous confidence sets melampaui Bonferroni).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-holm-01` | `CLM-STAT-12` | 2 | Abstract | "It is shown that the test has a prescribed level of significance protection against error of the first kind for any combination of true hypotheses." | `author statement` |
| `ev-holm-02` | `CLM-STAT-12b` | 3 | Section 1 | "Our test is based on the simple Boole inequality and can be applied to any parametric or non-parametric model, but yet it has good power properties." | `author statement` |
| `ev-holm-03` | `CLM-STAT-12c` | 4 | Section 2 | "Except in trivial non-interesting cases the sequentially rejective Bonferroni test has strictly larger probability of rejecting false hypotheses and thus it ought to replace the classical Bonferroni test at all instants where the latter usually is applied." | `author statement` |
| `ev-holm-04` | `CLM-STAT-12d` | 5 | Section 3 | "It should however be noted that the sequentially rejective Bonferroni test can not be used to construct smaller confidence sets than those constructed by the classical Bonferroni test." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
