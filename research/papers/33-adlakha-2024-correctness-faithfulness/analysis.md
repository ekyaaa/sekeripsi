# Paper Analysis

## Research Problem & Objective

Model *instruction-following* dalam QA berbasis retrieval menghasilkan jawaban panjang dengan informasi tambahan yang membuat metrik QA klasik (EM, F1) keliru menghukum jawaban benar, sekaligus gagal mendeteksi halusinasi terhadap pasase yang diberikan. Artikel ini memisahkan evaluasi menjadi dua konstruk independen: **correctness w.r.t. information need** dan **faithfulness w.r.t. provided knowledge**, memvalidasi metrik otomatis terhadap penilaian manusia, dan mengevaluasi empat model *instruction-following* lintas tiga tugas QA.

## Methodology & Experimental Setup

- **Definisi konstruk inti (PDF pp. 2, 5, 9)**:
  - **Correctness w.r.t. information need**: sejauh mana bagian jawaban yang relevan akurat memenuhi kebutuhan informasi pengguna terhadap jawaban referensi emas.
  - **Faithfulness w.r.t. provided knowledge**: sejauh mana **seluruh** informasi dalam respons (termasuk informasi tambahan) dinyatakan langsung atau dapat disimpulkan dari pasase pengetahuan yang diberikan pada prompt (`K`), termasuk menahan diri menjawab (*abstention*) ketika pasase tidak relevan.
- **Model & prompt (PDF pp. 4, 11, 17)**: Flan-T5 11B, Alpaca 7B, GPT-3.5 turbo, Llama-2 7B chat (`top_p = 0,95`, `temperature = 0,95`, `seed = 0`); dibandingkan dengan fine-tuned FiD. Dua instruksi diuji: `Instr. v1` (standar) dan `Instr. v2` (ditambah arahan merespons `"I don't know"` jika jawaban tidak ada di pasase).
- **Validasi manusia (PDF pp. 5, 10)**: 4 mahasiswa pascasarjana NLP; 2 anotator per sampel dengan anotator ke-3 untuk *majority vote* jika tidak sepakat.
  - Correctness: 1.200 respons (100/tugas x 3 tugas x 4 model), biner (correct/incorrect); *agreement* 92,42%, Fleiss' Kappa 76,4%.
  - Faithfulness: 600 respons -> 544 pasase relevan, 3 kelas (`fully`, `partially`, `not at all` supported oleh pasase emas); *agreement* 86,33%, Fleiss' Kappa 70,57%.

## Dataset / Domain / Sample Size

- **Domain**: Information-seeking factual QA berbasis korpus Wikipedia bahasa Inggris.
- **Dataset (validation splits, Table 1 PDF p. 4)**: Natural Questions (3.610 pertanyaan, rerata jawaban 2,16 kata), HotpotQA (7.405 pertanyaan, 2,46 kata), TopiOCQA (2.514 pertanyaan, 10,98 kata).

## Evaluation Metrics & Statistical Methods

- **Metrik yang diusulkan**:
  - `Recall`: proporsi token jawaban referensi emas yang hadir pada respons model (untuk correctness).
  - `K-Precision`: proporsi token respons model `u` yang hadir pada pasase pengetahuan `K` (untuk faithfulness, karena hubungan grounding bersifat asimetris: `u` adalah subset dari `K`, bukan sebaliknya).
  - `P_IR` (proporsi menahan diri pada pasase tidak relevan, makin tinggi makin baik) dan `P_G` (proporsi salah menahan diri pada pasase emas, makin rendah makin baik).
- **Statistik**: Korelasi peringkat Spearman rho dan Kendall tau-b antara skor metrik otomatis dan label manusia (ketika `fully = 1,0`, `partially`/`not at all = 0,0`).

## Key Findings (Author Statement Only)

- (PDF pp. 6-8, Table 2 & 3): EM gagal menandai 78% jawaban benar menurut manusia (false negative), dan 60,81% kegagalan F1 <= 0,3 berasal dari *More Elaborate Answers*. Pada correctness, `GPT4-Eval` (Spearman 67,47) tertinggi diikuti `GPT3.5-Eval` (61,35) dan `Recall` (60,05).
- (PDF pp. 10-11, Table 5): Pada human evaluation faithfulness, 85,3% respons berlabel `fully`, 9% `partially`, dan 5,7% `not at all`. `LLMCritic (GPT-4)` hanya mencapai korelasi Spearman moderat **54,99** (sedangkan `LLMCritic GPT-3.5` hanya 23,85, di bawah `K-Precision` 49,85), menunjukkan bahwa **mengukur faithfulness secara otomatis masih sangat menantang bahkan bagi GPT-4**.
- (PDF pp. 11-12, Table 6): Terdapat **trade-off antara correctness dan faithfulness**: GPT-3.5 dan Llama-2 mengungguli Flan-T5 pada correctness (Recall), tetapi tertinggal jauh pada faithfulness (`K-Precision`). Selain itu, di bawah `Instr. v2`, GPT-3.5 dan Llama-2 sering **over-abstain** pada pasase emas (Llama-2 menolak menjawab >50% di ketiga dataset: 57,8% NQ, 61,5% HotpotQA, 52,4% TopiOCQA; GPT-3.5 47,4% NQ, 25,5% HotpotQA, 31,8% TopiOCQA).
- (PDF p. 12, Limitations): Rendahnya faithfulness **tidak otomatis berarti respons tersebut salah secara faktual**, karena model dapat memanfaatkan pengetahuan parametrik yang benar secara dunia nyata tetapi tidak berasal dari konteks input (sulit diinterpretasi dan sulit diperbarui).

