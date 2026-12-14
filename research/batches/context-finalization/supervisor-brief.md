# Bahan diskusi pembimbing

Versi 7B.1 · rancangan `PROPOSED`.

**Usulan judul** — Seleksi Segmen Audio Berbasis Teacher-Aligned Multiple Instance Learning untuk Efisiensi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas.

Penelitian ini menguji apakah selector yang belajar dari perilaku model emosi frozen dapat memilih crop audio yang lebih berguna daripada aturan energi RMS. Crop dipilih sebelum model utama bekerja, sehingga waktu komputasi yang dihemat perlu dibandingkan dengan biaya ekstraksi fitur selektor serta risiko kehilangan konteks. Penggunaan EVA/Luna memberi motivasi untuk batas CPU; evaluasi membandingkan pipeline SER pada lingkungan terukur.

Pilot A menunjukkan markup pemilihan berbasis label utterance kerap menyerupai RMS, sementara fragmentasi, agregasi dan head pada pipeline independent menurunkan kualitas terhadap audio penuh. Pilot B menunjukkan pemulihan kualitas pada sejumlah kondisi tetapi belum menjawab manfaat teacher secara terisolasi. Pada head yang dilatih per metode, RMS kontigu mendapat Macro-F1 0,7990 dan 0,9042 (CREMA-D dan Emo-DB), dibanding CtxMIL 0,7955 dan 0,8950; RMS juga lebih cepat di proxy. Skor 0,9015 CtxMIL Emo-DB berasal dari jalur stitched nonkontigu. Semua angka berasal dari development dan desain pilot natural-K. [Rekonsiliasi](../option-b-literature/pilot-6b-reconciliation.md).

Zhao telah menunjukkan learned contiguous crop pada MFCC untuk SER, sedangkan SCSampler memakai ranking berbasis confidence classifier untuk seleksi klip video. Rancangan ini menguji transfer utility cached dari encoder emosi ke pemilihan waveform sebelum encoder, dengan RMS menerima jumlah sampel dan head yang sama. Jika learned tidak meningkatkan kualitas, hasil tetap menjawab apakah tambahan training/overhead berguna pada batas sumber daya dan durasi yang diuji. [Peta bukti](claim-evidence-map.md).

| Keputusan untuk dibahas | Default yang direkomendasikan |
| --- | --- |
| 1. Judul dan kontribusi | Judul di atas, fokus teacher alignment. Tambahkan Context-Aware hanya bila self-attention diwajibkan; bila kontribusi metode tidak bertahan, bahas judul evaluatif. |
| 2. Pertanyaan primer dan head | Selisih Macro-F1 L1 vs RMS single crop pada CREMA-D dengan head yang sama, fit full + uniform crop dari train. Audio penuh sebagai pembanding biaya. |
| 3. Budget, utility dan loss | 1 s nonoverlap, r=0,50, cap panjang valid terkecil per utterance, 34 fitur + MLP, cached LOO cross-fit, KL-only. CE-only sebagai kontrol. CtxMIL/hybrid, 174 fitur, self-attention dan pairwise loss sebagai langkah lanjutan. |
| 4. Dataset dan konstruk | Intended CREMA-D sebagai label usulan; Emo-DB deskriptif; pertahankan lock penutur. Data restricted berdurasi lebih panjang hanya jika akses dan waktu mencukupi. |
| 5. Interpretasi statistik | Paired speaker bootstrap CREMA-D 36 penutur holdout, CI dua sisi dan Pareto; Emo-DB dua penutur deskriptif. Bahas manfaat praktis dan margin sebelum tes jika diperlukan. |
| 6. Jadwal dan gate | Susun draft privat setelah instruksi terpisah. Sesudah seminar, jalankan development, kunci protokol, lalu evaluasi holdout melalui persetujuan dan catat jadwal resmi saat diketahui. |

[Kontrak dan worked examples](method-contract.md), [outline empat bab](proposal-outline.md), [status keputusan](decision-register.md).
