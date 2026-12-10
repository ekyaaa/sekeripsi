# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, IEEE Access VoR)

## Total PDF Pages

31 (nomor halaman cetak: 151122-151152; offset: `printed_page = pdf_page + 151121`)

## Abstract (verified summary or excerpt)

Survei ini meninjau database emosi suara (acted, elicited, natural), teknik ekstraksi fitur (LLDs seperti MFCC, LPC, pitch, prosodik, spektral, kualitas suara, artikulatori, linguistik), dan model klasifikasi tradisional (SVM, RF, GMM, k-NN, ANN) hingga deep learning (CNN, LSTM, RNN, autoencoder), serta menyoroti kebutuhan pemrosesan real-time, model ringan untuk sumber daya terbatas, dan ketangguhan terhadap variabilitas bahasa/noise (PDF pp. 1-2, 24-26).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section I Introduction (PDF pp. 1-2 / printed pp. 151122-151123): definisi SER, korelasi pita akustik (energi, pitch, laju bicara), tantangan noise/variabilitas penutur/budaya/subjektivitas, serta urgensi *real-time & lightweight models*.
- Section II Speech Emotion Recognition Beyond HCI (PDF pp. 2-4 / printed pp. 151123-151125): aplikasi non-HCI (riset pasar, pemantauan kesehatan mental, keamanan, pendidikan, voice assistants, gaming) beserta pertimbangan privasi/etika.
- Section III Databases (PDF pp. 4-7 / printed pp. 151125-151128): pengelompokan *acted*, *elicited*, *natural* dan Table 1 (hal. 7).
- Section IV Speech Features (PDF pp. 7-17 / printed pp. 151128-151138): fitur *local* vs *global*, lima kategori fitur (Prosodic, Acoustic, Spectral, Articulatory, Linguistic/Face/Discourse), Table 2-15 (*embedded graphics*).
- Section V Classifiers (PDF pp. 17-25 / printed pp. 151138-151146): ML tradisional dan DL (CNN, DNN, RNN, LSTM, Autoencoder), Table 16-22 (*embedded graphics*).
- Section VI Critical Review and Open Problems & References (PDF pp. 24-31 / printed pp. 151145-151152): keterbatasan dataset akting vs spontan, dominasi fitur lama vs representasi deep learned, kesenjangan bahasa ber-sumber daya rendah, dan 4 masalah terbuka.

## Tables & Figures Relevant to Thesis

- Table 1-3 & Table 9-20 (PDF pp. 7-24, *embedded graphics*): daftar studi database, fitur, dan klasifikasi SER klasik.
- Table 21 & Table 22 (PDF p. 25, *embedded graphic*, diinspeksi visual): distribusi studi DL (CNN 5, DNN 5, RNN 6, LSTM 7, Autoencoder 5; total 28 entri) dan perbandingan kualitatif akurasi vs kecepatan vs kompleksitas komputasi (termasuk Mirsamadi et al. [11] RNN with Attention vs GMM).
