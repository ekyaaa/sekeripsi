# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified

## Total PDF Pages

23

## Abstract (verified summary or excerpt)

Artikel memperkenalkan paket R glmmTMB (berbasis Template Model Builder / TMB dan Laplace approximation) untuk memasang GLM, GLMM, model dispersi, model zero-inflated, dan model hurdle dengan antarmuka mirip lme4, serta membandingkan kecepatan, fleksibilitas, dan perilaku konvergensinya terhadap glmmADMB, MCMCglmm, brms, INLA, mgcv, dan gamlss.

## Structure & Key Sections (with 1-based PDF pages)

- Introduction (PDF p. 1-2): data hitungan berklaster, overdispersi (Poisson vs negative binomial vs observation-level RE vs Conway-Maxwell-Poisson), perbedaan structural zero vs sampling zero, dan tinjauan paket R.
- Implementation of glmmTMB (PDF p. 2-4): 4 komponen model (conditional, family, dispformula, ziformula), MLE + Laplace approximation (tanpa REML/GHQ pada v0.2.0), dan Table 1 perbandingan fitur paket (p. 3).
- Examples & Benchmarks (PDF p. 4-8): studi kasus Salamanders (model fitting, gagal konvergensi 3 model ZI, AICtab, timing comparisons Figs. 1-2) dan Owl nestlings.
- Conclusions & References (PDF p. 7-10): peringatan bahwa model zero-inflated sering tidak memperbaiki kecocokan dan model terlalu kompleks dapat gagal konvergen.
- Appendices A & B (PDF p. 11-23): kode R lengkap, peringatan Hessian non-positive-definite/singular convergence (p. 12), simulasi prediktif, dan perbandingan lintas paket.

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 3): matriks perbandingan fitur glmmTMB vs glmmADMB, MCMCglmm, brms, INLA, mgcv, gamlss.
- Section Examples & Appendix A (PDF p. 4, 12-13): pada data Salamanders, model paling parsimonious justru tidak memerlukan zero-inflation, sedangkan 3 model zero-inflated gagal konvergen (non-positive-definite Hessian / singular convergence).
