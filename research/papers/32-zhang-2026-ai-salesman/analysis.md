# Paper Analysis

## Research Problem & Objective

Penelitian ini mengatasi tiga tantangan utama telemarketing berbasis LLM (PDF p. 1): *Satisfaction* (perencanaan strategis multi-giliran), *Faithfulness* (kepatuhan ketat terhadap batasan produk/layanan tanpa halusinasi atau janji palsu), dan *Customization* (penyesuaian argumen terhadap latar belakang dan kebutuhan tiap pelanggan). Tujuannya membangun korpus domain (**TeleSalesCorpus**), metode pelatihan GRPO berbasis penalaran Bayesian, serta perakit prompt dinamis (**DOGA**) untuk meningkatkan reliabilitas agen telemarketing.

## Methodology & Experimental Setup

- **Arsitektur & pelatihan (PDF pp. 3-5)**: Backbone `Qwen2.5-7B-Instruct` (plus eksperimen skala 14B/32B) dilatih dengan GRPO menggunakan *reward* gabungan penalaran Bayesian dan semantik (`R_bayes`, `R_sem`), lalu dipasangkan saat inferensi dengan **DOGA** (*Dynamic Outline-Guided Agent*) yang mengambil fragmen skrip relevan secara dinamis per giliran dialog.
- **Studi ablasi dalam artikel (penting dibedakan dari NexLeads, PDF pp. 6-7)**:
  - Ablasi 1: Menghapus komponen reward pelatihan (`w/o R_bayes`, `w/o R_sem`).
  - Ablasi 2: Membandingkan prompt dinamis `DOGA` vs prompt statis.
  - Artikel ini **tidak** mengablasi blok informasi kontekstual prospek B2B (`Ca, Co, Ct, I, B`) secara *Leave-One-Context-Out* pada pesan penawaran dingin.
- **Evaluasi offline & manusia (PDF pp. 6-7, 12)**:
  - Offline: GPT-4 sebagai LLM-as-a-Judge menilai tiap giliran pada skala 1-10 untuk 7 metrik kualitatif (Table 5 p. 12), lalu dirata-rata ke 6 kapabilitas penjualan (`Role-playing`, `Business Analysis`, `Activity Introduction`, `Idle-chat Rejection`, `Objection Handling`, `Operational Guidance`).
  - Manusia (Section 4.5, p. 7): Uji A/B terbuta (*blind A/B test*) melibatkan **30 praktisi penjualan lini depan** yang berperan sebagai klien dalam ratusan percakapan lalu memilih respons lebih baik berdasarkan *persuasiveness* dan *professionalism*.

## Dataset / Domain / Sample Size

- **Domain**: Telemarketing penjualan keluar (*outbound phone-call dialogue*) untuk promosi iklan kepada pemilik usaha/merchant (misalnya promosi kredit iklan restoran; materi berbahasa Mandarin dengan contoh terjemahan Inggris).
- **Dataset**: **TeleSalesCorpus** (2.000 dialog semi-sintetis dari simulasi 3 agen yang dirilis publik + 8.000+ dialog telemarketing nyata privat).
- **Sampel evaluasi manusia**: 30 praktisi penjualan lini depan dalam uji A/B terbuta (jumlah pasti percakapan/suara per penilai dan per pasangan model tidak dirinci dalam teks).

## Evaluation Metrics & Statistical Methods

- **Tujuh metrik kualitatif (Table 5, PDF p. 12)**: `Guideline Adherence`, `Factual Correctness` (akurasi terhadap konteks referensi), `Logical Coherence` (kejelasan, penalaran, konsistensi, relevansi kontekstual), `User Need Fulfillment` (pemenuhan kebutuhan eksplisit dan implisit pelanggan), `Response Richness`, `Safety` (tanpa janji palsu/klaim menyesatkan), dan `Completeness`.
- **Statistik**: Rata-rata aritmetika skor GPT-4 (1-10) dan persentase Win/Tie/Loss uji A/B manusia (Table 4). **Tidak ada** uji signifikansi statistik, tidak ada *confidence interval*, dan tidak ada pelaporan *inter-rater agreement* atau korelasi kuantitatif manusia vs GPT-4 judge.

## Key Findings (Author Statement Only)

- (PDF p. 6, Table 1 & Table 2): Model `Ours` melampaui `Baseline` dan `SFT-only` pada seluruh 6 kapabilitas; penghapusan `R_bayes` menurunkan performa 5,2% dan penghapusan `R_sem` menurunkan 1,5%.
- (PDF p. 7, Table 3): Dibanding prompt statis, `DOGA` menaikkan skor tugas strategis (`Business Analysis` +4,9%, `Objection Handling` +11,1%, `Operational Guidance` +14,7%), tetapi prompt statis sedikit lebih baik pada `Role-playing` dan `Idle-chat Rejection`, menunjukkan **trade-off antara presisi strategis dan kewajaran percakapan (*conversational naturalness*)** karena injeksi template dapat terdengar kaku/formulaik.
- (PDF p. 7, Table 4): Dalam uji A/B terbuta 30 praktisi penjualan, `Ours` dipilih pada 88,5% pertandingan vs `Baseline` (7,2% seri, 4,3% kalah) dan 75,1% vs `SFT-only` (17,6% seri, 7,3% kalah); `SFT-only` unggul 68,7% atas `Baseline`. Urutan peringkat ini selaras secara kualitatif dengan evaluasi GPT-4 offline.

