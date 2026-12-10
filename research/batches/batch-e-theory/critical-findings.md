# Batch E Critical Findings, Contradictions & Risks

## 1. Kekeliruan Faktual & Editorial pada PDF Sumber yang Ditemukan Saat Audit

1. **Kesalahan Klasifikasi & Atribusi Korpus pada Dar & Delhibabu (2024, ID `25`) - SEVERE**:
   - Pada PDF p. 4 (`Section III-A`), `25` menulis *"The Berlin Database of Emotional Speech (EmoDB) and the Emotional Prosody Speech and Transcripts (EMO-DB)"* di bawah sub-judul bahasa Jerman, padahal *Emotional Prosody Speech and Transcripts* adalah korpus bahasa Inggris dari LDC (Liberman et al.), bukan nama alternatif EmoDB Berlin.
   - Pada PDF p. 5 (`Section III-B`), `25` memasukkan `IEMOCAP` dan `MSP-IMPROV` ke dalam kelompok *"Natural Speech Emotion Database"*, bertentangan dengan klasifikasi standar bidang SER yang menempatkan kedua korpus tersebut sebagai skenario *acted/elicited* laboratorium (cf. `26` Table 4 p. 7).
   - **Tindakan wajib**: Dilarang mengutip `25` sebagai referensi deskripsi atau taksonomi korpus IEMOCAP, EmoDB, atau MSP-IMPROV; batasi penggunaannya hanya pada definisi umum SER, fitur lokal/global, kebutuhan *lightweight models* (`ev-dar-25-03`), dan ketimpangan bahasa ber-sumber daya rendah (`ev-dar-25-06`).
2. **Placeholder Editorial Belum Terisi pada Jalil & Zafra (2025, ID `29`)**:
   - Pada PDF pp. 25-26 (`Section V-D` dan `Section V-E`), naskah cetakan memuat placeholder `"only X% of MIL-based DL models"` yang lupa diisi penulis saat publikasi. Jangan pernah menebak atau menginterpolasi persentase tersebut; angka tren yang sah pada `29` berasal dari `Section VII-A` (`>60%`, `ev-jalil-29-07`), `Fig. 10` p. 34 (`27` vs `4` studi pada 2024), dan `Table 7` p. 29 (`IEMOCAP` `[14]` sebagai satu-satunya entri SER).
3. **Pengulangan Kata Editorial pada Fatima et al. (2023, ID `28`)**:
   - Pada PDF p. 3 tertulis `"marked as positive as positive"`. Kutipan verbatim `ev-fatima-28-02` mempertahankan teks asli tersebut persis sesuai aturan verifier kutipan.

## 2. Kontra-Bukti & Kesenjangan Survei terhadap Desain Sistem yang Diusulkan

1. **Zero Coverage atas Selector MIL Pra-Backbone SSL di Seluruh Survei (`24-29`)**:
   - Empat survei SER (`24, 25, 26, 27`) sama sekali **tidak membahas MIL**, sedangkan tiga di antaranya (`24, 25, 27`) berhenti sebelum *Transformer speech SSL* modern (`wav2vec 2.0`, `HuBERT`, `WavLM`, `emotion2vec`), sementara `26` (`Latif 2023`, diterima 2021) hanya sampai *early wav2vec*.
   - Kedua survei MIL (`28, 29`) tidak membahas arsitektur *pre-backbone selection* untuk melewati komputasi encoder fondasi besar pada CPU; keduanya memperlakukan `ADeep`, `attention`, dan `top-k pooling` sebagai modul agregator setelah fitur seluruh instance diekstrak (`ev-fatima-28-05`, `ev-jalil-29-05`).
   - **Implikasi**: Landasan konseptual dapat disokong oleh `24-29`, tetapi klaim *research gap* dan *novelty* empiris seleksi segmen **tidak boleh** disimpulkan dari `24-29` saja; harus diuji terhadap studi primer `Batch A` (Zhao ID `01`, Mustaqeem ID `04`, Lin & Busso ID `05`, Xia ID `06`, SEAEI-MIL ID `33`, serta P0 paywalled tanpa Article ID: `MSMF-MIL` Lead `L07`, `Zhang 2026` Lead `L43` [bedakan dari Article `43` DistilHuBERT], `Gil-Pita 2025` Lead `L28`) dan `Batch B` (Ilse ID `03`, Mao ID `34/35/36`; catatan koreksi recovery `2026-12-10` atas `ERR-03`: Article `22` = Dror, `15` = SpeechPrune, `17` = Shinde).
