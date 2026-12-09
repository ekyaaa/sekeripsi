# Candidate Literature Leads (`PENDING_FULLTEXT`)

Dokumen ini mencatat daftar awal kandidat literatur (*research leads*) yang berasal dari dua ringkasan sintesis Consensus yang diberikan pengguna (*Research Gap Segmentasi Audio pada Emotion2Vec untuk SER Efisien CPU* dan *Seleksi Segmen Berbasis ML untuk Emotion2Vec di CPU Terbatas*).

> **Peringatan Provenance & Verifikasi**:
> - Berkas asli laporan Consensus **tidak tersedia di dalam workspace** pada saat reset (2026-12-09); daftar di bawah disusun dari seed prompt pengguna.
> - **Seluruh 10 entri di bawah berstatus `PENDING_FULLTEXT` dan BELUM diverifikasi secara independen** (nama penulis lengkap, tahun publikasi final, DOI, venue, ketersediaan full-text, lisensi, dan isi klaim belum diperiksa dari PDF fisik).
> - **Dilarang** memasukkan entri dari file ini ke `articles/proposal/article-list.md`, `research/synthesis/evidence-matrix.md`, `latex/proposal/references.bib`, atau `latex/proposal/citations-evidence.json` sebelum proses intake PDF full-text resmi dilakukan.

## 1. Daftar Candidate Leads dari Sintesis Awal

| Lead ID | Candidate Lead (Dilaporkan) | DOI yang Dilaporkan (Belum Diverifikasi) | Relevansi / Alasan Diperiksa | Status | Tindakan Verifikasi Wajib |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `L01` | emotion2vec: Self-Supervised Pre-Training for Speech Emotion Representation (2024) | `10.18653/v1/2024.findings-acl.931` | Backbone target (`Emotion2Vec` / `Emotion2Vec+ Large`) dan batas representasi | `PENDING_FULLTEXT` | Cek metadata ACL Anthology, unduh PDF resmi, audit arsitektur, sample rate, lisensi, serta relasi ke checkpoint Emotion2Vec+ Large |
| `L02` | Mao et al. (2019), segment-level MIL | `10.21437/interspeech.2019-1968` | Formulasi *weak supervision* utterance-level berbasis MIL | `PENDING_FULLTEXT` | Verifikasi penulis/judul/tahun pada ISCA Archive, unduh PDF, cek formulasi bag/instance dan metrik evaluasi |
| `L03` | Mao et al. (2020), MIL attention | `10.21437/interspeech.2020-1779` | Mekanisme *attention* pada MIL sebagai selector/weighting | `PENDING_FULLTEXT` | Verifikasi metadata ISCA Archive, unduh PDF, cek apakah memakai soft attention saja atau hard selection & evaluasi efisiensi |
| `L04` | Mustaqeem et al. (2020), clustering-based SER | `10.1109/ACCESS.2020.2990405` | Baseline seleksi segmen berbasis klasterisasi (`B4`) | `PENDING_FULLTEXT` | Cek metadata IEEE Access, unduh PDF open access, verifikasi metode klasterisasi segmen, dataset, dan batasan |
| `L05` | Lin & Busso (2021), chunk-level SER | `10.1109/TAFFC.2021.3083821` | Strategi chunking audio dan agregasi tingkat chunk | `PENDING_FULLTEXT` | Cek DOI IEEE TAFFC dan ketersediaan PDF legal (akses kampus/preprint resmi), audit durasi chunk, overlap, dan agregasi |
| `L06` | Zhao et al. (2026), adaptive pre-selection | `10.3390/electronics15122608` | **Pembanding sangat dekat**; wajib cek tumpang tindih kontribusi | `PENDING_FULLTEXT` | Prioritas tinggi: verifikasi DOI MDPI Electronics, unduh PDF full-text, bandingkan fitur, selector, backbone, dataset, dan uji efisiensi CPU |
| `L07` | Li et al. (2025), MSMF-MIL | `10.1109/tce.2025.3596056` | Pembanding MIL modern untuk SER | `PENDING_FULLTEXT` | Verifikasi DOI IEEE TCE, cek akses PDF legal, bandingkan arsitektur multi-scale/MIL serta beban komputasi |
| `L08` | Li & Janson (2024), optimal ablation | `10.52202/079017-3468` | Landasan batas interpretasi target ablasi LOO (`B6`) | `PENDING_FULLTEXT` | Verifikasi DOI/prosiding resmi dan akses PDF, cek batasan teoretis ablasi marginal dan interaksi antar fitur/segmen |
| `L09` | Santoso et al. (2026), Indonesian SER dataset | `10.1109/access.2026.3652377` | Kandidat tambahan dataset SER bahasa Indonesia | `PENDING_FULLTEXT` | Verifikasi DOI IEEE Access, unduh PDF, audit lisensi data, jenis label (emosi vs sentimen), distribusi durasi, dan speaker ID |
| `L10` | Septiyanto et al. (2025), Indonesian emotion classification | `10.33387/jiko.v8i3.10820` | Kandidat tambahan klasifikasi emosi bahasa Indonesia | `PENDING_FULLTEXT` | Verifikasi DOI JIKO, unduh PDF, audit modalitas (audio vs teks), label, ukuran data, dan kualitas metodologi |

## 2. Area Pencarian Tambahan di Luar Consensus (`PENDING`)

Pencarian literatur tahap berikutnya **tidak boleh** bergantung hanya pada daftar di atas. Topik berikut wajib ditelusuri secara sistematis pada IEEE Xplore, ACL Anthology, ISCA Archive (Interspeech), arXiv, ScienceDirect, dan Springer:

1. **Adaptive pre-selection / key-segment selection sebelum backbone SSL audio** (HuBERT, WavLM, Wav2Vec 2.0, Emotion2Vec).
2. **Segment selection khusus Emotion2Vec / Emotion2Vec+** serta efisiensi inferensi Emotion2Vec pada CPU.
3. **Budget-aware MIL / hard top-K MIL** untuk penghematan komputasi inferensi audio atau *multimodal*.
4. **Learned audio pruning / frame pruning / token dropping / dynamic chunking** pada *speech foundation models* sebagai pembanding efisiensi dan kontra-bukti.
5. **Komparasi efisiensi SER pada edge/CPU** (termasuk perbandingan terhadap *quantization* dan *knowledge distillation* sebagai alternatif penghematan komputasi).
