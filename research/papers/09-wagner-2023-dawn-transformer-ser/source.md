# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY-NC-SA 4.0 via arXiv:2203.07378v4)

## Total PDF Pages

20 (halaman fisik 1-20 sesuai nomor halaman cetak 1-20)

## Abstract (verified summary or excerpt)

Paper ini mengevaluasi secara sistematis varian pra-latih `wav2vec 2.0` dan `HuBERT` (base dan large, beragam korpus pra-latih) yang di-fine-tune untuk SER dimensional (arousal, dominance, valence) pada MSP-Podcast, dengan pengujian *cross-corpus* pada IEMOCAP dan MOSI. Studi meneliti kebenaran (CCC), generalisasi, ketangguhan (*robustness*), keadilan (*group & individual fairness*), peran informasi linguistik implisit, freeze vs fine-tuning, dan efisiensi (stabilitas konvergensi, pruning lapisan Transformer dari 24 menjadi 12, serta fraksi data latih), mencapai CCC valence `0.638` pada MSP-Podcast tanpa masukan teks eksplisit (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section 1 Introduction (PDF pp. 1-2): paradoks dimensi vs kategori, aliran linguistik vs paralinguistik, dan tujuan evaluasi holistik.
- Section 2 Related Work (PDF pp. 2-3): Table 1 sintesis 22 baris studi kategorikal 4 kelas IEMOCAP (wav2vec 2.0/HuBERT, base vs large, FT-SR, FT-D) dan 5 observasi umum, serta perbandingan studi dimensional (Srinivasan et al.).
- Section 3 Experimental setup (PDF pp. 3-6):
  - `3.1 Pre-trained models` (PDF pp. 3-4): 7 model SSL (`w2v2-b`, `hubert-b`, `w2v2-L`, `hubert-L`, `w2v2-L-robust`, `w2v2-L-vox`, `w2v2-L-xls-r`, Table 2).
  - `3.2 Architecture` (PDF pp. 4-5): average pooling lapisan terakhir + 1 hidden + output layer, CNN dibekukan & Transformer di-fine-tune (*partial fine-tuning*), CCC loss 5 epoch, vs baseline `CNN14` dari awal (60 epoch, log-Mel).
  - `3.3 Datasets` (PDF p. 5): MSP-Podcast v1.7 (62h train, 21h test-1 12,902 sampel / 60 spk), IEMOCAP penuh (10,039 sampel, 12h, cross-corpus), MOSI test (685 sampel, 1h, sentiment).
  - `3.4 Evaluation` (PDF p. 6): definisi CCC, 5 augmentasi robustness (ESC-50 noise 0/10/20 dB, speed-up segment, fade), dan gender fairness score.
- Section 4 Evaluation (PDF pp. 6-14): 11 sub-pertanyaan (`4.1` valence gap, `4.2` fusi teks BERT, `4.3` ucapan sintesis & peringatan kebocoran skrip IEMOCAP, `4.4` freeze vs fine-tuning, `4.5` cross-corpus, `4.6` pengaruh data pra-latih, `4.7` ukuran model base vs large, `4.8` robustness, `4.9` gender fairness, `4.10` speaker-level fairness, `4.11` random init & t-SNE).
- Section 5 Efficiency (PDF pp. 14-16): `5.1` konvergensi 5 vs 60 epoch, `5.2` top-layer pruning 24 -> 12/10/8/6 lapisan, `5.3` reduksi fraksi data latih (5%-100%).
- Section 6 Summary & Section 7 Conclusion (PDF pp. 16-17).
- Section 8 References (PDF pp. 17-20).

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 2): rangkuman 4-class IEMOCAP UAR/WAR untuk wav2vec 2.0 & HuBERT (termasuk catatan kaki `**` koreksi hasil SI vs SD pada Wang et al. [20]).
- Table 2 (PDF p. 4): perbandingan 7 varian SSL (`95M` base 12L/768d vs `317M` large 24L/1024d, 960h hingga 436k h).
- Figure 2 (PDF p. 7): CCC in-domain (MSP-Podcast) & cross-corpus (IEMOCAP, MOSI) untuk 7 model SSL + CNN14.
- Figure 4 (PDF p. 8) & Figure 5 (PDF p. 9): efek *fine-tuning* vs *frozen* Transformer (`CCC_ft - CCC_frz`), menunjukkan lompatan valence hingga `+0.235` dan hilangnya korelasi pada ucapan sintesis saat dibekukan.
- Figure 8 (PDF p. 12): ketimpangan performa per penutur (*individual fairness*) pada 19 penutur MSP-Podcast (`>= 200` sampel, bootstrap 1000x).
- Figure 12 (PDF p. 15): *top-layer pruning* pada `w2v2-L-robust` (6, 8, 10, 12, 24 lapisan) -> 12 lapisan (`w2v2-L-robust-12`) tanpa penurunan CCC.
