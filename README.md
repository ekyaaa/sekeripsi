# SER Segment Selection Thesis Research Workspace

Repositori riset skripsi D4 Teknik Informatika Politeknik Negeri Malang, pengelolaan korpus literatur PDF terverifikasi, scaffold naskah LaTeX standar Polinema, serta pratinjau web interaktif untuk inspeksi bukti sitasi PDF.

## Arah Penelitian Aktif

**Judul kerja sementara (`PROPOSED`, otoritas kanonis di [research/research-requirements.md](research/research-requirements.md)):**

> Seleksi Segmen Audio Berbasis Multiple Instance Learning untuk Optimasi Inferensi Emotion2Vec+ Large pada Lingkungan CPU Terbatas

- **Fokus**: studi eksperimen *Speech Emotion Recognition* (SER) *offline/utterance-level* untuk menguji seleksi segmen audio berbasis *machine learning* (*lightweight attention-based Multiple Instance Learning* dari fitur akustik ringan + *hard top-K* saat inferensi) sebelum backbone `Emotion2Vec+ Large` frozen pada lingkungan CPU terbatas.
- **Status rancangan**: Arah pivot ke SER (`DECIDED` oleh pengguna). Judul kerja, model selector, checkpoint, durasi chunk, dataset, budget, RQ, dan protokol final berstatus `PROPOSED` atau `PENDING` dan belum disahkan pembimbing.
- **Korpus literatur PDF**: [articles/proposal/](articles/proposal/) dengan indeks [articles/proposal/article-list.md](articles/proposal/article-list.md) (saat ini `0` PDF pasca reset; daftar kandidat awal belum terverifikasi berada di [research/literature-leads.md](research/literature-leads.md)).

## Urutan Baca Konteks

Mulai dari [research/README.md](research/README.md) untuk peta otoritas dokumen dan urutan baca lengkap:

1. [research/research-requirements.md](research/research-requirements.md) (arah pivot, judul kerja, ruang lingkup, RQ, tujuan, hipotesis kerja, non-goals, definisi status)
2. [research/system-pipeline.md](research/system-pipeline.md) (alur teknis pipeline SER, pemisahan training vs inference, audit checkpoint, pengukuran overhead per tahap)
3. [research/methodology.md](research/methodology.md) (formulasi MIL, pembanding selector, kandidat dataset, baseline `B0-B6`, variasi budget, split anti-leakage, kontrol CPU, risiko)
4. [research/statistical-analysis.md](research/statistical-analysis.md) (metrik kualitas dan efisiensi, unit analisis anti-pseudoreplikasi, perbandingan berpasangan, CI, non-inferiority)
5. [research/synthesis/research-gap.md](research/synthesis/research-gap.md), [research/synthesis/evidence-matrix.md](research/synthesis/evidence-matrix.md), dan [research/literature-leads.md](research/literature-leads.md)
6. [research/research-status.md](research/research-status.md) (status korpus, keputusan `DECIDED`/`PROPOSED`/`PENDING`, dan backlog validasi)

## Struktur Direktori

```text
sekeripsi/
├── articles/proposal/             # Korpus PDF literatur lokal (dilindungi) & katalog article-list.md
├── docs/                          # Templat kampus Polinema (docs/templates/), preset layout & audit template
├── research/                      # Single Source of Truth (Markdown) untuk riset, leads, dan templat data
├── latex/
│   └── proposal/                  # Scaffold Proposal Skripsi Polinema (saat ini berstatus inactive)
├── revisions/                     # SQLite revision store & frozen snapshot bimbingan (kosong pasca reset)
├── web/                           # Pratinjau web interaktif (otomatis sinkron dari naskah aktif di latex/)
├── output/                        # Direktori artefak kompilasi PDF lokal
└── .agents/                       # Aturan domain, skill validator/sync, dan hook citation guard
```

## Validasi Sitasi dan Pratinjau Web

Validasi ketat sitasi berbasis bukti PDF lokal (fail-closed terhadap korpus):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 .agents/skills/citation-evidence-verifier/scripts/verify_citations.py --strict
```

Sinkronisasi naskah aktif `latex/` ke `web/` dan uji build:

```bash
cd web
npm run sync
npm run build
npm run build:ci
```

> Status saat ini: `latex/proposal/` berupa scaffold kosong berstatus `inactive` sehingga pratinjau web menampilkan keadaan kosong (*empty state*) hingga penulisan proposal resmi dimulai. Korpus `articles/proposal/` saat ini berisi `0` PDF pasca reset konteks, sehingga validasi korpus fail-closed akan berstatus gagal hingga artikel PDF terverifikasi pertama masuk katalog.
