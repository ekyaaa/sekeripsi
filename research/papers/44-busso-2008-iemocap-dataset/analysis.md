# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1-5)**: Korpus emosi sebelumnya didominasi kalimat tunggal berlakon tanpa konteks dialog, sedikit penutur, dan hanya satu modalitas. Penulis membangun `IEMOCAP` sebagai korpus multimodal diadik (~12 jam) dengan 10 aktor dalam skenario bernaskah dan improvisasi untuk memicu emosi lebih autentik dalam konteks percakapan.

## Methodology & Experimental Setup

- **Struktur sesi & penutur (Author statement, PDF p. 2, 7-10)**: `10` aktor (5 perempuan, 5 laki-laki: 7 aktor profesional + 3 mahasiswa tingkat akhir drama USC) direkam berpasangan dalam **5 sesi diadik** (~6 jam/sesi). Setiap sesi mencakup 3 naskah drama (*scripted*) dan 8 skenario improvisasi hipotetis (*spontaneous*, Table I). Audio direkam simultan dengan dua mikrofon shotgun Schoeps CMIT 5U pada `48 kHz` (distribusi rilis SER standar umumnya di-downsample ke `16 kHz`).
- **Segmentasi & anotasi (Author statement, PDF p. 11-19)**:
  - Dialog disegmentasi manual per giliran bicara (*dialog turn*) menghasilkan **`10.039` turns** (`5.255` scripted, `4.784` spontaneous) dengan **durasi rata-rata `4.5 s`** (`4.6 s` scripted, `4.3 s` spontaneous) dan `11.4` kata/turn.
  - **Asumsi label tunggal per turn (PDF p. 13-14)**: Penilai mengevaluasi giliran bicara secara **berurutan sambil menonton video** (*in-context audio-visual*), dengan asumsi penyederhanaan bahwa tidak ada transisi emosi di dalam satu giliran bicara, meskipun penilai diizinkan memilih lebih dari satu label untuk emosi campuran.
  - **Anotasi kategorikal**: 3 dari 6 penilai menilai setiap utterance pada 9 kategori + *other* (*anger, sadness, happiness, disgust, fear, surprise, frustration, excited, neutral*). Mayoritas unik tercapai pada **`74.6%`** turns (`66.9%` scripted, `83.1%` spontaneous).
  - **Asal-usul penggabungan *happy + excited* (PDF p. 16)**: Penulis sendiri melakukan analisis ulang dengan menggabungkan *happiness* dan *excited* (karena dekat di ruang activation-valence) serta mengelompokkan *fear/disgust/surprise* ke *other*, yang menaikkan Fleiss' Kappa dari `0.27` (`0.40` sepakat) menjadi `0.35` (`0.48` sepakat).
  - **Anotasi dimensional**: 2 penilai memberi skor SAM skala 1-5 untuk valence, activation, dominance (`85.5%` data pada manuskrip 2007; Cronbach $\alpha$ `0.809` valence, `0.607` activation, `0.608` dominance).

## Dataset / Domain / Sample Size

- **IEMOCAP (semi-natural dyadic acted/improvised American English, PDF p. 2, 11, 23)**:
  - Korpus penuh: `10.039` turns, `10` aktor, `5` sesi diadik (~12 jam total).
  - **Perbedaan versi asli vs subset standar literatur / EmoBox**: Paper primer 2008 menyajikan `10.039` turns dengan 9+1 kelas (tanpa menetapkan subset 4 kelas `5.531` secara formal sebagai protokol evaluasi tunggal). Konvensi `5.531` utterance 4 kelas (`Neutral 1.708`, `Happy+Excited 1.636`, `Sad 1.084`, `Angry 1.103`; 5-fold LOSO sesi seperti di `07` Antoniou & `08` EmoBox) adalah standar komunitas hilir yang diturunkan dari penggabungan `hap+exc` pada p. 16 paper ini.
  - **Akses & lisensi**: Distribusi korpus fisik terbatas oleh formulir rilis akademik USC SAIL (non-komersial, dilarang redistribusi); terpisah dari status `LOCAL_ONLY` PDF manuskrip ini.

## Evaluation Metrics & Statistical Methods

- Tidak ada eksperimen klasifier SER otomatis pada paper primer ini; hanya analisis kesepakatan manusia: *majority agreement* (`74.6%`), *human confusion matrix* (rata-rata `72%`), Fleiss' Kappa (`0.27/0.40` asli; `0.35/0.48` gabungan), Cronbach's alpha dimensional, dan kecocokan *self-evaluation* aktor (`60%`) vs penilai luar (`79%`).

## Key Findings (Author Statement Only)

- (PDF p. 11, Table II): Rerata panjang giliran bicara `4.5 s` (`4.6 s` scripted, `4.3 s` spontaneous) menyerupai korpus percakapan spontan Switchboard-I (`4.5 s`) dan lebih panjang dari Fisher (`3.3 s`).
- (PDF p. 15-17, Table IV-V): Sesi *spontaneous/improvised* mencapai kesepakatan manusia lebih tinggi (`83.1%`, $\kappa = 0.34/0.43$) dibandingkan sesi *scripted* (`66.9%`, $\kappa = 0.20/0.36$). Kekeliruan manusia terbesar terjadi antara *happiness* dan *excitement* (`18%`/`16%`) serta *neutral/anger/disgust* dengan *frustration*.
- (PDF p. 19-20, Table VII): Evaluasi mandiri 6 aktor berbeda tajam dari mayoritas penilai luar (`60%` vs `79%`), menandakan kesenjangan fundamental antara ekspresi dan persepsi emosi.
- (PDF p. 23): Penulis mengklasifikasikan IEMOCAP sebagai ***semi-natural*** (karena tetap melibatkan aktor yang dapat melebih-lebihkan ekspresi) dengan keterbatasan jumlah penutur hanya `10` orang (`5` sesi).

