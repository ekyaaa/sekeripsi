# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/34 - Mao (2019) - Deep Learning of Segment-Level Feature Representation with MIL.pdf`. Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)**, disertai padanan nomor halaman cetak prosiding (1686-1690).

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, ISCA Copyright, free-to-read non-CC)

## Total PDF Pages

5 (printed proceedings pages 1686-1690)

## Abstract (verified summary or excerpt)

Penulis menggabungkan pembelajaran representasi fitur berbasis *deep learning* dengan kerangka *Multiple Instance Learning* (MIL) untuk pengenalan emosi ucapan tingkat utterance. Sistem terlebih dahulu mengklasifikasikan status emosi tiap segmen menggunakan dua arsitektur DNN: `SegMLP` (dari fitur perseptual manual IS09) dan `SegCNN` (dari 64-bin *log Mel filterbanks*), lalu mengagregasi keputusan tingkat segmen menjadi klasifikasi tingkat utterance. Eksperimen pada CASIA dan IEMOCAP menunjukkan bahwa agregasi keputusan tingkat segmen melampaui statistik LLD seluruh utterance, dan pembelajaran fitur otomatis (`SegCNN`) mengungguli fitur manual (`SegMLP`) (PDF p. 1 / printed p. 1686).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction** (PDF p. 1-2 / printed p. 1686-1687): Keterbatasan fitur LLD dinamis vs global, motivasi unit segmen, ketiadaan label segmen pada korpus SER, dan formulasi MIL (utterance = bag, segment = instance).
- **Section 2: Methods** (PDF p. 2-3 / printed p. 1687-1688):
  - **2.1 Segment-level features** (PDF p. 2): `2.1.1 Perceptual features` (384 fitur IS09 via openSMILE, Table 1) dan `2.1.2 Log Mel filterbanks` (64-bin, STFT window 25 ms, hop 10 ms, FFT 512).
  - **2.2 Segment-level emotion classification** (PDF p. 2): Strategi *Single Instance Learning* (SIL), arsitektur `SegMLP` dan `SegCNN`, output softmax $q$ (Eq. 1), analisis variasi probabilitas lintas segmen (Figure 2).
  - **2.3 Utterance-level emotion classification** (PDF p. 2-3): Ekstraksi $14 \times K$ fitur statistik probabilitas segmen (Eq. 2-6) dan klasifier tahap kedua (ELM, RF, SVM).
- **Section 3: Speech Corpora** (PDF p. 3 / printed p. 1688): CASIA (7.200 utterances, 4 penutur, 6 emosi) dan IEMOCAP (5.347 utterances, 10 penutur, 4 emosi: anger, happiness, neutral, sadness; majority agreement $\ge 2/3$).
- **Section 4: Experiments and results** (PDF p. 3-4 / printed p. 1688-1689): Durasi segmen 335 ms (32 frame, shift 30 ms), arsitektur `SegMLP`/`SegCNN` (Figure 3), protokol SD/SI CV, Tables 3-4, confusion matrices (Figure 4).
- **Section 5: Conclusions** (PDF p. 4 / printed p. 1689): Ringkasan temuan dan keterbatasan (semua segmen dipakai untuk melatih klasifier segmen; *segment selection* ditunda ke riset mendatang).
- **Section 6: References** (PDF p. 5 / printed p. 1690): 39 referensi.

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 2 / printed p. 1687): Diagram kerangka MIL *instance space paradigm* (`Instances in a Bag` -> `Instance-level Classifier (SegMLP/SegCNN)` -> `Instance-level Decisions` -> `Bag-level Prediction`).
- **Table 1** (PDF p. 2 / printed p. 1687): Komposisi 384 fitur IS09 (16 LLD x 2 termasuk delta, 12 fungsional).
- **Figure 2** (PDF p. 2 / printed p. 1687): Plot probabilitas segmen `SegCNN` sepanjang satu pernyataan CASIA untuk 6 emosi, memperlihatkan fluktuasi probabilitas non-uniform dan segmen yang membingungkan.
- **Equations (2)-(6)** (PDF p. 3 / printed p. 1688): 14 statistik agregasi probabilitas segmen per kelas emosi ($14 \times K$ fitur utterance).
- **Table 2** (PDF p. 3 / printed p. 1688): Ringkasan korpus CASIA dan IEMOCAP.
- **Figure 3** (PDF p. 3 / printed p. 1688): Struktur arsitektur `SegCNN`.
- **Table 3** (PDF p. 4 / printed p. 1689): Perbandingan WA [%] SD dan SI pada CASIA.
- **Table 4** (PDF p. 4 / printed p. 1689): Perbandingan UA [%] dan WA [%] SI pada IEMOCAP.
- **Figure 4** (PDF p. 4 / printed p. 1689): Confusion matrices SD CASIA untuk `SegMLP` dan `SegCNN` (tingkat segmen vs tingkat utterance dengan ELM).
