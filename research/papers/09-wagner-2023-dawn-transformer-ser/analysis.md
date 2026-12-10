# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF pp. 1-2):** Studi SER berbasis Transformer sebelumnya belum mengevaluasi secara sistematis pengaruh ukuran model dan data pra-latih terhadap performa downstream, serta minim perhatian pada generalisasi lintas korpus, ketangguhan (*robustness*), keadilan (*fairness*), dan efisiensi. Paper ini melakukan analisis menyeluruh terhadap 7 varian pra-latih `wav2vec 2.0` dan `HuBERT` pada SER **dimensional** (arousal, dominance, valence) dibanding baseline CNN14.

## Methodology & Experimental Setup

- **Model yang dibandingkan (PDF pp. 3-5, Table 2):**
  - Base (`12` lapisan Transformer, `768` hidden, `95M` param): `w2v2-b`, `hubert-b` (keduanya LibriSpeech 960h, English).
  - Large (`24` lapisan Transformer, `1024` hidden, `317M` param): `w2v2-L` (LibriSpeech; catatan kaki koreksi), `hubert-L` (Libri-Light 60k h), `w2v2-L-robust` (63k h Inggris termasuk 2k Fisher + 300h Switchboard telepon), `w2v2-L-vox` (100k h, 23 bahasa parlemen), `w2v2-L-xls-r` (436k h, 128 bahasa).
  - Baseline non-Transformer: `CNN14` (log-Mel 64 bin, dilatih dari awal 60 epoch, SGD).
- **Arsitektur & rezim latih (PDF pp. 4-5, 8-9):** Input raw waveform dinormalisasi zero-mean/unit-variance -> 7-layer CNN (`512` dim, stride `20 ms`) -> Transformer -> *average pooling* lapisan Transformer terakhir -> 1 hidden layer -> output 3 dimensi (multitask CCC loss, Adam LR `1e-4`, batch 32, 5 epoch, 1 random seed). Rezim utama adalah **partial fine-tuning** (CNN dibekukan, seluruh lapisan Transformer + head dilatih), dibandingkan dengan rezim **frozen** (semua lapisan Transformer dibekukan, hanya head yang dilatih, Sec. 4.4).
- **Eksperimen efisiensi yang benar-benar diukur (PDF pp. 14-16, Sec. 5):**
  1. Stabilitas & jumlah epoch konvergensi (`5` epoch `w2v2-b` vs `60` epoch `CNN14`, 3 seed).
  2. *Top-layer pruning* sebelum fine-tuning (`6, 8, 10, 12, 24` lapisan bawah dipertahankan pada `w2v2-L-robust`).
  3. Efisiensi data latih (`5%` hingga `100%` data latih MSP-Podcast pada `w2v2-L-robust-12`).
- **Metrik komputasi runtime (latency CPU/GPU, RTF, RAM, FLOPs):** `Not reported`.

## Dataset / Domain / Sample Size

- **In-domain train & test (PDF p. 5, Sec. 3.3):** `MSP-Podcast v1.7` (label 1-7 dipetakan ke `[0, 1]`): train `62` jam; `test-1` `21` jam (`12,902` sampel, 60 penutur: 30F/30M, 42-912 sampel/penutur).
- **Cross-corpus evaluation (PDF p. 5, Sec. 3.3):**
  - `IEMOCAP`: seluruh korpus (`10,039` sampel, `12` jam, 10 penutur, dimensi 1-5 dipetakan ke `[0, 1]`, **bukan** subset kategorikal 4 kelas `N = 5,531`).
  - `MOSI test`: `685` sampel (`1` jam, 41F/48M, skor sentimen -3..3 dipetakan ke `[0, 1]` sebagai proksi valence).

## Evaluation Metrics & Statistical Methods

- **Metrik utama (PDF pp. 6, 12):** Concordance Correlation Coefficient (`CCC`) untuk arousal, dominance, dan valence/sentiment; `Gender Fairness Score` (`CCC_female - CCC_male`); *speaker-level CCC* pada 19 penutur MSP-Podcast (`>= 200` sampel) dengan **bootstrap 1,000x** (sampling with replacement 200 sampel/penutur) dan korelasi peringkat Spearman antar model.
- **Catatan statistik:** Model utama dilatih hanya dengan **single random seed** (PDF p. 4, kecuali uji stabilitas 3 run pada Sec. 5.1); tidak ada uji signifikansi antar model untuk skor global.

## Key Findings (Author Statement Only)

