# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, IEEE Access VoR)

## Total PDF Pages

19 (nomor halaman cetak: 117327-117345; offset: `printed_page = pdf_page + 117326`)

## Abstract (verified summary or excerpt)

Survei ini mengulas transisi teknik SER dari metode machine learning tradisional menuju teknik deep learning (DNN, DBM/RBM, RNN/LSTM, RvNN, DBN, CNN, Autoencoder), membandingkan alur tradisional vs deep learning, serta merangkum database ucapan emosional, kategori emosi diskrit vs ruang kontinu 2D/3D, dan tantangan komputasi serta real-time deployment (PDF pp. 1-6, 15).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section I Introduction (PDF pp. 1-2 / printed pp. 117327-117328): konteks HCI, model emosi diskrit vs ruang 3D (arousal, valence, potency), fitur energi/prosodik/vocal tract, klasifikasi linear vs non-linear, serta perbandingan ringkas CNN vs RNN/LSTM.
- Section II Traditional Techniques for SER (PDF pp. 2-5 / printed pp. 117328-117331): preprocessing & enhancement (`II-A`), short-term vs long-term features & segmentasi (`II-B`), ukuran akustik & kontinum spontan vs acted (`II-C`, Fig. 2 ruang 2D arousal-valence), klasifikasi linear vs non-linear (`II-D`, Table 3), dan 3 jenis database (`Simulated`, `Induced`, `Natural`, `II-E`, Table 4).
- Section III Need of Deep Learning Techniques for SER (PDF pp. 5-6 / printed pp. 117331-117332): keterbatasan GMM/HMM, keunggulan DL dalam representasi paralel, perbandingan alur tradisional vs DL (Fig. 4), dan biaya komputasi real-time.
- Section IV Deep Learning Techniques for SER (PDF pp. 6-9 / printed pp. 117332-117335): formulasi matematis dan arsitektur DBM/RBM (`IV-A`), RNN (`IV-B`), RvNN (`IV-C`), DBN (`IV-D`), CNN (`IV-E`), dan AE/SAE/VAE (`IV-F`).
- Section V Summary of the Literature, Discussion and Future Directions (PDF pp. 9-15 / printed pp. 117335-117341): Table 6-7 (*embedded graphics*) dan sintesis studi CNN, RNN/BLSTM, hybrid CNN-RNN, serta *salient features* (Mao et al. `[121]`).
- Section VI Conclusion & References (PDF pp. 15-19 / printed pp. 117341-117345): 133+ referensi.

## Tables & Figures Relevant to Thesis

- Figure 2 & Figure 3 (PDF p. 4, diinspeksi visual): ruang emosi 2D (arousal vs valence) serta kontinum tingkat kesulitan korpus (*Acted/Read [Easy] -> Elicited [Medium] -> Real-life [Difficult]*).
- Figure 4 & Table 5 (PDF p. 6, diinspeksi visual): perbedaan alur ML tradisional (ekstraksi fitur manual + klasifikasi terpisah) vs alur DL (*end-to-end*); Table 5 perbandingan kNN/LDA/SVM/RDA/DCNN dari Sidorov et al. `[56]`.
- Table 6 & Table 7 (PDF pp. 10-14, *embedded graphics*): ringkasan teknik DL untuk SER beserta fitur, dataset, dan catatan arah masa depan.
