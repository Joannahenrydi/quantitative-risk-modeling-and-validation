import math
import unittest

import numpy as np

from advanced_study import run
from risklab.frtb import liquidity_adjusted_es, stress_scaled_es
from risklab.nonlinear import StraddleBook


class AdvancedRiskTests(unittest.TestCase):
    book = StraddleBook(100, 100, .25, .03, 60 / 252, 30, -100)

    def test_analytic_greeks_agree_with_bumped_value(self):
        book = self.book
        s, v, t = book.spot, book.volatility, book.maturity
        d, dv = .01, .00001
        up = book.value(s + d, v, t)
        down = book.value(s - d, v, t)
        metrics = book.greeks(t)
        self.assertAlmostEqual(metrics["delta"], (up - down) / (2 * d), places=5)
        self.assertAlmostEqual(metrics["gamma"], (up - 2 * book.value(s, v, t) + down) / d**2,
                               places=5)
        self.assertAlmostEqual(metrics["vega_per_unit"],
                               (book.value(s, v + dv, t) - book.value(s, v - dv, t)) / (2 * dv),
                               places=5)

    def test_zero_shock_uses_same_carry_for_all_methods(self):
        for amount in self.book.losses(0, 0).values():
            self.assertEqual(amount, 0)
        rolled = self.book.losses(0, 0, elapsed=1 / 252)
        np.testing.assert_allclose(list(rolled.values()), rolled["full"])
        self.assertLess(rolled["full"], 0)

    def test_linear_stock_book_reprices_exactly(self):
        book = StraddleBook(100, 100, .25, .03, .2, 30, 0)
        losses = book.losses(np.log([.85, 1.15]), 0, elapsed=1 / 252)
        for method in losses.values():
            np.testing.assert_allclose(method, [450, -450])

    def test_liquidity_horizon_weights_and_stress_floor(self):
        self.assertAlmostEqual(liquidity_adjusted_es(100, {20: 40, 40: 30, 60: 20, 120: 10}),
                               math.sqrt(100**2 + 40**2 + 2*30**2 + 2*20**2 + 6*10**2))
        self.assertEqual(stress_scaled_es(80, 100, 150)["stress_scaled_es"], 150)
        self.assertEqual(stress_scaled_es(200, 100, 150)["stress_scaled_es"], 300)
        with self.assertRaises(ValueError):
            stress_scaled_es(100, 0, 150)
        with self.assertRaises(ValueError):
            liquidity_adjusted_es(100, {20: 80})

    def test_synthetic_benchmark_exposes_curvature_and_stress_error(self):
        result = run()
        daily = result["nonlinear_one_day"]
        self.assertLess(daily["delta_vega"]["es_975"], daily["full"]["es_975"])
        self.assertLess(daily["delta_gamma_vega"]["rmse_vs_full"], daily["delta_vega"]["rmse_vs_full"])
        stress = result["prescribed_stress"]["selloff_vol_up"]["losses"]
        self.assertGreater(stress["delta_gamma_vega"], stress["full"])
