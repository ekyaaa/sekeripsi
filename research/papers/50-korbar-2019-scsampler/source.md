# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/50%20-%20Korbar%20%282019%29%20-%20scsampler.pdf) · [sumber resmi](https://openaccess.thecvf.com/content_ICCV_2019/papers/Korbar_SCSampler_Sampling_Salient_Clips_From_Video_for_Efficient_Action_Recognition_ICCV_2019_paper.pdf).

## Total PDF Pages

11 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Memotong biaya klasifikasi video panjang dengan memilih cuplikan sebelum jaringan visual 3D. PDF p. 3–5, Fig. 1 dan Eq. 1–4. Skor SAL-RANK dilatih dari perbandingan confidence label video yang benar pada sepasang klip menurut classifier aksi pralatih. Loss pasangan memakai margin. Alternative AC memakai label aksi secara langsung. Sampler visual memanfaatkan RGB resolusi rendah dan motion vectors, sampler audio memakai mel-spectrogram audio terkait klip. Inference memberi skor seluruh kandidat dengan sampler saja lalu mengirim K klip ke classifier dan merata prediksi; tidak menyambung input dan tidak membutuhkan teacher pada klip yang dibuang.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 4 (Sec. 3.2.2) membahas saliency ranking menurut classifier.
- PDF p. 5 (Sec. 3.3.2) membahas sampler audio memakai target ranking.

## Tables & Figures Relevant to Thesis

Sports1M video panjang dan Kinetics video pendek, K=10 pada tabel utama, akurasi kelas aksi dan waktu kumulatif evaluasi GPU. Table 1 p. 6, ir-CSN-152 84,0%/0,9 hari vs 77,0%/14 hari dense. Table 2 dan 5 memperlihatkan sensitivitas durasi dan pilihan sampler. Table 4 p. 8 memakai 32 GPU. Random, uniform, posisi empiris dan oracle tersedia.
