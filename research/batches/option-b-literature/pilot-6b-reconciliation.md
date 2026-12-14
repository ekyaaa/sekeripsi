# Rekonsiliasi pilot Opsi A dan B

Audit statis terhadap baseline `a59dae3c67ba955224dd26da4eecbe3aa6b04064`. Unit kualitas adalah utterance development OOF, dengan penutur sebagai klaster. Pilot B mengevaluasi 4.491 utterance dari 55 penutur CREMA-D dan 429 utterance dari 8 penutur Emo-DB. Manifest split menyisakan 36 penutur (2.944 utterance) dan 2 penutur (106 utterance) pada holdout masing-masing. Sumbernya adalah [split Phase 6](../mil-pilot/dataset-split-report.md) dan [ringkasan Stage B2 CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/run-summary.json) serta [Emo-DB](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/run-summary.json).

## Hasil kualitas development

Geometri bersama 1,0 s, nonoverlap, r = 0,50. Tabel memakai `seed_mean_pooled_oof` jika tersedia. A berasal dari [ringkasan Phase 6](../mil-pilot/quality-summary.csv), B dari [CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/quality-summary.csv) dan [Emo-DB](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/quality-summary.csv) Stage B2.

| Kondisi | CREMA-D Macro-F1 | Emo-DB Macro-F1 |
| --- | ---: | ---: |
| Full audio B0 head0 | 0,8648 | 0,9703 |
| B1 semua chunk independen head1 | 0,7138 | 0,8969 |
| Opsi A MIL independen | 0,6776 | 0,8376 |
| Opsi A RMS independen | 0,6770 | 0,8589 |
| RMS independen hasil hitung ulang 6B | 0,6768 | 0,8589 |
| CtxMIL independen | 0,6817 | 0,8791 |
| RMS stitched head_matched | 0,7975 | 0,8932 |
| CtxMIL stitched head_matched | 0,7794 | 0,9015 |
| RMS kontigu head0 / head_aug / head_matched | 0,7833 / 0,7915 / 0,7990 | 0,8285 / 0,8860 / 0,9042 |
| CtxMIL kontigu head0 / head_aug / head_matched | 0,7861 / 0,7917 / 0,7955 | 0,8599 / 0,8914 / 0,8950 |

[Kontras berpasangan CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/paired-contrasts.csv) dan [Emo-DB](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/paired-contrasts.csv) melaporkan bootstrap speaker-clustered eksploratif. Selisih dalam poin persentase.

| CtxMIL dikurangi RMS, kebijakan dan head sepadan | CREMA-D seluruh dev | Emo-DB seluruh dev |
| --- | --- | --- |
| Independen | +0,49 [−0,18, +1,28] | +2,02 [+0,19, +4,15] |
| Kontigu head0 | +0,28 [−0,15, +0,70] | +3,13 [+1,01, +5,55] |
| Kontigu head_aug | +0,03 [−0,47, +0,49] | +0,54 [−2,56, +2,52] |
| Kontigu head_matched | −0,36 [−0,97, +0,25] | −0,92 [−3,01, +1,29] |
| Stitched head_matched | −1,80 [−2,63, −1,04] | +0,84 [−1,60, +3,36] |

Pada stratum `1 < K < N`, Emo-DB kontigu matched adalah −2,07 pp [−4,01, −0,52]. Head0 kontigu keseluruhan positif pada Emo-DB, tetapi CI stratum eligible melintasi nol. CI melintasi nol menyisakan ketidakpastian arah dan besarnya efek. Equivalence dan noninferiority memerlukan margin yang ditetapkan terdahulu serta desain yang sesuai. Dengan 8 penutur development dan pemilihan desain berdasarkan dev, seluruh CI diperlakukan eksploratif. Phase 6A menunjukkan B0→B1 turun 15,1/7,3 pp pada pipeline chunk independen, pooling dan head terkait. B5 A vs B3 A +0,06/−2,13 pp, dengan CI melintasi nol pada konfigurasi utama. Lihat [kontras Phase 6](../mil-pilot/paired-contrasts.csv).

## Perilaku implementasi dan koreksi laporan historis

