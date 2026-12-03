# Research Status, Audit Lintas Batch, dan Daftar Keputusan Terbuka

Terakhir diperbarui: `2026-12-03` (pasca-penyelesaian **Prompt 6B Supplementary Literature Review**: **33/33 `Utama`** + **11/50 `Pendukung`** terpilih = **44/83 PDF lokal `VERIFIED` full-text**, 39/50 `Pendukung` *screened only*, 8/91 belum tersedia)

## 1. Status Umum Repositori

| Komponen | Status | Keterangan |
| :--- | :---: | :--- |
| Konteks penelitian Markdown (`research/`) | `DECIDED` / `PROPOSED` | Satu arah penelitian aktif (Context Ablation Study pesan penawaran B2B berbasis LLM); `business-logic.md`, `methodology.md` (termasuk adaptasi *Datasheets for Datasets*), dan `statistical-analysis.md` (termasuk Holm primer `91`, Aickin & Gensler `87`, Krippendorff `88`, GLMM `89-90`) telah diselaraskan lintas Batch 1-5 dan Prompt 6B (seluruh rancangan operasional/statistik tetap `PROPOSED` hingga Prompt 6C & pilot) |
| Korpus PDF literatur (`articles/proposal/`) | `VERIFIED` | **91 target artikel** di `article-list.md`: **83 PDF valid** di disk (**33/33 `Utama`**, **50/58 `Pendukung`**), **8 artikel `Pendukung` belum tersedia** (`27, 31, 60, 61, 69, 70, 71, 73`, dilarang disitasi) |
| Telaah full-text per artikel (`research/papers/`) | `VERIFIED` (**44/83 PDF lokal**) | **Seluruh 33/33 `Utama` selesai (`VERIFIED`)**: Batch 1 (`55, 78, 04, 10, 11, 17`), Batch 2 (`21, 22, 29, 30, 32`), Batch 3 (`33, 35, 43, 44, 47, 54`), Batch 4 (`62, 64, 66, 68, 76, 77`), Prompt 6B (`79, 80, 81, 82, 83, 85, 86, 87, 88, 91`). **`Pendukung` full-text selesai (11 ID)**: Batch 5 (`28, 36, 45, 46, 49, 52, 56, 65`) + Prompt 6B (`84, 89, 90`). **Screened only (39 ID `Pendukung`)**: tercatat di [search-log.md](search-log.md), **tidak** dihitung sebagai full-text dan tidak disitasi |
| Evidence matrix (`research/synthesis/evidence-matrix.md`) | `VERIFIED` (**202 baris `VERIFIED`, 0 `PENDING`**) | 202 kutipan verbatim halaman fisik 1-based terverifikasi dari 44 PDF lokal (30 Batch 1 + 24 Batch 2 + 28 Batch 3 + 33 Batch 4 + 33 Batch 5 + 54 Prompt 6B), seluruhnya lulus cek PDF termasuk 2 PDF pindaian/OCR terverifikasi visual (`87`, `91`) |
| Search log (`research/search-log.md`) | `VERIFIED` | Memuat penyaringan lengkap 47 PDF `Pendukung` lokal Batch 5, 7 kueri pencarian eksternal Batch 5, serta catatan provenance penambahan korpus Prompt 6A/6B (ID `79-91`) termasuk penambahan primer Holm (1979) sebagai ID `91` |
| Research gap (`research/synthesis/research-gap.md`) | `PARTIAL` / `PENDING` | Posisi gap dinilai **layak dengan penyempitan eksplisit** berbasis 44 PDF terverifikasi; menunggu tahap **Prompt 6C (Evidence Synthesis & Methodology Finalization)** serta persetujuan pembimbing |
| Naskah proposal (`latex/proposal/`) | `INACTIVE` (scaffold kosong) | `document.json` tetap `"active": false` / `"status": "inactive"`; BibTeX kosong, evidence map `{}` |
| Web preview (`web/`) | `READY` (empty state) | `web/src/generated/index.json` kosong (`{"documents": []}`) dan menampilkan empty state yang valid |

## 2. Ringkasan Ketersediaan Korpus dan Progres Telaah (Batch 1-5 + Prompt 6B)

