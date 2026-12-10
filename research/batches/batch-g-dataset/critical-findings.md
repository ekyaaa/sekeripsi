# Batch G Critical Findings: Dataset Risks, Counter-Evidence & Open Decisions

Dokumen ini merangkum temuan kritis, kontra-bukti terhadap asumsi dataset/durasi awal, serta pemisahan item yang dapat ditangani dalam desain eksperimen versus blocker eksternal.

## 1. Kontra-Bukti & Risiko Utama yang Ditemukan

1. **Ancaman bag 1-instance ($N=1$) pada ukuran chunk awal `3.0 s` (`ev-santoso-31-04`, `ev-busso-46-03`, `30` Table 2)**:
   - Hanya `IEMOCAP` yang memiliki rerata durasi di atas `3 s` (`4.5 s`, `ev-busso-44-02`). `MSP-IMPROV` target hanya `1.9 s` dan non-target `3.0 s` (`ev-busso-46-03`), `E-SERAVD` memuncak di `1.8-2.0 s` (`ev-santoso-31-04`), dan `CREMA-D` dilaporkan memiliki mean `2.19 s` pada `30` Table 2.
   - Jika mayoritas utterance suatu korpus berdurasi `<= 3.0 s`, maka pada `w_c = 3.0 s` (non-overlap) akan lahir terlalu banyak bag $N=1$ sehingga hard top-K ($K=1$) tidak memangkas satu chunk pun! **Wajib diuji secara fisik pada Phase 5A.**

2. **Konfound energi sinyal bawaan perekaman pada `Emo-DB` (`ev-burkhardt-45-04`)**:
   - Paper primer `45` Burkhardt (2005, p. 3) menyatakan secara eksplisit bahwa jarak mulut-mikrofon aktor tidak konstan dan *recording gain* disesuaikan antara ucapan keras (*anger*) dan pelan (*sadness*), sehingga **analisis energi sinyal tidak andal**.
   - Hal ini berimplikasi langsung pada desain `B3` (*energy-based baseline*) dan fitur energi pada `B5` di Emo-DB: normalisasi amplitudo/fitur per utterance dan fitur spektral-prosodik (`MFCC, ZCR, F0`) sangat diperlukan agar selector tidak tertipu konfound gain studio.

3. **Kegagalan kualitas & kebocoran data pada dua studi korpus bahasa Indonesia (`31`, `32`)**:
   - `32` Septiyanto (2025) melakukan augmentasi 2:1 (`300 -> 900`) **sebelum** split 80:20 (`180` sampel uji, `ev-septiyanto-32-02`, `ev-septiyanto-32-04`, `ev-septiyanto-32-05`) pada korpus 1 kalimat tunggal (`ev-septiyanto-32-01`) dan merata-ratakan MFCC sebelum memasukkannya ke BiLSTM (`ev-septiyanto-32-03`).
   - `31` Santoso (2026) tidak mencatat ID penutur (`ev-santoso-31-03`), memotong 6 film komersial berhak cipta, memiliki durasi pendek `1.0-2.5 s` (`ev-santoso-31-04`), serta memuat salah tulis rumus Recall/F1 (Eq. 5-6) dan inkonsistensi akurasi (`90%` vs `86%` vs `~73%`).
   - **Keputusan usulan (`PROPOSED`)**: Tolak `E-SERAVD` dan `IndoWaveSentiment` sebagai benchmark utama; catat keduanya hanya sebagai konteks keterbatasan sumber daya SER Indonesia.

4. **Ambiguitas modalitas audio-only & bias *neutral* (`39`, `44`, `46`)**:
   - Pada `CREMA-D`, manusia hanya mengenali `40.9%` emosi target dari audio saja (`ev-cao-39-01`) dengan bias kuat memilih *neutral* (`ev-cao-39-06`) dan `<15%` intensitas ekstrem (`ev-cao-39-05`). Pada `IEMOCAP` dan `MSP-IMPROV`, label diberikan dari **video** (bukan audio-only) dan pada `IEMOCAP` secara **in-context**. Hal ini menetapkan batas langit-langit (*noise floor*) bagi semua model SER berbasis audio saja.

5. **Bahaya *Accuracy* pada kelas tidak seimbang (`46` `ev-busso-46-06`)**:
   - Pada `MSP-IMPROV Natural interaction`, *overall accuracy* mencapai nilai tertinggi (`64.2%`) namun F-score terendah (`39.2%`) karena *Anger* dan *Sad* sangat langka. Ini menjadi bukti primer kuat untuk mengunci `Macro F1` dan `UAR` sebagai metrik kualitas utama (selaras Batch F & `40` Schuller 2009).

---

## 2. Pemisahan Risiko: Dapat Diperbaiki vs Blocker

| Kategori | Item | Dasar Evidence | Tindakan / Usulan (`PROPOSED`) |
| :--- | :--- | :--- | :--- |
| **Fixable (Desain)** | Risiko $N=1$ pada jendela `3.0 s` | `ev-busso-44-02`, `ev-busso-46-03`, `ev-santoso-31-04` | Jalankan simulasi fisik $w_c \in \{1.0, 1.5, 2.0, 3.0\}\text{ s}$ pada Phase 5A dan laporkan hasil terstratifikasi *full corpus* vs *long subset* ($N \ge 2$ atau $N \ge 4$). |
| **Fixable (Desain)** | Konfound energi pada `Emo-DB` | `ev-burkhardt-45-04` | Gunakan normalisasi fitur per-utterance / per-fold train-only dan kombinasikan fitur spektral-prosodik pada `B5`; catat keterbatasan `B3` pada Emo-DB. |
| **Fixable (Desain)** | Keterbatasan 5 sesi `IEMOCAP` untuk inferensi statistik berklaster | `ev-busso-44-01`, `ev-cao-39-02` | Pasangkan `IEMOCAP` (durasi lebih panjang, 5 sesi) dengan `CREMA-D` (91 penutur, kuat untuk *speaker-clustered bootstrap*) bila akses fisik keduanya terpenuhi. |
| **Blocker Eksternal** | Akses fisik `IEMOCAP` & `MSP-IMPROV` memerlukan persetujuan formulir/EULA | `44` USC SAIL, `46` UT Dallas | Pada Phase 5A, ukur langsung korpus legal terbuka (`Emo-DB` & `CREMA-D`), dan dokumentasikan prosedur pengajuan rilis akademik manual untuk `IEMOCAP`/`MSP-IMPROV`. |
| **Blocker Publikasi** | Status `LOCAL_ONLY` pada PDF `39`, `44`, `45`, `46` | `research/corpus-access.json` | Pisahkan dari public build via fail-closed gate `--public-mode` dan sediakan tautan DOI/landing resmi sebagai fallback publik. |
