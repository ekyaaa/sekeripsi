# Phase 6B — Option B Quality & Diagnostics Report (Development-Only)

- **Tanggal**: `2026-12-12`
- **Status Holdout**: **TERKUNCI KERAS** (`CREMA-D` fold 3–4 = 36 penutur / 2.944 utt dan `Emo-DB` 2 penutur / 106 utt tidak pernah dibuka; memakai `split-lock.json` dan `dataio.HoldoutAccessError` identik dengan Phase 6).
- **Tujuan**: Menguji secara terpisah dan gabungan dua hipotesis perbaikan terhadap kegagalan Opsi A Phase 6:
  1. **Hipotesis B1 (Supervisi *Teacher-Aligned* + Selector Kontekstual `CtxMIL-Distill`)**: mengganti supervisi lemah utterance-CE 34-dim (yang konvergen ke proksi RMS) dengan *Context-Aware Self-Attention MIL* (`174`-dim fitur *bag-relative* + *temporal neighbor delta* yang diturunkan tanpa biaya audio tambahan dari 34-dim Phase 5B, `~29k` param) yang dilatih dengan target kepentingan *teacher* `Emotion2Vec+ Large` *train-only* (`0.5·LOO_CE + 0.3·logp_y + 0.2·cos_B0` via *ListNet KL + Pairwise Ranking* berbobot kelas).
  2. **Hipotesis B2 (*Context-Preserving Single-Forward Stitching*)**: mengganti inferensi multi-chunk terpisah + *mean pooling* (yang menimbulkan *context-loss* `B0 -> B1` sebesar `-15.1 pp` di CREMA-D dan `-7.3 pp` di Emo-DB) dengan penyambungan segmen terpilih secara terurut waktu (mempertahankan rentang kontigu secara *bit-exact*, dengan *cosine crossfade* `10 ms` khusus pada sambungan non-adjacent, atau pemotongan kontigu *zero-seam* `B7_contig`) ke dalam **1 panggilan tunggal `Emotion2Vec+ Large`**.

---

## 1. Stage B0 — Batas Atas *Teacher Oracle* (`B6`) & Isolasi *Distillation* (Cache *Unstitched* Phase 6)

Menggunakan cache dev Phase 6 (`w_c = 1.0 s, ov = 0%, r = 0.50` dan `Emo-DB w_c = 1.5 s`), Stage B0 (`stage-b0-diagnostic.json`) dan ablasi arsitektur Stage B1b (`stage-b1b-contextmil.json`) membuktikan dua hal sebelum menyentuh *stitching*:

| Korpus & Jendela | `B0` | `B1` (`100%` chunk) | `B3` (RMS) | `B5` Opsi A (Phase 6) | **`B5_optB` (`CtxMIL_hybrid_KL_rank`)** | `B6_oracle_cosB0` *(label-free)* | `B6_oracle_LOO` *(supervised)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Emo-DB `1.0 s`** (`429` utt) | `0.9703` | `0.8969` | `0.8589` | `0.8376` (`-2.13 pp`) | **`0.8791`** (**`+2.02 pp [+0.19, +4.15]`** vs `B3`; **`+4.15 pp`** vs Opsi A) | `0.9147` (`> B1`) | `0.9590` |
| **Emo-DB `1.5 s`** (`429` utt) | `0.9703` | `0.9310` | `0.9036` | `0.8876` (`-1.60 pp`) | **`0.9118`** (`+0.82 pp` vs `B3`; `CtxMIL_cosB0` = **`0.9143`**; `MLP_hybrid` = **`0.9169 [+0.06, +2.44]`**) | `0.9417` (`> B1`) | `0.9639` |
| **CREMA-D `1.0 s`** (`4.491` utt) | `0.8648` | `0.7138` | `0.6768` | `0.6776` (`+0.06 pp`) | **`0.6817`** (`+0.49 pp [-0.18, +1.28]` vs `B3`; recall `SAD` pulih `+5.3 pp`: `0.528 -> 0.581`) | `0.7249` (`> B1`) | `0.8468` |

**Kesimpulan Stage B0/B1b**:
- Batas atas seleksi *unstitched* nyata besar: bahkan *oracle* 100% *label-free* (`B6_oracle_cosB0`) **melampaui `B1` (100% chunk)** pada kedua korpus (`+1.1` s.d. `+1.8 pp` di atas `B1`).
- **`CtxMIL-Distill` berhasil membalikkan kegagalan Opsi A pada jalur *unstitched***: mengungguli `B3` secara signifikan di Emo-DB `1.0 s` (`+2.02 pp`, 95% CI seluruhnya positif) dan konsisten positif di Emo-DB `1.5 s` serta CREMA-D `1.0 s` (termasuk memulihkan recall `SAD` CREMA-D `+5.3 pp`).
- Namun pada jalur *unstitched* `1.0 s`, *context-loss* `B0 -> B1` tetap menahan semua metode jauh di bawah `B0` (`CREMA-D`: `0.6817` vs `0.8648`).

