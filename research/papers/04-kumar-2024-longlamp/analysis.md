# Paper Analysis

## Research Problem & Objective

Benchmark personalisasi LLM sebelumnya (seperti LaMP) berfokus pada teks pendek (misalnya judul atau subjek email). LongLaMP merumuskan masalah generasi teks panjang terpersonalisasi (*personalized long-form text generation*) yang harus menjaga gaya tulis, koherensi, konsistensi, serta fokus topik sepanjang beberapa paragraf. Tujuannya adalah menyediakan benchmark publik/ekstensibel berisi 4 tugas teks panjang dan mengevaluasi efektivitas Retrieval-Augmented Generation (RAG) dalam mengondisikan LLM pada profil pengguna `P_u`.

## Methodology & Experimental Setup

- **Jenis profil/konteks**: Satu jenis konteks utama berupa riwayat dokumen dan atribut historis milik *penulis yang sama* (`P_u`, one-party personalization): pasangan subjek-email lampau (Avocado), makalah terdahulu (Citation Network V14), ulasan + rating + deskripsi produk lampau (Amazon Reviews), dan ringkasan-konten posting lampau (Reddit TL;DR).
- **Retrieval & penyusunan prompt (PDF pp. 4, 18-19)**: Query `q = phi_q(x_i)` diambil dari bagian non-templat input `x_i`; retriever `R` (BM25, Contriever, serta Recency di temporal setting) mengambil top-`k` item profil (`k = 1, 2, 4`); `phi_p` menggabungkan Per Profile Entry Prompt (PPEP) menjadi Aggregated Input Prompt (AIP). Untuk menekan kebisingan panjang konteks, abstrak dipotong 750 kata pertama (dan 100 kata pertama review pada Llama-7B).
- **Model & decoding (PDF pp. 4-5, 18)**:
  - Zero-shot: `GPT-3.5-turbo` (Azure OpenAI `2023-07-01-preview`, max 2048 token, temp 0,6; tidak dijalankan pada Email Completion karena kerahasiaan dataset Avocado) dan `Llama-2-7b-chat-hf` (max 4096 token, temp 0,8, `top_p=0,95`).
  - Fine-tuning: `FlanT5-base` (beam search size 4, max output 1024 token, 20 epoch). Semua hasil berbasis **single run** (PDF p. 5).
- **Baseline & perbandingan konteks (PDF pp. 5-8, 21-24)**: Non-Personalized (`k=0`), Non-Personalized Random (profil acak dari semua user), Personalized Untuned (profil acak dari user target), BM25 vs Contriever vs Recency, dan variasi `k` (`k=0,1,2,4`). Tidak ada ablasi blok konteks semantik multi-komponen maupun Leave-One-Context-Out.
- **Kendali kebocoran data yang dilaporkan (PDF pp. 3-4, 6, 9, 11)**:
  1. *User split* (tanpa tumpang tindih user antara train/val/test; cold-start).
  2. *Temporal split* (urutan kronologis: dokumen terbaru untuk test, sebelumnya val, sebelumnya train, dokumen lebih lama menjadi profil `P_u`; pengecualian pada Topic Writing yang diacak karena tidak ada timestamp).
  3. *Mitigasi pre-training contamination*: memasukkan dataset privat **Avocado Research Email Collection** (tidak publik di web) dan tidak mengirimkannya ke API eksternal GPT-3.5.

## Dataset / Domain / Sample Size

Empat tugas generasi teks panjang berbahasa Inggris (Table 1, PDF p. 5):
1. **LongLaMP-1 (Personalized Email Completion, Avocado)**: User split 3.286 train / 958 val / 823 test; Temporal 3.234 / 833 / 818; rata-rata output ~92,6-92,8 kata; input berupa subjek + prefix 20-30% isi email (PDF p. 11).
2. **LongLaMP-2 (Personalized Abstract Generation, Citation Network V14)**: User 13.693 / 4.560 / 4.560; Temporal 22.822 / 4.565 / 4.564; output ~144-161 kata.
3. **LongLaMP-3 (Personalized Review Writing, Amazon Reviews)**: User 14.745 / 1.826 / 1.822; Temporal 16.197 / 1.831 / 1.784; output ~296-305 kata.
4. **LongLaMP-4 (Personalized Topic Writing, Reddit TL;DR)**: User 11.442 / 2.452 / 2.453; Random 16.347 / 2.452 / 2.452; output ~263 kata.

## Evaluation Metrics & Statistical Methods

- **Metrik**: Hanya metrik otomatis berbasis kemiripan referensi: `ROUGE-1`, `ROUGE-L`, dan `METEOR` (PDF p. 4).
- **Statistik**: Perbandingan poin tunggal (single run) dan persentase gain relatif atas baseline non-personalized (Tables 16-18). Tidak ada evaluasi manusia, tidak ada confidence interval/uji signifikansi statistik, dan tidak ada audit faktualitas/faithfulness klaim.

## Key Findings (Author Statement Only)

