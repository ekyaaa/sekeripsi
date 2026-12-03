# Research Status, Audit Lintas Batch, dan Daftar Keputusan Terbuka

Terakhir diperbarui: `2026-12-03` (pasca-penyelesaian **Batch 5**: 23/23 `Utama` + 8/47 `Pendukung` terpilih = **31/70 PDF lokal `VERIFIED` full-text**, 39/47 `Pendukung` disaring judul/abstrak saja, 8/78 belum tersedia)

## 1. Status Umum Repositori

| Komponen | Status | Keterangan |
| :--- | :---: | :--- |
| Konteks penelitian Markdown (`research/`) | `DECIDED` / `PROPOSED` | Satu arah penelitian aktif (Context Ablation Study pesan penawaran B2B berbasis LLM); `business-logic.md` (11 tahap pipeline), `methodology.md` (Bagian 1-8 termasuk dataset, sampling, provenance, etika), dan `statistical-analysis.md` (Bagian 1-11 termasuk ICC desain tidak lengkap) telah diselaraskan lintas Batch 1-5 (seluruh rancangan operasional/statistik tetap `PROPOSED` hingga finalisasi & pilot) |
| Korpus PDF literatur (`articles/proposal/`) | `VERIFIED` (utuh, tidak dimodifikasi) | 78 target artikel di `article-list.md`: **70 PDF valid** di disk (`23/23 Utama`, `47/55 Pendukung`), **8 artikel `Pendukung` belum tersedia** (`27, 31, 60, 61, 69, 70, 71, 73`, dilarang disitasi) |
| Telaah full-text per artikel (`research/papers/`) | `VERIFIED` (**31/70 PDF lokal**) | **Seluruh 23/23 `Utama` selesai (`VERIFIED`)**: Batch 1 (`55, 78, 04, 10, 11, 17`), Batch 2 (`21, 22, 29, 30, 32`), Batch 3 (`33, 35, 43, 44, 47, 54`), Batch 4 (`62, 64, 66, 68, 76, 77`). **Batch 5 `Pendukung` full-text selesai (8 ID)**: `28, 36, 45, 46, 49, 52, 56, 65`. **Screened only (39 ID `Pendukung`)**: tercatat di [search-log.md](search-log.md), **tidak** dihitung sebagai full-text dan tidak disitasi |
| Evidence matrix (`research/synthesis/evidence-matrix.md`) | `VERIFIED` (**148 baris `VERIFIED`, 0 `PENDING`**) | 148 kutipan verbatim halaman fisik 1-based terverifikasi dari 31 PDF lokal (30 Batch 1 + 24 Batch 2 + 28 Batch 3 + 33 Batch 4 + 33 Batch 5), dengan daftar eksplisit kandidat referensi eksternal `PENDING` yang tidak boleh diatribusikan ke korpus lokal |
| Search log (`research/search-log.md`) | `VERIFIED` | Memuat tabel penyaringan lengkap 47 PDF `Pendukung` lokal (8 Include / 39 Exclude) serta 7 kueri pencarian eksternal aktual (`2026-12-03`) untuk kandidat `PENDING` (tanpa unduhan otomatis ke `articles/proposal/`) |
| Research gap (`research/synthesis/research-gap.md`) | `PARTIAL` / `PENDING` | Posisi gap dinilai **layak dengan penyempitan eksplisit** berbasis 31 PDF terverifikasi; menunggu tahap terpisah *Evidence Synthesis & Methodology Finalization* serta persetujuan dosen pembimbing |
| Naskah proposal (`latex/proposal/`) | `INACTIVE` (scaffold kosong) | `document.json` tetap `"active": false` / `"status": "inactive"`; BibTeX kosong, evidence map `{}` |
| Web preview (`web/`) | `READY` (empty state) | `web/src/generated/index.json` kosong (`{"documents": []}`) dan menampilkan empty state yang valid |

## 2. Ringkasan Ketersediaan Korpus dan Progres Telaah (Batch 1-5)

