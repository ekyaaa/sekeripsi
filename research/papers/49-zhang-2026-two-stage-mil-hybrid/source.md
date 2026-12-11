# Paper Source Notes

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, Publisher Version of Record, ScienceDirect / Elsevier; tidak untuk redistribusi publik)

## Total PDF Pages

13 (halaman cetak jurnal: 1-13)

## Abstract (verified summary or excerpt)

Penulis mengangkat persoalan pelabelan kasar tingkat utterance (*emotional ambiguity*) dan mengusulkan jaringan *two-stage Multiple Instance Learning* (`MIL`) dengan agregasi hibrida berbasis attention untuk SER kategorikal. Setiap utterance diperlakukan sebagai bag yang dibagi menjadi segmen-segmen 3 detik (instance). Stage-1 adalah *segment-level acoustic feature encoder* yang mengekstrak tiga jenis fitur mendalam (`Wav2vec2` fine-tuned, `AlexNet` fine-tuned pada spektrogram RGB, dan `Bi-LSTM` pada MFCC) untuk setiap segmen lalu memadukannya dengan *cross-attention* dan *co-attention*. Stage-2 adalah *MIL-based hybrid aggregator* yang melakukan agregasi adaptif atas seluruh skor segmen (`y_ins`), *instance selection* berbasis standar deviasi (`Std3top` / `Stdtop3`) untuk membentuk pseudo-bag berukuran `3`, agregasi berbasis *self-attention* + `std_token` (`y_bag`), lalu memadukan `y_hat = beta * y_bag + (1 - beta) * y_ins` (`beta = 0.3`). Dievaluasi pada IEMOCAP (`73.93% UA / 72.62% WA`) dan MELD (`45.36% WF1`).

## Structure & Key Sections (with 1-based PDF pages)

- Abstract & Section 1: Introduction (PDF p. 1-2): Latar belakang fitur LLD vs deep features, ambiguitas temporal emosi, dan ringkasan 3 kontribusi jaringan MIL dua tahap.
- Section 2: Related Work (PDF p. 2): Ringkasan fitur SER dan studi MIL SER sebelumnya (Mao 2020, Fu 2021).
- Section 3: Proposed Method (PDF p. 2-7): Formulasi MIL biner & instance-based vs embedding-based (Sec. 3.1, Eq. 1-2), System Overview & Fig. 1 (Sec. 3.2), Stage-1 Segment-Level Acoustic Feature Encoder (Sec. 3.3, Eq. 3-11, Algorithm 1), dan Stage-2 MIL-Based Hybrid Aggregator (Sec. 3.4: Adaptive Aggregation Eq. 12, Instance Selection `Std3top`/`Stdtop3`, Attention-Based Aggregation Fig. 2 Eq. 13-15, Hybrid Aggregation Eq. 16, Algorithm 2).
- Section 4: Experiments (PDF p. 7-11): Datasets IEMOCAP & MELD (Sec. 4.1), Setup segmentasi 3 detik & Table 1 (Sec. 4.2), Perbandingan 15+ metode & Table 2 + Fig. 3 (Sec. 4.3), dan Studi Ablasi w/o stage-2, w/o selection, serta sapuan hyperparameter `beta` (Sec. 4.4, Fig. 4-6, Table 3).
- Section 5: Conclusion, CRediT, Acknowledgments, Data Availability, & References (PDF p. 11-13).

## Tables & Figures Relevant to Thesis

- **Fig. 1** (PDF p. 3): Diagram arsitektur lengkap dua tahap; membuktikan secara visual bahwa **Stage-1 (`Wav2vec2` + `AlexNet` + `Bi-LSTM` + Cross-Attention + MLP)** dijalankan pada **100% segmen**, baru kemudian hasilnya dikirim ke Stage-2 (`Adaptive aggregation` + `Instance selection` + `Attention-based aggregation`).
- **Algorithm 1 & Algorithm 2** (PDF p. 5 & p. 7): Pseudocode eksplisit pelatihan Stage-1 (`for r_k in bag_i` memproses seluruh $n$ segmen) dan Stage-2 (`selection({o_1, ..., o_n})` memilih 3 embedding pasca-encoder, sementara `y_ins = f_aa(y; n)` tetap memakai seluruh $n$ skor segmen).
- **Fig. 2** (PDF p. 6): Pipeline modul *attention-based aggregation* pada Stage-2 (`Bi-LSTM -> Std_Token -> Self-attention -> Adaptive aggregation -> Classifier`).
- **Table 1** (PDF p. 8): Spesifikasi dimensi tensor Stage-1 (`Wav2vec2` `48,000 -> 149 x 768 -> 128`; `AlexNet` `3 x 256 x 384 -> 256 x 6 x 6 -> 128`; `Bi-LSTM MFCC` `300 x 40 -> 128`) dan Stage-2 (`Bi-LSTM` `64`x2 + `Self-attention D=128, h=1`).
- **Table 2 & Fig. 3** (PDF p. 9): Perbandingan SOTA pada IEMOCAP (`73.93% UA / 72.62% WA` vs `Stage1` saja `72.18% UA / 71.17% WA`) dan MELD (`45.36% WF1` vs `Stage1` `44.82% WF1`), serta confusion matrices (MELD 6 emosi non-netral seluruhnya `< 26.1%`).
- **Fig. 4 & Table 3** (PDF p. 10): Ablasi Stage-2 dan Instance Selection (`Stdtop3`: `73.93% UA / 72.62% WA / 45.36% WF1`; `Std3top`: `73.42% / 72.14% / 45.32%`; `w/o selection`: `73.25% / 72.01% / 44.87%`).
- **Fig. 5 & Fig. 6** (PDF p. 11): Confusion matrices `w/o stage-2` dan kurva sapuan `beta in [0, 1]` yang menunjukkan performa puncak pada `beta = 0.3` dan performa **terburuk** pada `beta = 1.0` (hanya pseudo-bag tanpa seluruh instance).