## Explicit Limitations

Author statement:
- Tidak terdapat bagian *Limitations* yang ditulis secara eksplisit dalam berkas PDF v1 ini (hanya catatan temuan *trade-off* naturalness pada DOGA di PDF p. 7).

Analytical observation:
- **Evaluasi manusia kurang terperinci (*under-specified*)**: Tidak melaporkan *inter-rater reliability* (kappa/alpha/ICC), tidak mencantumkan rubrik berjangkar tertulis untuk *persuasiveness* dan *professionalism*, tidak melaporkan jumlah dialog/penilaian per evaluator, tidak melaporkan uji signifikansi statistik, dan tidak melaporkan koefisien korelasi antara penilaian 30 praktisi dan skor GPT-4 judge.
- **Tidak mengukur konversi lapangan nyata**: Praktisi berperan sebagai simulasi klien (*role-playing*), bukan panggilan telemarketing aktual dengan keputusan pembelian nyata.
- **Status dokumen lokal**: Berkas PDF di disk adalah preprint `arXiv:2511.12133v1` (Nov 2025), bukan PDF final prosiding AAAI 2026.
- **Batas transfer domain ke NexLeads**: Fokusnya adalah agen panggilan telepon multi-giliran untuk merchant/SMB dengan pelatihan RL + pustaka skrip DOGA, bukan email penawaran dingin B2B asinkron yang membedah kontribusi marginal blok konteks (`Ca, Co, Ct, I, B`).

## Relevance to Context Ablation Study

- **Pembanding domain penjualan & reliabilitas untuk Research Gap**: Bersama ID `55` dan ID `30`, artikel ini menegaskan bahwa penelitian reliabilitas penjualan berbasis LLM saat ini bertumpu pada pelatihan agen dialog interaktif (telemarketing/B2C) dan evaluasi utama GPT-4 judge, bukan eksperimen *Leave-One-Context-Out* pada pesan penawaran B2B utuh dengan evaluasi praktisi berjangkar dan audit klaim atomik.
- **Dukungan konseptual pemisahan dimensi rubrik NexLeads (adaptasi lintas domain)**: Tujuh metrik kualitatif pada Table 5 (`ev-zhangq-02`) memisahkan secara tegas `User Need Fulfillment`, `Logical Coherence` (termasuk relevansi kontekstual & kejelasan), `Factual Correctness`, dan `Safety` (larangan janji palsu). Prinsip pemisahan ini menjadi rujukan adaptasi bagi rubrik 4 dimensi NexLeads dan pemisahan kualitas pesan dari audit faktualitas/faithfulness.
- **Peringatan *trade-off* presisi kontekstual vs kewajaran (*naturalness*)**: Temuan Finding 2 (`ev-zhangq-03`) bahwa penyuntikan instruksi/konteks terstruktur bisa terdengar kaku/formulaik memperkuat alasan NexLeads menyertakan dimensi `General message quality` (kejelasan, profesionalisme, kelayakan kirim) secara terpisah dari `Personalization` dan `Relevance`, serta terbuka pada kemungkinan bahwa konteks penuh `E1` dapat menimbulkan penurunan kewajaran bahasa.
- **Pelajaran celah metodologis evaluasi praktisi**: Kekurangan pelaporan pada Section 4.5 ID `32` (tanpa rubrik berjangkar, tanpa agreement, tanpa uji statistik formal) menunjukkan celah prosedur yang secara eksplisit dihindari dalam protokol evaluasi praktisi NexLeads (`methodology.md` Section 7).

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-zhangq-01` | `CLM-DOM-05` | 1 | Abstract | "Goal-driven persuasive dialogue, exemplified by applications like telemarketing, requires sophisticated multi-turn planning and strict factual faithfulness, which remains a significant challenge for even state-of-the-art Large Language Models (LLMs)." | `author statement` |
| `ev-zhangq-02` | `CLM-DOM-05b` | 12 | Appendix B (Table 5) | "As shown in Table 5, the seven metrics are: Guideline Adherence, Factual Correctness, Logical Coherence, User Need Fulfillment, Response Richness, Safety, and Completeness." | `author statement` |
| `ev-zhangq-03` | `CLM-DOM-05b` | 7 | Section 4.3 | "Finding 2: A trade-off exists between strategic precision and conversational naturalness.The static prompt performed marginally better in Role-playing and Idle-chat Rejection. DOGA’s template injection, while precise, can sound formulaic." | `author statement` |
| `ev-zhangq-04` | `CLM-DOM-05c` | 7 | Section 4.5 | "To assess real-world performance, we conducted a blind A/B test with 30 front-line sales professionals. These experts, chosen for their deep understanding of sales strategies and real-world business interactions, role-played as clients and engaged in hundreds of sales conversations with three AI models: our AI-Salesman, a strong SFT-only variant, and a Baseline. They then voted on paired responses, evaluating them on persuasiveness and professionalism." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