Verifikasi terhadap working tree per `2026-12-03`:
- Total target dalam [../articles/proposal/article-list.md](../articles/proposal/article-list.md): **78 artikel unik** (ID `01` sampai `78`).
- Tersedia fisik di `articles/proposal/`: **70 PDF** (`23/23 Utama`, `47/55 Pendukung`).
- **Distribusi status telaah 78 target artikel**:
  1. **Full-text `VERIFIED` (31 artikel: 23 `Utama` + 8 `Pendukung`)**:
     - **Batch 1 `Utama` (6 ID)**: `55` Srivastava et al. (2026, arXiv v2), `78` Wang et al. (2023, arXiv v1), `04` Kumar et al. (2024, arXiv v3), `10` Mei et al. (2025, arXiv v2), `11` Salemi et al. (2024, ACL 2024), `17` Zhang et al. (2025, TMLR).
     - **Batch 2 `Utama` (5 ID)**: `21` Lee et al. (2024, *IEEE Access* early-access), `22` Lim & Schmälzle (2024 / PDF lokal arXiv v2 2023), `29` Smith et al. (2022, ACL NLP4ConvAI), `30` Su et al. (2026, EMNLP 2026 Main), `32` Zhang et al. (2026 / PDF lokal arXiv v1 Nov 2025).
     - **Batch 3 `Utama` (6 ID)**: `33` Adlakha et al. (2024, TACL), `35` Bayat et al. (2025, ACL), `43` Min et al. (2023, EMNLP), `44` Song et al. (2024, Findings EMNLP), `47` Wanner et al. (2024, `*SEM`), `54` Rashkin et al. (2023, *Computational Linguistics*).
     - **Batch 4 `Utama` (6 ID)**: `62` Bürkner & Vuorre (2019, *AMPPS*), `64` Gambarota & Altoè (2024, *Int J Psychol*), `66` Howcroft & Rieser (2021, EMNLP 2021), `68` Liddell & Kruschke (PDF lokal draf SSRN Nov 2017 / terbit *JESP* 2018), `76` Taylor et al. (2023 / online 2022, *Behavior Research Methods*), `77` Vanbelle et al. (2024, *BMC Med Res Methodol*).
     - **Batch 5 `Pendukung` terpilih (8 ID)**: `28` Shi et al. (2026, EMNLP 2026 Industry Track; *catatan COI afiliasi LESSIE*), `36` Guo et al. (2022, TACL), `45` Sun et al. (2026, arXiv v1), `46` Wallat et al. (PDF lokal arXiv v1 Dec 2024 / katalog ACM 2025), `49` Batzner et al. (PDF lokal arXiv v1 Nov 2025 / diterima AIES 2025), `52` Kshirsagar & Chandak (2026, IJCOREM; **dinilai kritis sebagai studi kasus OJT *low-rigor* tanpa data numerik**), `56` Zhang, Liu, & August (2026, arXiv v1 Jun 2026), `65` ten Hove, Jorgensen, & van der Ark (2024, *Psychological Methods* Vol. 29(5), PDF p. 1 = sampul UvA-DARE).
  2. **Screened only (39 artikel `Pendukung` lokal)**: disaring pada tingkat judul/abstrak di [search-log.md](search-log.md) Bagian 2; **bukan** telaah full-text dan **tidak** disitasi.
  3. **Belum tersedia fisik (8 artikel `Pendukung`)**: ID `60` (Baayen, 2008), `61` (Brauer & Curtin, 2018), `70` (Pujol-Rigol, 2025), `27` (Saxena, 2026), `31` (Wang, 2026), `69` (Lin, 2015), `71` (Qiu, 2026), `73` (Schober, 2021). Dilarang keras disitasi.

## 3. Audit Konsistensi Lintas Batch (Batch 1-5)

### 3.1 Rekonsiliasi Bukti <-> RQ <-> Metode <-> Variabel <-> Output

