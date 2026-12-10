# Paper Source Notes

Catat struktur sumber langsung dari berkas PDF fisik di `articles/proposal/`. Bedakan selalu **nomor halaman fisik PDF (1-based)** dari nomor halaman cetak jurnal/prosiding.

## Access Status

Full-text local PDF verified (`LOCAL_ONLY`, arXiv nonexclusive-distrib/1.0, `arXiv:2307.10757v2`)

## Total PDF Pages

14 (halaman fisik 1-14 sesuai nomor cetak 1-14)

## Abstract (verified summary or excerpt)

Paper ini mengusulkan paradigma kompresi sekaligus adaptasi tanpa label (*label-free adaptation*) dari model pra-latih skala besar menjadi encoder khusus emosi yang ringkas dan efektif bernama `Vesper`. Dibangun dari `WavLM Large` (24 lapisan) dengan memangkas jumlah lapisan Transformer menjadi 4 (`Vesper-4`) atau 12 (`Vesper-12`), Vesper dipra-latih lanjutan pada data emosi menggunakan *emotion-guided masking* berbasis energi RMS, *hierarchical self-supervision*, dan *cross-layer self-supervision*. Pada IEMOCAP, MELD, dan CREMA-D, `Vesper-4` mengungguli `WavLM Base` (12 lapisan) dan `Vesper-12` mengungguli `WavLM Large` (24 lapisan) (PDF p. 1).

## Structure & Key Sections (with 1-based PDF pages)

- Title, Authors, Abstract & Section I Introduction (PDF pp. 1-2): perbandingan kompresi vs adaptasi vs paradigma gabungan `Vesper` (Fig. 1), tautan kode `https://github.com/HappyColor/Vesper`.
- Section II Related Work (PDF pp. 2-3): tinjauan PTM, tiga mode pemanfaatan (transfer learning, knowledge distillation, feature extraction), serta arsitektur Transformer dan WavLM.
- Section III Proposed Paradigm and Vesper (PDF pp. 3-6):
  - `III-A Compression at Initialization` (PDF p. 4): perbandingan inisialisasi via distilasi KL vs *uniform extraction* dan *uniform averaging* langsung dari parameter `WavLM Large`.
  - `III-B Task-Specific Pretraining by Self-Supervision` (PDF pp. 4-6): (1) *Emotion-Guided Masking Strategy* berbasis 3 zona energi RMS `[0, 0.2]` noise, `(0.2, 0.5]` low energy, `(0.5, 1]` high energy dengan span fonem `160 ms` & kata `800 ms`; (2) *Hierarchical Self-Supervision* (`L_l` & `L_h` MSE terhadap lapisan tengah & akhir WavLM Large beku); (3) *Cross-Layer Self-Supervision* (`L_x` dari output akhir Vesper ke lapisan tengah WavLM Large).
- Section IV Experimental Setup (PDF pp. 6-7): dataset (`LSSED`, `IEMOCAP`, `MELD`, `CREMA-D`), metrik (`WA`, `UA`, `WF1`), serta detail implementasi (backbone & CNN **frozen**, 2-layer FC SUPERB hidden 256, crop/pad durasi tetap `6.5s/4.5s/3s`, GPU RTX 2080 Ti).
- Section V Results and Discussion (PDF pp. 7-12):
  - `V-A` performa & efisiensi komputasi `# Params` dan `FLOPs` (Table II-III).
  - `V-B` evaluasi dengan downstream kompleks Shiftformer & SpeechFormer-S (Table IV).
  - `V-C` perbandingan dengan sistem SER terdahulu (Table V).
  - `V-D` studi ablasi kompresi, masking, `L_l`, `L_h`, `L_x` (Table VI-VIII).
  - `V-E` penambahan perubahan pitch pada masking (Table IX).
  - `V-F` penambahan target lapisan ekstra (Table X).
  - `V-G` kecukupan representasi lapisan terakhir saja vs *weighted sum* (Table XI).
  - `V-H` visualisasi t-SNE (Fig. 6) & `V-I` validasi mengganti WavLM dengan HuBERT Large (Table XII).
- Section VI Conclusion & Acknowledgments (PDF p. 12); References (PDF pp. 12-14).

## Tables & Figures Relevant to Thesis

- Table II (PDF p. 7): `# Params` dan `FLOPs` teoritis pada IEMOCAP (6.5s), MELD (4.5s), CREMA-D (3s): `WavLM Base` (`94.70M`, 45.15G/31.23G/20.79G), `Vesper-4` (`63.52M`, 35.16G/24.33G/16.20G), `WavLM Large` (`316.62M`, 116.75G/80.74G/53.72G), `Vesper-12` (`164.29M`, 67.80G/46.89G/31.21G).
- Table III (PDF p. 7): perbandingan performa SER SUPERB FC (`WA`, `UA`, `WF1`) pada IEMOCAP, MELD, CREMA-D.
- Table IV & Table V (PDF p. 8): performa dengan Shiftformer/SpeechFormer-S dan sistem SER terdahulu.
- Table VI-VIII (PDF pp. 9-10): ablasi kompresi (`Extraction` > `Distillation` > `Averaging` > `Random`), masking (`Emotion-Guided` > `Random`), dan loss (`L_l + L_h + L_x`).
- Table IX (PDF p. 10): dampak menambahkan perubahan pitch ke masking energi (`+0.1%` sampai `+0.5%`).
- Table XI (PDF p. 11): perbandingan fitur *Weighted* vs *Last layer* saja (menunjukkan *last layer* Vesper hampir tidak kehilangan performa, berbeda dengan WavLM Base `-10.2%` di IEMOCAP).
- Table XII (PDF p. 12): generalisasi paradigma Vesper saat diinisialisasi & disupervisi dari `HuBERT Large`.
