import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from bag_budget import (  # noqa: E402
    SAMPLE_RATE,
    bottom_k,
    budget_k,
    contiguous_best,
    duration_accounting,
    is_contiguous,
    make_chunks,
    s_to_samples,
    stratum,
    topk,
    uniform_k,
    valid_budget_bounds,
)

W = s_to_samples(1.0)


class ChunkTests(unittest.TestCase):
    def test_exact_multiple(self):
        ch = make_chunks(3 * W, W, W)
        self.assertEqual(len(ch), 3)
        self.assertTrue(all(c.valid_len == W for c in ch))

    def test_shorter_than_window(self):
        ch = make_chunks(W // 2, W, W)
        self.assertEqual(len(ch), 1)
        self.assertEqual(ch[0].valid_len, W // 2)

    def test_length_equals_window(self):
        self.assertEqual(len(make_chunks(W, W, W)), 1)

    def test_tiny_tail_is_kept(self):
        ch = make_chunks(2 * W + 1, W, W)
        self.assertEqual(len(ch), 3)
        self.assertEqual(ch[-1].valid_len, 1)
        self.assertEqual(sum(c.valid_len for c in ch), 2 * W + 1)

    def test_no_audio_dropped_nonoverlap(self):
        for L in (1, W - 1, W, W + 1, 2 * W, 5 * W + 123):
            ch = make_chunks(L, W, W)
            self.assertEqual(sum(c.valid_len for c in ch), L)

    def test_overlap_covers_all_audio(self):
        h = W // 2
        L = 3 * W + 7
        ch = make_chunks(L, W, h)
        self.assertEqual(ch[-1].start + ch[-1].valid_len, L)
        self.assertEqual(duration_accounting(ch, list(range(len(ch))), W)["unique_samples"], L)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            make_chunks(0, W, W)
        with self.assertRaises(ValueError):
            make_chunks(10, W, 2 * W)
        with self.assertRaises(ValueError):
            s_to_samples(0)

    def test_rounding_integer(self):
        self.assertEqual(s_to_samples(1.5), 24000)
        self.assertEqual(s_to_samples(0.0001), 2)


class BudgetTests(unittest.TestCase):
    def test_k_bounds(self):
        for n in range(1, 30):
            for r in (0.25, 0.5, 0.75, 1.0):
                k = budget_k(n, r)
                self.assertTrue(1 <= k <= n)

    def test_values(self):
        self.assertEqual(budget_k(1, 0.5), 1)
        self.assertEqual(budget_k(3, 0.5), 2)
        self.assertEqual(budget_k(2, 0.75), 2)  # degenerate: zero pruning
        self.assertEqual(budget_k(3, 0.75), 3)
        self.assertEqual(budget_k(4, 0.75), 3)
        self.assertEqual(budget_k(4, 0.25), 1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            budget_k(0, 0.5)
        with self.assertRaises(ValueError):
            budget_k(3, 0.0)

    def test_n_ge_3_not_sufficient_for_eligibility(self):
        # N=3, r=0.25 -> K=1 : N>=3 but no contiguity decision
        self.assertEqual(stratum(3, budget_k(3, 0.25)), "K1_lt_N")
        self.assertEqual(stratum(3, budget_k(3, 0.5)), "eligible_1_lt_K_lt_N")
        self.assertEqual(stratum(3, budget_k(3, 0.75)), "K_eq_N")
        self.assertEqual(stratum(1, 1), "N1")
        # N=2 can never be eligible
        for r in (0.25, 0.5, 0.75, 1.0):
            self.assertNotEqual(stratum(2, budget_k(2, r)), "eligible_1_lt_K_lt_N")


class SelectorTests(unittest.TestCase):
    def test_topk_tie_break_and_order(self):
        self.assertEqual(topk([0.5, 0.5, 0.5, 0.1], 2), [0, 1])
        self.assertEqual(topk([0.1, 0.9, 0.2, 0.8], 2), [1, 3])

    def test_topk_never_selects_padding(self):
        sc = [0.1, 0.2, 99.0, 99.0]
        sel = topk(sc, 2, valid=[True, True, False, False])
        self.assertEqual(sel, [0, 1])

    def test_topk_rejects_nan_inf(self):
        with self.assertRaises(ValueError):
            topk([0.1, float("nan")], 1)
        with self.assertRaises(ValueError):
            topk([0.1, float("inf")], 1)

    def test_topk_k_exceeds_valid(self):
        with self.assertRaises(ValueError):
            topk([1.0, 2.0, 3.0], 3, valid=[True, True, False])

    def test_bottom_k(self):
        self.assertEqual(bottom_k([0.1, 0.9, 0.2, 0.8], 2), [0, 2])

    def test_contiguous_same_scorer(self):
        sc = [0.9, 0.0, 0.0, 0.5, 0.5]
        self.assertEqual(topk(sc, 2), [0, 3])
        self.assertFalse(is_contiguous(topk(sc, 2)))
        self.assertEqual(contiguous_best(sc, 2), [3, 4])
        self.assertTrue(is_contiguous(contiguous_best(sc, 2)))

    def test_contiguous_tie_earliest(self):
        self.assertEqual(contiguous_best([1, 1, 1, 1], 2), [0, 1])

    def test_k1_is_always_contiguous(self):
        sc = [0.1, 0.7, 0.3]
        self.assertEqual(topk(sc, 1), contiguous_best(sc, 1))

    def test_uniform(self):
        self.assertEqual(uniform_k(4, 2), [1, 3])
        self.assertEqual(uniform_k(3, 2), [0, 2])
        self.assertEqual(uniform_k(5, 5), [0, 1, 2, 3, 4])
        self.assertEqual(uniform_k(7, 1), [3])


class AccountingTests(unittest.TestCase):
    def test_bounds_contain_selection(self):
        L = 3 * W + W // 4
        ch = make_chunks(L, W, W)  # lens W,W,W,W/4
        k = 2
        lo, hi = valid_budget_bounds(ch, k)
        self.assertEqual((lo, hi), (W // 4 + W, 2 * W))
        for sel in ([0, 1], [0, 3], [2, 3]):
            v = duration_accounting(ch, sel, W)["valid_samples"]
            self.assertTrue(lo <= v <= hi)

    def test_same_k_not_same_duration(self):
        ch = make_chunks(2 * W + W // 4, W, W)
        a = duration_accounting(ch, [0, 1], W)
        b = duration_accounting(ch, [0, 2], W)
        self.assertEqual(a["items"], b["items"])
        self.assertEqual(a["padded_samples"], b["padded_samples"])
        self.assertNotEqual(a["valid_samples"], b["valid_samples"])

    def test_overlap_union_vs_total(self):
        h = W // 2
        ch = make_chunks(2 * W, W, h)
        acc = duration_accounting(ch, [0, 1], W)
        self.assertEqual(acc["valid_samples"], 2 * W)
        self.assertEqual(acc["unique_samples"], W + h)

    def test_old_unpadded_formula_is_only_a_bound(self):
        # Legacy simulation: min(K*w, L). Actual selection may be far below it.
        L = 2 * W + W // 10
        ch = make_chunks(L, W, W)
        k = 1
        legacy = min(k * W, L)
        lo, hi = valid_budget_bounds(ch, k)
        self.assertEqual(legacy, hi)
        self.assertLess(lo, legacy)


if __name__ == "__main__":
    unittest.main(verbosity=2)
