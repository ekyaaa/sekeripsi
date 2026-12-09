# Research Status & Validation Backlog

Pembaruan terakhir: **2026-12-09** (pasca *major research context reset* ke topik *Speech Emotion Recognition* / SER).

## 1. Ringkasan Metrik Repositori Aktual

| Indikator | Nilai Saat Ini | Status |
| :--- | :---: | :---: |
| PDF terverifikasi di `articles/proposal/` | `0` | Kosong pasca reset |
| Entri katalog di `articles/proposal/article-list.md` | `0` | Kosong pasca reset |
| Folder telaah paper di `research/papers/` (di luar `_template/`) | `0` | Kosong pasca reset |
| Baris bukti `VERIFIED` di `research/synthesis/evidence-matrix.md` | `0` | Kosong pasca reset |
| Candidate leads `PENDING_FULLTEXT` di `research/literature-leads.md` | `10` | Belum diverifikasi full-text |
| Naskah aktif di `latex/` (`proposal`) | `0` aktif (`proposal` = `inactive`) | Scaffold kosong |
| Snapshot & highlight revisi aktif (`revisions/revisions.db`) | `0` snapshot, `0` highlight | Bersih pasca reset |

## 2. Daftar Keputusan (`DECIDED` / `PROPOSED` / `PENDING`)

| Kategori | Item | Status | Keterangan |
| :--- | :--- | :---: | :--- |
| Arah riset | Pivot ke SER: seleksi segmen audio berbasis ML untuk efisiensi inferensi `Emotion2Vec+ Large` pada CPU terbatas | `DECIDED` (pengguna) | Mengikuti arahan dosen bahwa seleksi harus berbasis ML, bukan manual/heuristik saja. Pengesahan resmi proposal tetap `PENDING`. |
| Judul kerja | Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas | `PROPOSED` | Sementara; belum disahkan pembimbing. |
| Metode usulan | Lightweight attention-based MIL selector dari fitur akustik ringan + hard top-K -> `Emotion2Vec+ Large` frozen | `PROPOSED` | Belum diuji; perlu validasi transfer ranking dan overhead CPU. |
| Pembanding | `B0` full utterance, `B1` all chunks, `B2` random top-K, `B3` energy top-K, `B4` clustering (opsional), `B6` ablation-guided regressor (opsional) | `PROPOSED` | Semua baseline `B2-B6` wajib *budget-matched*. |
| Chunking & Budget | Durasi awal 3 detik; variasi stride/overlap/padding; budget K absolut dan/atau rasio 25%/50%/75%/100% | `PROPOSED` | Bukan asumsi optimal; diuji pada RQ3. |
| Dataset | IEMOCAP (kandidat utama); Emo-DB & CREMA-D (eksternal/alternatif); IndoWaveSentiment / E-SERAVD (opsional) | `PENDING` | Akses, lisensi, label, speaker ID, dan distribusi durasi belum diverifikasi. |
| Audit checkpoint | Dokumentasi resmi `Emotion2Vec+ Large` (versi, lisensi, parameter, sample rate, output embedding vs logits, dukungan CPU) | `PENDING` | Wajib selesai sebelum mengunci preprocessing dan classifier/aggregation. |
| Lingkungan benchmark | Target deployment `2 vCPU / 4 GB RAM`; training terpisah pada GPU/Colab bila tersedia | `PROPOSED` | Konfigurasi CPU, thread, dtype, warm-up, dan pengulangan belum dikunci. |
| Statistik & non-inferiority | Macro F1, UAR, p50/p95 latency, RTF, peak RAM, segment reduction rate; uji berpasangan menghormati klaster | `PROPOSED` / `PENDING` | Metode inferensi final dan margin non-inferiority (jika dipakai) ditetapkan sebelum melihat *test set*. |
| Administrasi proposal | Pembahas I, Pembahas II, tanggal seminar, jadwal penelitian resmi, persetujuan pembimbing | `PENDING` | Belum ditetapkan; tetap berupa placeholder di `latex/proposal/`. |

## 3. Backlog Validasi Sebelum Penulisan Proposal Aktif

Urutan pekerjaan berikutnya (belum dikerjakan pada tahap reset ini):

1. **Verifikasi literatur pembanding terdekat (`PENDING`)**: Cek metadata, DOI, dan unduh PDF legal untuk 10 kandidat di [literature-leads.md](literature-leads.md) (prioritas utama: Zhao et al. 2026 adaptive pre-selection, Li et al. 2025 MSMF-MIL, emotion2vec 2024, Mao et al. 2019/2020, Lin & Busso 2021, Mustaqeem et al. 2020) serta lakukan pencarian tambahan di luar Consensus (*adaptive pre-selection* sebelum SSL, *budget-aware MIL*, *learned audio pruning*).
2. **Intake korpus PDF & matriks bukti (`PENDING`)**: Lakukan telaah full-text ke `research/papers/<ID>-<slug>/`, daftarkan di `articles/proposal/article-list.md`, dan isi `research/synthesis/evidence-matrix.md` dengan halaman 1-based dan kutipan verbatim.
3. **Audit dataset & distribusi durasi (`PENDING`)**: Verifikasi akses dan lisensi IEMOCAP, Emo-DB, CREMA-D (serta kandidat Indonesia bila relevan); hitung distribusi durasi utterance, jumlah candidate chunks per utterance, proporsi bag satu instance, dan kelayakan budget.
4. **Audit resmi checkpoint `Emotion2Vec+ Large` (`PENDING`)**: Verifikasi checkpoint, lisensi, sample rate, output embedding/logits, kebutuhan memori CPU, dan protokol classifier/aggregation.
5. **Pilot terkontrol pada subset train/validation (`PENDING`)**: Uji kelayakan baseline (`B0-B3`) dan selector MIL ringan (`B5`) serta ukur *overhead* fitur dan selector pada CPU terbatas sebelum mengunci desain eksperimen dan margin non-inferiority.
6. **Finalisasi topik dengan dosen pembimbing (`PENDING`)**: Konfirmasi judul, RQ, dataset, baseline, dan jadwal sebelum mengaktifkan `latex/proposal/` untuk penulisan BAB I sampai IV.
