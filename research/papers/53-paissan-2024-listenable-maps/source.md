# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/53%20-%20Paissan%20%282024%29%20-%20listenable%20maps.pdf) · [sumber resmi](https://raw.githubusercontent.com/mlresearch/v235/main/assets/paissan24a/paissan24a.pdf).

## Total PDF Pages

13 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Decoder L-MAC membaca representasi internal classifier pralatih, memprediksi mask pada magnitudo STFT linear dan merekonstruksi audio interpretasi dengan fase asli. Fig. 1 dan Sec. 2 PDF p. 2–4. Loss mendorong confidence kelas prediksi pada bagian masked-in dan menekan confidence pada komplemennya, dengan regularisasi mask. Classifier dibekukan untuk melatih decoder; saat menghasilkan penjelasan tetap perlu classifier atas sinyal asli.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 1 (Abstract) membahas loss mask sufficiency.
- PDF p. 5 (Eksperimen) membahas classifier frozen.

## Tables & Figures Relevant to Thesis

PDF p. 4–9, ESC-50 dengan noise WHAM!, UrbanSound8K dan evaluasi suara/interpretasi sesuai eksperimen. Metrik fidelity/fidelity inverse, deletion dan evaluasi listening. Analisis masking dan sanity check terdapat p. 8–9 dan appendix. Tidak dilaporkan percepatan SER CPU dengan hard cut.
