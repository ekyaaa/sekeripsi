# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF pp. 1-2):** Model pra-latih skala besar (*PTMs*) seperti WavLM bersifat *task-agnostic* dan berukuran sangat besar sehingga sulit diterapkan dalam aplikasi praktis. Distilasi pengetahuan biasa menghasilkan model ringkas yang tetap *task-agnostic*, sedangkan fine-tuning langsung mempertahankan ukuran besar dan memerlukan banyak data berlabel. Paper ini mengusulkan paradigma gabungan **kompresi saat inisialisasi + pra-latih SSL lanjutan tanpa label khusus emosi** untuk membangun `Vesper`, encoder SER pra-latih yang ringkas sekaligus efektif.

## Methodology & Experimental Setup

- **Arsitektur & kompresi (PDF pp. 4, 7):** `Vesper-4` (`4` lapisan Transformer, `63.52M` param) dan `Vesper-12` (`12` lapisan Transformer, `164.29M` param) mempertahankan konfigurasi dimensi `WavLM Large` (24 lapisan, `316.62M` param) dan CNN encoder identik (CNN dibekukan selama pra-latih maupun fine-tuning). Inisialisasi terbaik menggunakan **uniform layer extraction** langsung dari lapisan `WavLM Large` (mengungguli distilasi KL dan perataan parameter, Table VI).
- **Pra-latih SSL khusus emosi (PDF pp. 4-6):**
  - *Emotion-Guided Masking*: menghitung energi RMS ter-normalisasi `[0, 1]` dan membaginya menjadi 3 zona: **noise `[0, 0.2]`**, **low-energy `(0.2, 0.5]`** (berkorelasi dengan emosi tertekan seperti *sadness*), dan **high-energy `(0.5, 1]`** (emosi intens seperti *anger/excitement*). Separuh posisi mask dipilih acak dari zona high-energy dan separuh lagi dari zona low-energy (mengabaikan zona noise). Masking dua tingkat: *phoneme-level* (`160 ms`, 20 posisi) di lapisan 1 dan *word-level* (`800 ms`, 4 posisi) di lapisan tengah.
  - *Hierarchical + Cross-Layer Self-Supervision*: MSE pada posisi termasker terhadap lapisan tengah (`L_l`, `lambda_l=1.0`) dan akhir (`L_h`, `lambda_h=0.1`) dari `WavLM Large` beku, ditambah `L_x` (`lambda_x=1.0`) di seluruh posisi dari lapisan akhir Vesper ke lapisan tengah WavLM Large agar output terakhir memuat informasi akustik dan semantik sekaligus.
- **Evaluasi downstream (PDF pp. 6-7):** Backbone `Vesper` **dibekukan (*frozen*)**; hanya classifier downstream yang dilatih (default SUPERB: 2 fully-connected layers hidden `256` + average pooling + bobot terpelajari lintas lapisan; juga diuji Shiftformer dan SpeechFormer-S). Platform eksperimen: Ubuntu 18.04 dengan **GeForce RTX 2080 Ti GPU** (PyTorch).
- **Pemotongan/padding durasi tetap (PDF p. 7):** Sampel audio dipotong atau di-pad (*cropped or padded*) menjadi durasi seragam **`5 s`** (LSSED pra-latih), **`6.5 s`** (IEMOCAP), **`4.5 s`** (MELD), dan **`3 s`** (CREMA-D).
- **Efisiensi yang benar-benar diukur (PDF p. 7, Table II):** Hanya **`# Params`** dan **teoritis `FLOPs`** per dataset. **Tidak ada** pengukuran latency dinding (CPU maupun GPU), RTF, peak RAM, atau throughput.

## Dataset / Domain / Sample Size

- **Pra-latih SSL tanpa label (PDF p. 6):** `LSSED` (`147,025` sampel, `820` subjek, bahasa Inggris, rata-rata `5.05 s`, total `~206` jam; label sentimen tidak dipakai).
- **Evaluasi downstream (PDF p. 6):**
  - `IEMOCAP`: `5,531` utterance, 4 kelas (`angry, neutral, happy+excited, sad`), 5-fold *speaker-independent* CV.
  - `MELD`: `13,708` utterance, 7 kelas, split resmi train/val/test.
  - `CREMA-D`: `7,442` klip, 91 aktor, 6 kelas, **split 80/20** (teks hanya menyebut *"standard rule of 80/20, where 80% of the samples are used for training and 20% are used for testing"*, **tidak** menyatakan secara eksplisit apakah *speaker-independent*).

## Evaluation Metrics & Statistical Methods

- **Metrik (PDF p. 6):** Weighted Accuracy (`WA`), Unweighted Accuracy (`UA`), dan Weighted Average F1 (`WF1`); metrik primer `WA` untuk IEMOCAP & CREMA-D, `WF1` untuk MELD.
- **Uji signifikansi statistik / multi-seed / simpangan baku:** `Not reported`.

## Key Findings (Author Statement Only)