- (PDF pp. 1, 6-7, Fig. 2 & Sec. 4.1): `w2v2-L-robust` (fine-tuned) mencapai CCC in-domain MSP-Podcast `0.745` (arousal), `0.634` (dominance), `0.635` (valence), dan cross-corpus IEMOCAP `0.663 / 0.518 / 0.448`, serta MOSI sentiment `0.539` (menutup *valence gap* sebesar `+0.26` CCC dibanding non-transformer terdahulu `0.377`). Versi terpruning 12 lapisan (`w2v2-L-robust-12`, PDF pp. 1, 15) bahkan mencapai valence `0.638` pada MSP-Podcast dan `0.478` pada IEMOCAP.
- (PDF pp. 8-9, Sec. 4.3-4.4 & Fig. 4-5): **Fine-tuning lapisan Transformer sangat krusial**, khususnya bagi valence: selisih `CCC_ft - CCC_frz` pada MSP-Podcast mencapai `+0.235` (`w2v2-L-robust`), `+0.220` (`hubert-L`), `+0.182` (`w2v2-b`), `+0.177` (`hubert-b`). Pada ucapan sintesis tanpa intonasi emosional (Fig. 4), model *frozen* mengalami kejatuhan korelasi valence hingga mendekati nol (`0.021` untuk `w2v2-L-robust` frozen vs `0.426` fine-tuned), membuktikan fine-tuning membuat Transformer menangkap informasi linguistik implisit.
- (PDF p. 8, Sec. 4.3): Penulis memperingatkan bahwa pada studi in-domain IEMOCAP, sebagian percakapan bersifat *scripted* sehingga dapat terjadi kebocoran informasi teks (*leakage of text information*) yang menghasilkan skor terlalu optimistis ketika dieksploitasi oleh model Transformer.
- (PDF pp. 9-10, Sec. 4.6-4.7): Arsitektur lebih besar atau data pra-latih multibahasa lebih banyak (`w2v2-L-vox` 100k h, `w2v2-L-xls-r` 436k h) **tidak otomatis** mengungguli model lebih kecil atau data Inggris sejenis (`w2v2-b`, `hubert-b`, `w2v2-L-robust`) saat diuji pada bahasa Inggris.
- (PDF pp. 10-12, Sec. 4.8-4.10): `w2v2-L-robust` paling tangguh terhadap augmentasi (rata-rata perubahan CCC `-0.068`, namun pada 0 dB *human non-speech* turun hingga `-0.278` valence). Keadilan gender relatif baik (`0.007` sampai `0.029`), tetapi **keadilan per individu penutur tetap bermasalah** (semua model anjlok pada penutur tertentu seperti speaker 7 dan 931).
- (PDF p. 15, Sec. 5.2 & Fig. 12): **Separuh lapisan teratas Transformer (12 dari 24 lapisan) dapat dihapus (*top-layer pruning*) sebelum fine-tuning tanpa penurunan CCC** (`w2v2-L-robust-12`: arousal `0.744`, dominance `0.655`, valence `0.638` vs 24 lapisan `0.745 / 0.634 / 0.635`); penurunan valence baru tampak di bawah 12 lapisan (`10, 8, 6`).

## Explicit Limitations

Author statement:
- (PDF p. 4): Model utama dilatih menggunakan satu *random seed* saja.
- (PDF p. 17, Sec. 6): Integrasi aliran linguistik-paralinguistik dapat bermasalah ketika keduanya bertentangan (mis. ironi), performa valence bergantung bahasa, dan keadilan antar individu penutur belum terpecahkan.
- (PDF p. 12): Visualisasi t-SNE 2D saja tidak cukup menyimpulkan ketidakbergantungan penutur karena kinerja per-speaker tetap bervariasi tajam.

Analytical observation:
- **Ketidaksetaraan tugas & metrik terhadap skripsi (Analytical inference):** Seluruh eksperimen primer Wagner adalah regresi **dimensional SER (CCC)** yang di-fine-tune pada MSP-Podcast, bukan klasifikasi kategorikal 4/6 kelas (`Macro F1` / `UAR`). Angka CCC Wagner **dilarang** dipindahkan atau dibandingkan dengan skor kategorikal.
- **Ketiadaan metrik efisiensi sistem aktual:** Meski memiliki Section 5 berjudul *Efficiency*, Wagner hanya mengukur jumlah epoch, jumlah lapisan Transformer, dan persentase data latih; **tidak ada** pengukuran latensi CPU/GPU, RTF, peak RAM, atau FLOPs.
- **Konsekuensi rezim *frozen* pada tugas yang berbeda:** Temuan bahwa *frozen* SSL melemah tajam pada valence berlaku pada SSL umum yang belum diadaptasi ke emosi (`wav2vec 2.0`/`HuBERT`); efeknya pada backbone yang sudah di-fine-tune ke emosi seperti `Emotion2Vec+ Large` tidak diuji oleh Wagner.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Salah satu studi empiris paling mendalam dan ketat secara analitis mengenai perilaku internal speech Transformer untuk SER (terutama pembuktian mekanisme linguistik implisit lewat ucapan sintesis, pengujian *random init* vs pra-latih, *individual speaker fairness* dengan bootstrap 1000x, dan *top-layer pruning*).
- **Pelajaran metodologis penting:** Memperlihatkan dua mekanisme kontras yang sangat relevan bagi desain efisiensi SER: (1) efisiensi arsitektural lewat *layer pruning* (`24 -> 12` lapisan tanpa penurunan CCC, meski tetap memerlukan fine-tuning), dan (2) sensitivitas tinggi performa terhadap individu penutur serta risiko kebocoran leksikal pada bagian *scripted* IEMOCAP.

