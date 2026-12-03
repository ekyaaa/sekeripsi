# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 23), berbeda dari nomor halaman cetak prosiding \*SEM 2024 (153 sampai 175, selisih +152).

## Access Status

Full-text local PDF verified (`articles/proposal/47 - Wanner (2024) - A Closer Look at Claim Decomposition.pdf`)

## Total PDF Pages

23

## Abstract (verified summary or excerpt)

Metrik evaluasi dukungan tekstual seperti FActScore sangat bergantung pada tahap dekomposisi klaim menjadi sub-klaim, tetapi keandalan tahap dekomposisi itu sendiri jarang diuji sehingga kesalahan dekomposisi sering keliru diatribusikan ke model generator teks. Penulis membandingkan enam metode dekomposisi (LLM prompting, *shallow semantic parsing* PredPatt, dan prompting berbasis *dependency parse* CoNLL-U) pada korpus biografi FActScore yang sama, membuktikan bahwa nilai FActScore **sensitif terhadap metode dekomposisi** yang digunakan. Penulis memperkenalkan **DecompScore** (jumlah rata-rata sub-klaim per teks yang didukung oleh kalimat aslinya) untuk mengukur kualitas dekomposisi (koherensi, cakupan, atomisitas) serta metode **R-ND** berbasis atomisme logis Russell dan semantik neo-Davidsonian yang menghasilkan sub-klaim paling atomik dengan koherensi tinggi.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction (PDF pp. 1-2): Tiga dimensi kualitas dekomposisi (*coverage*, *coherence*, *atomicity*, Figure 1) dan grafik sensitivitas FActScore (Figure 2).
- Section 2-3: Localized Textual Support & Evaluating Decomposition Quality (PDF pp. 2-4): Definisi **DecompScore** (Section 3.2), pembedaan *coherence theory* vs *correspondence theory* (Footnote 3), dan hubungan dengan NLI entailment.
- Section 4-5: Methods of Claim Decomposition (LLM prompting `D_FActScore`, `D_WiCE`, `D_Chen`, PredPatt, CoNLL-U) & Russellian/Neo-Davidsonian decomposition `D_R-ND` (PDF pp. 4-5; Table 1 p. 3).
- Section 6-8: Data (6.000 biografi dari 12 LLM FActScore), Experiments, Qualitative & Quantitative Analysis (PDF pp. 5-8): Pengaruh contoh in-context melebihi redaksi instruksi, efek penyaringan sub-klaim tidak koheren (Section 8.2 p. 7), dan peringatan bahwa FActScore lebih tinggi tidak berarti dekomposisi lebih baik.
- Section 9-10: Related Work, Conclusion, Limitations, Ethics Statement (PDF pp. 8-9).
- References (PDF pp. 9-12) & Appendices A-E (PDF pp. 13-23): Catatan implementasi *length penalty* FActScore vs DecompScore (Appendix A p. 13), tabel hasil lengkap DecompScore / #Subclaims / FActScore sebelum & sesudah filtering / %Coherence (Tables 2-7 pp. 14-18), korelasi NLI `r = 0,9978` (Appendix C p. 18), serta contoh kualitatif Hitchcock & Nash (Tables 8-9 pp. 19-20) dan 21 contoh in-context R-ND (Table 10 pp. 21-23).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 1) & Figure 2 (PDF p. 2): Ilustrasi mode kegagalan dekomposisi (*low coverage*, *low coherence*, *low atomicity*) dan pergeseran FActScore lintas 6 metode dekomposisi pada dokumen identik.
- Table 2, Table 3, Table 4, Table 5, Table 6 (PDF pp. 14-17): Bukti kuantitatif variasi jumlah sub-klaim (macro-average `20,2` pada `D_WiCE` s.d. `43,5` pada `D_R-ND`), pergeseran FActScore (`24,1%` `D_PP` s.d. `35,3%` `D_FS`, sedangkan `D_R-ND` `33,0%`), persentase koherensi (`86,0%` s.d. `98,1%`), dan kenaikan FActScore pasca-penyaringan sub-klaim tak koheren.
- Appendix A (PDF p. 13): Konfirmasi bahwa implementasi perangkat lunak FActScore menerapkan *length penalty* (sementara DecompScore sengaja tidak menerapkannya).
