import unittest

import numpy as np

from experiment import run
from risklab.tail import component_tail, empirical_tail
from risklab.validation import exception_summary, rolling_var, scenario_losses


class MarketRiskTests(unittest.TestCase):
    def test_fractional_tail_and_ties(self):
        var, es, weights = empirical_tail([0, 1, 1, 3], .60)
        self.assertEqual(var, 1)
        self.assertAlmostEqual(es, 2.25)
        self.assertAlmostEqual(weights[1], weights[2])

    def test_constant_and_invalid_loss(self):
        self.assertEqual(empirical_tail([2, 2], .99)[:2], (2.0, 2.0))
        with self.assertRaises(ValueError):
            empirical_tail([np.nan], .99)

    def test_component_reconciliation(self):
        _, es, contributions = component_tail([[0, 1], [5, -1], [1, 2]], .5)
        self.assertAlmostEqual(es, contributions.sum())

    def test_no_lookahead_and_strict_exceptions(self):
        forecasts = rolling_var([1, 2, 20, 3], 2, .75)
        np.testing.assert_array_equal(forecasts, [2, 20])
        result = exception_summary([2, 21], forecasts, .75)
        self.assertEqual(result["exceptions"], 1)

    def test_stress_sign(self):
        self.assertEqual(scenario_losses([100, 200], [-.1, .05]), 0)

    def test_monte_carlo_against_normal_reference(self):
        result = run()
        for estimate, reference in zip(result["monte_carlo_var_es"], result["gaussian_var_es"]):
            self.assertLess(abs(estimate / reference - 1), .03)