- (PDF p. 7, Table II & III, SUPERB FC, backbone frozen):
  - **`Vesper-4` (`63.52M`, `-32.9%` params & `-22.1%` FLOPs vs `WavLM Base` `94.70M`):**
    - IEMOCAP (6.5s, `35.16G` vs `45.15G` FLOPs): WA `0.684` (vs `0.659†` dari paper WavLM), UA `0.693`, WF1 `0.683`.
    - MELD (4.5s, `24.33G` vs `31.23G` FLOPs): WF1 `0.457` (vs `0.400`), WA `0.501` (vs `0.499`), UA `0.250` (vs `0.201`).
    - CREMA-D (3.0s, `16.20G` vs `20.79G` FLOPs): WA `0.734` (vs `0.599`), UA `0.737` (vs `0.599`), WF1 `0.733` (vs `0.600`).
  - **`Vesper-12` (`164.29M`, `-48.1%` params & `-41.9%` FLOPs vs `WavLM Large` `316.62M`):**
    - IEMOCAP (`67.80G` vs `116.75G` FLOPs): WA `0.707` (vs `0.706†`), UA `0.708`, WF1 `0.706`.
    - MELD (`46.89G` vs `80.74G` FLOPs): WF1 `0.480` (vs `0.476`), WA `0.535` (vs `0.542`), UA `0.268` (vs `0.253`).
    - CREMA-D (`31.21G` vs `53.72G` FLOPs): WA `0.772` (vs `0.757`), UA `0.776` (vs `0.762`), WF1 `0.768` (vs `0.755`).
- (PDF p. 8, Table IV): Dengan downstream `Shiftformer`, `Vesper-12` mencapai IEMOCAP WA `0.737` (UA `0.743`), MELD WF1 `0.479`, dan CREMA-D WA `0.806` (UA `0.809`).
- (PDF pp. 9-10, Table VI-IX): *Uniform extraction* mengungguli distilasi KL pada semua dataset; *emotion-guided masking* mengungguli *random masking* (`+2.8%` WA IEMOCAP pada Vesper-4, `+1.9%` pada Vesper-12); menambahkan variasi *pitch* ke masking energi menambah `+0.1%` hingga `+0.5%` (Table IX).
- (PDF p. 11, Table XI): Berkat *cross-layer self-supervision* (`L_x`), memakai **lapisan terakhir saja** pada `Vesper-12` hampir setara dengan *weighted sum* semua lapisan (`-0.2%` WA / `+0.4%` UA di IEMOCAP; `+0.2%` di CREMA-D), sedangkan `WavLM Base` anjlok `-10.2%` WA di IEMOCAP dan `WavLM Large` turun `-6.3%` WA di CREMA-D.
- (PDF p. 12, Table XII): Mengganti `WavLM Large` dengan `HuBERT Large` menghasilkan tren serupa (`Vesper-4` > `HuBERT Base`, `Vesper-12` > `HuBERT Large` pada WA IEMOCAP/CREMA-D dan WF1 MELD).

## Explicit Limitations

Author statement:
- (PDF p. 12, Sec. V-H): Semua model masih memiliki performa relatif rendah pada MELD sehingga visualisasi t-SNE MELD tidak dapat dibedakan; pada `Vesper-4`, emosi *happy* dan *angry* tetap saling membingungkan karena kemiripan fitur akustik (energi tinggi, laju bicara cepat).

Analytical observation:
- **Efisiensi hanya teoritis (`# Params` & `FLOPs`), bukan runtime CPU/RAM aktual (Analytical inference):** Table II hanya mengukur FLOPs teoritis pada durasi crop tetap (`6.5s/4.5s/3s`) dan seluruh eksperimen memakai GPU RTX 2080 Ti; tidak ada bukti latensi CPU, RTF, maupun peak RAM.
- **Ambiguitas split CREMA-D & pembanding IEMOCAP tidak identik (Analytical inference):** (1) CREMA-D hanya dinyatakan memakai *"standard rule of 80/20"* tanpa konfirmasi *speaker-independent*, sehingga skor `0.772-0.806` tidak dapat dibandingkan langsung dengan split SI 4-fold EmoBox; (2) Pada Table III & XI IEMOCAP, angka `WavLM Base` (`0.659†`) dan `WavLM Large` (`0.706†`) dikutip dari paper WavLM (protokol SUPERB), bukan dijalankan ulang pada pipeline crop `6.5s` yang sama.
- **Pemotongan durasi tetap (`6.5s / 4.5s / 3s`) tanpa seleksi segmen:** Vesper memotong/padding audio secara mekanis, bukan memilih segmen emosional paling relevan pada utterance panjang.

## Critical Appraisal

