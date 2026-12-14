# Paper Source Notes

## Access Status

Full-text local PDF verified. `PUBLIC_ALLOWED` pada versi yang diunduh. [PDF di korpus](../../../articles/proposal/66%20-%20Shao%20%282021%29%20-%20transmil.pdf) · [sumber resmi](https://arxiv.org/pdf/2106.00908).

## Total PDF Pages

15 halaman fisik 1-based. Halaman sampul repositori, bila ada, termasuk hitungan.

## Abstract (verified summary)

Correlated MIL untuk klasifikasi whole-slide; instance patch diekstrak fitur terlebih dahulu, lalu interaksi self-attention Nyström dan PPEG spasial dengan token bag. PDF p. 3–6, Fig. 1 dan Sec. 3. Label slide/supervisi lemah, fitur dari ResNet-50 pralatih, tanpa teacher importance. Hard drop patch latar pada preprocessing berdasarkan saturasi, tanpa learned hard budget.

## Structure & Key Sections (with 1-based PDF pages)

- PDF p. 1 (Abstract) membahas korelasi antar instance.
- PDF p. 1 (Abstract) membahas peran fitur spasial.

## Tables & Figures Relevant to Thesis

CAMELYON16, TCGA-NSCLC dan TCGA-RCC. AUC, accuracy/convergence dan ablation PPEG/struktur p. 6–9. Pengurangan biaya attention tidak mengukur praseleksi sebelum ekstraktor serta tidak berangkat dari akustik.
