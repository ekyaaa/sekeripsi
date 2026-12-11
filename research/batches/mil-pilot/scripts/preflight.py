#!/usr/bin/env python3
"""Phase 6A preflight: dataset provenance, locked split, support audit, freeze hashes.

Reads dataset audio only for DEVELOPMENT files (header + SHA-256). Holdout files are ``stat``-ed
(size) and never opened. Outputs are repo-safe: no private path, no raw audio, speaker ids are
anonymised.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from common import EXCLUSION_CSV, SPLIT_SEED, git_head, sha256_file, sha256_obj, write_json
from dataio import (
    CREMAD_CLASSES,
    EMODB_CLASSES,
    UttRecord,
    guard_disjoint,
    index_cremad,
    index_emodb,
    outer_folds,
    split_manifest,
)

VOTE2CODE = {"A": "ANG", "D": "DIS", "F": "FEA", "H": "HAP", "N": "NEU", "S": "SAD"}
LFS_RE = re.compile(r"oid sha256:([0-9a-f]{64})\s+size (\d+)", re.S)


def anon(ds: str, spk: str) -> str:
    return f"{ds}_spk_{hashlib.sha256(spk.encode()).hexdigest()[:8]}"


def cremad_provenance(recs: list[UttRecord], official_dir: Path | None) -> dict[str, Any]:
    out: dict[str, Any] = {"status": "PROVENANCE_PENDING", "mirror": "HF myleslinder/crema-d (data/crema_d.tar.gz)"}
    if official_dir is None or not (official_dir / "AudioWAV").exists():
        out["note"] = "official GitHub clone unavailable; mirror equivalence not verified"
        return out
    ptr: dict[str, tuple[str, int]] = {}
    for p in (official_dir / "AudioWAV").glob("*.wav"):
        txt = p.read_text(errors="ignore") if p.stat().st_size < 400 else ""
        m = LFS_RE.search(txt)
        if m:
            ptr[p.name] = (m.group(1), int(m.group(2)))
    mirror = {r.utt_id + ".wav": r for r in recs}
    # Mirror filename aliases: names only in the mirror whose "_X.wav" -> "_XX.wav" form exists only in official.
    aliases = {}
    for n in sorted(set(mirror) - set(ptr)):
        cand = n.replace("_X.wav", "_XX.wav")
        if cand in ptr and cand not in mirror:
            aliases[n] = cand
    out["filename_aliases_mirror_to_official"] = aliases
    mirror = {aliases.get(n, n): r for n, r in mirror.items()}
    out["official_lfs_pointers"] = len(ptr)
    out["mirror_files"] = len(mirror)
    out["names_only_in_mirror"] = len(set(mirror) - set(ptr))
    out["names_only_in_official"] = len(set(ptr) - set(mirror))
    common = sorted(set(mirror) & set(ptr))
    size_eq = sum(1 for n in common if mirror[n].file_size == ptr[n][1])
    out["size_match"] = f"{size_eq}/{len(common)}"
    dev_common = [n for n in common if mirror[n].role in ("dev", "excluded") and mirror[n].file_sha256]
    sha_eq = sum(1 for n in dev_common if mirror[n].file_sha256 == ptr[n][0])
    out["sha256_match_dev_files"] = f"{sha_eq}/{len(dev_common)}"
    out["sha256_checked_holdout"] = "NOT_CHECKED (holdout content never opened; size-only comparison above)"
    mism = [n for n in dev_common if mirror[n].file_sha256 != ptr[n][0]]
    out["sha256_mismatch_dev_examples"] = mism[:5]
    if len(ptr) and not out["names_only_in_mirror"] and not out["names_only_in_official"] and size_eq == len(common) \
            and sha_eq == len(dev_common) and dev_common:
        out["status"] = "OFFICIAL_EQUIVALENT_ON_DEV_BY_SHA256_AND_ALL_BY_SIZE"
    else:
        out["status"] = "PROVENANCE_PENDING"
    return out


def cremad_label_audit(recs: list[UttRecord], official_dir: Path | None) -> dict[str, Any]:
    """Intended (filename) vs crowd-perceived (summaryTable VoiceVote/MultiModalVote) on DEV only."""
    out: dict[str, Any] = {"label_policy": "intended (filename code) as PROPOSED default; perceived labels not mixed"}
    if official_dir is None or not (official_dir / "processedResults" / "summaryTable.csv").exists():
        return out
    dev = {r.utt_id: r.label for r in recs if r.role == "dev"}
    with (official_dir / "processedResults" / "summaryTable.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = rows[0].keys() if rows else []
    fn_col = next((c for c in cols if c.lower() in ("filename", "file", "clipname")), None)
    vote_cols = [c for c in cols if c.lower() in ("voicevote", "multimodalvote", "facevote")]
    out["summary_columns"] = list(cols)[:12]
    if fn_col is None:
        return out
    for vc in vote_cols:
        agree = tot = 0
        for r in rows:
            name = Path(r[fn_col]).stem
            if name in dev and r[vc]:
                tot += 1
                v = r[vc].strip().upper()[:1]
                agree += int(VOTE2CODE.get(v) == dev[name])
        out[f"intended_vs_{vc}_agreement_dev"] = f"{agree}/{tot} = {agree / tot:.3f}" if tot else "n/a"
    return out


def support_tables(recs: list[UttRecord], classes: list[str]) -> dict[str, Any]:
    folds = outer_folds(recs)
    dev = [r for r in recs if r.role == "dev"]
    by_spk = defaultdict(list)
    for r in dev:
        by_spk[r.speaker].append(r)
    table = []
    for fd in folds:
        test = [r for s in fd["test_speakers"] for r in by_spk[s]]
        trn = [r for s in fd["train_speakers"] for r in by_spk[s]]
        val = [r for s in fd["inner_val_speakers"] for r in by_spk[s]]
        cnt = Counter(r.label for r in test)
        table.append({
            "outer_id": fd["outer_id"],
            "test_speakers": len(fd["test_speakers"]),
            "test_utts": len(test),
            "train_utts": len(trn),
            "inner_val_speakers": len(fd["inner_val_speakers"]),
            "inner_val_utts": len(val),
            "test_support": {c: cnt.get(c, 0) for c in classes},
            "missing_test_classes": [c for c in classes if cnt.get(c, 0) == 0],
        })
    return {"folds": table}


def dup_audit(recs: list[UttRecord]) -> dict[str, Any]:
    by_sha: dict[str, list[UttRecord]] = defaultdict(list)
    for r in recs:
        if r.role == "dev" and r.file_sha256:
            by_sha[r.file_sha256].append(r)
    groups = [g for g in by_sha.values() if len(g) > 1]
    return {
        "dev_internal_duplicate_groups": len(groups),
        "dev_duplicate_cross_label_groups": sum(1 for g in groups if len({r.label for r in g}) > 1),
        "dev_duplicate_cross_speaker_groups": sum(1 for g in groups if len({r.speaker for r in g}) > 1),
        "holdout_vs_dev_duplicates": "NOT_CHECKED_BY_CONTENT (holdout never opened); Phase 5A manifest lists only same-speaker pairs "
        "(1006,1013,1017) which cannot cross the speaker-disjoint split",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cremad-dir", required=True, type=Path)
    ap.add_argument("--emodb-dir", required=True, type=Path)
    ap.add_argument("--cremad-official-dir", type=Path)
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()

    cre = index_cremad(args.cremad_dir)
    emo = index_emodb(args.emodb_dir)
    audit: dict[str, Any] = {"split_seed": SPLIT_SEED, "git_head": git_head()}
    for name, recs, classes in (("CREMA-D", cre, CREMAD_CLASSES), ("Emo-DB", emo, EMODB_CLASSES)):
        c_role = Counter(r.role for r in recs)
        spk_role: dict[str, set[str]] = defaultdict(set)
        for r in recs:
            spk_role[r.role].add(r.speaker)
        a = {
            "files": len(recs),
            "by_role": dict(c_role),
            "speakers_by_role": {k: len(v) for k, v in spk_role.items()},
            "disjoint": guard_disjoint(recs),
            "classes_dev": dict(sorted(Counter(r.label for r in recs if r.role == "dev").items())),
            "classes_holdout": dict(sorted(Counter(r.label for r in recs if r.role == "holdout").items())),
            "class_universe_native": classes,
            "support": support_tables(recs, classes),
            "duplicates": dup_audit(recs),
            "exclusions_applied": sorted(r.utt_id + ".wav" for r in recs if r.role == "excluded"),
        }
        audit[name] = a
    audit["CREMA-D"]["provenance"] = cremad_provenance(cre, args.cremad_official_dir)
    audit["CREMA-D"]["label_audit"] = cremad_label_audit(cre, args.cremad_official_dir)
    audit["Emo-DB"]["provenance"] = {
        "status": "OFFICIAL_SOURCE_DOWNLOAD",
        "source": "emodb.bilderbar.info download.zip (TU Berlin official distribution); 535 wav, no external checksum published",
    }
    man = split_manifest({"CREMA-D": cre, "Emo-DB": emo})
    audit["manifest_sha256"] = man["manifest_sha256"]
    audit["exclusion_manifest_sha256"] = sha256_file(EXCLUSION_CSV)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    cols = list(man["rows"][0].keys())
    with (args.out_dir / "split-manifest.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(man["rows"])
    audit["split_manifest_csv_sha256"] = sha256_file(args.out_dir / "split-manifest.csv")
    write_json(args.out_dir / "split-lock.json", audit)
    print(json.dumps({k: audit[k] for k in ("manifest_sha256", "split_manifest_csv_sha256")}, indent=1))
    for name in ("CREMA-D", "Emo-DB"):
        a = audit[name]
        print(name, a["by_role"], a["speakers_by_role"], a["disjoint"])
        print("  provenance:", a["provenance"].get("status"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
