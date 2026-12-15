# Outline proposal Polinema

Versi 7B.1 · `PROPOSED`. Berdasarkan [audit template](../../../docs/proposal-template-audit.md), [preset](../../../docs/layout-presets/polinema-penelitian-proposal.json), [contoh Proposal 2](../../../docs/templates/contoh%20proposal%202.pdf) dan struktur [scaffold](../../../latex/proposal/main.tex). Rev 3.1 DOCX menjadi acuan teknis; Proposal 2 menjadi acuan empat bab. Contoh Proposal 2 mencantumkan 3.2 Metode Penelitian dengan anak subbab CRISP-DM. Outline ini mengikuti scaffold yang mengelompokkan pekerjaan SER ke 3.2–3.5; konfirmasikan penamaan jika pembimbing menghendaki pengelompokan contoh. Penempatan hipotesis tetap pending, default di uraian evaluasi BAB III agar scaffold BAB I tetap sesuai.

| Bagian | Isi yang direncanakan | Bukti dan artefak yang dibutuhkan |
| --- | --- | --- |
| Bagian awal | Sampul, Pengesahan, Daftar Isi, Daftar Gambar dan Daftar Tabel | Gunakan nama prodi setelah konfirmasi dan simpan placeholder pembimbing/pembahas/jabatan, NIP, tanggal ujian atau persetujuan yang belum diverifikasi. |
| BAB I Pendahuluan — 1.1 Latar Belakang | SER dan variasi sinyal per utterance, biaya encoder, motivasi CPU, gap terikat preseden dan pilot development | P7B-E01/E02/E06/E15, I01–I04; satu paragraf studi pendahuluan dengan label dev. |
| 1.2 Rumusan Masalah | RQ1 teacher versus RMS, RQ2 kualitas/biaya terhadap full/RMS, RQ3 temporal dan head | [Traceability](rq-traceability.md). |
| 1.3 Batasan Masalah | Speech-only, offline, E frozen, anggaran CPU, korpus, outcome akustik dan overlap | P7B-E12/E13/E16, P5-DATA/P5-MODEL. |
| 1.4 Tujuan | T1–T3 selaras RQ | [Konteks](research-context-final.md). |
| 1.5 Manfaat | Nilai empiris pengukuran kondisi ketika seleksi bermanfaat atau gagal | Batas interpretasi dari [statistik](../../statistical-analysis.md). |
| BAB II Landasan Teori — 2.1 Studi Literatur | Zhao, SCSampler, Mustaqeem, Mao dan pembanding pruning/temporal. Batas transfer tiap studi | Tabel input/unit, teacher, tahap pruning, policy, backbone, budget dan hardware. P7B-E01–E04, E06–E10; [matriks 7A](../option-b-literature/closest-work-matrix.md). |
| 2.2 Dasar Teori | SER, fitur akustik, emotion2vec dan transfer frozen, bag/instance, cached utility sebagai proksi dan KL/ranking, metrik | P7B-E04/E05/E11/E12/E14–E16. Pisahkan paper base dari audit Plus Large. |
| BAB III Metodologi Penelitian — 3.1 Waktu dan Tempat Penelitian | Lingkungan penelitian kampus/praktis yang disetujui dan proxy CPU | Waktu/tempat resmi sebagai placeholder. |
| 3.2 Tahapan Penelitian | Split → fitting/cross-fit → evaluasi dev dan lock → evaluasi akhir → analisis | Diagram offline/online dan batas data di [kontrak](method-contract.md). |
| 3.3 Dataset dan Persiapan Data | Dataset, kelas, akses, intended/perceived, eksklusi, split, data lineage dan geometri | Tabel kelas dan jumlah klaster, P7B-E12/E13/E16 serta P5-DATA. |
| 3.4 Rancangan Eksperimen dan Pemodelan | Scorer CE/KL, target, head, cap, kondisi waktu, ladder minimum vs opsional | Tabel budget worked examples dan baseline, P7B-E01–E05/E09–E11. |
| 3.5 Evaluasi dan Analisis Data | Hipotesis usulan, ΔF1 primer, statistik paired, latency/RTF/memori, criteria untuk hasil negatif | P7B-E06/E13/E14, tabel endpoint dan Pareto yang akan dibuat setelah penelitian. |
| BAB IV Jadwal Penelitian | Jadwal fase dan dependensi dalam tabel aktivitas | Usulan Januari–April 2027, dalam delapan periode seperti proposal sebelumnya. Setelah seminar dan persetujuan metode, kegiatan berlanjut ke persiapan data, pelatihan dan validasi, penetapan konfigurasi, evaluasi akhir, serta analisis dan laporan. Tanggal resmi menunggu penetapan. |
| Daftar Pustaka | APA author-year, hanya referensi aktif dengan evidence PDF lokal | [Peta bukti](claim-evidence-map.md), aturan [verifier](../../../.agents/skills/citation-evidence-verifier/SKILL.md). |

Bahan pengantar dari Phase 6A/6B ditandai hasil studi pendahuluan. BAB IV adalah jadwal; tidak memuat hasil akhir. Gunakan caption per bab, preset potret border-only, dan konfirmasi penempatan hipotesis serta metadata administratif sebelum pengesahan.