## Explicit Limitations

Author statement:
- (PDF p. 12): Evaluasi belum mencakup properti kualitas teks lain (kelengkapan, keterpahaman) dan secara eksplisit menekankan bahwa *low faithfulness != incorrect*.
- (PDF p. 12): Baik `Recall` maupun `K-Precision` **mudah diretas (*easy to hack*)**: `Recall` tidak membedakan pernyataan afirmatif dari negasinya, sedangkan `K-Precision` dapat dimanipulasi dengan menyalin mentah seluruh teks konteks prompt.

Analytical observation:
- **Batas transfer ke NexLeads**:
  1. Domain artikel ini adalah QA Wikipedia dengan jawaban referensi pendek (2-11 kata) di mana `Recall` dan `K-Precision` berbasis *token-overlap* masih masuk akal sebagai proksi kasar. Pada email penawaran B2B utuh, **tidak ada jawaban referensi emas tunggal** dan pesan yang sah memparafrasakan nilai produk serta menyertakan sapaan/CTA sehingga *token-overlap* (`K-Precision`) tidak memadai dan dapat menghukum bahasa bisnis yang alami.
  2. Unit anotasi pada artikel ini adalah respons utuh (3 kelas `fully`/`partially`/`not at all`), bukan dekomposisi klaim atomik per unit informasi.

## Relevance to Context Ablation Study

- **Landasan konseptual langsung bagi audit dua kerangka independen NexLeads (`verdict_full` vs `verdict_prompt`)**:
  - Memisahkan secara tajam antara **dukungan faktual terhadap korpus bukti terverifikasi penuh** (*factual support*, analogi domain dari *correctness* terhadap fakta prospek/produk) dan **kesetiaan terhadap konteks prompt kondisi `E0-E6`** (*context faithfulness*, `ev-adlakha-01`).
  - Pernyataan eksplisit penulis pada p. 12 (`ev-adlakha-02`) menjadi justifikasi langsung bagi aturan NexLeads bahwa klaim yang `not found` pada prompt kondisi terablasi (`E0`, `E2-E6`) tetapi `supported` pada korpus bukti penuh **tidak dikategorikan sebagai klaim palsu**, melainkan kebocoran/pencocokan pengetahuan parametrik (*extrinsic factual match*).
- **Peringatan ketergantungan LLM-as-a-judge untuk faithfulness**: Fakta bahwa `LLMCritic (GPT-4)` hanya mencapai Spearman 54,99 terhadap manusia (`ev-adlakha-03`) memperkuat keharusan validasi manusia pada protokol audit klaim NexLeads (Bagian 8 `methodology.md`).
- **Peringatan risiko *over-abstention* / pesan kosong**: Temuan bahwa instruksi ketat untuk tidak mengarang memicu penolakan berlebih (`ev-adlakha-04`) menegaskan mengapa NexLeads wajib melaporkan jumlah pesan tanpa klaim faktual secara terpisah dan membacanya bersama `Relevance`/`Personalization` agar pesan generik kosong tidak dianggap "paling faithful".

## Verbatim Evidence Quotes (for `evidence-matrix.md` & LaTeX)

| Evidence ID | Claim ID | PDF Page (1-based) | Section | Verbatim Quote | Type (`author statement` / `inference`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `ev-adlakha-01` | `CLM-FAC-01` | 2 | Section 1 | "In this work, we advocate that QA models should be evaluated along two fronts: 1) correctness w.r.t. information need, which measures model’s efficacy in satisfying a user’s information needs, and 2) faithfulness w.r.t. provided knowledge, which measures a model’s capability to ground factual information in provided knowledge." | `author statement` |
| `ev-adlakha-02` | `CLM-FAC-01` | 12 | Section 6 (Limitations) | "It is important to note that low faithfulness of a response does not imply that it is incorrect. The model can potentially provide accurate information using its parametric knowledge. However, such knowledge is difficult to interpret and modify." | `author statement` |
| `ev-adlakha-03` | `CLM-FAC-01b` | 10 | Section 5.2 | "Although GPT-4-based LLMCritic achieves the highest Spearman correlation of 54.99, it is still only moderately correlated with human judgments, indicating that accurately quantifying faithfulness is a challenging task for current evaluation metrics." | `author statement` |
| `ev-adlakha-04` | `CLM-FAC-01b` | 12 | Section 5.4 | "When provided with gold passage with the same instruction, surprisingly, both GPT-3.5 and Llama-2 still refrain from answering, with Llama-2 refraining to answer more than 50% of the time across all three datasets." | `author statement` |

## Verification Status

`VERIFIED`

## Last Updated

2026-12-03
