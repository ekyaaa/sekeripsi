# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, Version of Record)

## Total PDF Pages

6 (printed proceedings pages 1042-1047)

## Abstract (verified summary or excerpt)

Presents real-time speech emotion and text sentiment modules for an interactive empathetic dialogue system. For SER, bypasses handcrafted feature extraction (which authors state causes decoding delay) by running a single-filter raw-waveform CNN on 8 kHz audio, achieving 65.7% average binary accuracy across 6 emotion categories on a custom TED-LIUM v2 subset (vs 61.2% linear SVM on IS09 openSMILE features) and 162 ms average CPU processing time on >13 s utterances (~13 ms/s of speech) on a commercial Intel i5 laptop.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2; pp. 1042-1043): Empathetic dialogue motivation; feature engineering latency motivation.
- Section 2 Speech Recognition (PDF p. 2; p. 1043): Kaldi DNN-HMM ASR (1,385 h speech, 7.6% clean WER).
- Section 3 Real-Time Emotion Recognition from Time-Domain Raw Audio Input (PDF p. 2-3; pp. 1043-1044): TED-LIUM v2 emotion dataset (Section 3.1), 8 kHz single-filter CNN architecture (Section 3.2, Fig. 1 p. 3), linear time scaling with audio length.
- Section 4 Sentiment Inference from Speech and Text (PDF p. 3-4; pp. 1044-1045): Text CNN over Word2Vec embeddings (outside acoustic SER scope).
- Section 5 Experiments (PDF p. 3-5; pp. 1044-1046): Binary one-vs-random setup in Theano, IS09+LibSVM baseline, Table 1 SER accuracy, **Section 5.2.1 CPU timing benchmark on Lenovo X250 Intel i5 laptop** (1-filter vs 2-filter CNN).
- Section 6 Conclusion & References (PDF p. 5-6; pp. 1046-1047).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): Single-filter raw-waveform CNN architecture (8 kHz -> 25 ms conv window / 6 ms stride -> max pooling -> FC -> softmax).
- Table 1 (PDF p. 3): Per-class binary classification accuracy (%) comparing openSMILE IS09 + linear SVM (`61.2%` avg) vs 1-filter raw-audio CNN (`65.7%` avg) across 6 TED-LIUM emotion categories.