| Topik | Hasil audit dan implikasi | Jejak lokal |
| --- | --- | --- |
| Arsitektur | Scaler fit pada inner-train. Dari 34 fitur, susun 34 standar, 34 delta rerata bag, 34 z-score bag dengan penyebut SD + 0,1 dan clipping ±5, empat cue struktural, dan masing-masing 34 delta kiri/kanan. MHA 64 dimensi, 4 head, satu blok. Jumlah parameter tersimpan 36.999 (CREMA-D) dan 37.064 (Emo-DB), meliputi classifier tambahan. Angka ~29k pada laporan meremehkan model aktual. Bag penuh dibutuhkan, sehingga inference offline. | [Model dan fitur](../mil-pilot-option-b/scripts/option_b_model.py#L36), [training CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/training-summary.csv), [training Emo-DB](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/training-summary.csv) |
| Teacher utility | LOO menghitung CE pada mean embedding chunk cached dengan dan tanpa satu embedding (`head1_itr`). `logp_y` memakai head yang sama pada embedding chunk tunggal sehingga ada potensi shift. Cosine membandingkan embedding chunk dan B0. Bobot 0,5 / 0,3 / 0,2 diberikan setelah within-bag z-score. Nilai bertanda dan magnitudo lintas bag hilang saat normalisasi. Ini proksi untuk fungsi teacher pada representasi tersebut. Klaim waveform deletion dan label emosi per chunk tidak didukung. | [Model](../mil-pilot-option-b/scripts/option_b_model.py#L156) |
| Objective | KL memakai `softmax(u/0.7)` dan log-softmax skor student tanpa pembagian temperatur. KL berbobot inverse-frequency per utterance. Pairwise logistic `softplus(-Δs)` memakai pasangan valid `Δu > 0.15`, clamp bobot Δu di 3 dan mean atas pasangan batch, tanpa class weighting eksplisit. Bag N=1 dikeluarkan dari loss ranking. `alpha_rank=0.3`, `alpha_ce=0`. CE classifier tambahan hanya opsi ablasi. | [Loss](../mil-pilot-option-b/scripts/option_b_model.py#L269), [konfigurasi run](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/run-summary.json) |
| Cross-fitting | Train dan inner-val memakai target yang dihasilkan oleh head fit pada inner-train. Inner-val ikut pemilihan regularisasi teacher dan early stopping student. Karena teacher menilai lagi sampel untuk fit head-nya, target train in-sample. Tidak terlihat penggunaan label outer-test untuk fit teacher/student pada jalur tersebut. Protokol final perlu cross-fitting hanya di outer-train dan pemisahan keputusan konfigurasi. | [Split dan fitting](../mil-pilot-option-b/scripts/stage_b2_full_eval.py#L135), [fit_head](../mil-pilot/scripts/heads.py#L61) |
| Geometri dan seams | B5 memilih K=ceil(rN) bebas, mempertahankan urutan asli. Run adjacent adalah slice float32 bit-exact sebelum padding. Run non-adjacent dapat mendapat cosine crossfade 160 sampel, dibatasi seperempat panjang kedua sisi dan dilewati bila <8 sampel. B7 memaksimalkan jumlah skor pada satu rentang K chunk. Penyebab degradasi di seam belum terisolasi karena subset, tensor length dan head turut berbeda. Kolom kemiripan diagnostik menggunakan RMS top-K bebas sebagai referensi bahkan ketika barisnya B7. | [Stitch](../mil-pilot-option-b/scripts/option_b_model.py#L86), [diagnostik](../mil-pilot-option-b/scripts/stage_b2_full_eval.py#L411) |
| Pemulihan A→B | +11,79 pp CREMA-D berasal dari B7 kontigu matched (0,7955). +6,39 pp Emo-DB berasal dari B5 stitched nonkontigu sebagai policy (0,9015). B7 Emo-DB matched 0,8950 berada di bawah B1 (0,8969). Perubahan A→B mencakup arsitektur, fitur, loss, policy dan head. Skor SAD CREMA-D 0,526→0,769 untuk B7 matched dan RMS kontigu 0,773. Gain recall head0 tidak berlaku otomatis pada matched. | [Kualitas historis](../mil-pilot-option-b/option-b-quality-and-diagnostics-report.md), [kelas CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/quality-by-class.csv) |
| Head dan kontrol | Head0 berasal dari full audio, head_aug bersama memakai full plus uniform stitched, head_matched fit per distribusi kondisi. Frozen backbone pada ketiganya. RMS tanpa pelatihan berlaku pada selector. Random stitched seed 11 dan bottom seed 17 saja. Seed learned 17/42/73. | [Stage B2](../mil-pilot-option-b/scripts/stage_b2_full_eval.py#L70), [head](../mil-pilot-option-b/scripts/stage_b2_full_eval.py#L280) |
| Provenance | `git_head` di manifest 3b69e95 mendahului commit pertama kode Opsi B. HEAD baseline, kode tersimpan, dan CSV cocok pada audit statis, namun hash HEAD di manifest saja tidak mengidentifikasi snapshot kode saat run. SHA-256 raw CPU CSV cocok dengan cpu-bench-meta.json. Hash prediksi privat tidak diperiksa ulang. Raw CSV historis memuat identifier utterance dan pseudonim penutur per baris. Ringkasan agregat lebih sesuai untuk paket berbagi. | [Run summary](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/run-summary.json), [skema raw](../mil-pilot-option-b/metrics-raw.csv#L1) |

## Efisiensi dan batas bukti

[CSV metrik](../mil-pilot-option-b/metrics-summary.csv), [metadata](../mil-pilot-option-b/cpu-bench-meta.json) dan [lingkungan](../mil-pilot-option-b/environment.json) mendukung 2.880 run uncached pada proxy 2 vCPU / 4,0 GB decimal / 0 swap, seluruh status ok dan puncak cgroup 3.035,9 MiB, warm RSS 943,8 MiB. Paritas 300/300 berlaku pada 60 utterance, lima kondisi, selector seed 17. VPS produksi 6B berstatus NOT_RUN.

| Dataset | B0 p50 / p95 ms | B7 p50 / p95 ms | RMS kontigu p50 / p95 ms | Paired speedup B7 / RMS vs B0 | Rata-rata rasio tensor B7 / RMS |
| --- | ---: | ---: | ---: | ---: | ---: |
| CREMA-D | 626,44 / 891,56 | 551,40 / 694,77 | 505,35 / 629,84 | 1,22x / 1,28x | 0,766 / 0,765 |
| Emo-DB | 684,53 / 1.045,27 | 555,54 / 749,44 | 500,77 / 676,91 | 1,35x / 1,50x | 0,667 / 0,657 |

Paired speedup dihitung dari pasangan per utterance, sehingga umumnya berbeda dari rasio dua median marginal. Benchmark dimulai dari waveform 16 kHz dalam memori. Pada Emo-DB, p50 CtxMIL stitched (552,04 ms) justru di atas RMS unstitched (535,09 ms) dan Opsi A unstitched (542,58 ms). Klaim percepatan stitching pada semua metode terlalu luas. Efek fitur/selector sekitar 6,5 ms pada p50, sedangkan variasi panjang, scheduling dan jalur backbone masih memengaruhi selisih E2E. Skala sintetis 5–8 s mendukung 1,79–2,31x B7 melawan B0 untuk runtime. Kualitas SER pada durasi panjang belum diuji melalui data tersebut. N=1 bypass mendukung overhead fitur/selector nol pada log, sementara timing total masih bervariasi.

Pada evaluasi kualitas penuh, B7 dev mempertahankan rata-rata **74,87–74,95%** sampel di CREMA-D dan **66,90–67,31%** di Emo-DB untuk tiga seed. B5 stitched mengirim sekitar **73,52–74,36%** dan **66,52–66,75%** panjang tensor masing-masing. Ini mendukung pelaporan rasio sampel, tail, dan crossfade secara terpisah dari r nominal. [Diagnostics CREMA-D](../mil-pilot-option-b/results/optb_cremad_w1_r0.5/selection-diagnostics.csv), [diagnostics Emo-DB](../mil-pilot-option-b/results/optb_emodb_w1_r0.5/selection-diagnostics.csv).

Keputusan gate historis dipertahankan sebagai ringkasan pilot: P1 pass proxy, P2 percepatan terhadap B0 dengan RMS lebih cepat, P3 parsial menurut head dan policy, P4 pemulihan pada konfigurasi tertentu. Seluruh angka internal di halaman ini memiliki status eksploratif.
