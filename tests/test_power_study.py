import unittest
from unittest.mock import patch

import numpy as np

from power_study import hit_batch, study, wilson_interval


class PowerStudyTests(unittest.TestCase):
    def test_clustered_process_starts_stationary(self):
        hits = hit_batch(np.random.default_rng(31), 100_000, 2, .01, .25)
        self.assertAlmostEqual(hits[:, 0].mean(), .01, delta=.0015)
        self.assertAlmostEqual(hits[:, 1].mean(), .01, delta=.0015)
        self.assertAlmostEqual(hits[hits[:, 0], 1].mean(), .25, delta=.04)

    def test_study_reproducible_and_rejections_use_all_runs(self):
        with patch("power_study.SAMPLE_LENGTHS", (25,)):
            rows = list(study(40, seed=27))
            self.assertEqual(rows, list(study(40, seed=27)))
        self.assertEqual(len(rows), 9)
        for row in rows:
            self.assertEqual(row["rejection_rate"], row["rejections"] / 40)
            available = 40 - row["not_assessable"]
            if available:
                self.assertEqual(row["rejection_rate_among_assessable"],
                                 row["rejections"] / available)
            else:
                self.assertIsNone(row["rejection_rate_among_assessable"])

    def test_wilson_bounds_for_extreme_counts(self):
        self.assertEqual(wilson_interval(0, 50)[0], 0)
        self.assertEqual(wilson_interval(50, 50)[1], 1)
