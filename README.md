# NexLeads Thesis Research Workspace

Repositori riset skripsi, pengelolaan korpus literatur PDF terverifikasi, scaffold naskah LaTeX standar Politeknik Negeri Malang, serta pratinjau web interaktif untuk inspeksi bukti sitasi PDF.

## Arah Penelitian Aktif

**Judul kerja saat ini** (otoritas kanonis di [research/research-requirements.md](research/research-requirements.md)):

> Analisis Kontribusi Informasi Kontekstual terhadap Kualitas Pesan Penawaran B2B Menggunakan Context Ablation pada Large Language Model

- **Fokus**: studi eksperimen kuantitatif komparatif (*repeated-measures / within-prospect*) menggunakan *Context Ablation Study* (teknik *Leave-One-Context-Out*) untuk mengukur kontribusi marginal blok informasi kontekstual terhadap kualitas dan dukungan faktual pesan penawaran B2B yang dihasilkan LLM.
- **Peran NexLeads**: sistem pendukung penyedia data prospek terverifikasi dan generasi pesan, bukan objek evaluasi sistem end-to-end (lihat [research/business-logic.md](research/business-logic.md)).
- **Korpus literatur PDF**: [articles/proposal/](articles/proposal/) dengan indeks [articles/proposal/article-list.md](articles/proposal/article-list.md).

## Urutan Baca Konteks

Mulai dari [research/README.md](research/README.md) untuk peta otoritas dokumen dan urutan baca lengkap:

1. [research/research-requirements.md](research/research-requirements.md) (judul, ruang lingkup, RQ, tujuan, hipotesis, batasan)
2. [research/business-logic.md](research/business-logic.md) (alur operasional NexLeads dan sistem pendukung)
3. [research/methodology.md](research/methodology.md) (taksonomi blok konteks, matriks kondisi E0-E6, dataset, kontrol, evaluasi manusia, audit faktualitas)
4. [research/statistical-analysis.md](research/statistical-analysis.md) (rencana analisis CLMM, agreement, kontras terencana, power analysis)
5. [research/synthesis/research-gap.md](research/synthesis/research-gap.md) dan [research/synthesis/evidence-matrix.md](research/synthesis/evidence-matrix.md)
6. [research/research-status.md](research/research-status.md) (status korpus dan daftar keputusan terbuka)

## Struktur Direktori

```text
sekeripsi/
├── articles/proposal/             # Korpus PDF literatur lokal & katalog article-list.md
├── docs/                          # Templat proposal Polinema (docs/templates/) & catatan (docs/notes/)
├── research/                      # Single Source of Truth (Markdown) untuk riset dan analisis
├── latex/
│   └── proposal/                  # Scaffold Proposal Skripsi Polinema (saat ini berstatus inactive)
├── web/                           # Pratinjau web interaktif (otomatis sinkron dari naskah aktif di latex/)
├── output/                        # Direktori artefak kompilasi PDF lokal
└── .agents/                       # Aturan domain, skill validator/sync, dan hook citation guard
```

## Validasi Sitasi dan Pratinjau Web

Validasi ketat sitasi berbasis bukti PDF lokal:

```bash
python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
```

Sinkronisasi naskah aktif `latex/` ke `web/` dan uji build:

```bash
cd web
npm run sync
npm run build
```

> Status saat ini: `latex/proposal/` masih berupa scaffold kosong berstatus `inactive` sehingga pratinjau web menampilkan keadaan kosong (*empty state*) hingga penulisan proposal resmi dimulai.
