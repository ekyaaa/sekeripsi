# Paper Analysis

## Research Problem & Objective

Audit relevansi terhadap seleksi segmen *pre-backbone* dan transfer utility teacher dalam Opsi B.

## Methodology & Experimental Setup

Robustness SER ketika input terpotong atau tidak berurutan. Arsitektur CNN–BiLSTM–Transformer dari MFCC dan PDSAS berupa augmentasi training dengan crop, mask, shuffle, dropout dan transformasi lain (p. 7–12). Seluruh pipeline task dilatih; tidak memiliki cheap per-input hard selector atau teacher ranking pra-encoder. Sample distinction raw audio crop versus permutasi/mask frame fitur perlu dijaga. Perturbasi augmentasi mengubah beberapa faktor sekaligus.

## Dataset / Domain / Sample Size and Evaluation Metrics

CREMA-D 7.442 rekaman, enam emosi, augmentasi menjadi 59.536 sampel, lima fold. Table 6–7 p. 21–22, penulis melaporkan accuracy 93,2% dan F1-score 92,5%. Tipe F1 dan perbandingan protokol belum sepadan dengan Macro-F1 pilot. Klaim speaker-independent ada dalam abstrak, tetapi batas grouping actor dan turunan augmentasi per split tidak dapat ditegakkan dari hitungan fold yang diberikan. Tidak ada latensi CPU atau actual-sample retention sepadan dengan pilot.

## Key Findings and Explicit Limitations

Pernyataan penulis yang dijadikan dasar sintesis ditelusuri pada tabel kutipan. Metrik dan kondisi uji terbatas pada rancangan studi tersebut.

## Relevance to SER Segment Selection Study

Kontra-bukti terhadap klaim semua gangguan urutan membuat SER gagal, khusus pada pipeline yang dilatih menghadapi gangguan. Tidak menguji sebab seam dari subset yang sama atau drop-in frozen SSL. Gunakan sebagai alasan melakukan kontrol augmentasi dan head, tanpa membawa angka model ini ke comparison Pareto.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type |
| --- | --- | --- | --- | --- | --- |
| `ev-tatapudi-69-01` | `CLM-SER-69-01` | 10 | Sec. 3.4.1 | "A continuous segment, covering 50–100% of the utterance, is randomly selected:" | `author statement` |
| `ev-tatapudi-69-02` | `CLM-SER-69-02` | 19 | Sec. 4.1 | "This adds more samples to the dataset, given a size of 59,536." | `author statement` |

## Verification Status

`COMPLETE`. Semua kutipan pada tabel cocok pada halaman PDF yang sama di pypdf dan pdftotext.

## Last Updated

2026-12-14
