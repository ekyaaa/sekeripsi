# Ringkasan telaah Batch H

## Posisi Opsi B setelah telaah

SCSampler menunjukkan scorer murah dengan supervisi ranking dari confidence classifier pralatih, dan Zhao menunjukkan satu crop MFCC kontigu yang dipilih sebelum CNN SER. Kedua pendekatan membatasi klaim kebaruan. Hipotesis yang tersisa ialah apakah **ranking dari perilaku teacher pada tugas yang sama** memberi manfaat di atas RMS jika audio terpilih, panjang masukan dan classifier diperlakukan sepadan. Ini selaras dengan hasil 6B yang bergantung pada head. [Matriks pembanding](closest-work-matrix.md), `ev-korbar-50-01`, `ev-korbar-50-02`, `ev-zhao-01-03`, `ev-zhao-01-04`.

Arah kerja Opsi B dipilih pengguna. Prioritas paling sederhana ialah waveform crop kontigu, RMS kontigu wajib, head bersama dan satu loss KL-alignment kandidat. Cached LOO dan hybrid adalah kandidat ablation. Contextual attention dan pairwise ranking dipertahankan sebagai pengujian tambahan jika kontribusi terisolasi. CtxMIL pilot memakai KL + pairwise logistic dengan CE label dinonaktifkan. [Rancangan Phase 7B](methodology-recommendation.md), [audit pilot](pilot-6b-reconciliation.md), `ev-cao-64-01`, `ev-burges-65-01`.

## Lima kelompok bukti

| Kelompok | Hasil lintas telaah | Implikasi terbatas |
| --- | --- | --- |
| MIL kontekstual | Shao mengatasi interaksi antarpotongan pada slide. Lin/Busso dan Zhang memodelkan konteks segmen pada fitur yang sudah diekstrak. `ev-shao-66-01`, `ev-lin-05-05`, `ev-zhang-49-03`. | Motivasi self-attention sudah ada dan posisi inference menentukan biaya yang benar-benar dapat dihindari. |
| Akustik relatif | GeMAPS memberi dasar akustik, TIM-Net memberi preseden konteks temporal dua arah dengan MFCC. `ev-eyben-12-03`, `ev-ye-67-01`. | Layak menguji 34 vs 174 fitur serta shortcut panjang dan posisi. Bukti tidak menetapkan jumlah fitur optimal. |
| Utility teacher | Covert mendefinisikan pilihan removal; L2X, Paissan dan Kelly memeriksa subset atau mask dari model. Shen dan Hjuler mengingatkan perbedaan stabilitas antarseed serta lintas dataset. `ev-covert-52-01`, `ev-chen-51-02`, `ev-paissan-53-01`, `ev-kelly-57-01`, `ev-shen-54-01`, `ev-hjuler-68-01`. | Audit faithfulness/ranking terhadap definisi subset yang benar dan cek shift full/mean/single-chunk. |
| Distilasi ranking | SCSampler, L2E, ListNet dan RankNet menunjukkan ranking dapat dipelajari dari model/label preferensi. `ev-korbar-50-01`, `ev-situ-60-01`, `ev-cao-64-01`, `ev-burges-65-01`. | Listwise/Pairwise adalah fondasi. Variasi bobot dan target hybrid adalah keputusan penelitian yang perlu ablation. |
| Temporal crop | Zhao sudah melakukan crop learned, Quelennec menunjukkan pengaruh temporal support, Tatapudi & Suma melatih model untuk data parsial/teracak. `ev-zhao-01-03`, `ev-quelennec-61-01`, `ev-tatapudi-69-01`. | Head dan training mengubah toleransi terhadap crop. Risiko seam dapat diperiksa dengan subset/head identik dan actual tensor budget. |

## Batas pemakaian hasil

Yamashita memproses SSL penuh sebelum VAD. SpeechPrune memilih token hasil audio encoder sebelum LLM dengan proksi bobot attention layer pertama. Gibier memilih setelah audio encoder. Triage juga memilih setelah encoder dan memakai pemotongan kedua di awal LLM untuk multiple choice. MelTrim menyeleksi data training. Perbedaan tahap ini menentukan batas klaim efficiency. Exclusion pada [register](candidate-register.md) mempertahankan lead marginal beserta alasannya. Sumber statistik, SER dan efisiensi historis tetap dapat digunakan sesuai scope. Evidence `ev-yamashita-63-01`, `ev-lin-15-03`, `ev-gibier-55-01`, `ev-park-56-02`, `ev-wang-14-01`.

Klaim kandidat tentang novelty dipersempit ke pertanyaan metode dan evaluasi. Keberhasilan lintas domain pada GPU tidak memprediksi besar penghematan atau kualitas pada CPU target. Dua korpus pendek dan synthetic scaling hanya memberi dasar untuk desain proposal yang bisa gagal secara informatif. [Delta kebaruan](novelty-delta.md), [rekonsiliasi pilot](pilot-6b-reconciliation.md).

Audit posisi memakai makalah primer. Uraian terkait SpeechPrune pada Gibier p. 2 dan deskripsi Triage p. 7 memakai istilah yang berbeda. Fig. 2 dan Sec. III-B makalah SpeechPrune menunjukkan attention layer pertama diestimasi dari bobot yang dibinarisasi, sehingga tidak disamakan dengan menjalankan prefill layer tersebut pada seluruh token. `ev-lin-15-03`.
