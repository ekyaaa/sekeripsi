# Paper Source Notes

Catatan struktur sumber langsung dari berkas PDF fisik `articles/proposal/06 - Xia (2020) - Learning Salient Segments for Speech Emotion Recognition.pdf`. **Nomor halaman fisik PDF (1-based)** adalah `1` sampai `13`, berkorespondensi dengan halaman cetak jurnal `151740` sampai `151752`.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0). Seluruh prosa dan persamaan terekstrak dari text layer; `Tables 1-6` dan `Figures 1-6` berformat gambar raster sehingga diinspeksi visual langsung dari render halaman PDF.

## Total PDF Pages

13 (halaman cetak jurnal 151740-151752)

## Abstract (verified summary or excerpt)

Penulis mengusulkan kerangka SER berbasis segmen dengan *attentive temporal pooling* yang menggabungkan DNN (ekstraksi representasi padat + prediksi probabilitas emosi per segmen) dengan modul *attentive temporal pooling* berbasis *auxiliary DNN* dan *Gaussian Mixture Model* (GMM) terdiferensiasi. Utterance dibagi merata menjadi $N$ segmen tumpang tindih ($N = 5$), tiap segmen direpresentasikan oleh `6.902` fitur fungsional openSMILE, seluruh segmen diproses DNN, lalu GMM menghasilkan bobot saliensi lunak untuk mengagregasi probabilitas segmen menggunakan supervisi *utterance-level* saja. Dievaluasi pada RML, EMO-DB, dan IEMOCAP.

## Structure & Key Sections (with 1-based PDF pages)

- **Title, Abstract, Section I. Introduction** (PDF p. 1-3; cetak 151740-151742): Keterbatasan model *utterance-wise*, *frame-wise*, dan *segment-wise* sebelumnya; ringkasan kerangka DNN + auxiliary DNN + GMM; 2 kontribusi utama.
- **Section II. Related Work** (PDF p. 3; cetak 151742): II-A Utterance-wise SER, II-B Frame-wise SER, II-C Segment-wise SER.
- **Section III. Proposed Segment-Wise SER Model with Attentive Temporal Pooling** (PDF p. 3-6; cetak 151742-151745):
  - **III-A Hand-Crafted Audio Features** (PDF p. 4-5): 121 LLDs (window 25 ms, hop 10 ms, Table 1) + segmentasi $N$ segmen adaptif (minimal 300 ms / 30 frame) + 29 fungsional (Table 2) -> `6.902` fitur per segmen; Figure 1.
  - **III-B Segment-Level Emotion Probability Estimation** (PDF p. 5): Shared-weight DNN $Y_n = F_1(V_n; W_1)$ dan softmax $S_n$ (Eq. 1-2).
  - **III-C Attentive Temporal Pooling** (PDF p. 5-6): Auxiliary DNN $\Theta = F_2(Y; W_2)$ memparameterisasi GMM dengan $K$ komponen -> sampling bobot $w_n = H(i_n; \Theta)$ (Eq. 3-5); Figure 2.
  - **III-D Utterance-Level Estimation Aggregation** (PDF p. 6): Weighted average skor softmax segmen + lapisan softmax akhir.
- **Section IV. Experiments and Analysis** (PDF p. 6-11; cetak 151745-151750):
  - **IV-A Emotion Datasets** (PDF p. 6-7): RML (720 sampel, 8 subjek, 6 emosi), EMO-DB (535, 10 aktor, 7 emosi), IEMOCAP (4 emosi *improvised* saja: Happy, Sad, Angry, Neutral).
  - **IV-B Setup** (PDF p. 7): openSMILE 2.3.0, z-norm hanya dari train fold, PyTorch pada 1 NVIDIA 1080 Ti GPU (12 GB), SGD momentum 0.9, batch 16, $N = 5$ segmen, LOSO (RML, EMO-DB) & 5-fold LOSGO (IEMOCAP), WA & UA.
  - **IV-C Experimental Results** (PDF p. 7-11): Contoh visual EMO-DB (Figure 3), Table 3 (utterance baseline), Table 4 (average pooling), Table 5 (attentive temporal pooling), Figure 4 (efek $K \in \{1..4\}$), Figures 5-6 (confusion matrices), Table 6 (perbandingan SOTA).
- **Section V. Conclusion, References, Biographies** (PDF p. 11-13; cetak 151750-151752).

## Tables & Figures Relevant to Thesis

- **Figure 1 & Figure 2** (PDF p. 4, 6): Arsitektur *post-encoder attentive temporal pooling* — mengonfirmasi bahwa `BBNet` (DNN fitur & probabilitas segmen) memproses **seluruh $N$ segmen terlebih dahulu** sebelum `AUNet` + GMM menghitung bobot lunak $w_n$.
- **Table 3** (PDF p. 8, gambar raster, diinspeksi visual): Baseline fitur global seluruh utterance (`RML` WA `69.44%`/UA `68.58%`, `EMO-DB` WA `81.89%`/UA `81.20%`, `IEMOCAP` WA `64.52%`/UA `57.22%`).
- **Table 4** (PDF p. 8, gambar raster, diinspeksi visual): Segment-level DNN + Average Pooling (`RML` WA `70.30%`/UA `68.61%`, `EMO-DB` WA `83.82%`/UA `82.61%`, `IEMOCAP` WA `67.51%`/UA `59.23%`).
- **Table 5** (PDF p. 9, gambar raster, diinspeksi visual): Segment-level DNN + Attentive Temporal Pooling ($K = 3$: `RML` WA `73.15%`/UA `71.97%`, `EMO-DB` WA `85.73%`/UA `84.89%`, `IEMOCAP` WA `69.37%`/UA `60.66%`).
- **Table 6** (PDF p. 11, gambar raster, diinspeksi visual): Perbandingan dengan SOTA pada RML, EMO-DB, dan IEMOCAP.
