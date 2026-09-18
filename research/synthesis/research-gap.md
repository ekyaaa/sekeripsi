# Analisis Gap Penelitian (*Research Gap*)

## Gambaran Umum

Sintesis sistematis terhadap 20 artikel ilmiah yang ditinjau mengungkapkan satu *research gap* utama berbasis bukti yang sangat jelas: **Literatur saat ini meneliti penjelajahan prospek (*prospecting*), pemprofilan pelanggan (*profiling*), penambangan kebutuhan (*need mining*), dan generasi teks LLM sebagai tahapan yang terpisah dan terisolasi, namun masih kekurangan penelitian empiris yang mengevaluasi alur kerja akuisisi B2B terintegrasi secara *end-to-end* yang menghubungkan penemuan bisnis dari web terbuka secara langsung ke kualifikasi AI, analisis kebutuhan terinferensi, dan penyusunan pesan outreach terpersonalisasi berbasis LLM.**

---

## Gap Penelitian Berbasis Bukti Literatur

### Gap 1: Integrasi Alur Kerja Terputus (*Primary Integration Gap*)
- **Kategori**: Gap Integrasi & Orkestrasi Metodologis
- **Bukti dari Literatur**:
  - Studi *open-web prospecting* (Kaplan et al. 2025; Priebe et al. 2026; Stadlmann et al. 2021) berfokus pada penjelajahan bisnis, pemadanan entitas, dan hasil kualifikasi prospek, namun berhenti pada pelaporan daftar prospek tanpa menghasilkan pesan *outreach* terpersonalisasi.
  - Studi *funnel* dan personalisasi (Abass et al. 2021; Paschen et al. 2020) memodelkan deteksi niat dan keterikatan terarah, namun bergantung pada riwayat CRM yang sudah ada ketimbang prospek baru dari web terbuka.
  - Studi *Generative AI* (Lee et al. 2024; Babatunde et al. 2024) mengevaluasi *prompt engineering* LLM untuk naskah pesan, namun mengasumsikan wawasan prospek terstruktur sudah disediakan.
- **Aspek Belum Terjawab**: Bagaimana data bisnis dari web terbuka dapat ditransformasikan secara mulus melalui kualifikasi AI dan inferensi *pain points* menjadi draf pesan *outreach* individual berbasis LLM dalam satu arsitektur teruji.
- **Dampak & Signifikansi**: Menjawab gap ini menentukan apakah akuisisi *end-to-end* otomatis layak secara operasional dan dapat dipertanggungjawabkan secara akademis tanpa mengorbankan relevansi prospek atau kualitas pesan.
- **Dijawab oleh Skripsi**: NexLeads mengimplementasikan dan mengevaluasi alur kerja 10 tahap ini secara empiris.

### Gap 2: Fragmentasi Rezim Data (*Data Regime Fragmentation*)
- **Kategori**: Keterbatasan Metodologi / Dataset
- **Bukti dari Literatur**:
  - Literatur *prospecting* menggunakan data HTML web terbuka (Kaplan et al. 2025).
  - Literatur *need mining* menggunakan unggahan media sosial konsumen (Salminen et al. 2022; Kilroy et al. 2022).
  - Literatur *profiling* menggunakan log transaksi CRM internal (Kasem et al. 2023; Ernawati et al. 2021).
- **Aspek Belum Terjawab**: Ketiadaan alur data terpadu yang mengkstrak kebutuhan bisnis B2B langsung dari rekam jejak web korporat publik untuk komunikasi B2B.
- **Dampak & Signifikansi**: Menghambat evaluasi tolok ukur komparatif lintas tahapan alur kerja.
- **Dijawab oleh Skripsi**: NexLeads menstandarkan ekstraksi pada rekam jejak web korporat publik untuk penargetan Jasa TI B2B.

### Gap 3: Kelangkaan Tolok Ukur Efisiensi Multi-Dimensi pada Lingkungan Tanpa Riwayat (*Zero-Baseline*)
- **Kategori**: Gap Evaluasi Empiris & Efisiensi Operasional
- **Bukti dari Literatur**:
  - Priebe et al. (2026) mengevaluasi LeadFlow dalam lingkungan *zero-baseline* (12.720 bisnis), namun secara eksplisit menyatakan bahwa efektivitas *outreach* dan usaha validasi manusia tetap bersifat hipotetis.
  - Stadlmann & Zehetner (2021) mengamati pengurangan usaha pada *AI prospecting* namun tidak mengukur efisiensi penyusunan pesan LLM.
- **Aspek Belum Terjawab**: Kurangnya metrik empiris yang mengukur waktu per prospek, usaha peninjauan manusia, dan tingkat *false positive* ketika validasi manusia diintervensikan sebelum eksekusi *outreach*.
- **Dampak & Signifikansi**: Tim penjualan tidak dapat menilai apakah otomasi AI benar-benar mengurangi beban kerja total atau sekadar memindahkan beban ke pengeditan *prompt* dan peninjauan draf.
- **Dijawab oleh Skripsi**: NexLeads mengevaluasi 6 dimensi kinerja (Otomasi, Kualitas Data, Kualitas Prospek, Kualitas Pesan, Efisiensi Operasional, Efektivitas Outreach) membandingkan NexLeads terhadap baseline manual.