| Komponen Penelitian | Dokumen Kanonis | Cakupan Bukti Lokal Terverifikasi (`evidence-matrix.md`) | Kekuatan / Celah Tersisa |
| :--- | :--- | :--- | :--- |
| **Research Gap & Positioning** | `research-requirements.md`, `synthesis/research-gap.md` | `CLM-NEAR-01`..`CLM-NEAR-02`, `CLM-CTX-01`..`CLM-CTX-06`, `CLM-DOM-01`..`CLM-DOM-05` (`ev-srivastava-*`, `ev-wang-*`, `ev-kumar-*`, `ev-salemi-*`, `ev-zhang-*`, `ev-su-*`, `ev-zhangq-*`) | Gap **layak dengan penyempitan eksplisit**; perlu cek publikasi B2B ber-paywall (`31`, `27`) & status versi preprint sebelum proposal. |
| **Taksonomi Konteks (`P, Ca, Co, Ct, I, B`) & Ablation (`E0-E6`)** | `methodology.md` Bag. 2-4 | `CLM-TAX-01`, `CLM-CTX-01`..`CLM-CTX-06`, `CLM-PIPE-04c` (`ev-mei-*`, `ev-srivastava-*`, `ev-salemi-*`, `ev-zhang-*`, `ev-wallat-03`) | Adaptasi domain B2B `PROPOSED`; uji anti-kebocoran blok (`I` vs `Co`/`B`) wajib diverifikasi pada pilot 5-10 prospek. |
| **Human Evaluation, Rubrik 1-5, & Protokol Praktisi (RQ1, RQ2)** | `methodology.md` Bag. 6-7 | `CLM-EVAL-01`, `CLM-DOM-01`..`CLM-DOM-05`, `CLM-PIPE-06d` (`ev-lee-*`, `ev-lim-*`, `ev-smith-*`, `ev-su-*`, `ev-zhangq-*`, `ev-zhangl-04`) | Rubrik berjangkar 1-5 **belum tervalidasi empiris**; menunggu tinjauan pakar mitra dan kalibrasi pilot. |
| **Audit Faktualitas & Faithfulness (RQ3)** | `methodology.md` Bag. 8 | `CLM-FAC-01`..`CLM-FAC-06`, `CLM-FACT-07`, `CLM-PIPE-03`..`CLM-PIPE-04` (`ev-adlakha-*`, `ev-bayat-*`, `ev-min-*`, `ev-song-*`, `ev-wanner-*`, `ev-rashkin-*`, `ev-guo-*`, `ev-sun-*`, `ev-wallat-*`) | Protokol dua kerangka (`verdict_full` vs `verdict_prompt`) kuat secara literatur; belum teruji pilot di email B2B pendek. |
| **Analisis Statistik, Agreement, Power, & Fallback** | `statistical-analysis.md` Bag. 1-11 | `CLM-STAT-01`..`CLM-STAT-07` (`ev-burkner-*`, `ev-gambarota-*`, `ev-howcroft-*`, `ev-liddell-*`, `ev-taylor-*`, `ev-vanbelle-*`, `ev-tenhove-*`) | CLMM, agreement desain lengkap, dan ICC desain tidak lengkap (`65`) terverifikasi lokal; **Holm (1979), Krippendorff, GLMM, Friedman/Wilcoxon, & TOST** masih kandidat eksternal `PENDING`. |
| **Supporting Sales Pipeline 11 Tahap (NexLeads)** | `business-logic.md` Bag. 1-6 | `CLM-PIPE-01`..`CLM-PIPE-06` (`ev-shi-*`, `ev-guo-*`, `ev-wallat-*`, `ev-kshirsagar-*`, `ev-zhangl-*`) | Multi-source discovery & verification didukung lokal; **WSM formal, Entity Resolution, Query Expansion, & ML scoring pembanding** belum punya PDF lokal (`PENDING` di `search-log.md`). |
| **Dataset, Sampling, Provenance, Kontrol, & Etika** | `methodology.md` Bag. 5 | `CLM-DATA-01`..`CLM-DATA-03`, `CLM-CTX-02`..`CLM-CTX-03`, `CLM-PIPE-03d` (`ev-shi-04..05`, `ev-batzner-*`, `ev-zhangl-05`, `ev-guo-04`, `ev-srivastava-04`) | Bias seleksi & batas *ecological validity* terdokumentasi jujur; **Gebru et al. (2021) Datasheets** masih kandidat OA `PENDING`; legal/ToS review wajib sebelum pengumpulan data. |

### 3.2 Ringkasan Kontra-Bukti & Klaim Belum Terverifikasi (Lintas Batch 1-5)

1. **Kontra-bukti utama yang wajib tetap tercermin dalam hipotesis & interpretasi**:
   - Menambah konteks personalisasi tidak selalu meningkatkan kualitas maupun faktualitas: `ev-sun-01..02` menunjukkan *personalization-induced hallucinations* memburuk saat konteks makin panjang; `ev-zhangl-02..03` menemukan >60% atribut yang dianggap relevan oleh LLM ditolak manusia dan 54,6% respons terpersonalisasi dinilai `<= 3.0` (tidak lebih baik dari generik).
   - Atribusi dan *Audit Trail* post-hoc tidak menjamin *causal faithfulness*: hingga 57% sitasi RAG bisa berupa *post-rationalization* (`ev-wallat-01`, `ev-wallat-02`).
   - Presisi faktual tinggi tidak otomatis bermakna pesan berguna (pesan generik kosong pada `E0` bisa bebas salah namun tidak relevan, `ev-bayat-05`, `ev-rashkin-05`, `ev-song-05`).
   - *LLM-as-judge* tidak andal untuk personalisasi karena bias *self-rewarding* (`ev-zhangl-04`) dan korelasi terbatas pada *faithfulness* (`ev-adlakha-03`).
   - Bias seleksi *online visibility* (`ev-shi-04`), *top-ranked WSM*, *complete-case*, dan keterbatasan *ecological validity* (`ev-batzner-03`) membatasi klaim generalisasi.
