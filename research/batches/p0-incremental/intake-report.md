# Incremental P0 Intake & Provenance Report (`ID 47`, `48`, `49`)

- **Tanggal eksekusi**: `2026-12-10`
- **Baseline Git aktual**: `ad600a0fa5f07eae50cf274ac982d83a08eb05ca` (`main`, ahead 1 dari `origin/main` @ `f2fd134a01c2afc223de356012951c796482b49a`)
- **Worktree**: `<repo-root>` (`main`); 9 sibling worktree lainnya seluruhnya berstatus `prunable` pada commit lama `8d5b292` (nol artefak belum terintegrasi)
- **Cakupan**: Intake idempoten, verifikasi integritas, klasifikasi hak akses, dan penamaan standar (diizinkan eksplisit oleh pengguna hanya untuk 3 berkas baru) terhadap 3 pembanding P0 terakhir (`L07`, `L28`, `L43`). Tidak ada berkas PDF lama `01-46` yang diubah, dipindah, diganti nama, atau dihapus.

---

## 1. Inventaris & Verifikasi Integritas 3 PDF P0 Baru

| Article ID | Lead ID | Nama Berkas Awal di Disk | Nama Berkas Standar Baru (`articles/proposal/`) | Versi & Venue Terverifikasi | DOI | Hal. | Ukuran (Bytes) | Magic & Text Layer | SHA-256 Penuh | Duplikat | Access Scope | Owner |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| **`47`** | `L07` | `MSMF-MIL-Multi-Scale-Mixed-Feature-Based-Multiple-Instance-Learning-for-Speech-Emotion-Recognition.pdf` | `47 - Li (2025) - MSMF-MIL Multi-Scale Mixed Feature-Based MIL for SER.pdf` | `publishedVersion` (VoR); *IEEE Trans. Consumer Electronics*, Vol. 71, No. 3, Aug 2025, pp. 7539-7550 (pub. 5 Aug 2025, current ver. 7 Nov 2025) | `10.1109/TCE.2025.3596056` | 12 | `3,649,040` | `%PDF-1.4`, `12/12` text + render tabel/gambar | `051dfb7d670a09cb839210d6dab1de6b82aaab68c445d579f3258e9733743796` | Tidak | `LOCAL_ONLY` | `batch-a-closest-work` |
| **`48`** | `L28` | `Speech-Emotion-Recognition-Using-Transfer-Learning-and-Adaptive-Timeframe-Segmentation.pdf` | `48 - Gil-Pita (2025) - SER Using Transfer Learning and Adaptive Timeframe Segmentation.pdf` | `publishedVersion` (VoR); *2025 IEEE 15th ICSPCC* (18-21 Jul 2025) | `10.1109/ICSPCC66825.2025.11194503` | 6 | `957,255` | `%PDF-1.4`, `6/6` text + render persamaan/grafik | `01f1ecd1bbf682a3964c2306efbf9931aa70692e17a3432a2dad2f9979742ef3` | Tidak | `LOCAL_ONLY` | `batch-a-closest-work` |
| **`49`** | `L43` | `Two-stage multiple instance learning networks with  attention-based hybrid aggregation for speech emotion recognition.pdf` | `49 - Zhang (2026) - Two-Stage MIL Networks with Attention-Based Hybrid Aggregation for SER.pdf` | `publishedVersion` (VoR); *Computer Speech & Language*, Vol. 99 (2026), Art. 101946 (online 3 Feb 2026) | `10.1016/j.csl.2026.101946` | 13 | `1,568,652` | `%PDF-1.7`, `13/13` text + render diagram/grafik | `7c6f0def88b62901f012ce591b493ad1018d311e9080b8328c7e5185fb0dc383` | Tidak | `LOCAL_ONLY` | `batch-a-closest-work` |

---

## 2. Audit Lisensi, Provenance, & Risiko Kebocoran Publik

1. **Lisensi & Provenance**:
   - **`47` (IEEE TCE 2025)** dan **`48` (IEEE ICSPCC 2025)**: Keduanya memuat notice hak cipta `© 2025 IEEE` (`All rights reserved ... Personal use is permitted, but republication/redistribution requires IEEE permission`) serta footer watermark IEEE Xplore (`Authorized licensed use limited to: ...`). Salinan fisik disediakan langsung oleh pengguna di workspace lokal; **tidak memiliki izin redistribusi publik**.
   - **`49` (Elsevier CSL 2026)**: Memuat notice hak cipta `0885-2308/© 2026 Elsevier Ltd. All rights are reserved, including those for text and data mining, AI training, and similar technologies`. Salinan fisik disediakan langsung oleh pengguna di workspace lokal; **tidak memiliki izin redistribusi publik**.
   - Seluruh 3 berkas diklasifikasikan **`LOCAL_ONLY`** di `research/corpus-access.json` (`34 PUBLIC_ALLOWED` + `15 LOCAL_ONLY` = `49` PDF lokal). Sumber unduhan legal pribadi pengguna dicatat sebagai *user-supplied local VoR* (konfirmasi izin akses personal tetap menjadi tanggung jawab pengguna; tidak ada klaim izin publik).
2. **Audit Kebocoran Git & GitHub Pages (PENTING)**:
   - Commit `f2fd134` (`origin/main`) **sudah ter-push ke remote** dan membawa `14` PDF `LOCAL_ONLY` (`33-36`, `39-46`, plus nama awal `47` dan `48`).
   - Commit `ad600a0` (lokal `main`, ahead 1) menambahkan `49` (nama awal) ke riwayat lokal (total **`15` PDF `LOCAL_ONLY`** di tree lokal).
   - Workflow `.github/workflows/deploy-pages.yml` berjalan otomatis pada `push` ke `main` dan memanggil `npm run build:ci` (`web/package.json`), yang **belum** memanggil `sync_docs.py --public-mode --access-manifest research/corpus-access.json` (saat ini proposal masih `inactive`, namun gate publik belum terpasang end-to-end di CI).
   - **Tindakan yang sengaja ditahan**: Agent tidak melakukan `git commit`, `git push`, `deploy`, `git filter-repo`, maupun menghapus salinan lokal sah. Verdict publikasi publik tetap **`NOT_READY`**.

---

## 3. Delta Korpus (Before vs After Intake)

| Indikator | Sebelum (`85d2980` / Recovery) | Sesudah (`ad600a0` + Incremental P0) |
| :--- | :---: | :---: |
| Total PDF fisik terverifikasi di `articles/proposal/` | `46` | **`49`** (`+3`: `47`, `48`, `49`) |
| Distribusi Prioritas Katalog (`article-list.md`) | `26` Utama, `20` Pendukung | **`29` Utama, `20` Pendukung** |
| Distribusi Hak Akses (`corpus-access.json`) | `34` `PUBLIC_ALLOWED`, `12` `LOCAL_ONLY` | **`34` `PUBLIC_ALLOWED`, `15` `LOCAL_ONLY`** |
| Cakupan P0 (`14` total di `literature-leads.md`) | `11/14` lokal (`3` `PENDING_FULLTEXT`) | **`14/14` lokal (`14/14` `COMPLETE`, `0` `PENDING_FULLTEXT`)** |
| Total Lead Unik (`L01-L76`) | `76` | **`76`** (tidak menambah lead baru; hanya pembaruan status `L07, L28, L43` ke `PDF_LOCAL_ONLY`) |
| Folder Telaah (`research/papers/`) | `46/46 COMPLETE` | **`49/49 COMPLETE`** |