## Explicit Limitations

Author statement:
- (PDF p. 13-14, 22-23): Hanya `10` aktor (`5` sesi); bersifat *semi-natural* karena aktor dapat melebih-lebihkan ekspresi; evaluasi anotasi memakai asumsi tidak ada transisi emosi di dalam satu turn (`~4.5 s`); anotasi dilakukan secara *audio-visual in-context* (bukan *audio-only out-of-context*); Fleiss' Kappa antar-penilai hanya tergolong *fair/moderate* (`0.27-0.48`).

Analytical observation:
- **Implikasi langsung bagi desain statistik & seleksi segmen**:
  1. **Klaster sangat sedikit (`5` sesi / `10` aktor)**: Seperti disorot Batch F, `5` sesi membatasi daya uji inferensi berklaster tingkat sesi (*cluster-level bootstrap/permutation*), sehingga generalisasi antar-penutur di IEMOCAP perlu dilengkapi korpus berpenutur banyak (mis. `CREMA-D` dengan 91 penutur).
  2. **Rerata `4.5 s` lebih ramah bagi seleksi multi-chunk dibanding CREMA-D/Emo-DB**, namun distribusi aktualnya tetap memiliki banyak turn pendek (`< 3 s`) dan beberapa turn panjang (`> 10 s`), sehingga audit fisik distribusi durasi IEMOCAP (bila akses rilis USC SAIL diperoleh) tetap wajib.
  3. **Batas langit-langit akustik (*label noise*)**: Karena label IEMOCAP diberikan dari **video + konteks dialog sebelumnya**, beberapa giliran bicara memiliki label yang sebenarnya bergantung pada ekspresi wajah atau konteks sebelumnya, bukan hanya audio tunggal.

## Critical Appraisal

Telaah full-text paper primer IEMOCAP menyelesaikan beberapa kesalahpahaman umum di literatur sekunder: (1) IEMOCAP adalah *semi-natural* (bukan murni spontan), (2) durasi rerata `4.5 s` berlaku pada seluruh `10.039` turns, bukan jaminan setiap utterance panjang, (3) labelnya bersifat *audio-visual in-context* dengan $\kappa = 0.40$–`0.48`, dan (4) jumlah klaster independennya hanya **5 sesi (10 penutur)**. Ditambah dengan fakta dari Batch C (`02` Ma 2024 & `08` EmoBox) bahwa IEMOCAP termasuk dalam data *pre-training* `emotion2vec` dan *fine-tuning* hulu `EmoBox -> Emotion2Vec+ Large`, IEMOCAP tetap menjadi tolok ukur pembanding komunitas paling penting (`B0-B6`), tetapi **tidak boleh** dijadikan klaim *unseen-corpus generalization* dan harus diperlakukan sebagai evaluasi perbandingan relatif terkontrol dengan *frozen backbone*.

## Relevance to SER Segment Selection Study

Paper primer paling sentral untuk *G7/G8*: menjelaskan struktur 5 sesi/10 penutur, asal-usul subset 4 kelas (`hap+exc`), rerata durasi `4.5 s`, sifat anotasi *turn-level audio-visual in-context*, serta batasan jumlah klaster sesi.

## Implications for Proposed Study

- **Dokumentasikan akses terbatas IEMOCAP secara jujur (`Phase 5A`)**: Karena rilis fisik memerlukan formulir persetujuan USC SAIL, jangan mengarang statistik persentil durasi IEMOCAP dari rerata `4.5 s` di paper ini; lakukan pengukuran fisik segera setelah akses resmi USC SAIL disetujui.
- **Pertahankan 5-fold LOSO sesi + laporkan scripted vs improvised (`07` Antoniou + `44` Busso)**: Ikuti pemisahan per sesi (bukan random 5-fold seperti `01` Zhao) dan laporkan risiko *upstream exposure* `Emotion2Vec+ Large` secara eksplisit.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-busso-44-01` | `CLM-SER-44-01` | 2 | Section 1 | "In this database, which will be referred here on as the interactive emotional dyadic motion capture database (IEMOCAP), ten actors were recorded in dyadic sessions (5 sessions with 2 subjects each)." | `author statement` |
| `ev-busso-44-02` | `CLM-SER-44-02` | 11 | Section 5.1 | "In total the corpus contained ten thousand and thirty nine turns (scripted session: 5255 turns; spontaneous sessions: 4784 turns) with an average duration of 4.5 seconds. The average value of words per turn was 11.4." | `author statement` |
| `ev-busso-44-03` | `CLM-SER-44-03` | 14 | Section 5.2 | "This simplification is reasonable, since the average duration of the turns is only 4.5 seconds. Therefore the emotional content is expected to be kept constant. Notice that the evaluators were allowed to tag more than one emotional category per turn, to account for mixtures of emotions (e.g., frustration and anger ), which are commonly observed in human interaction [27]." | `author statement` |
| `ev-busso-44-04` | `CLM-SER-44-04` | 15 | Section 5.2 | "reached agreement in 74.6% of the turns (scripted session: 66.9%; spontaneous sessions: 83.1%)." | `author statement` |
| `ev-busso-44-05` | `CLM-SER-44-05` | 16 | Section 5.2 | "First, happiness and excited were merged since they are close in the activation and valence domain." | `author statement` |
| `ev-busso-44-06` | `CLM-SER-44-06` | 23 | Section 6.1 | "According to [28], this database would be labeled as semi-natural since actors were used for the recording, who may exaggerate the expression of the emotions." | `author statement` |

## Verification Status

`VERIFIED` (6/6 lolos dual-engine `pypdf` + `pdftotext` pada `2026-12-10`)

## Last Updated

2026-12-10
