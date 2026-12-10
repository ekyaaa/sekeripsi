# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-2)**: Perekaman emosi penuh di dunia nyata jarang terjadi, sulit dikendalikan secara akustik, dan bermasalah secara etis. Penulis merancang korpus ucapan emosional bahasa Jerman berlakon berkualitas studio (`Emo-DB`) di ruang anechoic dengan teks seragam agar fitur prosodik dan artikulasi dapat dianalisis secara bersih lintas penutur dan emosi.

## Methodology & Experimental Setup

- **Penutur & materi teks (Author statement, PDF p. 1-2)**: `10` aktor (5 perempuan, 5 laki-laki, diseleksi dari 40 pelamar oleh 3 ahli) mengucapkan `10` kalimat keseharian bahasa Jerman (5 satu frasa `a01, a02, a04, a05, a07` dan 5 dua frasa `b01, b02, b03, b09, b10`) dengan metode induksi emosi diri *Stanislavski*.
- **Perekaman (Author statement, PDF p. 2-3)**: Ruang *anechoic* TU Berlin, mikrofon Sennheiser MKH 40 P 48 (~30 cm) + *electro-glottogram*, direkam `48 kHz` dan **di-downsample ke `16 kHz`**. Total rekaman awal ~`800` utterance.
- **Penyaringan persepsi (Author statement, PDF p. 3)**: `20` pendengar menilai keterkenalan dan kealamian setiap rekaman (1 kali dengar, urutan acak). Utterance yang lolos kriteria **`>80%` keterkenalan dan `>60%` kealamian** dipertahankan untuk rilis final (catatan redaksi sumber p. 3: kalimat *"about 500 utterances out of 800 were left out"* adalah salah penerjemahan idiom Jerman *übrig geblieben* yang bermakna **tersisa/dipertahankan**, sesuai korpus rilis aktual **`535` berkas**!).

## Dataset / Domain / Sample Size

- **Emo-DB (acted studio German speech, PDF p. 1-4)**: `10` penutur (ID penutur eksplisit 2 digit di nama berkas -> mendukung 10-fold LOSO atau 5-fold speaker-independent), `7` kelas emosi (`neutral, anger, fear, joy/happiness, sadness, disgust, boredom`), `~500` (~`535` pada rilis resmi publik) utterance bersih ber-sample rate `16 kHz`, tersedia terbuka secara publik di internet (distribusi modern CC0 1.0; terpisah dari status `LOCAL_ONLY` PDF prosiding ISCA ini).
- **Catatan ketidaklengkapan paper**: Paper primer **tidak melaporkan distribusi durasi dalam detik** dan **tidak melaporkan jumlah eksak per kelas pasca-filter** (rincian eksak 535 berkas dan distribusi durasinya wajib diukur langsung pada Phase 5A!).

## Evaluation Metrics & Statistical Methods

- Tidak ada eksperimen klasifier SER otomatis pada paper primer ini; hanya uji persepsi manusia (20 pendengar, uji beda signifikan $p < 0.05$ antar kelas emosi).

## Key Findings (Author Statement Only)

- (PDF p. 3, Fig. 2): Tingkat pengenalan manusia tertinggi pada *anger* (`96.9%`), *neutral* (`88.2%`), *fear* (`87.3%`), *boredom* (`86.2%`), *happiness* (`83.7%`), *sadness* (`80.7%`), dan terendah *disgust* (`79.6%`).
- **Temuan teknis akustik yang sangat kritis (PDF p. 3, Section 6)**: Karena aktor berdiri dan bergerak di depan mikrofon gantung bebas, jarak mulut-mikrofon tidak konstan sehingga **analisis energi sinyal tidak andal (*unreliable*)**, ditambah teknisi **menyesuaikan gain/level perekaman** antara ucapan sangat keras (umumnya *anger*) dan ucapan sangat pelan (umumnya *sadness*) (`ev-burkhardt-45-04`)!

## Explicit Limitations

Author statement:
- (PDF p. 1, 3): Emosi bersifat berlakon (*acted*, bukan percakapan spontan); jarak mulut-mikrofon bervariasi dan level gain disesuaikan antar-emosi sehingga **energi sinyal tidak andal**; aktor memilih penekanan kata berbeda sehingga kontur F0 antar-kalimat bervariasi.

