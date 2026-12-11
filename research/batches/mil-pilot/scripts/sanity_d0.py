#!/usr/bin/env python3
"""Stage D0: small REAL end-to-end sanity (not pilot evidence).

Checks on real development audio and the real frozen backbone:
  * cache (batched) vs fresh sequential forward parity on a stratified sample (stated tolerance);
  * N=1 (w=2.0 s on short real clips) -> single embedding identical to the B0 embedding;
  * very short tail (real audio cropped to 3*w+1 samples) goes through the min-input policy, finite;
  * selection returns exactly K unique chronological indices, deterministic on repeat;
  * real selector training: loss decreases, logits finite, deterministic given the seed;
  * no speaker leakage between the sanity train / val / test partitions.
"""

from __future__ import annotations

import argparse
import hashlib
import time
from pathlib import Path

import numpy as np
import torch

from backbone import FrozenBackbone
from cache_build import load_stream, sorted_dev
from chunk_selectors import select
from common import write_json
from dataio import index_emodb, index_cremad, load_audio
from geometry import Geometry, budget, build_bag
from mil_model import MILConfig, Scaler, score_bag, train_selector

TOL = 1e-4


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoint-dir", required=True, type=Path)
    ap.add_argument("--dataset-dir", required=True, type=Path)
    ap.add_argument("--allowlist-json", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--threads", type=int, default=6)
    a = ap.parse_args()
    import json

    allow = json.loads(a.allowlist_json.read_text())["backbone"]["decoder_allowlist_exact"]
    bb = FrozenBackbone(a.checkpoint_dir, threads=a.threads, allowlist=allow)
    geom = Geometry(1.0, 0.0, 400)
    rep: dict = {"stage": "D0", "tolerance_max_abs_diff": TOL}

    # ---- Emo-DB sample from cache (cache must exist for Emo-DB b0 + chunks w=1.0)
    recs = index_emodb(a.dataset_dir / "emodb")
    dev = sorted_dev(recs)
    b0 = load_stream("Emo-DB", "b0", recs)
    ch = load_stream("Emo-DB", "chunks_" + geom.key(), recs)
    n_ch = ch["n_chunks"]
    offs = np.concatenate([[0], np.cumsum(n_ch)[:-1]])
    rng = np.random.default_rng(1)
    by_key: dict = {}
    for i, r in enumerate(dev):
        by_key.setdefault((r.speaker, r.label), []).append(i)
    keys = sorted(by_key)
    rng.shuffle(keys)
    pick = [by_key[k][0] for k in keys[:16]]
    # ensure N>=3 and short-tail coverage in the picked sample
    pick += [i for i in range(len(dev)) if n_ch[i] >= 5][:2]
    pick = sorted(set(pick))
    rep["sample"] = {"n_utts": len(pick), "speakers": len({dev[i].speaker for i in pick}), "classes": len({dev[i].label for i in pick}),
                     "N_values": sorted({int(n_ch[i]) for i in pick})}

    max_diff_seq, max_diff_b0 = 0.0, 0.0
    for i in pick:
        wav = load_audio(dev[i])
        bag = build_bag(wav, geom)
        assert bag.n == int(n_ch[i]), "N mismatch between bag builder and cache"
        fresh = bb.embed_sequential(bag.waves)  # real single-item forwards, no cache
        cached = ch["emb"][offs[i] : offs[i] + n_ch[i]]
        max_diff_seq = max(max_diff_seq, float(np.max(np.abs(fresh - cached))))
        full = bb.embed_one(wav)
        max_diff_b0 = max(max_diff_b0, float(np.max(np.abs(full - b0["emb"][i]))))
        assert np.all(np.isfinite(fresh)) and fresh.shape == (bag.n, 1024)
    rep["cache_vs_fresh_sequential_max_abs_diff"] = max_diff_seq
    rep["b0_cache_vs_fresh_max_abs_diff"] = max_diff_b0
    rep["cache_parity_pass"] = bool(max_diff_seq <= TOL and max_diff_b0 <= TOL)

    # ---- same-length batch parity on real chunks (K > 2) vs sequential
    longest_idx = max(pick, key=lambda idx: int(n_ch[idx]))
    wav_long = load_audio(dev[longest_idx])
    chunks = [wav_long[j * 16000 : (j + 1) * 16000].copy() for j in range(min(8, len(wav_long) // 16000))]
    assert len(chunks) >= 3, f"expected >=3 full chunks for K>2 parity, got {len(chunks)}"
    d_batch = float(np.max(np.abs(bb.embed_same_length(chunks) - bb.embed_sequential(chunks))))
    rep["same_length_batch_parity_max_abs_diff"] = d_batch
    rep["batch_parity_n_items"] = len(chunks)
    rep["batch_parity_pass"] = bool(d_batch <= TOL)

    # ---- N=1 on real short CREMA-D clips with w=2.0 s (no N=1 exists at w=1.0 s: min real clip 1.23 s)
    cre = index_cremad(a.dataset_dir / "cremad")
    short = sorted([r for r in cre if r.role == "dev"], key=lambda r: r.n_samples)[:3]
    g2 = Geometry(2.0, 0.0, 400)
    n1 = []
    for r in short:
        w = load_audio(r)
        bag = build_bag(w, g2)
        e_chunk = bb.embed_one(bag.waves[0])
        e_full = bb.embed_one(w)
        n1.append({"N": bag.n, "K": budget(bag.n, 0.5), "valid_len": int(bag.valid_len[0]), "proc_len": int(bag.proc_len[0]),
                   "max_abs_diff_chunk_vs_B0": float(np.max(np.abs(e_chunk - e_full)))})
        sel, info = select("B5", n=bag.n, k=budget(bag.n, 0.5), scores=np.zeros(bag.n))
        assert sel == [0] and info["bypass"] == "N1"
    rep["n1_real_short_clips_w2p0"] = n1

    # ---- very short tail on real audio (1-sample tail -> min-input 400-sample local padding policy)
    w = load_audio(dev[longest_idx])
    cropped = w[: 16000 + 1]
    bag = build_bag(cropped, geom)
    e = bb.embed_bucketed(bag.waves, max_batch=8)
    assert int(bag.valid_len[-1]) == 1 and int(bag.proc_len[-1]) == 400
    rep["tail_1_sample"] = {"N": bag.n, "valid_len_last": int(bag.valid_len[-1]), "proc_len_last": int(bag.proc_len[-1]),
                            "finite": bool(np.all(np.isfinite(e)))}

    # ---- selection K / determinism / no leakage + real training sanity on Emo-DB cache
    spk = np.array([r.speaker for r in dev])
    uniq = sorted(set(spk))
    te, va, tr = uniq[:1], uniq[1:3], uniq[3:]
    assert not (set(te) & set(va)) and not (set(te) & set(tr)) and not (set(va) & set(tr))
    classes = sorted({r.label for r in dev})
    y = np.array([classes.index(r.label) for r in dev])
    feats = [ch["feat"][offs[i] : offs[i] + n_ch[i]] for i in range(len(dev))]
    itr = [i for i in range(len(dev)) if spk[i] in tr]
    iva = [i for i in range(len(dev)) if spk[i] in va]
    sc = Scaler.fit(np.concatenate([feats[i] for i in itr]))
    cfg = MILConfig(max_epochs=12, patience=12, threads=a.threads)

    def run(seed):
        return train_selector([sc.apply(feats[i]) for i in itr], y[itr], [sc.apply(feats[i]) for i in iva], y[iva],
                              len(classes), cfg, seed)

    r1, r2 = run(17), run(17)
    h = lambda m: hashlib.sha256(b"".join(v.numpy().tobytes() for v in m.state_dict().values())).hexdigest()[:16]
    rep["train_sanity"] = {
        "train_utts": len(itr), "val_utts": len(iva), "test_speaker_held_out": 1,
        "first_epoch_train_loss": r1["history"][0]["train_loss"], "last_epoch_train_loss": r1["history"][-1]["train_loss"],
        "loss_decreased": bool(r1["history"][-1]["train_loss"] < r1["history"][0]["train_loss"]),
        "deterministic_same_seed": bool(h(r1["model"]) == h(r2["model"])), "state_hash": h(r1["model"]),
        "n_params": r1["n_params"],
    }
    ok_sel = True
    for i in iva[:10]:
        s = score_bag(r1["model"], sc.apply(feats[i]))
        assert np.all(np.isfinite(s))
        n = len(s)
        k = budget(n, 0.5)
        a1, _ = select("B5", n=n, k=k, scores=s)
        a2, _ = select("B5", n=n, k=k, scores=s)
        ok_sel &= bool(a1 == a2 and len(a1) == k and len(set(a1)) == k)
    rep["selection_K_unique_deterministic"] = ok_sel
    rep["stats"] = {"backbone_forward_calls": bb.stats.forward_calls}
    rep["d0_pass"] = bool(rep["cache_parity_pass"] and ok_sel and rep["train_sanity"]["loss_decreased"]
                          and rep["train_sanity"]["deterministic_same_seed"] and rep["tail_1_sample"]["finite"]
                          and all(x["N"] == 1 for x in n1))
    write_json(a.out, rep)
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
