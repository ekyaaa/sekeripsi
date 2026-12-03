# Paper Analysis

## Research Problem & Objective

Penelitian ini menguji apakah pengungkapan identitas pembuat pesan (*source disclosure*: pesan buatan AI vs manusia) mengubah evaluasi persepsi efektivitas pesan dan preferensi pemilihan pesan oleh audiens, serta apakah sikap negatif individu terhadap AI memoderasi efek pengungkapan sumber tersebut.

## Methodology & Experimental Setup

- **Stimuli (PDF pp. 3-4)**: 30 pesan pendek pencegahan vaping (15 tweet buatan manusia dan 15 pesan buatan LLM *Bloom 176B*).
- **Studi 1 (PDF pp. 3-5)**: Desain eksperimen acak 2 (Source Disclosure: disclosed vs undisclosed; *between-subjects*) x 2 (Message Source: AI vs Human; *within-subjects*) via Qualtrics. Pada kelompok perlakuan, label sumber jujur (`"AI-Generated Message:"` atau `"Human-Generated Tweet:"`) ditampilkan; pada kelompok kontrol, label disembunyikan. Urutan aktivitas rating vs ranking diacak untuk mengontrol *order effects*.
- **Studi 2 (PDF pp. 5-6)**: Desain serupa dengan tambahan moderator sikap negatif terhadap AI (subskala 8 item GAAIS skala 1-5; rerata 3,04, SD 0,80), *manipulation check*, dan penggantian tugas preferensi dari meranking seluruh 30 pesan menjadi memilih 5 pesan terbaik untuk menurunkan beban kognitif.

## Dataset / Domain / Sample Size

- **Domain**: Komunikasi kesehatan masyarakat (pesan singkat pencegahan vaping bergaya tweet berbahasa Inggris).
- **Sampel**:
  - Studi 1: N = 151 direkrut (pool mahasiswa + Prolific) -> N = 142 final (9 dikeluarkan karena tidak lengkap atau durasi <5 menit; usia 18-24 tahun; kontrol n = 72, perlakuan n = 70).
  - Studi 2: N = 216 direkrut (Prolific) -> N = 183 final (33 dikeluarkan karena tidak lengkap, durasi <5 menit, atau gagal *manipulation check*; rerata usia 33,83 tahun; kontrol n = 94, perlakuan n = 89).

## Evaluation Metrics & Statistical Methods

- **Konstruk utama (PDF pp. 3-4)**: Membedakan tegas *message perceptions* (kredibilitas dan keterpahaman pesan) dari *effects perception* (EP; sejauh mana pesan mendorong efikasi diri dan niat perilaku, diadaptasi dari skala UNC PME oleh Baig et al., 2019). Tiga dari empat item EP (skala Likert 1 sampai 5) dirata-rata menjadi skor komposit EP.
- **Preferensi**: Studi 1 memakai ranking penuh 1 sampai 30; Studi 2 memakai seleksi top-5 pesan.
- **Statistik**: Studi 1 menggunakan Mixed ANOVA (pada skor EP) dan Wilcoxon Rank Sum Test (pada selisih rerata ranking); Studi 2 menggunakan *mixed-effects linear regression* (random intercept peserta) dan *Poisson regression* untuk jumlah pesan AI yang dipilih.

## Key Findings (Author Statement Only)

- (PDF pp. 4-5, Table 1): Studi 1 menemukan interaksi signifikan antara pengungkapan sumber dan sumber pesan terhadap EP (`F(1,140) = 4,73`, `eta^2 = 0,0018`, `p = 0,031`), yang mengkualifikasi efek utama sumber pesan (`F(1,140) = 10,25`, `p = 0,0017`, di mana pesan AI awalnya dinilai lebih tinggi: undisclosed AI 4,31 vs Human 4,18; disclosed AI 4,23 vs Human 4,21). Namun uji-t terpisah per sumber pesan tidak signifikan (AI `t = 0,82`, `p = 0,41`; Human `t = -0,23`, `p = 0,82`).
- (PDF p. 5): H2 pada tugas ranking 30 pesan tidak didukung (`W = 2652,5`, `p > 0,05`); penulis menduga meranking seluruh 30 pesan menuntut beban kognitif terlalu besar.
- (PDF pp. 6-7, Table 3 & Table 6): Studi 2 menemukan interaksi tiga arah signifikan pada skor EP antara pengungkapan sumber, sumber pesan, dan sikap negatif terhadap AI (`b = -0,14`, `SE = 0,047`, `p = 0,0029`). Pada tugas pemilihan pesan (H4), interaksi regresi Poisson tidak signifikan (`p = 0,73`), tetapi perbandingan berpasangan pada tingkat sikap negatif moderat (mean = 3,04) menunjukkan peserta yang mengetahui sumber memilih lebih sedikit pesan AI (`z = -2,27`, `p = 0,023`).
- (PDF p. 8): Penulis menyoroti bahwa meskipun LLM mampu menghasilkan pesan persuasif, kecenderungan halusinasi tetap menjadi persoalan tak terpecahkan yang memengaruhi evaluasi kepercayaan dan reliabilitas sistem AI.

