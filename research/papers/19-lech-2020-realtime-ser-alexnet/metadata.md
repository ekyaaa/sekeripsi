# Bibliographic Metadata

## Article ID (from `articles/proposal/article-list.md`)

`19`

## Exact PDF Filename (in `articles/proposal/`)

`19 - Lech (2020) - Real-Time Speech Emotion Recognition Pre-trained Image Network.pdf`

## Title (verified from PDF)

Real-Time Speech Emotion Recognition Using a Pre-trained Image Classification Network: Effects of Bandwidth Reduction and Companding

## Authors (verified from PDF)

Margaret Lech, Melissa Stolar, Christopher Best, and Robert Bolia

## Year

2020 (Received 10 September 2019; Accepted 16 April 2020; Published 26 May 2020)

## Venue (Journal / Conference / Preprint)

Frontiers in Computer Science, Vol. 2, Article 14, pp. 1-14

## DOI / arXiv ID

`10.3389/fcomp.2020.00014`

## Publication & Peer-Review Status

Peer-reviewed journal article (`publishedVersion`, Version of Record; Open Access under `CC BY 4.0`, `PUBLIC_CC`)

## Priority in Catalog

Pendukung

## Verification Status

`VERIFIED`

## Attribution Check Notes

- Exact PDF SHA-256 verified against `research/pdf-acquisition-report.md`: `7de53073dbff45aed16d473b1245179b8d6bd85fc09a268291b53780425f8dfa` (14 pages, 1,560,722 bytes).
- **Internal arithmetic/reporting inconsistencies noted in PDF**:
  1. Table 2 (PDF p. 9) lists per-emotion EMO-DB utterances summing to `490` (`129+79+38+55+58+78+53`), total duration summing to `1,411 s`, and spectrogram images summing to `107,263`, yet prints `TOTAL: 390 | 1,207 | 1,11,425`; meanwhile text on PDF p. 10 erroneously states "43,371 speech samples".
  2. Abstract (PDF p. 1) reports baseline average accuracy `82%` and label period `1.033-1.026 s`, whereas Table 3 (p. 11) reports max weighted accuracy `80.5%` (Mel) and Table 7 (p. 12) reports `30.3-26.7 ms` per 1-s block (`1.0303-1.0267 s`).
  3. PDF contains minor non-printable control characters (`0x00, 0x01, 0x10-0x13`) in math/symbol runs; all prose quotes match cleanly in both `pymupdf` and `pdftotext`.

## Last Updated

2026-12-09
