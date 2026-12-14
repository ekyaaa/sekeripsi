# Decision Register (Phase 4B, status `PROPOSED`)

> Register historis Phase 4B. Untuk rancangan proposal aktif, lihat [register Phase 7B](../context-finalization/decision-register.md).

- **Tanggal**: 2026-12-11. **Baseline Git**: `d57d648` (`main`, sinkron `origin/main`, working tree bersih sebelum Phase 4B).
- **Aturan**: hanya keputusan yang disetujui eksplisit berstatus `DECIDED`. Hingga saat ini satu-satunya `DECIDED` adalah arah pivot (pengguna, 2026-12-09). Persetujuan pembimbing atas judul, metode, dataset, baseline, dan parameter belum ada. Tidak ada konflik dengan persetujuan terdokumentasi yang ditemukan.
- Sumber bukti dipisahkan: `E` = Evidence ID `VERIFIED` pada PDF, `A` = audit fisik/dokumentasi teknis, `D` = derivasi matematis, `R` = rekomendasi desain.

## 1. Register Keputusan

| ID | Keputusan | Status | Dasar | Alasan & konsekuensi | Persetujuan yang masih diperlukan |
| :--- | :--- | :---: | :--- | :--- | :--- |
| D01 | Arah pivot ke SER, seleksi segmen berbasis ML | `DECIDED` (pengguna) | Catatan pengguna 2026-12-09 | Dasar seluruh dokumen | Pengesahan formal proposal oleh pembimbing |
| D02 | Opsi A utama, Opsi B/C kontinjensi | `PROPOSED` | `R` [decision-memo.md](../gap-validation/decision-memo.md) Sec. 3; `E` `ev-zhao-01-*`, `ev-mustaqeem-04-*`, `ev-zhang-49-13` | Tidak menambah kompleksitas sebelum A gagal pada gate | Pengguna + pembimbing |
| D03 | Judul kerja ID & EN (tanpa perubahan) | `PROPOSED` | `R` memo Sec. 6.1 | Alternatif "Evaluasi ... Trade-Off ..." bila optimasi terhadap B0 tidak terbukti | Pembimbing |
| D04 | Tugas: SER kategorikal offline tingkat utterance, 1 utterance = 1 bag, 1 chunk = 1 instance | `PROPOSED` | `D` | Bukan streaming, bukan diagnosis | Pembimbing |
| D05 | Target CPU `2 vCPU / 4 GB` dengan definisi byte dicatat (`4 GiB = 4.294.967.296 B` vs `4 GB = 4e9 B`, pilih satu sebelum P1) | `PROPOSED` | `A` smoke test `NOT_RUN` | Batas bukan hanya RSS satu proses (lihat pilot-contract Sec. 5) | Pengguna (pilih definisi byte) |
| D06 | Dataset: CREMA-D primer sementara, Emo-DB pendukung, IEMOCAP sangat direkomendasikan bila rilis diperoleh, MSP-IMPROV opsional, korpus Indonesia ditolak sebagai benchmark utama | `PROPOSED` / `PENDING` akses | `A` dataset-audit; `E` Batch G | Tidak mengklaim akses audio IEMOCAP/MSP-IMPROV | Pengguna (pengajuan akses), pembimbing |
| D07 | Grid chunk non-overlap `1,0 / 1,5 / 2,0 s`; `3,0 s` hanya pembanding historis atau stratum panjang; overlap 50% hanya ablasi | `PROPOSED` | `A` + `D` ([methodology-corrections.md](methodology-corrections.md) C3) | Bukan produk Cartesian penuh | Pembimbing |
| D08 | Budget: `r=0,50` utama; `r=0,25` stress test (peringatan: K=1 pada 99%/91% bag pendek); `r=0,75` eksploratif pada bag dapat dipangkas; `r=1,00` kontrol | `PROPOSED` | `D`, [eligibility-audit.csv](eligibility-audit.csv) | Revisi dari memo: `r=0,25` bukan uji kontiguitas | Pembimbing |
| D09 | Baseline inti B0,B1,B2,B3,B4,B5,B7; B_uniform ringan; B5-bottom-K diagnostik; B6 opsional atau aktif bila Opsi B | `PROPOSED` | `R` + [methodology-corrections.md](methodology-corrections.md) | B7 = same-scorer contiguous constraint (adaptasi, bukan reproduksi `01`) | Pembimbing |
| D10 | Mode A: embedding frozen 1024-d + head per fold train-only | `PROPOSED` | `A` checkpoint-audit | Head dibedakan: B0 dilatih pada representasi full; B1 sampai B7 memakai head frozen/shared dari B1 | Pembimbing |
| D11 | Endpoint kualitas primer `Macro F1`, `UAR` pelengkap kunci; endpoint latency primer end-to-end `p50` median per utterance | `PROPOSED` | `E` `ev-leygue-37-02`, `ev-schuller-40-02` | Keluarga kontras dikunci sebelum test | Pembimbing |
| D12 | H1 default = estimasi efek + 95% CI berklaster + Pareto; TOST tidak default | `PROPOSED` | `E` `ev-dror-22-02`, `ev-dror-22-05`; `[NEED_EXTRA_REF]` untuk TOST | Tanpa margin praktis pra-test, tidak boleh memakai istilah "setara" | Pembimbing (bila ingin TOST) |
| D13 | Split development-only dikunci sebelum pilot; holdout terkunci | `PROPOSED` | `R` ([pilot-contract.md](pilot-contract.md) Sec. 7) | Pilot bukan hasil konfirmatori | Pengguna |
| D14 | CREMA-D: manifest eksklusi 7 berkas (1 silent + 6 duplikat lintas label) menghasilkan 7.435 | `PROPOSED` (terhitung nyata) | `A` [crema-d-exclusion-manifest.csv](crema-d-exclusion-manifest.csv) | Berkas asli tidak dihapus; mirror HF belum dibandingkan dengan distribusi resmi (`PENDING`) | Pengguna |
| D15 | Pernyataan klaim: perbandingan relatif pada backbone frozen identik; tanpa zero-shot, tanpa "pertama" | `PROPOSED` | `A` lineage `POTENTIAL_OVERLAP` | Wajib dalam semua tulisan | Pembimbing |
| D16 | Visibilitas repo, riwayat Git, workflow CI public-mode | `PENDING` (di luar ilmiah) | `A` p0-incremental readiness | Tidak diubah pada fase ini | Pengguna (otorisasi terpisah) |

