# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-4)**: Korpus multimodal emosi sebelumnya berukuran kecil, sedikit aktor, atau hanya memberi satu label gabungan audio-visual. Penulis membangun `CREMA-D` (*Crowd-sourced Emotional Multimodal Actors Dataset*) dengan `7.442` klip dari `91` aktor beragam demografi dan penilaian terpisah untuk audio-only, visual-only, dan audio-visual oleh `2.443` penilai, serta memisahkan secara eksplisit klip *matching*, *non-matching*, dan *ambiguous*.

## Methodology & Experimental Setup

- **Perekaman & korpus (Author statement, PDF p. 4-6)**: `91` aktor profesional (48 laki-laki, 43 perempuan, usia 20-74 tahun, rerata 36 tahun, beragam etnis: Caucasian, African American, Hispanic, Asian) dibimbing 2 sutradara teater (51 & 40 aktor) mengucapkan **12 kalimat pendek bermakna netral** pada 6 emosi (*happy, sad, anger, fear, disgust, neutral*). Kalimat pertama direkam dalam 3 tingkat intensitas (*low, medium, high*); 11 kalimat lainnya intensitas tidak ditentukan. Mikrofon *far-field* direksional, AAC `48 kHz` pada MP4 (catatan: distribusi WAV terbuka `AudioWAV` umum memakai `16 kHz`; paper tidak melaporkan distribusi durasi detik klip secara eksplisit).
- **Protokol anotasi (Author statement, PDF p. 6-11)**: `2.443` penilai *crowdsourced* (SSI, usia 18-89) menilai 3 modalitas terpisah (audio-only -> visual-only -> audio-visual) dengan label kategori + skala intensitas kontinu `0-100`. Lebih dari `95%` klip memiliki `>= 8` rating bersih (`>99.9%` memiliki `>= 6` rating). Konsensus ditentukan melalui *binomial majority* (`p < 0.05` melawan peluang acak 1/6), menghasilkan 3 subset: *matching* (persepsi grup = emosi target aktor), *non-matching*, dan *ambiguous*.

## Dataset / Domain / Sample Size

- **CREMA-D (acted American English sentences, PDF p. 1, 5-6)**: `7.442` klip (20 klip gagal diekstrak dari desain 7.462), `91` penutur unik (identitas aktor eksplisit di nama berkas sehingga sangat ideal untuk split *speaker-independent* dengan banyak klaster penutur!), `6` kelas kategori (`happy, sad, anger, fear, disgust, neutral`), serta label *intended* maupun *perceived* per modalitas (`audio-only`, `visual-only`, `audio-visual`).
- **Catatan variasi EmoBox vs korpus penuh**: Paper primer mencatat `7.442` klip & `91` aktor (lisensi repositori GitHub resmi `CheyneyComputerScience/CREMA-D` adalah ODbL v1.0, terpisah dari status `LOCAL_ONLY` manuskrip paper ini). Paper primer **tidak melaporkan statistik durasi per detik**, sehingga durasi fisik wajib diukur langsung pada Phase 5A (bukan diasumsikan).

## Evaluation Metrics & Statistical Methods

- Tidak ada eksperimen model SER otomatis pada paper primer ini; evaluasi berfokus pada psikometri manusia: recognition rate manusia, Krippendorff's alpha (`0.42` penuh, `0.79` subset `>=80%` sepakat), rater self-consistency (`~70%`), korelasi intensitas, dan uji signifikansi antar-modalitas ($p < 0.05$).

## Key Findings (Author Statement Only)

- (PDF p. 1): Tingkat pengenalan manusia terhadap emosi target aktor paling rendah pada **audio-only (`40.9%`)**, dibandingkan visual-only (`58.2%`) dan audio-visual (`63.6%`).
- (PDF p. 9): Korelasi rata-rata penilai terhadap referensi intensitas paling rendah pada audio-only (`0.62` vs `0.72` video-only & `0.75` AV), dan Krippendorff's alpha nominal keseluruhan adalah `0.42` (naik ke `0.79` pada subset jelas `>=80%` sepakat).
- (PDF p. 12): Pada modalitas audio-only, sebagian besar ekspresi dipersepsi berintensitas *mild* (`<15%` tergolong ekstrem), dan pengenalan meningkat `>25%` pada intensitas ekstrem dibanding *mild* (PDF p. 17).
- (PDF p. 13, 15-17): Penilai manusia menunjukkan **bias kuat ke kelas *neutral*** (di luar diagonal, *neutral* adalah kelas yang paling sering dipilih bagi kelima emosi lain); *sad* adalah emosi paling ambigu dan paling sering dipersepsi sebagai *neutral*; sedangkan *happy* sangat didominasi modalitas visual (`>70%` klip), sehingga hanya `318` klip yang dipersepsi *happy* dari audio-only dibanding `1.206` pada audio-visual!

## Explicit Limitations

Author statement:
- (PDF p. 5, 12-17): Emosi berlakon (*acted*) pada 12 kalimat netral yang sama (bukan dialog spontan); intensitas terstratifikasi hanya dikumpulkan untuk 1 dari 12 kalimat; pengenalan *audio-only* manusia sendiri rendah (`40.9%`) karena banyak ekspresi bersifat halus atau bergantung pada sinyal visual (*happy*, *disgust*, *fear*).

