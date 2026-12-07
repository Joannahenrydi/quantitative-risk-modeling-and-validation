import math
import unittest

import numpy as np

from experiment import run
from risklab.backtesting import var_backtest


class FormalVaRTests(unittest.TestCase):
    def test_small_sample_matches_direct_likelihoods(self):
        hits = [1, 0, 0, 1, 1, 0, 0, 0]
        result = var_backtest(hits, np.zeros(len(hits)), .75)
        self.assertEqual(result["transition_counts"], dict(n00=3, n01=1, n10=2, n11=1))
        markov = .75**3 * .25 * (2 / 3)**2 * (1 / 3)
        iid_transition = (5 / 7)**5 * (2 / 7)**2
        nominal_transition = .75**5 * .25**2
        uc = 2 * math.log(((5 / 8)**5 * (3 / 8)**3) / (.75**5 * .25**3))
        self.assertAlmostEqual(result["kupiec_unconditional_coverage"]["lr"], uc)
        self.assertAlmostEqual(result["christoffersen_independence"]["lr"],
                               2 * math.log(markov / iid_transition))
        joint = result["christoffersen_conditional_coverage"]
        self.assertAlmostEqual(joint["lr"], 2 * math.log(markov / nominal_transition))
        self.assertAlmostEqual(joint["p_value"], nominal_transition / markov)

    def test_correct_rate_but_clustered_exceptions(self):
        result = var_backtest([0] * 90 + [1] * 10, np.zeros(100), .90)
        self.assertEqual(result["kupiec_unconditional_coverage"]["decision"], "fail_to_reject")
        self.assertEqual(result["christoffersen_independence"]["decision"], "reject")
        self.assertEqual(result["christoffersen_conditional_coverage"]["decision"], "reject")

    def test_degenerate_histories_and_ties(self):
        for losses in ([0] * 50, [1] * 50, [1]):
            result = var_backtest(losses, np.zeros(len(losses)), .99)
            self.assertEqual(result["exceptions"], sum(losses))
            self.assertTrue(math.isfinite(result["kupiec_unconditional_coverage"]["lr"]))
            self.assertIsNone(result["christoffersen_independence"]["p_value"])
            self.assertEqual(result["christoffersen_conditional_coverage"]["decision"],
                             "not_assessable")

    def test_invalid_alignment_and_missing_values(self):
        for losses, forecasts in (([1, 2], [1]), ([1, np.nan], [0, 0]), ([], [])):
            with self.assertRaises(ValueError):
                var_backtest(losses, forecasts, .99)
        with self.assertRaises(ValueError):
            var_backtest([1], [1], .99, alpha=0)

    def test_reproducible_synthetic_integration(self):
        report = run()["formal_var_backtest"]
        self.assertEqual(report["observations"], 1250)
        self.assertEqual(report["exceptions"], 13)
        self.assertEqual(sum(report["transition_counts"].values()), 1249)
        self.assertEqual(report["transition_counts"]["n11"], 0)
