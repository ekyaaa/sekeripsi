# Paper Analysis

## Research Problem & Objective

- **Author statement (PDF p. 1):** Cara manusia dan mesin mengenali serta mengorelasikan aspek emosional sinyal bicara sangat berbeda secara kuantitatif maupun kualitatif, menimbulkan kesulitan menggabungkan pengetahuan antar-disiplin (SER, psikologi terapan, HCI). Survei ini mensintesis komponen desain SER (model emosi, korpus, preprocessing, fitur, dan klasifikasi) serta memetakan tantangan terbuka.

## Methodology & Experimental Setup

- **Sifat studi:** Survei literatur naratif dan komparatif (tidak menjalankan eksperimen empiris atau benchmark ulang sendiri).
- **Cakupan teknologi (PDF pp. 2-16):** Mencakup model emosi, pemrosesan sinyal (framing 20-30 ms dengan overlap 30-40%, Hamming window, VAD, Z-normalization), 4 keluarga fitur buatan tangan (prosodik, spektral, *voice quality*, TEO), klasifikasi ML klasik (GMM, HMM, SVM, ANN, kNN), dan deep learning era 2014-2020 (DBM, RBM, DBN, RNN, LSTM, CNN, attention).
- **Celah cakupan (Observed gap):** Tidak mencakup *self-supervised speech foundation models* (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`) dan **tidak** membahas formulasi *Multiple Instance Learning* (MIL). Hanya merujuk singkat metode seleksi segmen berbasis RBFN/clustering (Mustaqeem et al. [96] -> ID `04` pada korpus lokal) dan *RNN with local attention* (Mirsamadi et al. [69]) pada PDF pp. 10, 15.

## Dataset / Domain / Sample Size

- Membahas secara konseptual 3 kategori korpus SER (`spontaneous`, `acted`, `elicited`, PDF p. 3) dan merangkum korpus standar dalam Table 1 (Emo-DB, SAVEE, RECOLA, SEMAINE, eNTERFACE'05, IEMOCAP, FAU Aibo, BAUM-1, dsb.).

## Evaluation Metrics & Statistical Methods

- Tidak melakukan pengujian eksperimental maupun analisis statistik. Dalam rangkuman studi primer (PDF pp. 10-16), hanya mengutip ulang metrik yang dilaporkan penulis primer (`overall accuracy`, `WA`, `UA`, `F-score`, `ROC`).

## Key Findings (Author Statement Only)

- (PDF p. 3): Model emosi dibagi dua kategori utama: *Attributes* (dimensional) dan *Categorical* (kelas terpisah).
- (PDF p. 5): Sinyal suara di-framing 20-30 ms dengan overlap 30-40% karena bicara non-stasioner, serta dipisahkan oleh Voice Activity Detection (VAD) menjadi voiced speech, unvoiced speech, dan silence.
- (PDF p. 5): Fitur SER dibedakan menjadi *global (supra-segmental/long-term)* dan *local (segmental/short-term)* karena **fitur emosional tidak terdistribusi secara merata sepanjang sinyal bicara**.
- (PDF p. 11, Table 2): Klasifikasi tradisional membutuhkan rekayasa fitur yang krusial, data latih lebih sedikit, berbiaya komputasi murah, dan lebih mudah diinterpretasi; sebaliknya deep learning meniadakan rekayasa fitur manual dan berskala baik, tetapi menuntut dataset besar, mahal secara komputasi, dan sulit diinterpretasi.
- (PDF p. 15): Mekanisme attention meningkatkan beban komputasi model meskipun membantu akurasi (*"The attention mechanism increases the computational load of the model, but it enhances the accuracy rates..."*).
- (PDF p. 16): Tantangan utama mencakup emosi campuran/tersembunyi (*concealed, blended, or feeble*), noise aditif/konvolutif, subjektivitas pelabelan oleh anotator (tingkat pengenalan manusia pun tetap di bawah 90%), ketergantungan konteks dan budaya/bahasa, serta kerentanan DNN terhadap overfitting.

## Explicit Limitations

Author statement:
- (PDF pp. 16-17): Tidak ada konsensus definisi emosi maupun himpunan fitur universal; teknik seleksi fitur berbasis *wrapper* mahal secara komputasi sedangkan *filter* berisiko membuang fitur relevan; CNN/kNN/SVM melambat pada dataset besar; dan gangguan multi-pembicara (*multi-speech*) sering diabaikan.

Analytical observation:
- **Batas waktu cakupan (2021):** Terbit awal 2021, sebelum gelombang *large speech SSL transformers* (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`) mendominasi SER.
- **Keterbatasan ekstraksi tabel & ketergantungan sekunder:** Table 1 & Table 3 berupa grafis tersemat; selain itu beberapa klaim dalam teks (mis. "97% accuracy" atau "97.1% EmoDB") dikutip dari studi primer berprotokol berbeda tanpa menyertakan apakah split-nya *speaker-independent*. **Tidak boleh** mengutip angka studi primer tersebut sebagai fakta eksperimental dari Wani et al. (2021).

