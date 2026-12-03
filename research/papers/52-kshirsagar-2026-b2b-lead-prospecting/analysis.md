# Paper Analysis

## Research Problem & Objective

Mendokumentasikan dan memetakan proses praktis *B2B lead generation* dan *sales prospecting* tahap awal pada layanan konsultansi TI/SAP dari pengalaman magang OJT, serta merumuskan kerangka perbaikan proses secara kualitatif.

## Methodology & Experimental Setup

Desain studi kasus deskriptif berbasis observasi kerja lapangan (OJT) yang dibandingkan secara tematik dengan buku teks pemasaran B2B, CRM, dan *consultative selling*. Tidak ada eksperimen, kelompok kontrol, sampel statistik, maupun evaluasi model komputasional.

## Dataset / Domain / Sample Size

Tidak ada dataset numerik terverifikasi maupun sampel statistik yang dilaporkan; bukti primer berupa catatan aktivitas magang tunggal di satu firma konsultansi SAP/TI di India (data rahasia klien dihilangkan).

## Evaluation Metrics & Statistical Methods

Tidak ada analisis statistik atau metrik kinerja terukur; bagian IV.J hanya mengusulkan daftar indikator operasional masa depan (proporsi akun memenuhi ICP, persentase kontak terverifikasi, *response rate*, dll.).

## Key Findings (Author Statement Only)

- (PDF p. 1 & p. 3): Alur *prospecting* B2B menghubungkan riset pasar, identifikasi perusahaan target, pembuatan profil perusahaan, pemetaan pengambil keputusan (*buying centre*), kualifikasi/scoring, outreach konsultatif, dan *follow-up* dalam basis data terpusat.
- (PDF p. 3 & p. 5): *Lead scoring* harus diperlakukan sebagai **alat bantu keputusan** (*decision aid*), bukan jaminan pembelian, dan bobot numerik harus disepakati tim penjualan lalu divalidasi terhadap hasil pipeline karena laporan tidak menyediakan data untuk menetapkan bobot optimal.
- (PDF p. 5): Informasi yang hilang tidak boleh otomatis ditafsirkan sebagai bukti negatif (*negative fit*); diperlukan status terpisah seperti `"not yet verified"` untuk membedakan ketiadaan bukti dari ketidakcocokan.
- (PDF p. 5): Personalisasi outreach harus tetap faktual dan tidak boleh mengimplikasikan masalah internal perusahaan prospek kecuali diungkapkan prospek atau didukung sumber terpercaya; basis data prospek idealnya menyimpan `source URL`, `verification date`, `fit rationale`, dan status `opt-out / do-not-contact`.
- (PDF p. 6): Karena tidak memiliki sampel statistik, tingkat konversi, atau data pendapatan, studi tidak dapat membuktikan efektivitas numerik perbaikan yang diusulkan maupun menggeneralisasikannya.

## Explicit Limitations

Author statement:
- (PDF p. 1, p. 3, p. 6): Studi bersifat kualitatif-deskriptif tunggal dari laporan magang OJT tanpa dataset kuantitatif terverifikasi, tanpa uji hipotesis kausal, dan tidak dapat digeneralisasi secara statistik.

Analytical observation:
- **Penilaian kritis kualitas bukti**: Ini adalah artikel *low-rigor* dari jurnal non-bereputasi tinggi (*IJCOREM/IJCOPE*) dengan tanda tangan kualitas redaksional lemah (mis. ketidakcocokan rentang halaman 1-9 vs 7 halaman PDF). Oleh karena itu, ID `52` **dilarang** dipakai untuk memvalidasi efektivitas pipeline, ICP, atau WSM secara empiris; nilainya terbatas murni sebagai referensi operasional praktik B2B yang memperkuat kehati-hatian desain (membedakan `"not yet verified"` dari *negative fit*, bobot scoring sebagai kesepakatan bisnis bukan optimum ilmiah, dan pencatatan `source URL` / `verification date` / `opt-out`).

## Relevance to Context Ablation Study

Berguna secara terbatas dan kritis pada `business-logic.md` untuk menegaskan tiga prinsip tata kelola pipeline pendukung B2B: (1) skor WSM/ICP adalah alat bantu prioritas berbasis preferensi bisnis yang bobotnya tidak boleh diklaim optimal secara ilmiah tanpa validasi data historis (`ev-kshirsagar-01`, `ev-kshirsagar-02`); (2) nilai kosong (*missingness*) saat penyaringan/enrichment harus dibedakan sebagai `"not yet verified"` alih-alih langsung dihukum sebagai ketidakcocokan (`ev-kshirsagar-03`); dan (3) personalisasi B2B tidak boleh mengasumsikan *pain point* internal tanpa bukti sumber, sejalan dengan aturan pemisahan fakta terverifikasi vs inferensi di NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-kshirsagar-01` | `CLM-PIPE-05` | 3 | Section II.F Ideal Customer Profile and Lead Scoring | "The score should be treated as a decision aid, not as a guaranteed prediction of purchase. A useful framework makes its criteria visible, applies them consistently, and allows scores to be revised when new information becomes available." | `author statement` |
| `ev-kshirsagar-02` | `CLM-PIPE-05b` | 5 | Section IV.E Lead Qualification and Prioritisation | "The specific weights should be agreed by the sales team and validated against later pipeline outcomes; the OJT report does not provide data to prescribe numerical weights." | `author statement` |
| `ev-kshirsagar-03` | `CLM-PIPE-05c` | 5 | Section IV.E Lead Qualification and Prioritisation | "Scores should be updated when new information is obtained, and missing information should not automatically be interpreted as negative evidence. A separate status such as \"not yet verified\" can help distinguish lack of evidence from lack of fit." | `author statement` |
| `ev-kshirsagar-04` | `CLM-PIPE-05d` | 6 | Section V Conclusion | "Since the OJT report does not contain a defined statistical sample, conversion rates, or revenue data, the study cannot establish the numerical effectiveness of the proposed improvements or generalise them to all IT consulting firms." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
