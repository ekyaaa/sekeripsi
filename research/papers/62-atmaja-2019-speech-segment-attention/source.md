# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/62%20-%20Atmaja%20%282019%29%20-%20speech%20segment%20attention.pdf) · [sumber resmi](https://dspace.jaist.ac.jp/dspace/bitstream/10119/16077/1/2975.pdf).

## Total PDF Pages

6 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Paper SER dengan penghapusan silence sebelum ekstraksi akustik dan BLSTM attention untuk agregasi representasi. PDF p. 3–5 (p. 1 sampul JAIST). Pemotongan berdasarkan amplitudo/silence, dengan 100 frame fitur sebagai bentuk input BLSTM. Attention tahap downstream. Tidak melatih scorer teacher berbasis hard budget dan tidak memakai encoder SSL besar.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 3 (Sec. III) membahas posisi penghapusan silence.
- PDF p. 5 (Sec. V) membahas panjang input classifier.

## Tables & Figures Relevant to Thesis

IEMOCAP empat kelas dan perbandingan pipeline dengan/ tanpa silence removal, LSTM/BLSTM dan attention (PDF p. 2, 4–5). Weighted/unweighted accuracy sesuai Tabel. Tidak ada latency E2E CPU yang mendukung dugaan ekonomisnya segment removal.