Analytical observation:
- **Tidak melaporkan statistik durasi maupun split benchmark standar**: Karena 12 kalimatnya pendek (*"It's eleven o'clock"*, *"The surface is slick"*), panjang klip rata-rata cenderung singkat (~2-2.5 s menurut `30` Stefanowska Table 2) dan wajib diaudit secara fisik pada Phase 5A untuk mengecek proporsi bag $N=1$ vs $N \ge 2$!
- **Perbedaan label *intended* vs *audio-only perceived***: Banyak studi SER (termasuk EmoBox) memakai label *intended* 6 kelas (atau 4 kelas), padahal pada audio-only hanya `40.9%` yang sesuai dengan persepsi manusia. Pilihan label (*intended* vs *audio-only majority*) dan pemetaan kelas (`6` kelas atau `4` kelas `A/H/S/N`) harus dicatat eksplisit.

## Critical Appraisal

`CREMA-D` adalah salah satu kandidat korpus terbuka paling berharga bagi riset kita karena **jumlah klaster penuturnya sangat besar (`91` aktor)** sehingga jauh lebih kuat secara statistik untuk validasi *speaker-independent* dan *clustered bootstrap* dibanding IEMOCAP (hanya 5 sesi / 10 aktor) atau Emo-DB (10 aktor). Namun, temuan paper primer membongkar dua risiko serius: (1) ambiguitas akustik tinggi pada *audio-only* (terutama *sad -> neutral* dan lemahnya sinyal audio untuk *happy*), serta (2) 12 kalimat pendek yang berisiko menghasilkan banyak bag berkapasitas 1 chunk jika jendela chunk dipasang `3.0 s`.

## Relevance to SER Segment Selection Study

Paper primer kunci (*G7*) untuk merancang protokol evaluasi pada `CREMA-D`: menjelaskan asal-usul 91 aktor, 6 kelas, perbedaan label *intended* vs *perceived*, bias *neutral* / ambiguitas *sadness*, serta urgensi mengaudit distribusi durasi fisik klip pada Phase 5A.

## Implications for Proposed Study

- **Kekuatan klaster penutur (`PROPOSED`)**: Dengan `91` penutur unik, `CREMA-D` sangat cocok untuk evaluasi *speaker-independent* dan inferensi statistik berklaster per penutur (mengatasi keterbatasan 5 sesi IEMOCAP yang disorot Batch F).
- **Wajib audit durasi fisik (`Phase 5A`)**: Karena 12 kalimat CREMA-D pendek, audit fisik di Phase 5A harus mengukur distribusi $N$ pada $w_c \in \{1.0, 1.5, 2.0, 3.0\}\text{ s}$ sebelum memutuskan kelayakan CREMA-D sebagai korpus utama vs komplementer.
- **Perjelas skema label**: Dokumentasikan secara transparan apakah evaluasi memakai label *intended* (6 atau 4 kelas) atau *audio-only perceived majority*, dan waspadai paparan hulu `CREMA-D` di `EmoBox -> Emotion2Vec+ Large`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-cao-39-01` | `CLM-SER-39-01` | 1 | Abstract | "7,442 clips of 91 actors with diverse ethnic backgrounds were rated by multiple raters in three modalities: audio, visual, and audio-visual. Categorical emotion labels and real-value intensity values for the perceived emotion were collected using crowd-sourcing from 2,443 raters. The human recognition of intended emotion for the audio-only, visual-only, and audio-visual data are 40.9%, 58.2% and 63.6% respectively." | `author statement` |
| `ev-cao-39-02` | `CLM-SER-39-02` | 5 | Section 2.1 | "There are 91 actors, 48 male and 43 female (51 actors worked with one director, 40 with the another). The actors were between the ages of 20 and 74 with a mean age of 36." | `author statement` |
| `ev-cao-39-03` | `CLM-SER-39-03` | 9 | Section 3.1 | "The average alpha reliability score for the full set is 0.42. When assessing the reliability only for the subset of data for which at least 80% of the annotators identified the same emotion, the average alpha reliability score is 0.79." | `author statement` |
| `ev-cao-39-04` | `CLM-SER-39-04` | 10 | Section 3.2 | "The resulting three subsets are matching, non-matching and ambiguous. The matching subset corresponds to group recognition and is typically treated as the gold-standard, however, there are a number of uses for clips where the intended emotion does not match the majority rating." | `author statement` |
| `ev-cao-39-05` | `CLM-SER-39-05` | 12 | Section 4.2 | "In contrast, for audio a large fraction of the acquired expressions are in fact perceived as mild, with less than 15% of the stimuli rated to be of extreme intensity." | `author statement` |
| `ev-cao-39-06` | `CLM-SER-39-06` | 15 | Section 5.2 | "There is a clear bias of the raters to select neutral. Apart from the intended emotions in the diagonal, neutral was the most often perceived emotion, in all of the five emotion classes." | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
