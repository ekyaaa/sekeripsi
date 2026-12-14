# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/65%20-%20Burges%20%282005%29%20-%20ranknet.pdf) · [sumber resmi](https://www.microsoft.com/en-us/research/wp-content/uploads/2005/08/icml_ranking.pdf).

## Total PDF Pages

8 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Probabilitas ranking pasangan sigmoid atas selisih skor. PDF p. 2–3, Sec. 2, cross-entropy dengan target preferensi; untuk target keras i>j loss menjadi softplus dari selisih negatif. Skor scalar per dokumen bisa langsung diurutkan ketika inferensi.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 1 (Abstract) membahas cost ranking.
- PDF p. 5 (Sec. 5) membahas hard target probabilitas.

## Tables & Figures Relevant to Thesis

P. 4–7, data sintetik dan web retrieval. Pairwise accuracy dan NDCG, studi label target keras vs campuran dan timing pelatihan Table 6. Tidak mengukur kualitas klasifikasi waveform atau timing selector pada proxy.
