# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0 via Zenodo record 8367342, acceptedVersion)

## Total PDF Pages

5 (halaman fisik 1-5 sesuai urutan paper 1-5)

## Abstract (verified summary or excerpt)

Melalui tinjauan kritis literatur SER mutakhir yang menggunakan IEMOCAP sebagai studi kasus, paper ini mengidentifikasi beragam asumsi evaluasi yang menghambat perbandingan adil, reproduksibilitas, dan generalisasi. Kontribusinya mencakup (1) analisis tiga cacat protokol evaluasi umum dan pedoman evaluasi SER yang direkomendasikan, serta (2) studi reproduksibilitas atas 9 publikasi IEMOCAP dengan kode sumber terbuka (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section 1 Introduction (PDF p. 1): ambiguitas anotasi emosi, kebutuhan protokol evaluasi standar, dan dua kontribusi utama.
- Section 2 Related Work (PDF pp. 1-2): transisi fitur tradisional ke DNN/SSL (wav2vec 2.0, HuBERT, CAP, TRILLSSON) dan kaitan dengan studi *reality check* metodologi ML (Musgrave et al., 2020).
- Section 3 Revisiting IEMOCAP (PDF pp. 2-4):
  - `3.1 Dataset Details` (PDF p. 2): struktur 5 sesi dyadic / 10 penutur, 4 kelas standar (`N = 5,531`, rata-rata ~4.5 detik, 7 jam), ukuran kecil dan ketidakseimbangan kelas.
  - `3.2.1 Speaker Dependent Evaluations` (PDF pp. 2-3): bahaya speaker overlap, definisi 5-fold leave-one-session-out vs 10-fold leave-one-speaker-out, WA vs UA.
  - `3.2.2 Evaluation on Improvised Interaction Data` (PDF p. 3): bias evaluasi hanya pada bagian improvisasi.
  - `3.2.3 The 'excitement' class case` (PDF p. 3): dampak membuang kelas `happy` dan hanya memakai `excited`.
  - `3.2.4 Comparing literature results` (PDF p. 4): ketidakmungkinan membandingkan hasil SD lintas studi.
  - `3.3 Recommended evaluation guidelines` (PDF p. 4): protokol minimum yang direkomendasikan (4 kelas `happy+excited`, `N = 5,531`, 10-fold SI CV 8 train / 1 val / 1 test, serta catatan tentang 5-fold vs 10-fold).
- Section 4 Experiments to Examine Reproducibility (PDF p. 4): audit ulang 9 studi open-source di bawah protokol 3.3, termasuk bukti penurunan tajam skor GLAM saat kelas `happy` dimasukkan.
- Section 5 Conclusions (PDF p. 4) & Section 6 References (PDF p. 5).

## Tables & Figures Relevant to Thesis

- Table 1 (PDF p. 3): perbandingan 12 baris studi yang memakai evaluasi *Speaker Dependent* (SD), termasuk subset *improvised only* dan *Excited as Happy* (memperlihatkan skor terinflasi hingga `81.0%` WA pada HuBERT dan `81.18%` WA pada GLAM improvised).
- Table 2 (PDF p. 3): perbandingan 14 baris studi *Speaker Independent* (SI) (5-fold LOSO, 10-fold leave-one-speaker-out, dan Session 05 hold-out), mencakup Pepino [16], Wang [14], Aftab LIGHT-SERNET [4], Zou [10], Cai [18], Shor [19, 22].
- Table 3 (PDF p. 4): hasil studi reproduksibilitas pada 9 metode open-source di bawah protokol standar Section 3.3 (kolom `Pretrained`, `Reproducibility`, `WA (%)`).