Verifikasi terhadap working tree per `2026-12-03`:
- Total target dalam [../articles/proposal/article-list.md](../articles/proposal/article-list.md): **91 artikel unik** (ID `01` sampai `91`).
- Tersedia fisik di `articles/proposal/`: **83 PDF valid** (`33/33 Utama`, `50/58 Pendukung`).
- **Distribusi status telaah 91 target artikel**:
  1. **Full-text `VERIFIED` (44 artikel: 33 `Utama` + 11 `Pendukung`)**:
     - **Batch 1 `Utama` (6 ID)**: `55` Srivastava et al. (2026, arXiv v2), `78` Wang et al. (2023, arXiv v1), `04` Kumar et al. (2024, arXiv v3), `10` Mei et al. (2025, arXiv v2), `11` Salemi et al. (2024, ACL 2024), `17` Zhang et al. (2025, TMLR).
     - **Batch 2 `Utama` (5 ID)**: `21` Lee et al. (2024, *IEEE Access* early-access), `22` Lim & Schmälzle (2024 / PDF lokal arXiv v2 2023), `29` Smith et al. (2022, ACL NLP4ConvAI), `30` Su et al. (2026, EMNLP 2026 Main), `32` Zhang et al. (2026 / PDF lokal arXiv v1 Nov 2025).
     - **Batch 3 `Utama` (6 ID)**: `33` Adlakha et al. (2024, TACL), `35` Bayat et al. (2025, ACL), `43` Min et al. (2023, EMNLP), `44` Song et al. (2024, Findings EMNLP), `47` Wanner et al. (2024, `*SEM`), `54` Rashkin et al. (2023, *Computational Linguistics*).
     - **Batch 4 `Utama` (6 ID)**: `62` Bürkner & Vuorre (2019, *AMPPS*), `64` Gambarota & Altoè (2024, *Int J Psychol*), `66` Howcroft & Rieser (2021, EMNLP 2021), `68` Liddell & Kruschke (PDF lokal draf SSRN Nov 2017 / terbit *JESP* 2018), `76` Taylor et al. (2023 / online 2022, *Behavior Research Methods*), `77` Vanbelle et al. (2024, *BMC Med Res Methodol*).
     - **Batch 5 `Pendukung` terpilih (8 ID)**: `28` Shi et al. (2026, EMNLP 2026 Industry Track; *COI LESSIE*), `36` Guo et al. (2022, TACL), `45` Sun et al. (2026, arXiv v1), `46` Wallat et al. (arXiv v1 Dec 2024 / ACM 2025), `49` Batzner et al. (arXiv v1 Nov 2025 / AIES 2025), `52` Kshirsagar & Chandak (2026, IJCOREM; *OJT low-rigor*), `56` Zhang, Liu, & August (2026, arXiv v1), `65` ten Hove, Jorgensen, & van der Ark (2024, *Psychological Methods* Vol. 29(5), PDF p. 1 = sampul UvA-DARE).
     - **Prompt 6B Tambahan (13 ID: 10 `Utama` + 3 `Pendukung`)**: `79` Kaplan, Seker, & Yoruk (2025, *Frontiers in AI* OA; *COI OptiWisdom*), `80` D'Haen et al. (2016, UGent *Working Paper* lokal / *DSS* 2016), `81` Carpineto & Romano (2012, *ACM Computing Surveys*), `82` Xu et al. (2024, *Frontiers of Computer Science* OA), `83` Gschwind et al. (2019, arXiv v3 / IEEE BigData 2019), `84` Kaufman & Klevs (2022, *Political Analysis* OA, `Pendukung`), `85` Tofallis (2014, UHRA *Working Paper* lokal / *INFORMS Trans. Educ.* 2014), `86` Gebru et al. (2021, arXiv v8 / *CACM* 2021), `87` Aickin & Gensler (1996, *AJPH* 86(5):726-728 OA pindaian/OCR terverifikasi visual), `88` Krippendorff (2011, dokumen metodologis institusional Penn ScholarlyCommons `2011.1.25`), `89` Bolker et al. (2009, *Trends in Ecology & Evolution*, `Pendukung`), `90` Brooks et al. (2017, *The R Journal*, `Pendukung` opsional), `91` Holm (1979, *Scand. J. Stat.* 6(2):65-70 via JSTOR pindaian/OCR terverifikasi visual, PDF p. 1 = sampul JSTOR).
  2. **Screened only (39 artikel `Pendukung` lokal)**: disaring pada tingkat judul/abstrak di [search-log.md](search-log.md) Bagian 2; **bukan** telaah full-text dan **tidak** disitasi.
  3. **Belum tersedia fisik (8 artikel `Pendukung`)**: ID `27, 31, 60, 61, 69, 70, 71, 73`. Dilarang keras disitasi.

## 3. Audit Konsistensi Lintas Batch (Batch 1-5 + Prompt 6B)

### 3.1 Rekonsiliasi Bukti <-> RQ <-> Metode <-> Variabel <-> Output

