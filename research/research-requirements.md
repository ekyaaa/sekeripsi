# Research Requirements

Versi Phase 7B.1. Dokumen kanonis untuk arah, judul kandidat, RQ dan batas klaim. Rancangan `PROPOSED`; lihat [paket konteks](batches/context-finalization/research-context-final.md) dan [register](batches/context-finalization/decision-register.md).

## 1. Arah dan judul kerja

Pengguna menetapkan pivot ke SER dengan seleksi segmen berbasis ML (`DECIDED`, 2026-12-09) setelah kendala memperoleh data topik sebelumnya. Opsi B teacher-aligned dipilih sebagai arah kerja. Opsi A berbasis bag CE menjadi baseline dan studi pendahuluan; Opsi C berupa fokus evaluasi/diagnostik dapat dibahas jika nilai tambah selector learned tidak bertahan.

**`working_title_proposed`** — Seleksi Segmen Audio Berbasis Teacher-Aligned Multiple Instance Learning untuk Efisiensi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas

Padanan Inggris usulan: Teacher-Aligned Multiple Instance Learning for Audio Segment Selection and Efficient Emotion2Vec+ Large Inference in CPU-Constrained Environments. Jika self-attention kontekstual kemudian menjadi bagian wajib yang disetujui, varian judul menambahkan *Context-Aware* sebelum *Teacher-Aligned*. Judul resmi dan pengesahan pembimbing masih `PENDING`.

## 2. Identitas Peneliti dan Institusi

Identitas akademik berikut dipertahankan dari profil mahasiswa:

- Nama: Ekya Muhammad Hasfi Fadlilurrahman
- NIM: 2341720111
- Program Studi: Sarjana Terapan Teknik Informatika (`PROGRAM STUDI TEKNIK INFORMATIKA`)
- Jurusan: Teknologi Informasi (`JURUSAN TEKNOLOGI INFORMASI`)
- Institusi: Politeknik Negeri Malang
- Tahun Rencana: 2026
- Pembimbing Utama: Candra Bella Vista, S.Kom., MT. (NIP. 199412172019032020)
- Ketua Jurusan Teknologi Informasi: Mungki Astiningrum, S.T., M.Kom. (NIP. 197710302005012001)
- Ketua Program Studi Teknik Informatika: Dr. Ely Setyo Astuti, ST., MT. (NIP. 197605152009122001)

Nama Pembahas I, Pembahas II, tanggal seminar proposal, dan jadwal penelitian resmi berstatus `PENDING` dan dibiarkan sebagai placeholder hingga ditetapkan.

## 3. Masalah dan kontribusi usulan

Uji apakah pemilihan crop waveform sebelum backbone dapat mengurangi biaya pemrosesan SER pada CPU terbatas dan apakah supervisi utility teacher menambah kualitas dibanding RMS. Dua pertanyaan tersebut memakai pembanding berbeda. Preseden Zhao untuk crop MFCC dan SCSampler untuk ranking classifier membatasi klaim kebaruan. Kontribusi kandidat adalah menguji transfer ranking dari cached frozen embeddings ke single-forward crop dan membandingkan hasil pada durasi sampel, head dan geometri yang sama. [Peta bukti](batches/context-finalization/claim-evidence-map.md), [novelty delta](batches/option-b-literature/novelty-delta.md).

## 4. Rumusan masalah, tujuan dan hipotesis

| RQ | Rumusan dan tujuan | Hipotesis usulan |
| --- | --- | --- |
| RQ1 (primer) | Apakah selector dengan teacher alignment menambah kualitas SER dibanding RMS pada cap sampel, crop dan head setara? T1 mengestimasi Δ Macro-F1 pada holdout CREMA-D dan mengisolasi nilai prosedur supervisi dengan CE-only berarsitektur sama. | H1 mengharapkan ΔF1 >0. Analisis dua sisi dengan CI; hasil negatif tetap substantif, ambang praktis pending. |
| RQ2 | Bagaimana trade-off kualitas dan biaya inferensi end-to-end terhadap full audio dan RMS pada CPU terbatas? T2 mengukur latency, RTF, RAM, kualitas per kelas, sampel dan Pareto menurut durasi/budget. | H2 mengharapkan latency lebih rendah daripada full audio pada sebagian audio multichunk; beda latency dengan RMS dan beda kualitas dengan full dievaluasi terpisah. |
| RQ3 | Bagaimana policy temporal serta adaptasi classifier memengaruhi kualitas dan efisiensi? T3 membandingkan independent/concat pada subset identik, kontigu/unrestricted dari scorer sama, serta head0/shared/matched. | H3 mengharapkan perubahan trade-off akibat policy/head dengan kontras dua sisi yang didefinisikan sebelum evaluasi. |

RQ1 memakai TA_MIL_MIN vs RMS_CONTIG, 1 s nonoverlap, r=0,50, exact cap, crop satu forward dan `head_aug_contig_v2`. RQ2 membandingkan pula B0 dengan head yang sama. [Traceability](batches/context-finalization/rq-traceability.md), [analisis](statistical-analysis.md).

## 5. Ruang lingkup

SER kategorikal offline tingkat utterance, speech-only, frozen `emotion2vec/emotion2vec_plus_large` dengan embedding 1024 dan classifier ringan train-only (Mode A). Usulan lingkungan CPU 2 vCPU/4,0 GB desimal. CREMA-D primer, Emo-DB pendukung, korpus berdurasi lebih panjang bersifat opsional bila akses sah dan waktu mencukupi. Fitting teacher hanya offline. [Metodologi](methodology.md), [pipeline](system-pipeline.md).

Di luar lingkup: diagnosis, inferensi kausal streaming, transkrip atau label saat inferensi, kompresi bobot/pruning internal, integrasi produk atau data pengguna Luna/EVA, klaim real-time/concurrency produksi, generalisasi lintas domain tanpa validasi, dan klaim kebaruan universal atau kinerja zero-shot. Chunk tetap adalah pembangkit kandidat; skor learned dan utilitas teacher diperlakukan sebagai proksi. Luna/EVA memberi motivasi lingkungan CPU. Label akustik mengikuti definisi korpus.

## 6. Gate yang tersisa

Desain minimum 34 fitur, cached LOO, KL-only dan shared contiguous head diusulkan untuk dibahas. 174 fitur dan CtxMIL-Distill adalah kandidat lanjutan. Pembimbing perlu menyepakati judul, estimand, label, protokol dan batas praktis; pengguna/pembimbing perlu mengotorisasi evaluasi akhir sebelum holdout dibuka. [Register Phase 7B](batches/context-finalization/decision-register.md), [status](research-status.md).