## Critical Appraisal

- **Kualitas sebagai landasan teori BAB II:** Sangat kuat sebagai referensi definisi konseptual SER, taksonomi fitur *local (segmental)* vs *global (supra-segmental)*, preprocessing sinyal (framing, windowing, VAD, Z-norm), serta argumen ketidakmerataan distribusi emosi dan subjektivitas anotasi (<90%).
- **Apa yang tidak didukung:** Tidak mendukung klaim modern mengenai *SSL foundation models*, MIL, maupun perbandingan efisiensi CPU/RAM inferensi aktual.

## Implications for Proposed Study

- **Justifikasi BAB II tentang non-stationarity & ketimpangan temporal (`ev-wani-24-03`):** Pernyataan eksplisit bahwa fitur emosional tidak terdistribusi merata sepanjang ucapan mendukung premis dasar pemecahan utterance menjadi *candidate chunks* dan seleksi segmen alih-alih mengasumsikan seluruh segmen setara.
- **Justifikasi fitur ringan pra-backbone & kehati-hatian overhead (`ev-wani-24-06`):** Menjelaskan dasar teoritis fitur prosodik/MFCC/TEO untuk selector ringan, sekaligus memperingatkan bahwa attention menambah beban komputasi (*computational load*) sehingga overhead selector wajib diukur eksplisit terhadap penghematan backbone (RQ2).
- **Rujukan primer penting yang disebut di dalam survei:** Mirsamadi et al. (2017, `[69]`, RNN local attention) - belum ada di korpus lokal (usulan lead opsional bila diperlukan untuk latar attention SER); Mustaqeem et al. (2020, `[96]`) - sudah tersedia sebagai ID `04`.

## Relevance to SER Segment Selection Study

Landasan teori SER klasik (G1): menyediakan definisi *paralinguistic SER*, model emosi kategorikal vs atribut, struktur fitur segmental vs supra-segmental, preprocessing (VAD/Z-norm), dan justifikasi ketidakmerataan sinyal emosi antar-segmen.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-wani-24-01` | `CLM-SER-24-01` | 2 | Section I | "A classification of methodologies that process and at the same time characterize speech signals to identify emotions embedded in them is an SER system." | `author statement` |
| `ev-wani-24-02` | `CLM-SER-24-02` | 3 | Section II-A | "Attribute emotion models describe some dimensions with individual variables, determine emotions as per given dimensions, and categorical emotion models characterize a rundown of classes of disjunctive emotions from each other." | `author statement` |
| `ev-wani-24-03` | `CLM-SER-24-03` | 5 | Section II-D | "The significance of these fixed features originates from the certitude that emotional features are not consistently appropriated over all the points of the speech signal." | `author statement` |
| `ev-wani-24-04` | `CLM-SER-24-04` | 5 | Section II-C | "Three sections are included in utterance: unvoiced speech, voiced speech, and silence." | `author statement` |
| `ev-wani-24-05` | `CLM-SER-24-05` | 6 | Section II-D | "Prosodic features are extricated from massive units and, thus, are long-term features. These features are the ones passing on unique properties of emotional substance for speech emotion recognition. Energy, duration, and fundamental frequency are some characteristics on which broadly utilized prosodic features are based." | `author statement` |
| `ev-wani-24-06` | `CLM-SER-24-06` | 15 | Section III | "The attention mechanism increases the computational load of the model, but it enhances the accuracy rates as well as the model's performance." | `author statement` |
| `ev-wani-24-07` | `CLM-SER-24-07` | 16 | Section IV | "After the utterances are recorded, the speech data is labeled by human annotators. However, there is no doubt that the speaker's actual emotion might vary from the one perceived by the human annotator. Even for human annotators, the recognition rates stay lower than 90%." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-09