| Komponen Penelitian | Dokumen Kanonis | Cakupan Bukti Lokal Terverifikasi (`evidence-matrix.md`) | Kekuatan / Celah Tersisa |
| :--- | :--- | :--- | :--- |
| **Research Gap & Positioning** | `research-requirements.md`, `synthesis/research-gap.md` | `CLM-NEAR-01..02`, `CLM-CTX-01..06`, `CLM-DOM-01..05`, `CLM-PIPE-07..08` | Gap **layak dengan penyempitan eksplisit**; konsolidasi final dilakukan pada Prompt 6C (cek opsional paywall `31`, `27` dan versi preprint). |
| **Taksonomi Konteks (`P, Ca, Co, Ct, I, B`) & Ablation (`E0-E6`)** | `methodology.md` Bag. 2-4 | `CLM-TAX-01`, `CLM-CTX-01..06`, `CLM-PIPE-04c` | Adaptasi domain B2B `PROPOSED`; definisi batas blok `Ca`/`I` dan uji anti-kebocoran wajib dikunci di Prompt 6C & pilot. |
| **Human Evaluation, Rubrik 1-5, & Protokol Praktisi (RQ1, RQ2)** | `methodology.md` Bag. 6-7 | `CLM-EVAL-01`, `CLM-DOM-01..05`, `CLM-PIPE-06d` | Rubrik berjangkar 1-5 **belum tervalidasi empiris**; menunggu tinjauan pakar mitra dan kalibrasi pilot. |
| **Audit Faktualitas & Faithfulness (RQ3)** | `methodology.md` Bag. 8 | `CLM-FAC-01..06`, `CLM-FACT-07`, `CLM-PIPE-03..04` | Protokol dua kerangka (`verdict_full` vs `verdict_prompt`) kuat secara literatur; belum teruji pilot di email B2B pendek. |
| **Analisis Statistik, Agreement, Power, & Fallback** | `statistical-analysis.md` Bag. 1-11 | `CLM-STAT-01..12` (`62, 64, 65, 66, 68, 76, 77, 87, 88, 89, 90, 91`) | **Celah prioritas tinggi Batch 4-5 telah tertutup penuh** (Holm primer `91` + Aickin & Gensler `87`, Krippendorff `88`, GLMM `89-90`). Tersisa item kondisional opsional (TOST `Lakens 2018`, fallback ekstrem `Friedman/Wilcoxon`). |
| **Supporting Sales Pipeline 11 Tahap (NexLeads)** | `business-logic.md` Bag. 1-6 | `CLM-PIPE-01..13` (`28, 36, 45, 46, 52, 56, 79, 80, 81, 82, 83, 84, 85`) | Discovery, *query expansion*, *generative IE*, *staged company ER*, dan kritik formal SAW/WSM telah terverifikasi lokal (catatan jujur: `85` != Fishburn/Triantaphyllou; `83-84` != Elmagarmid/Christophides; bobot/ambang tetap `PENDING` mitra). |
| **Dataset, Sampling, Provenance, Kontrol, & Etika** | `methodology.md` Bag. 5 | `CLM-DATA-01..04`, `CLM-PIPE-08d`, `CLM-PIPE-11..12` (`28, 49, 56, 80, 83, 84, 86`) | Adaptasi *Datasheets for Datasets* (`86`) + bias *HTML crawlability* (`80`) terintegrasi; tinjauan hukum/ToS aktual tetap wajib sebelum pengumpulan data. |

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
   - Keselarasan teks/halaman 15 PDF lokal berstatus preprint/draf/working paper terhadap versi penerbit (`55, 78, 04, 10, 22, 32, 68, 45, 46, 49, 56, 80, 83, 85, 86`), status non-jurnal institusional ID `88` (Krippendorff 2011), serta catatan OCR pindaian terverifikasi visual pada ID `87` dan `91`.

### 3.3 Status Pengadaan PDF Eksternal Pasca-Prompt 6B

