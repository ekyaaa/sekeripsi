# Paper Source Notes

Nomor halaman di bawah adalah **nomor halaman fisik PDF (1-based)** (1 sampai 166). Teks utama berada pada PDF pp. 1-58, sedangkan Daftar Pustaka mencakup PDF pp. 59-166 (>1.400 referensi).

## Access Status

Full-text local PDF verified (`articles/proposal/10 - Mei (2025) - A Survey of Context Engineering for Large Language Models.pdf`)

## Total PDF Pages

166 (body text: pp. 1-58; references: pp. 59-166)

## Abstract (verified summary or excerpt)

Survei ini memformalkan disiplin **Context Engineering** yang melampaui perancangan prompt statis menuju optimasi sistematis muatan informasi (*information payloads*) bagi LLM. Berdasarkan telaah lebih dari 1.400 makalah, penulis menyusun taksonomi dua lapis: **Foundational Components** (1. Context Retrieval and Generation, 2. Context Processing, 3. Context Management) dan **System Implementations** (1. RAG, 2. Memory Systems, 3. Tool-Integrated Reasoning, 4. Multi-Agent Systems). Survei ini juga menyoroti kesenjangan asimetri kapabilitas (*comprehension-generation gap*): model unggul memahami konteks kompleks tetapi terbatas dalam menghasilkan keluaran panjang yang setara kompleksitasnya.

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract (PDF p. 1) & Table of Contents (PDF pp. 2-4).
- Section 1: Introduction (PDF pp. 4-5) & Section 2: Related Work (PDF pp. 5-7, Fig. 1 Taxonomy overview on p. 6).
- Section 3: Why Context Engineering? (PDF pp. 7-12):
  - 3.1 Definition of Context Engineering (PDF pp. 8-10): Formalisasi `C = A(c_1, ..., c_n)`, 6 komponen inti (`c_instr`, `c_know`, `c_tools`, `c_mem`, `c_state`, `c_query`), formulasi optimasi, prinsip information-theoretic & Bayesian context inference, Table 1 Prompt vs Context Engineering, dan Context Scaling.
  - 3.2 Why Context Engineering (PDF pp. 11-12): 3.2.1 Current Limitations (kompleksitas kuadratik, halusinasi, unfaithfulness, sensitivitas input), 3.2.2 Performance Enhancement, 3.2.3 Resource Optimization, 3.2.4 Future Potential.
- Section 4: Foundational Components (PDF pp. 12-27):
  - 4.1 Context Retrieval and Generation (PDF pp. 12-16, Fig. 3 p. 13, Table 2 p. 14): 4.1.1 Prompt Engineering (CLEAR Framework), 4.1.2 External Knowledge Retrieval, 4.1.3 Dynamic Context Assembly.
  - 4.2 Context Processing (PDF pp. 16-23, Tables 3-4 pp. 22-23): 4.2.1 Long Context Processing, 4.2.2 Self-Refinement, 4.2.3 Multimodal Context, 4.2.4 Relational & Structured Context.
  - 4.3 Context Management (PDF pp. 23-27, Table 5 p. 26): 4.3.1 Fundamental Constraints (*lost-in-the-middle*, statelessness, context window overflow, context collapse), 4.3.2 Memory Hierarchies, 4.3.3 Context Compression, 4.3.4 Applications.
- Section 5: System Implementations (PDF pp. 27-45): 5.1 RAG (Fig. 4 p. 28), 5.2 Memory Systems (Fig. 5 p. 31, Table 6 p. 34), 5.3 Tool-Integrated Reasoning (Fig. 6 p. 38, Table 7 p. 40), 5.4 Multi-Agent Systems (Fig. 7 p. 42).
- Section 6: Evaluation (PDF pp. 45-50): 6.1 Component-Level vs System-Level Assessment, 6.2 Benchmarks (Table 8 WebArena p. 48), 6.3 Evaluation Challenges (6.3.1 Methodological Limitations & Biases, 6.3.2 Emerging Paradigms, 6.3.3 Safety & Robustness).
- Section 7: Future Directions and Open Challenges (PDF pp. 50-58): 7.1 Foundational Challenges (theoretical foundations, information-theoretic optimal context composition, compositional understanding, comprehension-generation gap), 7.2 Technical Innovation (7.2.4 Intelligent Context Assembly and Optimization), 7.3 Application-Driven Research, 7.4 Deployment & Societal Impact.
- Section 8: Conclusion (PDF p. 58).
- References (PDF pp. 59-166).

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 6): Peta taksonomi menyeluruh Context Engineering (Foundational Components, Implementations, Evaluation, Future Directions).
- Table 1 (PDF p. 10): Perbandingan formal Prompt Engineering (`C = prompt`) vs Context Engineering (`C = A(c_1, ..., c_n)`).
- Figure 3 (PDF p. 13): Kerangka Foundational Components (Context Retrieval & Generation, Context Processing, Context Management).
- Section 4.3.1 (PDF pp. 23-24): Rangkuman kendala fundamental konteks (positional bias *lost-in-the-middle*, statelessness, overflow, context collapse).
- Section 6.3.1 & 7.1.1 (PDF pp. 49, 51): Tantangan atribusi kegagalan lintas komponen dan ketiadaan metode berprinsip untuk menentukan komposisi konteks optimal serta redundansi informasi.
