# Paper Source Notes

## Access Status

Full-text local PDF verified. `LOCAL_ONLY` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/54%20-%20Shen%20%282025%29%20-%20attribution%20reliability.pdf) · [sumber resmi](https://www.isca-archive.org/interspeech_2025/shen25b_interspeech.pdf).

## Total PDF Pages

5 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Audit reliabilitas attribution lintas fine-tuning seed pada wav2vec2-base. PDF p. 2–3. Attribution gradient (saliency dan integrated gradients) serta perturbasi (LIME dan feature ablation) dibandingkan pada raw waveform atau latent extractors di beberapa granularitas. Top-p dan Jaccard antar model digunakan untuk mengukur inter-seed agreement. Analisis tidak melatih selector ringan dan tidak menetapkan hard inference budget.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 2 (Sec. 1) membahas inter-seed agreement.
- PDF p. 4 (Sec. 5) membahas keterbatasan validitas.

## Tables & Figures Relevant to Thesis

Common Voice (gender/speaker ID) dan Fluent Speech Commands (intent dengan subtask). Sembilan seed, akurasi dan Fleiss kappa untuk prediksi, distribusi ISA untuk penjelasan. PDF p. 3–4, agregasi frame membantu beberapa metode, LIME sering tidak stabil, terutama granularitas yang diuji, dan integrated gradients sering lebih stabil. Hardware/latensi target tidak dilaporkan.
