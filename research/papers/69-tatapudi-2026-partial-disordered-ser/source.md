# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/69%20-%20Tatapudi%20%282026%29%20-%20partial%20disordered%20ser.pdf) · [sumber resmi](https://link.springer.com/content/pdf/10.1007/s10791-026-10256-0.pdf).

## Total PDF Pages

28 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Robustness SER ketika input terpotong atau tidak berurutan. Arsitektur CNN–BiLSTM–Transformer dari MFCC dan PDSAS berupa augmentasi training dengan crop, mask, shuffle, dropout dan transformasi lain (p. 7–12). Seluruh pipeline task dilatih; tidak memiliki cheap per-input hard selector atau teacher ranking pra-encoder. Sample distinction raw audio crop versus permutasi/mask frame fitur perlu dijaga. Perturbasi augmentasi mengubah beberapa faktor sekaligus.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 10 (Sec. 3.4.1) membahas crop acak dalam augmentasi.
- PDF p. 19 (Sec. 4.1) membahas augmentasi sebelum evaluasi jumlah sampel.

## Tables & Figures Relevant to Thesis

CREMA-D 7.442 rekaman, enam emosi, augmentasi menjadi 59.536 sampel, lima fold. Table 6–7 p. 21–22, penulis melaporkan accuracy 93,2% dan F1-score 92,5%. Tipe F1 dan perbandingan protokol belum sepadan dengan Macro-F1 pilot. Klaim speaker-independent ada dalam abstrak, tetapi batas grouping actor dan turunan augmentasi per split tidak dapat ditegakkan dari hitungan fold yang diberikan. Tidak ada latensi CPU atau actual-sample retention sepadan dengan pilot.