## 2. Unresolved Decisions

1. Definisi byte 4 GB dan metode pembatasan (cgroup v2 `memory.max` vs mesin virtual) pada hardware pengguna.
2. Apakah IEMOCAP/MSP-IMPROV diajukan; menentukan apakah stratum `> 3 s` tersedia.
3. Kebijakan tail pendek (tetap dipertahankan sebagai chunk valid kurang dari `w`, dengan opsi gabung ke chunk sebelumnya sebagai ablasi). Default dokumen ini: tail dipertahankan.
4. Pilihan ekstraktor fitur ringan final (diukur `feature_ms` pada P2-full).
5. Toleransi kualitas praktis untuk klaim optimasi (ditinjau pembimbing sebelum eksperimen konfirmatori; tidak ditetapkan di sini).
6. Apakah FunASR mendukung batch dengan padding mask. Belum diinspeksi (`UNKNOWN`).

## 3. Batas Klaim Publikasi

Target SINTA 2 atau Scopus Q3/Q4 adalah aspirasi kualitas, bukan klaim penerimaan. Kebaruan dibatasi pada 49 PDF dan 14 P0 yang ditelaah. Preselection, MIL, seleksi non-kontigu, dan adaptive chunking masing-masing sudah ada (`E` `ev-zhao-01-*`, `ev-mustaqeem-04-*`, `ev-ilse-03-*`, `ev-gilpita-48-*`). Kontribusi kandidat: learned budget-controlled pre-backbone selection beserta uji transfer ranking dan break-even CPU terhadap pembanding terdekat.

## Catatan Phase 7B (ditambahkan 2026-12-14)

Catatan di atas merekam keputusan pada Phase 4B. Untuk rancangan proposal terkini, gunakan [register Phase 7B](../context-finalization/decision-register.md). Pengguna menetapkan Opsi B sebagai arah kerja; D02 dan D09–D10 tetap berlaku untuk tafsir kontrak pilot historis, dengan usulan penerus P7B-02, P7B-05–07. D03 memiliki kandidat judul baru P7B-04. D14 memperoleh audit provenance development di [Phase 6](../mil-pilot/dataset-split-report.md). P7B-08–12 mencatat split, inferensi, margin, pengesahan dan gate unlock. Keputusan teknis dan pengesahan akademik tetap usulan atau pending.