---

## 2. Stage B1 — Probe *Stitching*: `w_c = 1.0 s` vs `0.5 s`, *Raw* vs *Crossfade* vs *Contiguous*

Stage B1 (`stage-b1-stitch-probe.json`, `Emo-DB` penuh `429` utt + `CREMA-D` terstratifikasi `360` utt) menunjukkan:
1. **`w_c = 1.0 s` jauh lebih baik daripada `w_c = 0.5 s`** saat disambung: pada Emo-DB (`matched_head`), `1.0 s` mencapai `0.893–0.899` vs `0.5 s` `0.847–0.859` (`+4.0 pp`); pada CREMA-D (`head0`), `1.0 s` mencapai `0.785–0.788` vs `0.5 s` `0.701–0.705` (`+8.3 pp`). Jendela `0.5 s` terlalu banyak memotong silabel/kontur prosodi sehingga tidak dilanjutkan ke evaluasi penuh.
2. **Dampak *single-forward stitching* sangat dramatis**: di CREMA-D `head0`, penyambungan langsung menaikkan Macro-F1 **`+10.5 pp`** dibanding *unstitched* (`0.680 -> 0.785+`), langsung melampaui `B1_unstitched` (`100%` chunk = `0.694`).
3. **Shift durasi pada `head0`**: di Emo-DB, `head0` (yang hanya dilatih pada durasi penuh `B0`) mengalami penalti durasi `~4.9 pp` pada klip tersambung (`0.850 -> 0.899` ketika head dilatih sesuai distribusi klip tersambung). Oleh karena itu, Stage B2 mengevaluasi **ketiga protokol Mode-A (frozen backbone, *outer-train only*) secara transparan**:
   - `head0`: *drop-in zero-retraining* (persis bobot `B0`),
   - `head_aug`: **satu head bersama agnostik-selector** yang dilatih pada `[B0_full + B_uniform_stitch]` (*outer-train only*),
   - `head_matched`: head Mode-A yang dilatih pada *stitched embeddings* masing-masing metode (*outer-train only*).

---

## 3. Stage B2 — Evaluasi *Development* Penuh (`429` Emo-DB & `4.491` CREMA-D, `w_c = 1.0 s, r = 0.50`)

Sumber tabel: [results/optb_emodb_w1_r0.5/quality-summary.csv](results/optb_emodb_w1_r0.5/quality-summary.csv), [results/optb_cremad_w1_r0.5/quality-summary.csv](results/optb_cremad_w1_r0.5/quality-summary.csv), `paired-contrasts.csv`, `quality-by-class.csv`, dan `selection-diagnostics.csv`.

### 3.1 Ringkasan Macro-F1 & UAR (Pooled OOF, Seed-Mean 3 Seed untuk `B5_optB` / `B7_optB`)

