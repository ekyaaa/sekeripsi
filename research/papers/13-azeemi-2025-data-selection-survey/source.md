# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, Version of Record)

## Total PDF Pages

20 (printed journal pages 109234-109253)

## Abstract (verified summary or excerpt)

PRISMA-guided systematic survey of 153 speech data selection papers across ASR, TTS, audio anti-spoofing, speaker recognition, emotion recognition, keyword spotting, and speaker diarization. Introduces a three-dimensional taxonomy: selection granularity (sample-level vs segment-level), selection process (static, dynamic, active learning), and selection criteria (uncertainty, diversity, hybrid).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section I Introduction (PDF p. 1-2; pp. 109234-109235): Scaling costs of Whisper (680k h) / VALL-E 2 (50k h), motivation for training-data selection.
- Section II Background & Preliminaries (PDF p. 2-3; pp. 109235-109236): Formal definitions of speech data point, dataset, utility function, and constrained subset selection `argmax sum U(x)`.
- Section III Methodology (PDF p. 3-4; pp. 109236-109237): PRISMA screening (323 identified -> 307 unique -> 153 included); explicitly excludes pure model pruning / architecture-only efficiency papers.
- Section IV Taxonomy of Data Pruning (PDF p. 4-7; pp. 109237-109240): Granularity (sample vs segment), process (static, dynamic, active learning), criteria (uncertainty/entropy, diversity/coverage, hybrid), heatmap across 153 papers (Fig. 4).
- Section V Data Selection for Speech Tasks (PDF p. 7-15; pp. 109240-109248): ASR (V-A), TTS (V-B/C), Anti-Spoofing (V-D), Speaker Recognition (V-E), **Emotion Recognition (V-F, PDF p. 14-15)**, KWS & Speaker Diarization (V-G).
- Section VI Conclusion & Future Research Directions (PDF p. 15-16; pp. 109248-109249): Over-pruning risk, fairness/bias amplification, inconsistent complexity reporting, five future directions.
- References (PDF p. 16-20; pp. 109249-109253): 171 references.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): PRISMA flow diagram (323 -> 307 -> 153).
- Figure 2 (PDF p. 4): Three-dimensional taxonomy diagram of speech data selection.
- Figure 4 (PDF p. 7, image-inspected): Proportion heatmap of 153 papers across tasks and taxonomy dimensions; confirms SER is dominated by sample-level active learning with very few segment-level studies.
- Table 5 (PDF p. 15, image-inspected): Categorization and performance of 8 key SER data selection studies (Le et al. [135], Han [136], Zhao [137], Abdelwahab [138], Li [139], Ren [140], Lin [141], Li [142]); only Le et al. [135] is segment-level (static training-data selection, 70.68% median UAR using <50% training data).
