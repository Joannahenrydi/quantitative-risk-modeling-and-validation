import unittest

import numpy as np

from es_study import run
from risklab.es_backtesting import es_backtest
from risklab.validation import rolling_var, rolling_var_es


class ExpectedShortfallBacktests(unittest.TestCase):
    def test_rolling_pair_uses_only_prior_losses(self):
        losses = [1, 2, 4, 100]
        var, es = rolling_var_es(losses, 3, .5)
        np.testing.assert_allclose(var, [2])
        np.testing.assert_allclose(es, [(4 + .5 * 2) / 1.5])
        np.testing.assert_array_equal(var, rolling_var(losses, 3, .5))

    def test_lag_zero_wald_matches_direct_population_covariance(self):
        losses = np.array([0, 1, 5, 0, 3, 0, 1, 7])
        var = np.ones(len(losses))
        es = np.full(len(losses), 4.0)
        result = es_backtest(losses, var, es, .75, lags=0)
        moments = np.column_stack(((losses > 1) - .25, np.maximum(losses - 1, 0) / .25 - 3))
        average = moments.mean(axis=0)
        covariance = np.cov(moments.T, bias=True)
        expected = len(losses) * average @ np.linalg.solve(covariance, average)
        self.assertAlmostEqual(result["joint_var_es"]["statistic"], expected)
        self.assertEqual(result["exceptions"], 3)
        scaled = es_backtest(losses * 100, var * 100, es * 100, .75, lags=0)
        self.assertAlmostEqual(scaled["joint_var_es"]["p_value"], result["joint_var_es"]["p_value"])

    def test_zero_hits_and_rank_deficient_covariance(self):
        var = [1.0] * 8
        es = [2.0] * 8
        no_hits = es_backtest([0.0] * 8, var, es, .75, lags=0)
        self.assertEqual(no_hits["joint_var_es"]["decision"], "not_assessable")
        self.assertIsNone(no_hits["es_gap_diagnostic"]["z"])
        singular = es_backtest([0, 2] * 4, var, es, .75, lags=0)
        self.assertIsNone(singular["joint_var_es"]["statistic"])
        self.assertIsNotNone(singular["es_gap_diagnostic"]["z"])

    def test_invalid_es_and_lags(self):
        with self.assertRaises(ValueError):
            es_backtest([0, 2], [1, 1], [0, 2], .75, lags=0)
        with self.assertRaises(ValueError):
            es_backtest([0, 2], [1, 1], [2, 2], .75, lags=2)

    def test_gaussian_controls_compare_es_at_identical_var(self):
        report = run()["known_dgp_controls"]
        oracle, low_es = report["gaussian_oracle"], report["same_var_half_es_gap"]
        self.assertEqual(oracle["exceptions"], low_es["exceptions"])
        self.assertEqual(oracle["joint_var_es"]["decision"], "fail_to_reject")
        self.assertEqual(low_es["joint_var_es"]["decision"], "reject")
        self.assertLess(low_es["es_gap_diagnostic"]["underprediction_p_value"], .05)
        self.assertGreater(low_es["mean_es_gap"], oracle["mean_es_gap"])
