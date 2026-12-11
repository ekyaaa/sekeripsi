"""Geometry, min-input policy, masked softmax, selectors, tie/determinism tests (no backbone)."""

from __future__ import annotations

import unittest

import numpy as np
import torch

import helpers  # noqa: F401

import bag_budget as bb
from chunk_selectors import (
    METHODS,
    select,
    select_cluster,
    select_random,
)
from geometry import Geometry, build_bag, budget, stratum
from mil_model import MILConfig, MILSelector, Scaler, masked_softmax, pad_bags

W = 16000


class GeometryTests(unittest.TestCase):
    def test_contract_matches_bag_budget(self):
        g = Geometry(1.0, 0.0, 400)
        for L in (W // 2, W, W + 1, 2 * W, 2 * W + 123, 5 * W + 999):
            bag = build_bag(np.random.default_rng(0).standard_normal(L).astype(np.float32) * 0.1, g)
            ref = bb.make_chunks(L, g.w, g.h)
            self.assertEqual(bag.n, len(ref))
            self.assertEqual(int(bag.valid_len.sum()), L)

    def test_short_tail_min_input_policy(self):
        g = Geometry(1.0, 0.0, 400)
        wav = (np.random.default_rng(1).standard_normal(2 * W + 1) * 0.1).astype(np.float32)
        bag = build_bag(wav, g)
        self.assertEqual(bag.n, 3)
        self.assertEqual(int(bag.valid_len[-1]), 1)
        self.assertEqual(int(bag.proc_len[-1]), 400)
        self.assertEqual(bag.waves[-1][0], wav[-1])
        self.assertTrue(np.all(bag.waves[-1][1:] == 0.0))
        # tails >= min_input are NOT padded (native length)
        wav2 = (np.random.default_rng(2).standard_normal(W + 500) * 0.1).astype(np.float32)
        bag2 = build_bag(wav2, g)
        self.assertEqual(int(bag2.proc_len[-1]), 500)
        # full chunks all exactly w
        self.assertTrue(all(len(c) == W for c in bag.waves[:-1]))

    def test_budget_and_stratum(self):
        self.assertEqual(budget(1, 0.5), 1)
        self.assertEqual(budget(3, 0.5), 2)
        self.assertEqual(budget(3, 0.25), 1)
        self.assertEqual(stratum(1, 1), "N1")
        self.assertEqual(stratum(3, 3), "K_eq_N")
        self.assertEqual(stratum(3, 1), "K1_lt_N")
        self.assertEqual(stratum(4, 2), "eligible_1_lt_K_lt_N")

    def test_reject_bad_input(self):
        g = Geometry()
        with self.assertRaises(ValueError):
            build_bag(np.zeros(0, dtype=np.float32), g)
        with self.assertRaises(ValueError):
            build_bag(np.array([0.1, np.nan], dtype=np.float32), g)


class MaskTests(unittest.TestCase):
    def test_masked_softmax_padding_zero_and_sum_one(self):
        s = torch.tensor([[1.0, -2.0, 3.0, 99.0], [-5.0, -6.0, 7.0, 7.0]])
        m = torch.tensor([[True, True, True, False], [True, True, False, False]])
        a = masked_softmax(s, m)
        self.assertTrue(torch.all(a[~m] == 0.0))
        self.assertTrue(torch.allclose(a.sum(1), torch.ones(2)))
        self.assertTrue(torch.all(a[m] > 0))

    def test_all_negative_valid_scores_still_normalised_and_padding_not_selected(self):
        s = torch.tensor([[-10.0, -3.0, -7.0, 0.0]])  # padding has the HIGHEST raw score
        m = torch.tensor([[True, True, True, False]])
        a = masked_softmax(s, m)
        self.assertEqual(float(a[0, 3]), 0.0)
        self.assertAlmostEqual(float(a.sum()), 1.0, places=6)
        valid = [bool(v) for v in m[0]]
        sel = bb.topk([float(v) for v in s[0]], 2, valid)
        self.assertNotIn(3, sel)

    def test_single_instance_and_empty_bag(self):
        a = masked_softmax(torch.tensor([[0.3, 0.0]]), torch.tensor([[True, False]]))
        self.assertEqual(float(a[0, 0]), 1.0)
        with self.assertRaises(ValueError):
            masked_softmax(torch.zeros(1, 3), torch.zeros(1, 3, dtype=torch.bool))

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            masked_softmax(torch.tensor([[float("nan"), 1.0]]), torch.tensor([[True, True]]))

    def test_padded_bags_do_not_change_scores(self):
        torch.manual_seed(0)
        model = MILSelector(MILConfig(), 6).eval()
        x1 = np.random.default_rng(0).standard_normal((3, 34)).astype(np.float32)
        x2 = np.random.default_rng(1).standard_normal((5, 34)).astype(np.float32)
        xp, mp = pad_bags([x1, x2])
        with torch.no_grad():
            both = model(xp, mp)
            s_single, _ = model.scores(torch.from_numpy(x1)[None])
        self.assertTrue(torch.allclose(both["scores"][0, :3], s_single[0], atol=1e-6))
        self.assertTrue(torch.all(both["attn"][0, 3:] == 0))

    def test_scaler_train_only_fit(self):
        tr = np.random.default_rng(0).standard_normal((100, 34)).astype(np.float32) * 3 + 5
        te = np.random.default_rng(1).standard_normal((50, 34)).astype(np.float32) * 10 - 20
        sc = Scaler.fit(tr)
        self.assertTrue(np.allclose(sc.apply(tr).mean(0), 0, atol=1e-4))
        self.assertFalse(np.allclose(sc.apply(te).mean(0), 0, atol=1e-1))  # test stats NOT used


class SelectorTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)

    def _args(self, n):
        return dict(
            scores=self.rng.standard_normal(n),
            chunk_rms=np.abs(self.rng.standard_normal(n)) + 0.1,
            x_std=self.rng.standard_normal((n, 34)),
        )

    def test_all_methods_k_unique_chronological(self):
        for n in (2, 3, 5, 9):
            for k in range(1, n + 1):
                a = self._args(n)
                for m in METHODS:
                    idx, info = select(m, n=n, k=k, seed=11, fold="f", utt_id="u", **a)
                    self.assertEqual(len(idx), k, (m, n, k))
                    self.assertEqual(len(set(idx)), k)
                    self.assertEqual(idx, sorted(idx))
                    self.assertTrue(all(0 <= i < n for i in idx))

    def test_bypass_n1_and_k_eq_n(self):
        for m in METHODS:
            idx, info = select(m, n=1, k=1, **self._args(1))
            self.assertEqual((idx, info["bypass"]), ([0], "N1"))
            idx, info = select(m, n=4, k=4, **self._args(4))
            self.assertEqual((idx, info["bypass"]), ([0, 1, 2, 3], "K_eq_N"))

    def test_deterministic_tie_break(self):
        s = np.array([1.0, 1.0, 1.0, 0.5, 1.0])
        self.assertEqual(select("B5", n=5, k=2, scores=s)[0], [0, 1])  # lower index wins ties
        self.assertEqual(select("B5_bottom", n=5, k=1, scores=s)[0], [3])
        # B7: equal window sums -> earliest start
        self.assertEqual(select("B7", n=5, k=2, scores=np.zeros(5))[0], [0, 1])
        r1 = select("B3", n=5, k=2, chunk_rms=np.ones(5))[0]
        self.assertEqual(r1, [0, 1])

    def test_b7_contiguous_and_equal_to_b5_edge_cases(self):
        for _ in range(50):
            n = int(self.rng.integers(3, 9))
            k = int(self.rng.integers(2, n))
            s = self.rng.standard_normal(n)
            b7, _ = select("B7", n=n, k=k, scores=s)
            self.assertTrue(bb.is_contiguous(b7))
        for n in range(2, 8):
            s = self.rng.standard_normal(n)
            self.assertEqual(select("B5", n=n, k=1, scores=s)[0], select("B7", n=n, k=1, scores=s)[0])
            self.assertEqual(select("B5", n=n, k=n, scores=s)[0], select("B7", n=n, k=n, scores=s)[0])

    def test_bottom_is_negative_control(self):
        s = np.array([5.0, 1.0, 4.0, 0.0, 3.0, 2.0])
        top, _ = select("B5", n=6, k=3, scores=s)
        bot, _ = select("B5_bottom", n=6, k=3, scores=s)
        self.assertFalse(set(top) & set(bot))
        self.assertEqual(top, [0, 2, 4])
        self.assertEqual(bot, [1, 3, 5])

    def test_random_deterministic_per_seed_fold_utt(self):
        a = select_random(9, 4, 11, "f0", "u1")
        self.assertEqual(a, select_random(9, 4, 11, "f0", "u1"))
        variants = {tuple(select_random(9, 4, s, "f0", "u1")) for s in (11, 23, 37, 53, 71)}
        self.assertGreater(len(variants), 1)
        by_utt = {tuple(select_random(9, 4, 11, "f0", f"u{i}")) for i in range(20)}
        self.assertGreater(len(by_utt), 1)  # depends on the utterance id, not constant

    def test_cluster_exact_k_unique_and_deterministic(self):
        x = self.rng.standard_normal((8, 34))
        i1, _ = select_cluster(x, 3, 101, "u")
        i2, _ = select_cluster(x, 3, 101, "u")
        self.assertEqual(i1, i2)
        self.assertEqual(len(set(i1)), 3)

    def test_cluster_degenerate_duplicates_fallback(self):
        x = np.ones((5, 34))
        idx, info = select_cluster(x, 3, 101, "dup")
        self.assertEqual(len(set(idx)), 3)
        self.assertEqual(idx, sorted(idx))
        self.assertGreaterEqual(info["fallback_fills"], 0)

    def test_uniform_matches_contract(self):
        self.assertEqual(select("B_uniform", n=7, k=3)[0], bb.uniform_k(7, 3))

    def test_nonfinite_scores_rejected(self):
        with self.assertRaises(ValueError):
            select("B5", n=4, k=2, scores=np.array([1.0, np.nan, 0.0, 2.0]))
        with self.assertRaises(ValueError):
            select("B5", n=4, k=5, scores=np.zeros(4))


if __name__ == "__main__":
    unittest.main()
