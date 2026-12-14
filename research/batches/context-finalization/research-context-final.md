# Konsolidasi konteks penelitian untuk proposal

Versi 7B.1 · `PROPOSED`. Kata *final* pada nama berkas menandai konsolidasi rancangan. Arah Opsi B dan penyusunan Phase 7B ditetapkan pengguna; judul, rancangan, evaluasi akhir dan pengesahan pembimbing masih terbuka. [Dokumen kanonis](../../research-requirements.md), [register](decision-register.md).

**Judul yang diusulkan.** Seleksi Segmen Audio Berbasis Teacher-Aligned Multiple Instance Learning untuk Efisiensi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas. Varian *Context-Aware Teacher-Aligned* berlaku bila self-attention menjadi syarat rancangan yang disetujui. Cadangan evaluatif untuk dibahas: *Evaluasi Seleksi Segmen Audio Berbasis Teacher untuk Inferensi Emotion2Vec+ Large pada CPU Terbatas*. Cadangan menekankan pengukuran batas manfaat dan memerlukan persetujuan pengguna/pembimbing jika mengubah fokus ke Opsi C.

## Masalah dan kontribusi

SER kategorikal tingkat utterance menggunakan model frozen dengan biaya pemrosesan audio yang perlu diukur pada CPU terbatas. Pipeline yang mengirim segmen lebih sedikit bisa kehilangan konteks dan bertambah overhead seleksinya. Studi ini menguji apakah teacher alignment memberi pemilihan yang lebih berguna daripada RMS dengan jumlah sampel, geometri dan classifier yang sama, serta mengukur trade-off terhadap pemrosesan audio penuh. Kontribusi yang diusulkan mencakup protokol teacher train-only dari utility cached, transfer ke crop waveform sekali forward, dan evaluasi CPU uncached berpasangan. Arah Opsi B tetap menguji selector learned, bahkan bila estimasi nilai tambah akhirnya negatif.

Zhao memberi preseden learned contiguous MFCC crop dalam pipeline CNN, dan SCSampler memberi preseden lightweight selection berdasar confidence classifier untuk video. Kombinasi keduanya merupakan kontra-argumen terhadap klaim luas tentang metode. Perbedaan yang masih layak diuji terletak pada cached utility frozen emotion encoder, pemilihan waveform sebelum encoder, dan kontrol RMS atas head/sampel/durasi dalam benchmark CPU. Pruning training, token pasca encoder, serta quantization memiliki batas komputasi berbeda. Prior art ekuivalen menyempitkan klaim metode; dominasi RMS dengan kontrol yang sama mengarah pada evaluasi batas manfaat. [Bukti](claim-evidence-map.md), [pembanding 7A](../option-b-literature/closest-work-matrix.md).

## RQ, tujuan dan hipotesis

| RQ | Tujuan | Hipotesis |
| --- | --- | --- |
| RQ1. Apakah teacher-aligned selector memberi nilai tambah kualitas terhadap RMS pada crop, cap dan head setara? | Estimasi Δ Macro-F1 pada CREMA-D holdout dan ukur L1−L0 pada arsitektur sama. | H1 mengharapkan efek positif, diestimasi dua sisi; ambang praktis pending. |
| RQ2. Bagaimana trade-off kualitas–biaya terhadap audio penuh dan RMS? | Ukur kualitas, latency, RTF, RAM, sampel dan Pareto menurut durasi/budget. | H2 mengharapkan latency lebih rendah dari full dalam sebagian rezim multichunk. |
| RQ3. Bagaimana policy temporal dan adaptasi classifier mengubah trade-off? | Uji subset identik independent vs single forward, kontigu vs bebas dengan scorer sama, dan variasi head. | H3 mengharapkan perubahan trade-off; kontras dua sisi. |

## Rancangan dan batas

Rancangan minimum ialah 34 DSP → MLP attention → skor; target cached LOO satu komponen dibentuk OOF berdasarkan penutur dan dipelajari dengan KL-only. Utterance 16 kHz mono, 1 s nonoverlap, r=0,50, window kontigu dari jumlah skor maksimum dan exact cap berdasarkan panjang window terpendek. Satu forward frozen Emotion2Vec+ Large (Mode A, embedding 1024) lalu `head_aug_contig_v2` train-only. Primary ΔF1 (TA_MIL_MIN − RMS_CONTIG) adalah rerata selisih Macro-F1 pooled per seed pada utterance holdout CREMA-D yang sama, analisis bootstrap paired by speaker. RMS dan learned memperoleh panjang valid/tensor yang sama, termasuk tail. B0 full dengan head sama untuk biaya, dan CE-only untuk kontras supervisi. CtxMIL-Distill dengan 174 fitur, self-attention, hybrid dan rank adalah kandidat lanjutan menurut ladder. [Kontrak](method-contract.md), [traceability](rq-traceability.md).

Development 6A/6B memberi dasar kelayakan, dengan penalti pipeline independent serta hasil yang berubah menurut policy/head. RMS matched kontigu lebih cepat dan memiliki point estimate lebih tinggi pada dua korpus pendek. Karena pilot natural-K dan head_aug berbeda, hasil pilot menjadi konteks, dan pembanding baru ditetapkan sebelum melihat hasil holdout. [Audit pilot](claim-evidence-map.md#bukti-internal-dev-pilot).

Lingkup mencakup speech-only, offline utterance dan CPU proxy 2 vCPU/4,0 GB desimal. Di luar lingkup: diagnosis, causal streaming, pelatihan backbone, model compression, integrasi atau klaim kapasitas produksi Luna/EVA. CREMA-D intended adalah default usulan; Emo-DB deskriptif dengan dua penutur holdout, dan korpus lebih panjang bersyarat akses. Potential upstream overlap, utility yang peka terhadap teacher/head, cap tail, noise pengukuran dan keterbatasan durasi membatasi generalisasi. Persetujuan pembimbing, protokol akhir dan pembukaan holdout ditangani terpisah. [Metodologi](../../methodology.md), [statistik](../../statistical-analysis.md).