2. **Klaim/metode yang belum terverifikasi secara empiris atau lokal**:
   - Validitas rubrik 1-5, protokol audit klaim pada email B2B pendek, dan kecukupan `N` (belum ada pilot atau simulasi power aktual).
   - Efektivitas komersial pengiriman pesan, WSM bobot `30/30/15/10/15` (murni contoh preferensi bisnis), dan kualitas bukti ID `52` (studi kasus OJT kualitatif tanpa data numerik, `ev-kshirsagar-04`).
   - Keselarasan teks/halaman 11 PDF lokal berstatus preprint/draf terhadap versi penerbit (`55, 78, 04, 10, 22, 32, 68, 45, 46, 49, 56`).

### 3.3 Daftar Prioritas Pengadaan PDF Eksternal Sebelum Penulisan Proposal

1. **Prioritas 1 (Wajib jika disitasi di Metodologi & Analisis Statistik)**:
   - `Holm (1979)` (*Scand. J. Stat.*, `10.2307/4615733`) untuk koreksi multiplisitas 6 kontras primer.
   - `Gebru et al. (2021)` (*Datasheets for Datasets*, CACM, Open Access `10.1145/3458723`) untuk dokumentasi *frozen dataset* & *provenance*.
   - `Krippendorff (2011/2018)` (UPenn ScholarlyCommons Open Access) apabila opsi *partial overlap* membutuhkan Krippendorff's alpha ordinal/nominal selain ICC ID `65`.
   - Rujukan primer **GLMM binomial/Poisson/NB** (mis. Bolker et al., 2009 / Brooks et al., 2017) untuk pemodelan audit klaim berklaster.
2. **Prioritas 2 (Fondasi Formal Pipeline Pendukung NexLeads)**:
   - `Fishburn (1967)` / `Triantaphyllou (2000)` untuk formulasi formal WSM/MCDA dan perbandingan TOPSIS/AHP.
   - `Elmagarmid et al. (2007)` / `Christophides et al. (2020)` untuk *Entity Resolution / Deduplication*.
   - `Carpineto & Romano (2012)` untuk *Query Expansion*.
   - `González-Flores et al. (2025)` (*Frontiers in AI*, Open Access `10.3389/frai.2025.1554325`) untuk perbandingan ML *lead scoring* vs WSM *cold-start*.
3. **Prioritas 3 (Kondisional, Akses Paywall Domain, & Verifikasi Versi)**:
   - `Lakens et al. (2018)` (Open Access, *AMPPS*) hanya jika opsi MEC diuji secara frequentist TOST; `Friedman (1937)` & `Wilcoxon (1945)` hanya jika fallback ekstrem digunakan.
   - Akses legal kampus untuk ID `31` (Wang, 2026, B2B Sales GenAI) dan ID `27` (Saxena, 2026, PromoCraft+), serta pengecekan versi terbit 11 PDF preprint/draf lokal (`68` *JESP* 2018, `46` ACM 2025, `49` AIES 2025, `22`, `32`, dll.).

## 4. Daftar Keputusan `PROPOSED` / `PENDING` yang Harus Dikunci

