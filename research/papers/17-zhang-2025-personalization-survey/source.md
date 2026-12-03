# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 67). Teks utama mencakup PDF pp. 1-41, sedangkan Daftar Pustaka mencakup PDF pp. 42-67.

## Access Status

Full-text local PDF verified (`articles/proposal/17 - Zhang (2025) - Personalization of Large Language Models A Survey.pdf`)

## Total PDF Pages

67 (body text: pp. 1-41; references: pp. 42-67)

## Abstract (verified summary or excerpt)

Survei peer-reviewed di TMLR ini menjembatani dua jalur riset personalisasi LLM yang selama ini terpisah: (a) generasi teks terpersonalisasi langsung (*personalized text generation*) dan (b) pemanfaatan LLM untuk tugas hilir (*downstream task personalization* seperti sistem rekomendasi). Penulis memformalkan fondasi personalisasi LLM dan menyusun serangkaian taksonomi sistematis atas data personalisasi, kriteria kualitas personalisasi, granularitas personalisasi, teknik personalisasi, metode evaluasi, dan dataset, lalu menutup dengan tantangan terbuka utama (evaluasi, cold-start, bias/stereotip, privasi, dan multimodalitas).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract, Section 1 Introduction (PDF pp. 1-3): 8 kontribusi utama survei.
- Section 2: Unifying Personalized LLMs (PDF pp. 4-6, Fig. 1 p. 4): Penyatuan *Direct Personalized Text Generation* (`y_hat = M(phi_p(x, A(phi_q(x), D_u, k)))`) vs *Indirect Downstream Task*.
- Section 3: Foundations of Personalized LLMs (PDF pp. 6-15):
  - 3.1 Preliminaries (PDF pp. 6-7): Definisi LLM, Downstream Tasks, System Prompt vs User Prompt.
  - 3.2 Formulation of Personalization (PDF pp. 7-8): Definisi Personalization, User Preferences, User Documents, User Attributes, User Interactions.
  - 3.3 Personalization Data (PDF pp. 8-10, Fig. 2 p. 8): 4 format data: Static Attributes, Interaction History, User-Written Text, Pair-Wise Human Preferences.
  - 3.4 Space of Personalized Generations (PDF pp. 10-11, Fig. 3 p. 10).
  - 3.5 Personalization Criterion Taxonomy (PDF pp. 11-13, Fig. 4 p. 12, Table 1 p. 13): 3 kriteria: *Tone and Style*, *Relevance* (Content + Contextual), dan *Accuracy* (Factual + User Data).
  - 3.6 Overview of Taxonomies & Table 2 Notation (PDF pp. 13-15, Figs. 5-6 p. 14).
- Section 4: Personalization Granularity of LLMs (PDF pp. 15-18): 4.1 User-level, 4.2 Persona-level, 4.3 Global Preference, 4.4 Discussion (hybrid & context-aware granularity).
- Section 5: Taxonomy of Personalization Techniques for LLMs (PDF pp. 18-28, Table 3 p. 18, Fig. 7 p. 19): 5.1 RAG (Sparse & Dense), 5.2 Prompting (Contextual Prompting, Persona-based Prompting, Profile-Augmented Prompting, Prompt Refinement), 5.3 Representation Learning (Full FT, PEFT, Embedding), 5.4 RLHF, 5.5 Discussion (trade-off komputasi, latensi, saturasi jendela konteks).
- Section 6: Taxonomy of Evaluation Metrics for Personalized LLMs (PDF pp. 28-31, Table 4 p. 31): 6.1 Intrinsic Evaluation (ROUGE/BLEU/METEOR/BERTScore, EGISES, PerSEval, LLM-as-a-Judge & keterbatasannya, indispensability of human evaluation), 6.2 Extrinsic Evaluation.
- Section 7: Taxonomy of Datasets for Personalized LLMs (PDF pp. 30-33, Table 5 p. 32): Ground-truth text (short vs long) vs without ground-truth text.
- Section 8: Applications of Personalized LLMs (PDF pp. 33-36): Education, Healthcare, Other Domains, Recommendation, Search.
- Section 9: Open Problems & Challenges (PDF pp. 37-41): 9.1 Comprehensive Evaluation (benchmarks, metrics, LLM-as-a-judge biases, controlled experiments isolating dimensions), 9.2 Cold-start Problem, 9.3 Stereotype & Bias Issues, 9.4 Privacy Issues, 9.5 Multimodality.
- Section 10: Conclusion (PDF p. 41).
- References (PDF pp. 42-67).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 4): Taksonomi penggunaan Personalized LLMs (Direct Personalized Text Generation vs Indirect Downstream Task).
- Figure 2 (PDF p. 8): Peta 4 jenis data personalisasi (Static Attributes, Interaction History, User-Written Text, Pair-Wise Human Preferences).
- Figure 4 (PDF p. 12) & Table 1 (PDF p. 13): Taksonomi 3 kriteria evaluasi personalisasi (Tone & Style, Relevance [Content & Contextual], Accuracy [Factual & User Data]).
- Figure 6 (PDF p. 14) & Section 4 (pp. 15-18): Taksonomi granularitas personalisasi (User-level, Persona-level, Global Preference).
- Table 3 (PDF p. 18) & Section 5.2 (pp. 21-24): Taksonomi teknik personalisasi berbasis Prompting (Contextual, Persona-based, Profile-Augmented, Prompt Refinement) beserta risiko *character hallucination* dan distraksi konteks tidak relevan.
- Table 4 (PDF p. 31) & Table 5 (PDF p. 32): Ringkasan metrik dan dataset personalisasi LLM yang ada di literatur.