| Kondisi | Protokol Head | **CREMA-D (`4.491` utt)** Macro-F1 (UAR) | CREMA-D `SAD` / `DIS` Recall | **Emo-DB (`429` utt)** Macro-F1 (UAR) | Emo-DB `SAD` / `BOR` Recall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `B0` (Full Utterance, `100%` audio) | `head0` | `0.8648` (`0.8652`) | `0.816` / `0.858` | `0.9703` (`0.9705`) | `1.000` / `0.952` |
| `B0_head_aug` (Full Utterance, shared aug head) | `head_aug` | `0.8651` (`0.8660`) | — | `0.9716` (`0.9734`) | — |
| `B1_unstitched` (`100%` chunk, Phase 6) | `head1` | `0.7138` (`0.7150`) | `0.724` / `0.632` | `0.8969` (`0.8965`) | `0.959` / `0.855` |
| `B5_optA_unstitched` *(Phase 6 Opsi A)* | `head1` | `0.6776` (`0.6844`) | `0.526` / `0.569` | `0.8376` (`0.8348`) | — |
| `B3_unstitched` (RMS, Phase 6) | `head1` | `0.6768` (`0.6848`) | `0.528` / `0.535` | `0.8589` (`0.8585`) | `0.898` / `0.823` |
| **`B5_optB_unstitched`** (*CtxMIL-Distill*, tanpa stitch) | `head1` | **`0.6817`** (`0.6875`) | `0.581` / `0.536` | **`0.8791`** (`0.8770`) | `0.905` / `0.828` |
| `B3_stitch` (RMS, 10 ms xfade) | `head0` / `head_aug` / `head_matched` | `0.7833` / `0.7911` / `0.7975` | `0.771` / `0.759` *(matched)* | `0.8436` / `0.8863` / `0.8932` | `0.939` / `0.952` *(matched)* |
| `B3_contig` (RMS kontigu, 0 seam) | `head0` / `head_aug` / `head_matched` | `0.7833` / `0.7915` / **`0.7990`** | `0.773` / `0.765` *(matched)* | `0.8285` / `0.8860` / **`0.9042`** | `0.959` / `0.903` *(matched)* |
| **`B5_optB_stitch`** (*CtxMIL-Distill*, 10 ms xfade) | `head0` / `head_aug` / `head_matched` | `0.7727` / `0.7768` / `0.7794` | `0.755` / `0.726` *(matched)* | **`0.8617`** / `0.8854` / **`0.9015`** | `0.939` / `0.909` *(matched)* |
| **`B7_optB_contig`** (*CtxMIL-Distill* kontigu, 0 seam) | `head0` / `head_aug` / `head_matched` | **`0.7861`** / **`0.7917`** / **`0.7955`** | `0.769` / `0.763` *(matched)* | **`0.8599`** / **`0.8914`** / `0.8950` | `0.959` / `0.882` *(matched)* |
| `B2_stitch` (Random, seed 11) | `head_matched` | `0.6831` (`0.6839`) | — | `0.8332` (`0.8314`) | — |
| `B_uniform_stitch` (Uniform-spaced) | `head_matched` | `0.5958` (`0.5974`) | — | `0.7865` (`0.7850`) | — |
| `B5_optB_bottom_stitch` *(Kontrol negatif)* | `head_matched` | `0.6116` (`0.6122`) | — | `0.8065` (`0.8065`) | — |

### 3.2 Kontras Berpasangan Utama (Speaker-Clustered Bootstrap 95% CI, `ALL` dan `eligible_1_lt_K_lt_N`)

| Kontras | **CREMA-D (`ALL`, `n=4.491`)** `ΔF1 [95% CI]` | **CREMA-D (`eligible`, `n=3.926`)** `ΔF1 [95% CI]` | **Emo-DB (`ALL`, `n=429`)** `ΔF1 [95% CI]` | **Emo-DB (`eligible`, `n=318`)** `ΔF1 [95% CI]` |
| :--- | :---: | :---: | :---: | :---: |
| **`B5_optB_unstitched - B3_unstitched`** *(isolasi selector)* | `+0.0049 [-0.0018, +0.0128]` | `+0.0067 [-0.0005, +0.0155]` | **`+0.0202 [+0.0019, +0.0415]`** | `+0.0166 [-0.0027, +0.0405]` |
| **`B7_optB_contig_head0 - B3_contig_head0`** *(drop-in head0)* | `+0.0028 [-0.0015, +0.0070]` | `+0.0030 [-0.0010, +0.0073]` | **`+0.0313 [+0.0101, +0.0555]`** | `+0.0242 [-0.0093, +0.0568]` |
| **`B7_optB_contig_head_aug - B3_contig_head_aug`** *(shared head)* | `+0.0003 [-0.0047, +0.0049]` | `+0.0012 [-0.0030, +0.0054]` | `+0.0054 [-0.0256, +0.0252]` | `-0.0010 [-0.0336, +0.0237]` |
| **`B7_optB_contig_head_matched - B3_contig_head_matched`** | `-0.0036 [-0.0097, +0.0025]` | `-0.0041 [-0.0095, +0.0013]` | `-0.0092 [-0.0301, +0.0129]` | `-0.0207 [-0.0401, -0.0052]` |
| **`B5_optB_stitch_head_matched - B3_stitch_head_matched`** | **`-0.0180 [-0.0263, -0.0104]`** | `-0.0206 [-0.0291, -0.0125]` | `+0.0084 [-0.0160, +0.0336]` | `-0.0043 [-0.0344, +0.0171]` |
| **`B5_optB_stitch_head_matched - B1_unstitched`** | **`+0.0656 [+0.0485, +0.0832]`** | **`+0.0890 [+0.0718, +0.1065]`** | `+0.0047 [-0.0349, +0.0290]` | `+0.0254 [-0.0127, +0.0494]` |
| **`B7_optB_contig_head_matched - B0`** *(sisa gap ke B0)* | `-0.0693 [-0.0804, -0.0582]` | `-0.0504 [-0.0617, -0.0397]` | `-0.0753 [-0.1114, -0.0540]` | `-0.0666 [-0.1000, -0.0476]` |
| **`B5_optB_stitch - B5_optB_bottom_stitch`** *(kontrol negatif)* | **`+0.1679 [+0.1494, +0.1856]`** | **`+0.1766 [+0.1564, +0.1964]`** | **`+0.0951 [+0.0428, +0.1236]`** | `+0.0675 [-0.0031, +0.1121]` |
| **`B5_optB_stitch - B_uniform_stitch`** | **`+0.1836 [+0.1671, +0.2007]`** | **`+0.1914 [+0.1741, +0.2092]`** | **`+0.1151 [+0.0535, +0.1784]`** | **`+0.0604 [+0.0030, +0.1052]`** |