2. **Counter-Evidence Efisiensi: Attention & MIL Juga Mahal Secara Komputasi**:
   - `Wani et al. (2021)` secara eksplisit menyatakan mekanisme attention menambah beban komputasi (`ev-wani-24-06`).
   - `Fatima et al. (2023)` dan `Jalil & Zafra (2025)` menegaskan kompleksitas komputasi MIL naik seiring membesarnya jumlah instance per bag atau dimensi fitur (`ev-fatima-28-07`, `ev-jalil-29-09`).
   - **Risiko bagi desain `PROPOSED`**: Jika jumlah *candidate chunk* sangat besar pada ujaran pendek atau dimensi fitur selector terlalu tinggi, overhead ekstraksi fitur akustik + *forward pass* MIL selector berisiko menggerus penghematan CPU dari pemangkasan `Emotion2Vec+ Large`. Solusi: jadikan fitur selector ringan dan evaluasi latensi/RAM *end-to-end* secara ketat (`RQ2`).
3. **Risiko Transfer Domain Biner/Visi ke Multikelas SER**:
   - Formulasi dasar MIL membatasi bag menjadi biner (`ev-fatima-28-03`) dan >170 studi di `29` didominasi oleh citra spasial medis (histopatologi WSI), sedangkan sinyal audio menuntut pemodelan lintas skala waktu (*multiple time scales*, `ev-jalil-29-06`) dan emosi kategorikal bersifat multikelas (`4-6` kelas). Penerapan pada SER memerlukan *extended/collective assumption* dan pemodelan agregasi akhir yang adil tanpa mengasumsikan *single positive instance* cukup.
4. **Attention Weight != Ground Truth / Bukti Kausal Segmen**:
   - `Fatima et al. (2023)` memperingatkan keterbatasan interpretabilitas MIL akibat ambiguitas label (`ev-fatima-28-08`), dan `Latif et al. (2023)` + `Wani et al. (2021)` menekankan subjektivitas anotasi (`<90%` kesesuaian, `outer emotion`, `entanglement`). Skor attention pada selector tidak boleh dilaporkan sebagai bukti kausal emosi tingkat segmen.
5. **Bahaya Sitasi Sekunder (Secondhand Citation Hazard)**:
   - Contoh nyata: `29` (p. 7, `ev-jalil-29-03`) merangkum `Mao et al. (2019)` `[14]` mengikuti *standard MIL hypothesis* dengan *statistical pooling*, sedangkan `24` merangkum akurasi studi primer tanpa detail split. Klaim metodologis mengenai studi primer yang ada di korpus (`01-23`, `30-42`) **wajib** diambil dari PDF primernya pada Batch A/B/C/D, bukan dari ringkasan survei Batch E.

## 3. Usulan Keputusan & Blocker Terbuka

| Item | Jenis | Status & Rekomendasi |
| :--- | :--- | :--- |
| Pemakaian `Dar & Delhibabu (2024, ID 25)` | Usulan Keputusan (`DECIDED` di lingkup Batch E, perlu persetujuan Integrator) | Batasi sitasi hanya pada definisi umum, kebutuhan *lightweight models*, dan kesenjangan bahasa; **dilarang** untuk definisi/klasifikasi dataset. |
| Pemisahan Klaim Sekunder vs Primer pada BAB II | Usulan Keputusan | Sitasi survei `24-29` hanya untuk taksonomi konseptual, evolusi lapangan, dan meta-temuan SLR; setiap studi spesifik (mis. `Ilse 2018`, `Mao 2019`, `Eyben 2015`, `Emotion2Vec`) wajib disitasi langsung ke PDF primernya. |
| Kelengkapan Paper Primer Teori MIL (`Foulds 2010`, `Amores 2013`, `Carbonneau 2018`) & Dataset (`IEMOCAP`, `Emo-DB`) | Blocker Literatur Minor (Sebagian Teratasi `2026-12-10`) | Paper primer dataset `IEMOCAP` (`ID 44`), `Emo-DB` (`ID 45`), dan `MSP-IMPROV` (`ID 46`) telah berhasil di-intake secara legal dan ditelaah pada Batch G; teori MIL klasik tambahan tetap opsional. |
| Lingkungan Verifikasi Lokal (`pypdf`) | Teratasi (`2026-12-10`) | `pypdf 6.21.2` terpasang pada Python aktif; seluruh bukti diverifikasi dual-engine (`pypdf` + `pdftotext`). |