| No | Area Ketidakpastian | Status | Rincian yang Perlu Ditetapkan |
| :---: | :--- | :---: | :--- |
| 1 | Persetujuan administratif judul & identitas penguji | `PENDING` | Persetujuan judul oleh dosen pembimbing; penetapan nama/NIP Pembimbing Utama, Pembahas I, Pembahas II, dan jadwal seminar proposal |
| 2 | Mitra industri, produk `P`, dan konfigurasi kampanye `Ca` | `PENDING` | Identitas mitra, satu produk target, batas klaim terlarang (`prohibited claims`), target industri/wilayah, dan kriteria ICP aktual |
| 3 | Kanal utama eksperimen | `PROPOSED` | Rekomendasi awal adalah satu kanal (**email**); perlu konfirmasi final (WhatsApp tetap fitur produk di luar eksperimen) |
| 4 | Model LLM, versi, dan parameter generasi | `PENDING` | Penetapan satu `model_name` + `model_version` terpin (bukan alias bergulir), `prompt_template_version`, urutan blok kanonis, dan parameter decoding |
| 5 | Batas taksonomi konteks, overlap, dan dependency | `PROPOSED` / `PENDING` | Penguncian aturan batas blok (`Ca, Co, Ct, I, B`) pada pilot: aturan sapaan `E0` & `E4`, isi blok `I` (tanpa skor WSM), dan hasil 3 uji anti-kebocoran ([methodology.md](methodology.md) Bag. 4.2) |
| 6 | Sumber data, aturan ICP/WSM, & inklusi blok kosong | `PROPOSED` / `PENDING` | Daftar sumber legal + verifikasi ToS aktual, bobot final WSM (menggantikan contoh `30/30/15/10/15`), ambang `tau`, opsi missingness M1 vs M2, uji sensitivitas bobot, serta aturan inklusi prospek dengan `B` kosong ([business-logic.md](business-logic.md) Bag. 5 & [methodology.md](methodology.md) Bag. 5.1) |
| 7 | Rubrik evaluasi manusia 1-5 | `PROPOSED` / `PENDING` | Validasi isi oleh praktisi/pakar mitra, ronde kalibrasi terpisah, dan uji pilot 5-10 prospek (*disjoint* dari set utama) |
| 8 | Evaluator praktisi & skema penugasan | `PROPOSED` / `PENDING` | Jumlah akhir praktisi (angka 3 asumsi awal), kontrak *informed consent*/NDA, dan pilihan *full* vs *partial overlap* pasca-pilot |
| 9 | Studi pilot, MMES, & *simulation-based power analysis* | `PROPOSED` / `PENDING` | Menjalankan pilot 5-10 prospek, menetapkan MMES bersama praktisi & pembimbing, lalu mengunci `N` akhir via simulasi power ([statistical-analysis.md](statistical-analysis.md) Bag. 8) |
| 10 | Protokol analisis statistik akhir | `PROPOSED` / `PENDING` | Mengunci Opsi A vs B *gatekeeping*, definisi family sekunder, kriteria *agreement* pilot, serta pengadaan PDF referensi statistik Prioritas 1 |
| 11 | Protokol audit faktualitas/faithfulness | `PROPOSED` / `PENDING` | Kalibrasi anotator ganda pada pilot (5-10 prospek) untuk `verdict_full` & `verdict_prompt`, validasi dekomposisi klaim, dan aturan *spot audit* |
| 12 | Etika, privasi, retensi, dan kepatuhan hukum/ToS | `PENDING` | Tinjauan kepatuhan hukum/ToS aktual sumber data (tanpa klaim kepatuhan otomatis), kebijakan retensi/penghapusan data mentah, dan perjanjian kerahasiaan mitra |
| 13 | Pengadaan PDF eksternal `PENDING` & cek versi preprint | `PENDING` | Pengadaan legal kandidat Prioritas 1-2 di [search-log.md](search-log.md) dan verifikasi keselarasan 11 PDF preprint/draf lokal sebelum aktivasi `latex/proposal/` |

## 5. Rekomendasi Kesiapan Tahap Berikutnya (Penilaian Jujur)

- **Status kesiapan saat ini**:
  - **SIAP** memasuki tahap terpisah **Evidence Synthesis & Methodology Finalization** (konsolidasi temuan lintas 31 PDF terverifikasi, penguncian daftar keputusan `PROPOSED`/`PENDING` bersama pembimbing dan mitra, serta pengadaan PDF eksternal Prioritas 1-2).
  - **BELUM SIAP untuk penulisan proposal resmi** (*NOT ready for proposal writing*): `latex/proposal/document.json` wajib tetap berstatus **`inactive`** sampai (1) keputusan kunci No. 1-12 di atas dikonfirmasi/dikunci (minimal identitas mitra/produk, spesifikasi metodologi terkunci, dan rencana pilot/etika disetujui pembimbing), dan (2) referensi eksternal `PENDING` yang akan disitasi di naskah memiliki berkas PDF lokal terverifikasi di `articles/proposal/`.
- **Langkah selanjutnya (menunggu instruksi eksplisit pengguna, tidak dijalankan otomatis)**:
  1. Meninjau hasil Batch 5 dan audit lintas Batch 1-5 bersama pengguna/pembimbing.
  2. Menjalankan tahap terpisah **Evidence Synthesis & Methodology Finalization** serta memperoleh berkas PDF resmi untuk kandidat eksternal Prioritas 1-2 yang dipilih.
  3. Mengaktifkan `latex/proposal/document.json` hanya setelah seluruh prasyarat finalisasi metodologi dan PDF sitasi terpenuhi.
