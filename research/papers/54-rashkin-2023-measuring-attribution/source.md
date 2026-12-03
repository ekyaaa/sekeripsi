# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 64), berbeda dari nomor halaman cetak jurnal *Computational Linguistics* (777 sampai 840, selisih +776).

## Access Status

Full-text local PDF verified (`articles/proposal/54 - Rashkin (2023) - Measuring Attribution in Natural Language Generation Models.pdf`)

## Total PDF Pages

64

## Abstract (verified summary or excerpt)

Penulis memformalkan kerangka evaluasi manusia **Attributable to Identified Sources (AIS)** untuk menguji apakah pernyataan yang dihasilkan model NLG mengenai dunia eksternal didukung oleh sumber informasi spesifik yang disediakan (`P`). AIS membangun fondasi formal berbasis *standalone propositions*, *interpretability*, *explicatures* (makna proposisional kalimat dalam konteks linguistik dan waktu `t`), serta uji intuitif *"According to P, E(c, s)"* bergaya akurasi jurnalistik. Penulis memvalidasi protokol anotasi dua tahap (Tahap 1: *Interpretability* tanpa memperlihatkan sumber `P`; Tahap 2: *Attribution* dengan memperlihatkan `P`) pada tiga tugas NLG lintas empat dataset (QReCC, Wizard of Wikipedia, CNN/DM, ToTTo) bersama 9 anotator terlatih, serta melaporkan ablasi desain anotasi (menghapus tahap interpretability, skala Likert 5 poin, dan anotasi tingkat kalimat).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1: Introduction & Section 2: Background (PDF pp. 1-5): Definisi attribution, pemisahan attribution vs absolute factuality & source quality, hubungan dengan decontextualization.
- Section 3: A Formal Definition of AIS (PDF pp. 5-12):
  - 3.1 Standalone Propositions & AIS Definition 1-2 (uji *"According to P, s"* pada waktu `t`, Table 1 tantangan penalaran & latar belakang).
  - 3.2-3.3 Interactions, Linguistic Context, Explicatures (Definitions 3-8, Figure 1), serta batas bahwa AIS hanya berlaku pada proposisi deklaratif mandiri (bukan pertanyaan tanpa presuposisi atau kalimat perintah).
  - 3.4 Operationalization of AIS (Figure 2 dua langkah: A menentukan informasi yang disampaikan, B memeriksa representasi akurat atas sumber).
- Section 4: Human Evaluation Study (PDF pp. 12-17):
  - 4.1 Task Design: Tahap 1 Interpretability **tanpa menampilkan sumber `P`** (p. 15), Tahap 2 AIS Rating (Figure 4 uji *"according to"*), dan `Flag` untuk item rusak/sumber terlalu samar.
  - 4.2 Human Evaluation Procedure: 9 anotator penuh waktu terlatih, pilot 50-100 item dengan justifikasi tertulis wajib, tinjauan pola error, adjudikasi *edge cases* untuk memperluas pedoman, dan audit internal berkala.
- Section 5: Experiments (PDF pp. 17-32):
  - 5.1-5.4 Hasil pada QReCC (Table 3), WoW (Table 4), CNN/DM (Table 5), ToTTo (Table 6).
  - 5.5 Annotation Quality: IAA (Krippendorff's alpha AIS `0,69-0,79`, PA `0,88-0,92`, Table 7), audit berkala (Table 8), waktu penyelesaian turun seiring latihan (Table 9), perbandingan dengan konsensus pakar (5.5.4, Table 10-11), keterbatasan gold reference (5.5.5), dan **pemisahan AIS dari relevansi/kualitas lain** (5.5.6 p. 27).
  - 5.6 Comparison to Prior Work (Table 13 p. 28).
  - 5.7 Ablations of Annotation Task Design (`A1` tanpa interpretability, `A2` Likert 5 poin, `A3` per kalimat; Tables 14-16 pp. 28-32).
- Section 6-7: Discussion & Conclusion (PDF pp. 32-33): Batas AIS pada kalimat perintah/pertanyaan/sistem hibrida persuasif-informatif, peran dekomposisi proposisi untuk membantu anotator, dan keterbatasan metrik otomatis pada teks abstraktif.
- Appendices A-G (PDF pp. 34-60): Contoh anotasi (A), instruksi lengkap verbatim QA/Summarization/Table-to-Text (B-D), dan screenshot antarmuka (E-G); Acknowledgments & References (PDF pp. 61-64).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 4) & Table 1 (PDF p. 7): Contoh *explicature* dalam konteks dan batas penalaran aritmetika/latar belakang yang sah vs ambigu.
- Figure 2 (PDF p. 12) & Figure 4 (PDF p. 14): Dua langkah operasionalisasi AIS dan panduan uji *"according to P, s"* bergaya standar akurasi jurnalistik.
- Table 7 (PDF p. 21) & Table 8-9 (PDF pp. 22-23): IAA (Krippendorff's alpha, PA, F1) serta perbandingan anotator vs pakar dan kurva waktu anotasi pilot -> produksi.
- Tables 14-16 (PDF pp. 29-31): Ablasi desain anotasi (tingkat kalimat menambah ~1 menit/item namun memberi label lebih terperinci; skala Likert meningkatkan kenyamanan tetapi menaikkan varians waktu & butuh ambang ketat `== 5`).
