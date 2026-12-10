# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`PUBLIC_CC`, CC BY 4.0, `arXiv:2412.12009v2`)

## Total PDF Pages

6

## Abstract (verified summary or excerpt)

Introduces Speech Information Retrieval (SIR), a long-context (~90 s) speech QA task for Speech LLMs, the 1,012-sample synthetic SPIRAL benchmark, and SPEECHPRUNE, a training-free two-phase token pruning method operating between the audio encoder/projector and the LLM decoder using speech-text cosine similarity and binarized first-layer LLM attention.

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section I Introduction (PDF p. 1-2): 30-second audio limit of Speech LLMs (750-1500 Whisper tokens -> GPU OOM), motivation for SIR and training-free token pruning.
- Section II Speech Information Retrieval (PDF p. 2-3): Formal SIR formulation `r* = f(A, q)`, SPIRAL (1,012 samples, avg 87.89 s, GPT-4o + StyleTTS 2) and SPIRAL-H (401 Qwen2-Audio failure cases), quality metrics (Whisper-v3-large WER 0.0389, UTMOS 3.91).
- Section III SPEECHPRUNE (PDF p. 3-4):
  - Section III-A Preliminaries (PDF p. 3-4): Whisper 80-ch mel -> 40 ms/token (750 tokens/30 s) -> MLP/Q-Former projector -> LLM `O(n^2)` attention (10 min = ~15k tokens = 58.66 TFLOPS for Qwen2-Audio).
  - Section III-B Methodology (PDF p. 4, Fig. 1 p. 3): Phase 1 speech-text cosine similarity with 1-s frame-wise softmax allocation; Phase 2 binarized first-layer Q/K attention estimation (`<1%` of network complexity).
- Section IV Experiments (PDF p. 4-6): Main results on Qwen2-Audio (Table I), t-SNE visualization (Fig. 2), ablations on SPIRAL-H (Fig. 3), generalization on DREAM-TTS & CN-College-Listen >60 s with Qwen2-Audio and DiVA (Table II).
- Section V Conclusion & References (PDF p. 6): Summary and 24 references.

## Tables & Figures Relevant to Thesis

- Figure 1 (PDF p. 3): Architecture diagram proving SPEECHPRUNE operates **post-audio-encoder / pre-LLM** on already-encoded speech tokens `S_1..S_n` and text tokens `T_1..T_k`.
- Table I (PDF p. 5): Efficiency and accuracy on Qwen2-Audio (Quadro RTX6000 GPU, `calflops`, `LLM-Viewer`) across pruning rates 0.2-0.8: TFLOPS (12.2 -> 3.66), Prefill Time (779 -> 278 ms), **Total Memory (13.40 -> 13.09 GB)**, Activation Storage (0.19 -> 0.04 GB), SPIRAL and SPIRAL-H accuracy vs Original (trimmed 30 s), RAP, and RAC.
- Table II (PDF p. 6): Generalization accuracy on SPIRAL, DREAM-TTS (>60 s), and CN-College-Listen (>60 s) for Qwen2-Audio (PR 0.2) and DiVA (PR 0.15).