- **Kualitas metodologi & bukti:** Kontribusi arsitektural dan ablasi yang rapi (kompresi *uniform extraction*, masking energi dua-zona, supervisi hierarkis & lintas-lapisan, serta verifikasi ulang pada HuBERT). Namun, dari sisi metodologi evaluasi dan efisiensi deployment: (1) mengutip baseline WavLM IEMOCAP langsung dari paper lain (`†`), (2) tidak mengonfirmasi *speaker-independence* pada split 80/20 CREMA-D, (3) tidak melaporkan variansi multi-seed/uji signifikansi, dan (4) hanya mengukur FLOPs teoritis tanpa pengukuran waktu inferensi aktual.

## Implications for Proposed Study

- **Pembanding paradigma efisiensi (`Model-centric` vs `Input-centric`):** Vesper adalah perwakilan kuat paradigma efisiensi **model-centric** (memangkas lapisan backbone 24 -> 4/12 + pra-latih ulang 206 jam LSSED sebelum deployment). Skripsi ini meneliti paradigma **input-centric** (menyeleksi subset chunk audio via MIL sebelum backbone `Emotion2Vec+ Large` beku tanpa pra-latih ulang backbone). Kedua pendekatan ortogonal dan berpotensi digabungkan pada studi lanjutan; namun klaim efisiensi skripsi tetap wajib diukur secara **end-to-end CPU wall-clock latency, RTF, dan peak RAM**, melampaui sekadar FLOPs teoritis seperti pada Vesper.
- **Bukti ilmiah terhadap bahaya bias energi (`B3`):** Desain *emotion-guided masking* Vesper (PDF p. 4) secara eksplisit memisahkan zona *high energy* `(0.5, 1]` (*anger/excitement*) dan zona *low energy* `(0.2, 0.5]` (*sadness/depressed*), serta menunjukkan manfaat tambahan *pitch* (Table IX). Ini memperkuat argumen metodologis skripsi bahwa baseline heuristik energi tinggi (`B3`) rentan bias terhadap kelas ber-arousal tinggi dan mengabaikan kelas ber-energi rendah seperti *sadness/neutral*.
- **Pemanfaatan *last-layer representation*:** Table XI Vesper memberi contoh penting bahwa tidak semua SSL menyimpan fitur terbaik di lapisan terakhir (WavLM turun tajam di last layer, sedangkan model yang diadaptasi emosi dapat terkonsentrasi di lapisan akhir); oleh sebab itu protokol fitur `Emotion2Vec+ Large` (last layer vs multi-layer / embedding vs logits) perlu dicatat jelas.

## Relevance to SER Segment Selection Study

Pembanding kunci backbone SER ringkas khusus emosi (G2/G6): menyediakan referensi kuat model-centric compression (`Vesper-4/12` vs `WavLM Base/Large`), justifikasi akustik dua-zona energi + pitch, serta kontras jelas antara efisiensi FLOPs teoritis vs efisiensi inferensi CPU aktual.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-chen-42-01` | `CLM-SER-42-01` | 1 | Abstract | "Experimental results on the IEMOCAP, MELD, and CREMA-D datasets demonstrate that Vesper with 4 layers outperforms WavLM Base with 12 layers, and the performance of Vesper with 12 layers surpasses that of WavLM Large with 24 layers." | `author statement` |
| `ev-chen-42-02` | `CLM-SER-42-02` | 4 | Section III-B.1 | "For example, more intense emotional states such as anger or excitement are usually associated with higher signal energy, while more depressed emotional states such as sadness or depression have lower signal energy compared to the normal state." | `author statement` |
| `ev-chen-42-03` | `CLM-SER-42-03` | 4 | Section III-B.1 | "Therefore, we randomly select half of the mask positions from the high-energy zone and the other half from the low-energy zone to enable Vesper to better focus on emotional information." | `author statement` |
| `ev-chen-42-04` | `CLM-SER-42-04` | 6 | Section IV-A | "The model is tested using the standard rule of 80/20, where 80% of the samples are used for training and 20% are used for testing." | `author statement` |
| `ev-chen-42-05` | `CLM-SER-42-05` | 7 | Section IV-C | "Note that the pretrained Vesper remains fixed, and only the classifier is trained during the fine-tuning process. In addition, we freeze the CNN encoder throughout the process, including during pretraining and fine-tuning." | `author statement` |
| `ev-chen-42-06` | `CLM-SER-42-06` | 7 | Section IV-C | "The audio samples in IEMOCAP, MELD, and CREMA-D are cropped or padded to 6.5s, 4.5s, and 3s for fine-tuning, respectively." | `author statement` |
| `ev-chen-42-07` | `CLM-SER-42-07` | 7 | Section V-A | "In addition, Vesper-4 demonstrates a 22.1% reduction in computational burden compared to WavLM Base, and the computational burden of Vesper-12 is reduced by 41.9% compared to WavLM Large." | `author statement` |
| `ev-chen-42-08` | `CLM-SER-42-08` | 11 | Section V-G | "On the IEMOCAP dataset, notable performance degradation is observed when only the representation from the last layer of WavLM is used. Specifically, there is a decrease of 10.2% in WA for WavLM Base and 2.0% in WA for WavLM Large." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
