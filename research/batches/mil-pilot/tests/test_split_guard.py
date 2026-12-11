"""Speaker/holdout guard, Phase 5B split equivalence, labels, folds, cache-scope tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401
from helpers import make_cremad, make_emodb

import dataio
from dataio import (
    HoldoutAccessError,
    cremad_speaker_folds,
    guard_disjoint,
    index_cremad,
    index_emodb,
    load_audio,
    load_exclusions,
    outer_folds,
    parse_cremad,
    parse_emodb,
)


class SplitTests(unittest.TestCase):
    def test_equivalence_with_phase5b_workload_builder(self):
        """Dev/holdout speaker assignment must equal Phase 5B ``build_real_dev_workload`` exactly."""
        from workload_builder import build_real_dev_workload
        import hashlib

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            spk = make_cremad(td / "cre", valid_holdout=True)
            make_emodb(td / "emo", valid_holdout=True)
            samples, _, audit = build_real_dev_workload(
                cremad_dir=td / "cre", emodb_dir=td / "emo", cremad_target_n=60, emodb_target_n=8
            )
            recs = index_cremad(td / "cre")
            emo = index_emodb(td / "emo")
        mine = {r.speaker: r.fold for r in recs}
        anon_to_fold = {s.speaker_anon: int(s.fold_or_group.split("_")[1]) for s in samples if s.dataset == "CREMA-D"}
        self.assertGreater(len(anon_to_fold), 10)
        for s, f in mine.items():
            a = "cremad_spk_" + hashlib.sha256(s.encode()).hexdigest()[:8]
            if a in anon_to_fold:
                self.assertEqual(anon_to_fold[a], f)
                self.assertIn(f, (0, 1, 2))  # 5B only selected dev folds
        self.assertEqual(audit["cremad"]["dev_speakers_count"], len({r.speaker for r in recs if r.role == "dev"}))
        self.assertEqual(audit["cremad"]["holdout_locked_speakers_count"], len({r.speaker for r in recs if r.role == "holdout"}))
        self.assertEqual(audit["emodb"]["dev_speakers_count"], len({r.speaker for r in emo if r.role == "dev"}))
        self.assertEqual(audit["emodb"]["holdout_locked_speakers_count"], 2)
        self.assertEqual(len(spk), 91)

    def test_fold_sizes_91_speakers(self):
        spk = [str(1001 + i) for i in range(91)]
        folds = cremad_speaker_folds(spk)
        counts = [sum(1 for v in folds.values() if v == k) for k in range(5)]
        self.assertEqual(counts, [19, 18, 18, 18, 18])
        self.assertEqual(sum(counts[:3]), 55)

    def test_holdout_never_opened(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            make_cremad(td / "cre")
            make_emodb(td / "emo")
            # garbage content for holdout files: indexing succeeds only if they are never opened
            cre = index_cremad(td / "cre")
            emo = index_emodb(td / "emo")
            for rec in cre + emo:
                if rec.role == "holdout":
                    self.assertIsNone(rec.n_samples)
                    self.assertIsNone(rec.file_sha256)
                    with self.assertRaises(HoldoutAccessError):
                        load_audio(rec)
                elif rec.role == "dev":
                    self.assertGreater(len(load_audio(rec)), 0)
            self.assertTrue(any(r.role == "holdout" for r in cre))
            self.assertTrue(any(r.role == "holdout" for r in emo))

    def test_disjoint_guard_blocks(self):
        rec = dataio.UttRecord("CREMA-D", "a", "1001", "ANG", "dev", 0, 10)
        rec2 = dataio.UttRecord("CREMA-D", "b", "1001", "ANG", "holdout", 3, 10)
        with self.assertRaises(RuntimeError):
            guard_disjoint([rec, rec2])

    def test_outer_inner_folds_leak_free(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            make_cremad(td / "cre")
            make_emodb(td / "emo")
            for recs, n_expected in ((index_cremad(td / "cre"), 3), (index_emodb(td / "emo"), 8)):
                folds = outer_folds(recs)
                self.assertEqual(len(folds), n_expected)
                dev_spk = {r.speaker for r in recs if r.role == "dev"}
                holdout_spk = {r.speaker for r in recs if r.role == "holdout"}
                seen = set()
                for fd in folds:
                    te, tr = set(fd["test_speakers"]), set(fd["train_speakers"])
                    iv, it = set(fd["inner_val_speakers"]), set(fd["inner_train_speakers"])
                    self.assertFalse(te & tr)
                    self.assertFalse(iv & it)
                    self.assertEqual(iv | it, tr)
                    self.assertFalse((te | tr) & holdout_spk)
                    self.assertEqual(te | tr, dev_spk)
                    self.assertFalse(seen & te)  # each speaker is outer-test exactly once
                    seen |= te
                self.assertEqual(seen, dev_spk)

    def test_labels_and_exclusions(self):
        self.assertEqual(parse_cremad("1001_DFA_ANG_XX.wav"), ("1001", "ANG"))
        self.assertEqual(parse_cremad("1040_ITH_SAD_X.wav"), ("1040", "SAD"))
        self.assertEqual(parse_emodb("03a01Fa.wav"), ("03", "HAP"))
        self.assertEqual(parse_emodb("16b10Td.wav"), ("16", "SAD"))
        with self.assertRaises(ValueError):
            parse_cremad("1001_DFA_XXX_XX.wav")
        ex = load_exclusions()
        self.assertEqual(len(ex), 7)
        self.assertEqual(sum(v == "all_zero_pcm" for v in ex.values()), 1)
        self.assertEqual(sum(v == "sha256_duplicate_cross_label" for v in ex.values()), 6)

    def test_exclusion_applied(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            make_cremad(td / "cre")
            # add an excluded file (content irrelevant -> must not be opened)
            (td / "cre" / "1006_TIE_HAP_XX.wav").write_bytes(b"x" * 10)
            recs = index_cremad(td / "cre")
            ex = [r for r in recs if r.utt_id == "1006_TIE_HAP_XX"]
            self.assertEqual(ex[0].role, "excluded")
            with self.assertRaises(HoldoutAccessError):
                load_audio(ex[0])


if __name__ == "__main__":
    unittest.main()