## Explicit Limitations

Author statement:
- (PDF pp. 8-9): Studi hanya menggunakan format pesan singkat bergaya tweet pada satu topik kesehatan (vaping), sehingga belum tentu berlaku pada format pesan lebih panjang (seperti selebaran/poster atau email panjang).
- (PDF p. 8): Efek pengungkapan sumber berukuran kecil dan memerlukan penelitian longitudinal seiring perubahan sikap publik terhadap konten AI.

Analytical observation:
- **Batas transfer krusial ke NexLeads (larangan overclaim blinding)**:
  1. Studi ini menguji **pengungkapan sumber AI vs manusia** pada tweet kesehatan dengan ukuran efek sangat kecil (`eta^2 = 0,0018`). Studi ini **tidak** menguji penyembunyian **label kondisi ablasi konteks (`E0-E6`)** ketika seluruh pesan sudah diketahui dihasilkan oleh AI.
  2. Oleh karena itu, ID `22` hanya menyediakan **analogi/bukti tidak langsung** bahwa paparan label asal/metadata pesan dapat memicu bias ekspektasi penilai (*label/source bias*), sehingga memotivasi penyembunyian label kondisi `E0-E6` (*blinding*) di NexLeads, **bukan** bukti langsung bahwa *blinding* menghilangkan seluruh bias kondisi.
- **Catatan inkonsistensi editorial minor**: Pada Studi 2 (PDF p. 6 bagian Data Analysis), tertulis *"selecting the best messages out of 3"* padahal bagian prosedur (PDF p. 5-6) menyatakan pemilihan 5 pesan terbaik dari 30 pesan.
- **Perlakuan data ordinal**: Rata-rata 3 item skala Likert 1-5 dianalisis dengan Mixed ANOVA / regresi linier metrik (aspek pemodelan ordinal dibahas khusus pada Batch 4).

## Relevance to Context Ablation Study

- **Justifikasi tidak langsung untuk *blinding* dan pengacakan urutan**: Menunjukkan bahwa mengetahui label sumber/metadata pesan dapat menggeser evaluasi penilai meskipun ukuran efeknya kecil dan dipengaruhi sikap awal penilai (`ev-lim-01`, `ev-lim-02`). Pada protokol evaluasi manusia NexLeads, seluruh label kondisi (`E0-E6`) dan konfigurasi konteks disembunyikan serta urutan presentasi diacak (dengan pengakuan jujur bahwa blinding mungkin tidak sempurna bila kekosongan detail pada `E0` terasa secara implisit).
- **Ergonomi instrumen evaluasi (rating vs ranking penuh)**: Temuan bahwa meranking 30 pesan sekaligus memicu beban kognitif tinggi (`ev-lim-04`) mendukung keputusan NexLeads menggunakan penilaian berjangkar per pesan alih-alih meminta praktisi meranking seluruh puluhan pesan sekaligus.
- **Pemisahan konstruk persepsi pesan vs dampak perilaku**: Pembedaan eksplisit *message perceptions* vs *effects perception* (`ev-lim-03`) memperkuat batas validitas konstruk di NexLeads: skor praktisi mengukur persepsi kualitas/relevansi pesan, bukan perilaku respons atau konversi aktual prospek.
- **Penguatan kebutuhan audit faktualitas**: Pernyataan bahwa pesan AI yang persuasif tetap rawan halusinasi (`ev-lim-05`) mendukung desain evaluasi ganda NexLeads (rubrik kualitas + audit klaim atomik).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-lim-01` | `CLM-DOM-02` | 4 | Section 2.4 | "We find that there was a significant interaction effect between source disclosure and the message source (F(1,140) = 4.73,η2 = .0018, p = .031)." | `author statement` |
| `ev-lim-02` | `CLM-DOM-02` | 6 | Section 3.3 | "For the EP ratings, we found that there was a significant three-way interaction of source disclosure, message source (AI vs. Human), and the extent of having a negative attitude toward AI (b = -.14, SE = .047, p = .0029; see Table 3)." | `author statement` |
| `ev-lim-03` | `CLM-DOM-02b` | 3 | Section 2.2.1 | "Message perceptions refer to the extent the messages seem credible and understandable, while effects perception refers to how the message promotes self-efficacy and behavioral intention." | `author statement` |
| `ev-lim-04` | `CLM-DOM-02b` | 5 | Section 2.5 | "This could have occurred for many reasons, one of which is that ranking all 30 messages may have required too much cognitive effort." | `author statement` |
| `ev-lim-05` | `CLM-DOM-02c` | 8 | Section 4.3 | "It is well known that although LLMs are capable of generating persuasive messages, they are prone to hallucinations (Kaddour et al., 2023; Zhang et al., 2023)." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