1. **Ditutup di Korpus Lokal (`VERIFIED` pada ID `79-91`)**:
   - **Koreksi multiplisitas Holm**: `Holm (1979)` primer (`ID 91`, *Scand. J. Stat.* via JSTOR) + `Aickin & Gensler (1996)` (`ID 87`, *AJPH* OA untuk *Holm-adjusted P values* dan perbandingan ANOVA vs direct Holm).
   - **Dokumentasi dataset**: `Gebru et al. (2021)` (`ID 86`, arXiv v8 *Datasheets for Datasets*).
   - **Reliabilitas data tidak lengkap**: `Krippendorff (2011)` (`ID 88`, Penn ScholarlyCommons `2011.1.25`).
   - **GLMM & perangkat lunak opsional**: `Bolker et al. (2009)` (`ID 89`, *TREE*) dan `Brooks et al. (2017)` (`ID 90`, *The R Journal*, opsional).
   - **Pipeline pendukung**: `Kaplan et al. (2025)` (`ID 79`), `D'Haen et al. (2016)` (`ID 80`, UGent WP), `Carpineto & Romano (2012)` (`ID 81`, *ACM CSUR*), `Xu et al. (2024)` (`ID 82`, *FCS* OA), `Gschwind et al. (2019)` (`ID 83`, arXiv v3), `Kaufman & Klevs (2022)` (`ID 84`, *Political Analysis* OA), dan `Tofallis (2014)` (`ID 85`, UHRA WP).
2. **Tersisa Opsional / Kondisional (`PENDING`, belum ada PDF lokal, tidak memblokir Prompt 6C)**:
   - `Lakens et al. (2018)` (TOST frequentist, hanya jika opsi MEC diuji secara frequentist) dan `Friedman (1937)` / `Wilcoxon (1945)` (hanya bila fallback ekstrem nonparametrik terpaksa dipakai).
   - Referensi pembanding opsional jika diinginkan pada Bab II: `Fishburn (1967)` / `Triantaphyllou (2000)`, `Elmagarmid et al. (2007)` / `Christophides et al. (2020)`, `González-Flores et al. (2025)`, serta akses legal kampus untuk artikel paywall domain B2B ID `31` (Wang, 2026) dan ID `27` (Saxena, 2026).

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
| 10 | Protokol analisis statistik akhir | `PROPOSED` / `PENDING` | Mengunci Opsi A vs B *gatekeeping*, definisi family sekunder, kriteria *agreement* pilot, serta usulan penyederhanaan analisis audit klaim (`statistical-analysis.md` Bag. 7.4) |
| 11 | Protokol audit faktualitas/faithfulness | `PROPOSED` / `PENDING` | Kalibrasi anotator ganda pada pilot (5-10 prospek) untuk `verdict_full` & `verdict_prompt`, validasi dekomposisi klaim, dan aturan *spot audit* |
| 12 | Etika, privasi, retensi, dan kepatuhan hukum/ToS | `PENDING` | Tinjauan kepatuhan hukum/ToS aktual sumber data (tanpa klaim kepatuhan otomatis), kebijakan retensi/penghapusan data mentah, penyusunan *Datasheet* reflektif (`86`), dan perjanjian kerahasiaan mitra |
| 13 | Cek versi preprint/working paper & item kondisional | `PENDING` | Verifikasi keselarasan 15 PDF preprint/draf/working paper lokal serta keputusan opsional pengadaan item kondisional (TOST / Friedman-Wilcoxon / paywall `27, 31`) sebelum aktivasi `latex/proposal/` |

## 5. Rekomendasi Kesiapan Tahap Berikutnya (Penilaian Jujur)

- **Status kesiapan saat ini**:
  - **SIAP** memasuki tahap **Prompt 6C: Evidence Synthesis & Methodology Finalization** (sintesis tematik utuh lintas **44 PDF lokal `VERIFIED`** dengan **202 kutipan verbatim**, penguncian keputusan `PROPOSED`/`PENDING` No. 1-13 bersama pengguna/pembimbing/mitra, termasuk pilihan Opsi A vs B *gatekeeping*, isi blok `I`, dan penyederhanaan analisis audit klaim).
  - **BELUM SIAP untuk penulisan proposal resmi** (*NOT ready for proposal writing*): `latex/proposal/document.json` wajib tetap berstatus **`inactive`** sampai (1) Prompt 6C menyelesaikan sintesis literatur akhir dan mengunci spesifikasi metodologi/statistik, serta (2) keputusan kunci No. 1-12 (minimal identitas mitra/produk, model LLM terpin, aturan blok/WSM, dan rencana pilot/etika) dikonfirmasi bersama pembimbing.
- **Langkah selanjutnya (menunggu instruksi eksplisit pengguna, tidak dijalankan otomatis)**:
  1. Meninjau hasil Prompt 6B (13 artikel tambahan ID `79-91` dan pembaruan dokumen kanonis) bersama pengguna.
  2. Menjalankan **Prompt 6C (Evidence Synthesis & Methodology Finalization)** setelah pengguna memberi instruksi.
  3. Mengaktifkan `latex/proposal/document.json` (Prompt 7) hanya setelah seluruh prasyarat finalisasi metodologi dan penguncian keputusan terpenuhi.
