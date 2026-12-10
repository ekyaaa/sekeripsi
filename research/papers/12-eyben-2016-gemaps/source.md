# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 3.0, Version of Record)

## Total PDF Pages

13 (printed journal pages 190-202)

## Abstract (verified summary or excerpt)

Proposes two standardized minimalistic acoustic parameter sets for automatic voice analysis and affective computing: GeMAPS (18 LLDs, 62 parameters) and eGeMAPS (25 LLDs, 88 parameters), selected via physiological voice-production relevance, empirical value in prior studies plus automatic extractability, and theoretical significance. Implemented publicly in openSMILE 2.2 and benchmarked against large brute-force INTERSPEECH challenge sets (384 to 6,373 parameters) across six affective speech corpora.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1 Introduction (PDF p. 1-2; journal pp. 190-191): Motivation for standardized minimalistic parameter set, interpretability, and reduced overfitting vs brute-force sets.
- Section 2 Related Work (PDF p. 2-3; journal pp. 191-192): Literature evidence on prosodic (F0, loudness), spectral slope/shape, cepstral (MFCC 1-4), formant, and voice-quality cues; noise/reverberation degradation of prosody vs spectral shape.
- Section 3 Acoustic Parameter Recommendation (PDF p. 3-5; journal pp. 192-194):
  - Section 3.1 Minimalistic Parameter Set (PDF p. 4): 18 LLDs, smoothing, functionals, 6 temporal features -> 62 parameters.
  - Section 3.2 Extended Parameter Set (PDF p. 4-5): +7 LLDs (MFCC 1-4, spectral flux, F2-F3 bandwidth) + functionals + equivalent sound level -> 88 parameters (eGeMAPS).
- Section 4 Baseline Evaluation (PDF p. 5-8; journal pp. 194-197): Six corpora (FAU AIBO, TUM-AVIC, EMO-DB, GEMEP, GeSiE, VAM), binary arousal/valence mapping, LOSO CV with linear SVM (17 C values, speaker standardization, upsampling), comparison with IS09-ComParE.
- Section 5 Discussion and Conclusion (PDF p. 8; journal p. 197): Automatic extractability constraint ("in clean acoustic conditions"), binary classification scope, future glottal/inverse-filtering directions.
- Appendix 6.1 Implementation Details (PDF p. 8-11; journal pp. 197-200): openSMILE 2.2 algorithmic definitions, frame/window lengths (60 ms vs 20 ms / 25 ms, 10 ms hop), SHS F0 + Viterbi, jitter, shimmer, auditory loudness, LEq, HNR, spectral slope, Hammarberg index, Alpha ratio, LP formants, MFCC 1-4, spectral flux.
- Appendix 6.2 Detailed Results & References (PDF p. 10-13; journal pp. 199-202): SVM complexity curves (Figs. 1-5) and 68 references.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 6; journal p. 195): Mapping of corpus-specific emotion categories across 6 datasets to binary Activation (low/high) and Valence (negative/positive).
- Table 2 (PDF p. 7; journal p. 196): Averaged LOSO binary Arousal and Valence UAR (%) across 5 corpora (excluding FAU AIBO) and top 9 SVM C values (>= 0.0025): GeMAPS (79.59 / 65.32), eGeMAPS (79.71 / 66.44) vs IS09-ComParE (76.08-78.00 / 64.44-67.17).
- Table 3 (PDF p. 7; journal p. 196): Per-database best-C UAR (%) for categorical emotions and binary Arousal/Valence comparing best large feature set vs GeMAPS vs eGeMAPS.
- Figures 1-5 (PDF p. 10-11; journal pp. 199-200): UAR vs SVM complexity C across TUM-AVIC, EMO-DB, GEMEP, GeSiE, and VAM showing sensitivity of compact sets to classifier tuning.
