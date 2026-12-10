# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, IEEE Access VoR)

## Total PDF Pages

20 (nomor halaman cetak: 47795-47814; offset: `printed_page = pdf_page + 47794`)

## Abstract (verified summary or excerpt)

Survei ini menelaah komponen desain sistem Speech Emotion Recognition (SER), meliputi model emosi (kategorikal vs atribut/dimensional), korpus suara (spontaneous, acted, elicited), tahap preprocessing, ekstraksi fitur akustik (prosodik, spektral termasuk MFCC/LPCC/GFCC, kualitas suara, Teager Energy Operator), klasifikasi tradisional vs deep learning, serta tantangan terbuka seperti ambiguitas label subjektif, noise, variabilitas lintas bahasa/budaya, dan overfitting (PDF pp. 1-3, 16).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section I Introduction (PDF pp. 1-2 / printed pp. 47795-47796): informasi linguistik vs paralinguistik pada ucapan, definisi dasar SER, serta peran fitur yang *salient*.
- Section II Speech Emotion Recognition System (PDF pp. 2-11 / printed pp. 47796-47805):
  - `II-A Emotional Models` (PDF pp. 2-3): model *Attributes* (dimensional) vs *Categorical*.
  - `II-B Databases` (PDF pp. 3-4): *spontaneous*, *acted*, *elicited*, plus Table 1 (embedded image).
  - `II-C Speech Processing` (PDF pp. 4-5): preprocessing, framing (20-30 ms, overlap 30-40%), Hamming window, VAD (voiced/unvoiced/silence), Z-normalization, noise reduction, feature selection.
  - `II-D Speech Features` (PDF pp. 5-6): *global* (supra-segmental) vs *local* (segmental/short-term) serta alasan ketidakmerataan sinyal emosi sepanjang waktu; prosodik, spektral (MFCC, LPCC, GFCC), kualitas suara (HNR, jitter, shimmer), dan TEO.
  - `II-E Classifiers` (PDF pp. 6-11): GMM, HMM, SVM, ANN, KNN, DBN/DBM/RBM, RNN, LSTM, CNN.
- Section III Review of Speech Emotion Recognition (PDF pp. 11-16 / printed pp. 47805-47810): perbandingan tradisional vs DL (Table 2, PDF p. 11, embedded table) dan sintesis studi primer termasuk local attention (Mirsamadi et al. [69]), segment selection (Mustaqeem et al. [96]), dan attention head fusion (Xu et al. [100]).
- Section IV Challenges (PDF pp. 16-17 / printed pp. 47810-47811): emosi campuran/lemah, noise konvolutif/background, biaya wrapper feature selection, perbedaan persepsi anotator (<90% human rate), lintas bahasa, kelambatan CNN/kNN/SVM, overfitting, dan multi-speech separation.
- Section V Conclusion & References (PDF pp. 17-20 / printed pp. 47811-47814): 109 referensi.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): diagram blok sistem SER umum (sinyal -> preprocessing -> feature extraction/selection -> classification).
- Table 1 (PDF p. 4, *embedded graphic*): daftar database SER terkemuka.
- Table 2 (PDF p. 11, *embedded graphic*, diinspeksi visual): perbandingan *Deep-Learning Classifiers* (tanpa feature engineering manual, perlu dataset besar, mahal, sulit diinterpretasi) vs *Traditional Classifiers* (feature engineering krusial, butuh lebih sedikit data, murah secara komputasi, lebih mudah diinterpretasi).
- Table 3 (PDF pp. 12-14, *embedded graphic*): ringkasan survei database dan teknik klasifikasi dari studi primer.
