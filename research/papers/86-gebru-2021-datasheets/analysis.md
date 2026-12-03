# Paper Analysis

## Research Problem & Objective

Ketiadaan standar dokumentasi yang sistematis mengenai motivasi, komposisi, proses pengumpulan, pembersihan, batas penggunaan, distribusi, dan pemeliharaan dataset sehingga memicu penyalahgunaan, bias tersembunyi, dan masalah reproduksibilitas.

## Methodology & Experimental Setup

Perancangan kerangka konseptual berbasis literatur dan iterasi umpan balik lintas disiplin (peneliti ML, praktisi produk, dan tim hukum) serta demonstrasi penyusunan datasheet pada dua dataset nyata (Labeled Faces in the Wild dan Pang & Lee polarity dataset).

## Dataset / Domain / Sample Size

Dua contoh datasheet pada Appendix (Labeled Faces in the Wild dan Pang & Lee movie review polarity dataset).

## Evaluation Metrics & Statistical Methods

Tidak ada eksperimen kuantitatif; makalah merupakan proposal standar tata kelola dan protokol dokumentasi dataset.

## Key Findings (Author Statement Only)

- (PDF p. 2): Daftar pertanyaan datasheet bersifat fleksibel dan tidak preskriptif, harus diadaptasi sesuai domain dan alur kerja organisasi.
- (PDF p. 3): Penyusunan datasheet sengaja tidak dimaksudkan untuk diotomatisasi penuh karena tujuannya memicu refleksi kritis pembuat dataset atas asumsi dan risikonya.
- (PDF p. 3-4): Atas masukan tim hukum, pertanyaan mengenai kepatuhan regulasi eksplisit dihapus dan diganti dengan pertanyaan faktual agar pembuat dataset tidak membuat putusan hukum sendiri.
- (PDF p. 11): Datasheet untuk dataset dinamis menuntut pembaruan datasheet berversi, dan keberadaan datasheet tidak otomatis menyelesaikan bias sosial maupun risiko penggunaan.

## Explicit Limitations

Author statement:
- (PDF p. 11): Datasheet tidak menjamin mitigasi tuntas terhadap bias atau bahaya, sulit dipertahankan untuk dataset dinamis yang sering berubah tanpa disiplin versi, dan membutuhkan biaya waktu/upaya organisasi untuk diisi secara bermakna.

Analytical observation:
- Berkas lokal adalah preprint arXiv v8 (bukan versi cetak CACM 64(12)); penerapan di NexLeads bersifat adaptasi kerangka dokumentasi untuk frozen B2B prospect snapshot, bukan klaim bahwa menyusun datasheet membuktikan validitas atau representativitas sampel secara otomatis.

## Relevance to Context Ablation Study

Menutup celah referensi Dataset Documentation & Provenance pada methodology.md Bagian 5. Selaras langsung dengan struktur frozen snapshot NexLeads (7 dimensi adaptasi: Motivation, Composition, Collection, Preprocessing/Cleaning/Verification, Uses, Distribution/Access/Retention, Maintenance/Versioning), sekaligus memperkuat penafian hukum eksplisit (pertanyaan faktual, bukan klaim kepatuhan UU PDP/GDPR) dan pembedaan dokumentasi dari pembuktian validitas sampel.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-gebru-01` | `CLM-DATA-04` | 2 | Section 1 | "these questions are not intended to be prescriptive. Indeed, we expect that datasheets will necessarily vary depending on factors such as the domain or existing organizational infrastructure and workflows." | `author statement` |
| `ev-gebru-02` | `CLM-DATA-04b` | 3 | Section 1 | "We emphasize that the process of creating a datasheet is not intended to be automated. Although automated documentation processes are convenient, they run counter to our objective of encouraging dataset creators to carefully reflect on the process of creating, distributing, and maintaining a dataset." | `author statement` |
| `ev-gebru-03` | `CLM-DATA-04c` | 3 | Section 2 | "following feedback from the team of lawyers, we removed questions that explicitly asked about compliance with regulations, and introduced factual questions intended to" | `author statement` |
| `ev-gebru-04` | `CLM-DATA-04d` | 11 | Section 5 | "Datasheets for datasets do not provide a complete solution to mitigating unwanted societal biases or potential risks or harms." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
