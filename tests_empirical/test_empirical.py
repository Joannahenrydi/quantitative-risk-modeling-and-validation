import json
from pathlib import Path
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.stats import t

from empirical_study import calibrated_var, metrics, null_reference
from risklab.empirical_models import MODELS, forecast, student_tail


class EmpiricalValidationTests(unittest.TestCase):
    def test_same_date_and_future_losses_cannot_change_current_forecast(self):
        config = json.loads(Path("config/empirical.json").read_text())
        config.update(min_history=40, max_history=80, garch_refit_sessions=5)
        losses = np.random.default_rng(42).standard_normal(85) * .01
        baseline, _ = forecast(losses, 50, config)
        changed = losses.copy()
        changed[55:] *= 2
        updated, _ = forecast(changed, 50, config)
        for model in MODELS:
            np.testing.assert_array_equal(baseline[model][:6], updated[model][:6])

    def test_student_es_matches_independent_tail_integration(self):
        confidence, degrees = .975, 7
        var, es = student_tail(confidence, degrees)
        scale = np.sqrt((degrees - 2) / degrees)
        expected, _ = quad(lambda value: value * scale * t.pdf(value, degrees),
                           var / scale, np.inf)
        self.assertAlmostEqual(es, expected / (1 - confidence))

    def test_monte_carlo_p_values_use_plus_one_and_assessable_runs(self):
        sample = np.r_[np.zeros(200), np.ones(50)]
        reference = null_reference(250, .99, 50, 42)
        result = calibrated_var(sample, np.zeros(250), .99, reference, .05)
        for test, statistics in reference.items():
            self.assertEqual(result[test]["mc_assessable"], len(statistics))
            self.assertGreaterEqual(result[test]["mc_p_value"], 1 / (len(statistics) + 1))

    def test_score_units_and_tail_orientation(self):
        losses = np.array([0, .01, .02, .03, .04])
        paths = np.tile([[.02, .03], [.03, .04]], (len(losses), 1, 1))
        base = metrics(losses, paths)
        scaled = metrics(100 * losses, 100 * paths)
        self.assertEqual(base["exceptions_99"], 1)
        self.assertAlmostEqual(scaled["quantile_loss_975"], 100 * base["quantile_loss_975"])
        self.assertAlmostEqual(scaled["fz0_975"] - base["fz0_975"], np.log(100))