- (PDF p. 2, p. 8): Kerangka RAG personalisasi meningkatkan performa 5,7% hingga 128% di berbagai metrik dibanding baseline non-personalized, dengan rata-rata peningkatan keseluruhan 30,21% pada ROUGE-1 dan 47,5% pada ROUGE-L lintas tugas.
- (PDF pp. 5-7, Tables 2-3): Pada Email Completion (LLaMA2 zero-shot, user setting), Contriever `k=4` menaikkan ROUGE-1 dari 0,1773 ke 0,3490 dan ROUGE-L dari 0,1111 ke 0,2993 (+169,40% gain ROUGE-L); pada fine-tuned FlanT5-base, `k=2` memberi kenaikan ROUGE-L 101,8% (user) dan 86,2% (temporal).
- (PDF p. 8, Section 4.4 & Fig. 2): Penambahan jumlah profil `k` tidak selalu monoton menguntungkan: pada LongLaMP-4 (Topic Writing), skor ROUGE naik dari `k=0` ke `k=1` lalu **menurun** setelahnya (*too many profiles degraded performance*); pada LongLaMP-3 (temporal), performa mendatar atau menurun setelah jumlah profil tertentu.
- (PDF p. 18): Pada Abstract Generation, memangkas abstrak profil menjadi 750 kata pertama menghasilkan performa lebih baik dibanding memasukkan seluruh abstrak karena mengurangi noise konteks panjang.

## Explicit Limitations

Author statement:
- (PDF p. 9): Metrik evaluasi standar (ROUGE-1, ROUGE-L, METEOR) memiliki keterbatasan dalam menangkap kompleksitas generasi teks panjang dan personalisasi.
- (PDF p. 9): Fine-tuning pada data pengguna memunculkan risiko privasi (memorisasi dan *membership inference attacks*) yang tidak diselesaikan dalam artikel ini.
- (PDF p. 4): Tugas LongLaMP-4 (Topic Writing) tidak memiliki informasi temporal sehingga pembagian temporalnya dilakukan secara acak.

Analytical observation:
- **Personalisasi satu pihak (*author mimicry*)**: Seluruh tugas (termasuk Email Completion) mempersonalisasi keluaran agar menyerupai gaya/konten *penulis* (`u`) sendiri, bukan pesan persuasif dua pihak untuk *penerima* B2B independen.
- **Tidak ada evaluasi manusia atau faktualitas**: Ketergantungan 100% pada ROUGE/METEOR terhadap satu teks referensi tunggal tidak dapat mengukur relevansi bisnis, *product-customer alignment*, maupun halusinasi/faithfulness klaim faktual.
- **Tanpa ablasi blok konteks terstruktur**: Hanya menguji variasi jumlah item homogen `k` dari satu repositori profil pengguna, bukan kontribusi marginal blok konteks heterogen (`Ca, Co, Ct, I, B`).
- **Single run tanpa uji inferensial**: Seluruh hasil dilaporkan dari 1 run tanpa interval ketidakpastian atau pengujian statistik formal.

## Relevance to Context Ablation Study

- **Pembanding benchmark teks panjang**: LongLaMP menunjukkan bahwa personalisasi teks panjang berbasis konteks sangat berdampak pada email dan dokumen panjang, tetapi benchmark ini masih berada pada paradigma satu pihak, profil homogen, dan metrik overlap leksikal (ROUGE/METEOR).
- **Bukti kontra terhadap asumsi "lebih banyak konteks selalu lebih baik"**: Temuan Section 4.4 (penurunan performa pada `k > 1` di LongLaMP-4 dan saturasi di LongLaMP-3) serta manfaat pemotongan noise profil (Appendix B) menjadi dukungan empiris bahwa penambahan blok konteks pada NexLeads (`E1`) tidak boleh diasumsikan selalu unggul; konteks berlebih atau bising dapat menurunkan kualitas keluaran.
- **Praktik kendali kebocoran**: Penggunaan data non-publik (Avocado) untuk mencegah kontaminasi pre-training dan pemisahan kronologis memberi preseden metodologis untuk penggunaan *frozen verified prospect snapshot* yang terisolasi pada NexLeads.

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-kumar-01` | `CLM-CTX-01` | 2 | Section 1 | "this paper proposes the Long-text Language Model Personalization (LongLaMP) benchmark, consisting of 4 diverse personalized tasks: (1) Personalized Email Generation, (2) Personalized Abstract Generation, (3) Personalized Review Generation and, (4) Personalized Topic Writing" | `author statement` |
| `ev-kumar-02` | `CLM-CTX-01b` | 8 | Section 4.4 | "For LongLaMP-4, ROUGE scores increased from k=0 to k=1 but declined after, suggesting too many profiles degraded performance." | `author statement` |
| `ev-kumar-03` | `CLM-CTX-01c` | 9 | Section 7 (Limitations) | "The standard evaluation metrics used have limitations in fully capturing the complexities of long text generation and personalization." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
