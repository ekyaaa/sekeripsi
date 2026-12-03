# Business Logic: NexLeads Supporting System

Dokumen ini adalah otoritas kanonis untuk alur operasional produk NexLeads sebagai sistem pendukung penelitian. Peran NexLeads dalam skripsi dibatasi pada penyediaan data prospek terverifikasi, penyusunan konteks, dan generasi pesan untuk eksperimen, bukan evaluasi sistem produksi end-to-end (lihat [research-requirements.md](research-requirements.md)).

## 1. Alur Operasional Sales Pipeline (`DECIDED` sebagai konteks produk)

```text
Product configuration
  -> Campaign configuration (terkait produk)
  -> Lead discovery
  -> Multi-source data enrichment
  -> Evidence verification / entity resolution / deduplication
  -> Mandatory ICP filtering
  -> ICP scoring & ranking
  -> Context construction
  -> Personalized outreach drafting (email / WhatsApp sebagai fitur produk)
  -> Human review sebelum penggunaan pesan
```

Keterkaitan ke eksperimen penelitian: data hasil tahap persiapan dan kualifikasi prospek dibekukan menjadi *verified prospect dataset (frozen snapshot)* sebelum memasuki alur eksperimen di [methodology.md](methodology.md). Lead ranking dilakukan satu kali sebelum eksperimen dan tidak dihitung ulang pada setiap kondisi ablation.

## 2. Definisi Konfigurasi Bisnis

### 2.1 Product Configuration
Memuat informasi produk atau layanan yang ditawarkan, mencakup:
- Deskripsi produk/layanan
- Manfaat utama (*benefits*)
- Fitur (*features*)
- Value proposition
- Permasalahan bisnis yang dapat ditangani oleh produk

### 2.2 Campaign Configuration
Terkait dengan satu produk tertentu dan memuat:
- Target wilayah (*location*)
- Target industri (*industry*)
- Prioritas kanal komunikasi
- Target kontak / jabatan (*contact role*)
- Kriteria wajib (*mandatory ICP criteria*)
- Kriteria ICP berbobot (*weighted ICP criteria*)

Contoh konfigurasi bobot ICP yang pernah dirancang untuk bisnis (`PROPOSED`, bukan bobot optimal hasil validasi penelitian):

| Kriteria ICP | Contoh Bobot Bisnis | Status |
| :--- | :---: | :--- |
| Industry relevance | 30% | Konfigurasi bisnis (`PROPOSED`) |
| Product fit | 30% | Konfigurasi bisnis (`PROPOSED`) |
| Company size | 15% | Konfigurasi bisnis (`PROPOSED`) |
| Location fit | 10% | Konfigurasi bisnis (`PROPOSED`) |
| Buying signals | 15% | Konfigurasi bisnis (`PROPOSED`) |

## 3. Metode Pendukung yang Diusulkan (`PROPOSED`)

Seluruh metode berikut merupakan rancangan teknis sistem pendukung, bukan klaim metode yang sudah divalidasi secara empiris dalam skripsi ini:

| Tahap Operasional | Metode Pendukung (`PROPOSED`) | Catatan |
| :--- | :--- | :--- |
| Lead discovery | Information retrieval & query expansion | Menggunakan sumber legal/diizinkan; tidak mewajibkan Google Maps sebagai satu-satunya sumber |
| Multi-source data enrichment | Information extraction | Mengumpulkan profil perusahaan, kontak profesional yang diperlukan, dan bukti aktivitas bisnis |
| Deduplication | Entity resolution | Menyatukan catatan duplikat dari berbagai sumber ke satu entitas prospek |
| Evidence verification | Evidence-grounded verification | Memisahkan fakta terverifikasi dari inferensi kebutuhan atau *pain points* |
| Mandatory ICP filtering | Rule-based filtering | Menyingkirkan prospek yang tidak memenuhi syarat wajib sebelum pemeringkatan |
| ICP scoring & ranking | Weighted Sum Model (WSM) | Dihitung satu kali sebelum eksperimen, tidak dihitung ulang per kondisi ablation |

### 3.1 Formulasi Weighted Sum Model (WSM) (`PROPOSED`)

$$S_i = \sum_{j} w_j \cdot r_{ij}$$

Ketentuan operasional WSM sebelum pemakaian:
- Bobot $w_j$ dinormalisasi sehingga $\sum_j w_j = 1$.
- Skala skor kriteria $r_{ij}$ harus konsisten antar seluruh kriteria.
- Skala penilaian, ambang batas (*threshold*), aturan penanganan data hilang (*missing data*), serta sumber penilaian setiap kriteria wajib ditetapkan secara eksplisit sebelum sistem dipakai pada data penelitian (`PENDING`).

## 4. Sumber Data, Legalitas, Privasi, dan Disiplin Fakta

- **Sumber data**: gunakan hanya sumber publik/profesional yang legal dan diizinkan; tidak mengunci Google Maps sebagai sumber tunggal.
- **Minimalisasi data pribadi**: kumpulkan hanya data profesional yang benar-benar diperlukan untuk penyusunan konteks B2B.
- **Pemisahan fakta vs inferensi**: sistem harus memisahkan secara eksplisit antara fakta terverifikasi yang memiliki sumber bukti dengan hasil inferensi kebutuhan atau *pain points*. Dugaan atau inferensi tidak boleh disajikan sebagai fakta terverifikasi.

## 5. Output Operasional dan Definisi Audit Trail

Output operasional NexLeads meliputi:
1. Daftar perusahaan kandidat prospek.
2. Data profil perusahaan dan kontak profesional yang relevan.
3. Sumber bukti (*evidence URL/dokumen* dan kutipan relevan).
4. Status kualifikasi (*mandatory ICP pass/fail*).
5. Skor dan peringkat ICP (WSM).
6. Draf pesan penawaran untuk ditinjau manusia (*human review*).

Definisi **Audit Trail** dalam NexLeads:
- Mencatat fakta yang dipakai, referensi sumber bukti, konfigurasi produk/kampanye, alasan kualifikasi ringkas, prompt yang dikirim ke LLM, serta output pesan yang dihasilkan.
- Audit trail **tidak** mengklaim akses terhadap penalaran internal privat (*private internal reasoning*) milik LLM.

## 6. Batasan Fitur Produk vs Eksperimen

- Fitur pengiriman email/WhatsApp, pemantauan balasan, *delivery rate*, *reply rate*, dan *conversion rate* berada pada ranah fitur produk di masa depan, bukan bagian evaluasi eksperimen skripsi.
- Koneksi dari data terverifikasi ke protokol eksperimen ablation diatur sepenuhnya di [methodology.md](methodology.md).