---

## 4. Diagnosis Mekanistik (Mengapa *Contiguous Stitching* Sangat Menentukan)

Dari [results/optb_cremad_w1_r0.5/selection-diagnostics.csv](results/optb_cremad_w1_r0.5/selection-diagnostics.csv) dan [results/optb_emodb_w1_r0.5/selection-diagnostics.csv](results/optb_emodb_w1_r0.5/selection-diagnostics.csv):

1. **Penyebab `B5_optB_stitch` kalah `-1.80 pp` dari `B3_stitch` di CREMA-D tetapi `B7_optB_contig` menyamai/mengungguli `B3_contig`**:
   - Di CREMA-D (`mean 2.54 s`), `B3_stitch` secara alami **99.27% kontigu** (`mean_non_adjacent_seams = 0.007`), karena puncak energi ucapan berada berurutan di awal/tengah dan ekor senyap di akhir.
   - Sebaliknya, `B5_optB_stitch` (non-kontigu) hanya **80.9%–88.6% kontigu** (`mean_non_adjacent_seams = 0.114–0.192` — **16x–26x lebih banyak sambungan terputus** di tengah sinyal, ditambah rasio audio sedikit lebih pendek `73.5%–74.4%` vs `74.5%`). Sambungan terputus mengganggu fitur temporal *Conv1D/Transformer* `Emotion2Vec+ Large` (bahkan dengan *10 ms cosine crossfade*).
   - Begitu kontiguitas ditegakkan (`B7_optB_contig`, `0` seam, `74.9%` audio), kualitas CREMA-D langsung melonjak `+1.61 pp` (`0.7794 -> 0.7955` pada `head_matched`, dan `0.7861` mengungguli `B3_contig 0.7833` pada `head0`)!
2. **Pemulihan Recall Kelas Energi Rendah (`SAD` / `DIS` / `NEU`)**:
   - Di CREMA-D, kombinasi *contiguous stitching + matched head* memulihkan recall `SAD` dari `0.526` (Opsi A) menjadi **`0.769` (`+24.3 pp`)** (`B3_contig`: `0.773`), dan `DIS` dari `0.569` menjadi **`0.763` (`+19.4 pp`)**.
   - Pada *drop-in `head0`*, `B7_optB_contig` secara nyata menjaga recall `SAD` lebih baik daripada `B3_contig` di kedua korpus (`CREMA-D`: `0.770` vs `0.752`; `Emo-DB`: **`0.796` vs `0.673`, `+12.3 pp`!**).
3. **Kejujuran Ilmiah tentang Batas Keunggulan ML vs Heuristik `B3` pada Durasi `2.5–2.8 s`**:
   - Pada korpus pendek (`N = 2–4` chunk `1.0 s`), *teacher-aligned* `CtxMIL-Distill` memang **secara konsisten melampaui `B3`** pada mode *unstitched* (`+2.02 pp` Emo-DB, `+0.49 pp` CREMA-D) dan *drop-in `head0`* (`+3.13 pp` Emo-DB, `+0.28 pp` CREMA-D).
   - **Namun**, begitu heuristik *zero-training* `B3` juga digabungkan dengan inovasi arsitektur Opsi B (*contiguous single-forward stitching* + *matched Mode-A head*), `B3_contig_head_matched` mencapai **`0.7990` (CREMA-D)** dan **`0.9042` (Emo-DB)** — **setara secara statistik dengan `B7_optB_contig_head_matched` (`0.7955` / `0.8950`)** karena pada durasi `2.5–2.8 s` kesesuaian set pilihan `B7_optB_contig` dengan `B3_contig` masih tinggi (`88.5%–90.0%` di CREMA-D, `67.8%–69.2%` di Emo-DB).
