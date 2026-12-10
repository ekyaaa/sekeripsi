# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/35 - Mao (2020) - Advancing MIL with Attention Modeling for Categorical SER.pdf` (`arXiv:2008.06667v1`). Berkas tidak mencantumkan nomor halaman cetak prosiding; seluruh rujukan memakai **nomor halaman fisik PDF (1-based)** `1-5`.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, `submittedVersion` `arXiv:2008.06667v1`, 5 halaman)

## Total PDF Pages

5

## Abstract (verified summary or excerpt)

Untuk mengekstrak informasi emosi tingkat segmen dari korpus berlabel lemah (hanya label tingkat utterance), penulis menggunakan kerangka *Multiple Instance Learning* (MIL) guna mempelajari *segment embeddings* melalui CNN, lalu menerapkan tiga model jaringan saraf berbasis *attention* (`D-Single-Att.`, `D-Multi-Att.`, `Feature-Att.`) pada *segment embeddings* tersebut guna memfokuskan perhatian pada bagian paling menonjol (*salient*) dalam utterance panjang. Evaluasi pada CASIA dan IEMOCAP melaporkan performa yang melampaui atau kompetitif dengan metode pembanding (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract & Section 1: Introduction** (PDF p. 1): Formulasi *sequence-to-label*, keterbatasan ketiadaan label segmen, motivasi kombinasi MIL untuk *segment embeddings* + *attention neural networks*, Figure 1.
- **Section 2: Methodology** (PDF p. 2-3):
  - **2.1 MIL-based segment embedding learning** (PDF p. 2): `2.1.1 Log Mel spectrograms` (64-bin, STFT 25 ms/10 ms/512 FFT) dan `2.1.2 Segment embeddings` (SIL label inheritance pada CNN, ekstraksi *penultimate layer* berdimensi 64, Eq. 1, Figure 2).
  - **2.2 Attention-based neural networks** (PDF p. 2-3): `2.2.1 Decision-level single attention` (Eq. 2-3), `2.2.2 Decision-level multiple attention`, `2.2.3 Feature-level attention` (Eq. 4-6, Figure 3).
- **Section 3: Emotion Corpora** (PDF p. 3): CASIA (7.200 utterances, 4 penutur, 6 emosi) dan IEMOCAP (5.531 utterances, 5 sesi / 10 penutur, 4 emosi: angry, happy+excited, neutral, sad).
- **Section 4: Experiments** (PDF p. 3-4):
  - **4.1 Setup** (PDF p. 3): Segmen 335 ms (shift 60 ms), pemotongan/zero-padding pada durasi rata-rata dataset (2.07 s CASIA, 4.55 s IEMOCAP), arsitektur CNN (`{256, 64, K}`), Adam, early stopping, 10-fold CV CASIA & 5-fold LOSO IEMOCAP + *second cross-validation*.
  - **4.2 Baseline systems** (PDF p. 3-4): `CNN-MAX-RF` (Eq. 7), `CNN-AVG-RF`, `CNN-MP` (Eq. 8), `CNN-AP` (Eq. 9).
  - **4.3 Results and analysis** (PDF p. 4): Tables 1-2, Figure 4 (confusion matrices).
- **Section 5: Conclusion** (PDF p. 4): Ringkasan dan keterbatasan eksplisit (semua segmen tetap digunakan secara naif saat melatih klasifier segmen; *segment selection* belum dilakukan).
- **Section 6: References** (PDF p. 5): 24 referensi.

## Tables & Figures Relevant to Thesis

- **Figure 1** (PDF p. 1): Diagram pipeline 2-tahap (log-Mel segmen -> CNN -> segment embeddings -> attention neural network -> utterance label).
- **Figure 2** (PDF p. 2): Contoh keluaran probabilitas CNN per segmen pada berkas CASIA `"Happy liuchanhg 382.wav"`.
- **Equations (2)-(6)** (PDF p. 2-3): Formulasi matematis `D-Single-Att.` dan `Feature-Att.` (normalisasi bobot per kelas $k$ atau per dimensi fitur $d$).
- **Figure 3** (PDF p. 3): Diagram arsitektur detail 3 model attention (`FC: (M, H), Relu`, `FC: (H, H), Relu`, cabang attention Softmax/Sigmoid, cabang classifier/feature Sigmoid/Linear, dan FC output Sigmoid).
- **Table 1 & Table 2** (PDF p. 4): Perbandingan Unweighted Accuracy (`UA [%]`) pada CASIA dan IEMOCAP.
- **Figure 4** (PDF p. 4): Confusion matrices `Feature-Att.` pada CASIA dan IEMOCAP.