## Implications for Proposed Study

- **Justifikasi evaluasi berklaster per penutur (`PROPOSED`):** Temuan Section 4.10 bahwa skor global tinggi dapat menyembunyikan kegagalan parah pada penutur individu memperkuat `statistical-analysis.md` untuk melaporkan variabilitas antar-fold/penutur dan uji berpasangan menghormati klaster penutur.
- **Kontra-argumen & posisi efisiensi:** `w2v2-L-robust-12` (layer pruning 50% lapisan) dan `Vesper` (ID `42`) adalah strategi efisiensi **model-centric** (mengubah kedalaman arsitektur + melatih ulang/fine-tune), sedangkan skripsi ini menguji strategi **input-centric** (memilih subset segmen audio sebelum backbone `Emotion2Vec+ Large` yang tetap utuh dan beku). Keduanya tidak saling menggantikan secara langsung dan perlu dibedakan posisinya dalam tinjauan pustaka.
- **Waspada efek freeze & kebocoran skrip:** Karena `Emotion2Vec+ Large` dipakai secara *frozen*, jika pada pilot terdapat celah pada kelas berbasis valensi (atau pada bahasa non-Inggris), perlu dicatat bahwa representasi *frozen* pada model multibahasa/domain-shift dapat memiliki batas atas tertentu (selaras dengan observasi Wagner Sec. 4.4 & 4.6). Pada IEMOCAP, pertimbangkan pelaporan terpisah *scripted* vs *improvised* untuk memeriksa pengaruh kebocoran teks.

## Relevance to SER Segment Selection Study

Pembanding fundamental backbone speech Transformer (G2/G6): menyediakan bukti ilmiah mengenai pengaruh skala model vs data pra-latih, perbedaan *frozen* vs *partial fine-tuning*, efisiensi *top-layer pruning*, ketangguhan terhadap noise, kebocoran skrip IEMOCAP, dan variasi performa antar penutur.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-wagner-09-01` | `CLM-SER-09-01` | 4 | Section 3.1 | "Both wav2vec 2.0 and HuBERT exist in two forms: a base architecture with 12 transformer layers of 768 hidden units each (95M parameters), and a large architecture with 24 transformer layers of 1024 hidden units each (317M parameters)." | `author statement` |
| `ev-wagner-09-02` | `CLM-SER-09-02` | 4 | Section 3.2 | "During training, we freeze the CNN layers but fine-tune the transformer ones. According to Wang et al. [20], such a partial fine-tuning yields better results." | `author statement` |
| `ev-wagner-09-03` | `CLM-SER-09-03` | 8 | Section 4.3 | "This finding is also important for works doing in-domain training on IEMOCAP, as parts of the conversations are scripted which results in a leakage of text information that may result in overoptimistic results [56] when that text information is exploited by transformer models." | `author statement` |
| `ev-wagner-09-04` | `CLM-SER-09-04` | 8 | Section 4.4 | "Fine-tuning the transformer layers is necessary to obtain state-of-the-art performance, in particular for the valence dimension. The highest gain is observed for hubert-L and w2v2-L-robust, which are the models that benefit the least from a fusion with text." | `author statement` |
| `ev-wagner-09-05` | `CLM-SER-09-05` | 10 | Section 4.7 | "A larger architecture does not lead to better performance per se. Larger architectures using different data during pre-training might perform worse than smaller architectures." | `author statement` |
| `ev-wagner-09-06` | `CLM-SER-09-06` | 12 | Section 4.10 | "Performance for the best foundation models is similar between most speakers in MSP-Podcast, but can deteriorate to low CCC values for some speakers." | `author statement` |
| `ev-wagner-09-07` | `CLM-SER-09-07` | 15 | Section 5.2 | "We can reduce the number of transformer layers to 12 without a degradation in performance. With less than 12 layers we begin to see a negative effect on valence." | `author statement` |
| `ev-wagner-09-08` | `CLM-SER-09-08` | 17 | Section 6 | "Interestingly, this is only possible when fine-tuning the self-attention layers (Section 4.4), as keeping them frozen results to complete failure for synthesised speech (Section 4.3)." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
