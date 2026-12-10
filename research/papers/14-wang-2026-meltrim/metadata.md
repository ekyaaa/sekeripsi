# Bibliographic Metadata

## Article ID (from `articles/proposal/article-list.md`)

`14`

## Exact PDF Filename (in `articles/proposal/`)

`14 - Wang (2026) - MelTrim Coarse-to-Fine Data Pruning for Speech Classification.pdf`

## Title (verified from PDF)

MelTrim: Coarse-to-Fine Data Pruning for Speech Classification

## Authors (verified from PDF)

Shaobo Wang, Tianle Niu, Xuan Ouyang, Xintong Li, Zhengkun Ge, Yue Min, Xiaoqian Liu, Hankun Wang, and Linfeng Zhang

## Year

2026 (Findings of the Association for Computational Linguistics: ACL 2026, July 2-7, 2026, pp. 13751-13765)

## Venue (Journal / Conference / Preprint)

Findings of the Association for Computational Linguistics: ACL 2026, pp. 13751-13765

## DOI / arXiv ID

`10.18653/v1/2026.findings-acl.672`

## Publication & Peer-Review Status

Peer-reviewed conference findings (`publishedVersion`, Version of Record; ACL Anthology Open Access under `CC BY 4.0`, `PUBLIC_CC`)

## Priority in Catalog

Utama

## Verification Status

`VERIFIED`

## Attribution Check Notes

- Exact PDF SHA-256 verified against `research/pdf-acquisition-report.md`: `64c2a8ece4f315dcb1489c4db3bc88a0e0b02be5a7f684a03ed9aa832c041346` (15 pages, 865,672 bytes).
- Internal text discrepancy noted: Abstract (PDF p. 1) and Section 1 (PDF p. 2) state "up to a 49.5% improvement in WA on the MEAD dataset", whereas Section 4 Conclusion (PDF p. 8) writes "a 49.5% improvement in weighted accuracy on the M3ED dataset". Table 1 (PDF p. 6) confirms MEAD MelTrim 0.18% WA (51.84%) vs K-Center/SOTA baseline (34.68%) = +49.5% relative gain (whereas on M3ED the highest relative gain vs SOTA baseline is smaller).
- Citations verified: Cites `emotion2vec` (Ma et al., 2024b) and `EmoBox` (Ma et al., 2024a) on PDF p. 1, 5, 10, but does NOT evaluate `Emotion2Vec+ Large` directly (uses Whisper-tiny/base/small/medium for SER and RawNet3 for SID).

## Last Updated

2026-12-09