Analytical observation:
- **Ukuran korpus kecil (`535` berkas) & durasi pendek**: Hanya 10 penutur dan 10 kalimat pendek-menengah (umumnya 1.2-9 s, rata-rata ~2.8 s; wajib diverifikasi fisik pada Phase 5A), sehingga Emo-DB berisiko tinggi memiliki banyak bag $N=1$ pada jendela `3.0 s` dan hanya 10 klaster penutur.
- **Konfound langsung bagi baseline energi (`B3`) & fitur energi (`B5`)**: Peringatan eksplisit Burkhardt et al. (PDF p. 3) bahwa gain perekaman disesuaikan per emosi dan jarak mikrofon berubah menjadikan Emo-DB uji stres penting bagi keandalan baseline `B3` (*energy-based*) dan fitur energi pada selector ringan!
- **Peralihan domain & paparan hulu**: Bahasa Jerman (bukan Inggris/Indonesia) dan berstatus *acted* anechoic, serta termasuk dalam korpus `EmoBox` (`08` Ma 2024) yang menjadi sumber *fine-tuning* hulu `Emotion2Vec+ Large` (wajib ditandai `POTENTIAL_OVERLAP` pada audit lineage Phase 5A).

## Critical Appraisal

Telaah full-text paper primer Emo-DB mengungkap fakta penting yang jarang dicatat studi hilir: (1) Emo-DB bukan korpus spontan (mengoreksi kesalahan fatal `01` Zhao 2026 p. 19 yang menyebut Emo-DB *"German spontaneous databases"*!), dan (2) **energi sinyal pada Emo-DB terkonfound oleh gerakan aktor dan penyesuaian gain studio** (`ev-burkhardt-45-04`). Karena Emo-DB terbuka penuh, legal diunduh tanpa formulir terbatas, dan memiliki 10 ID penutur eksplisit, Emo-DB sangat tepat untuk audit fisik cepat di Phase 5A, tetapi tidak cukup kuat bila digunakan sendirian sebagai satu-satunya benchmark utama (ukurannya kecil `535` berkas dan rata-rata durasinya singkat).

## Relevance to SER Segment Selection Study

Paper primer penting (*G7/G5*): mengonfirmasi sifat *acted* anechoic `Emo-DB`, 7 kelas, 10 penutur, 16 kHz, sekaligus menghadirkan bukti primer tentang ketidakandalan fitur energi (`B3`) akibat perubahan jarak mikrofon dan penyesuaian *gain*.

## Implications for Proposed Study

- **Lakukan audit fisik Emo-DB pada Phase 5A (`PROPOSED`)**: Unduh rilis terbuka Emo-DB secara legal ke penyimpanan privat untuk mengukur langsung distribusi durasi, proporsi $N=1$, dan $K<N$ pada $w_c \in \{1.0, 1.5, 2.0, 3.0\}\text{ s}$.
- **Jadikan temuan energi p. 3 sebagai kontrol interpretasi `B3` vs `B5`**: Pada Emo-DB, jangan hanya mengandalkan fitur energi absolut; sertakan fitur spektral/prosodik ternormalisasi per utterance (MFCC, ZCR, F0) pada selector ringan `B5`.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-burkhardt-45-01` | `CLM-SER-45-01` | 1 | Abstract | "Ten actors (5 female and 5 male) simulated the emotions, producing 10 German utterances (5 short and 5 longer sentences) which could be used in everyday communication and are interpretable in all applied emotions." | `author statement` |
| `ev-burkhardt-45-02` | `CLM-SER-45-02` | 1 | Section 3 | "the same emotional labels were used, notably (German terms in brackets) neutral (neutral), anger (Ärger), fear (Angst), joy (Freude), sadness (Trauer), disgust (Ekel) and boredom (Langeweile)." | `author statement` |
| `ev-burkhardt-45-03` | `CLM-SER-45-03` | 2 | Section 6 | "Recordings were taken with a sampling frequency of 48 kHz and later downsampled to 16 kHz." | `author statement` |
| `ev-burkhardt-45-04` | `CLM-SER-45-04` | 3 | Section 6 | "Because the actors were not only standing but moving in front of the loose-hanging microphone, the distance between mouth and microphone was not constant and that is why the analysis of signal energy would be unreliable. Furthermore the recording level had to be adjusted between very loud speech (mostly anger) and very quiet speech (mostly sadness)." | `author statement` |
| `ev-burkhardt-45-05` | `CLM-SER-45-05` | 3 | Section 7 | "Utterances with a recognition rate better than 80% and naturalness better than 60% were chosen for further analysis." | `author statement` |

## Verification Status

`VERIFIED` (5/5 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
