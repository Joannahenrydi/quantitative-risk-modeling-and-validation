"""Unconditional VaR–ES moment tests for one-period loss forecasts."""

from math import erfc, exp, sqrt

import numpy as np

from .validation import exceedances


def _long_run_covariance(moments, lags):
    centered = moments - moments.mean(axis=0)
    observations = len(centered)
    covariance = centered.T @ centered / observations
    for lag in range(1, lags + 1):
        cross = centered[lag:].T @ centered[:-lag] / observations
        covariance += (1 - lag / (lags + 1)) * (cross + cross.T)
    return covariance


def es_backtest(realized, var, es, confidence, *, lags=10, alpha=.05):
    """Test mean VaR–ES calibration and report a directional severity diagnostic.

    Positive losses and strict VaR exceedances are assumed. The joint
    statistic uses a Bartlett HAC covariance. The ES moment alone is not
    an ES-only test: interpretation depends on the accompanying VaR.
    """
    hits = exceedances(realized, var, confidence)
    var = np.asarray(var, dtype=float)
    es = np.asarray(es, dtype=float)
    observations = len(hits)
    if es.shape != var.shape or not np.isfinite(es).all() or np.any(es < var):
        raise ValueError("Require aligned finite ES forecasts at least as large as VaR")
    if not isinstance(lags, int) or not 0 <= lags < observations or not 0 < alpha < 1:
        raise ValueError("Require lags in [0, observations) and significance in (0, 1)")

    tail_probability = 1 - confidence
    overshoot = np.maximum(np.asarray(realized, dtype=float) - var, 0)
    moments = np.column_stack((hits - tail_probability,
                               overshoot / tail_probability - (es - var)))
    mean_hit, mean_gap = moments.mean(axis=0)
    covariance = _long_run_covariance(moments, lags)
    hit_count = int(hits.sum())
    joint = dict(statistic=None, df=2, p_value=None, decision="not_assessable")
    severity = dict(z=None, hac_standard_error=None, underprediction_p_value=None,
                    two_sided_p_value=None, underprediction_decision="not_assessable")
    if 0 < hit_count < observations and covariance[1, 1] > 0:
        se = sqrt(covariance[1, 1] / observations)
        z = float(mean_gap / se)
        upper = .5 * erfc(z / sqrt(2))
        severity = dict(z=z, hac_standard_error=se, underprediction_p_value=upper,
                        two_sided_p_value=erfc(abs(z) / sqrt(2)),
                        underprediction_decision="reject" if upper < alpha else "fail_to_reject")
        if covariance[0, 0] > 0:
            scales = np.sqrt(np.diag(covariance))
            correlation = covariance / np.outer(scales, scales)
            # Test identification after standardizing both moment units.
            if np.linalg.eigvalsh(correlation)[0] > 1e-12:
                standardized = np.array([mean_hit, mean_gap]) / scales
                statistic = float(observations * standardized @ np.linalg.solve(
                    correlation, standardized))
                p_value = exp(-statistic / 2)
                joint = dict(statistic=statistic, df=2, p_value=p_value,
                             decision="reject" if p_value < alpha else "fail_to_reject")

    return dict(observations=observations, confidence=confidence, significance=alpha,
                hac_lags=lags, exceptions=hit_count, expected_exceptions=observations * tail_probability,
                mean_var_hit_residual=float(mean_hit), mean_es_gap=float(mean_gap),
                joint_var_es=joint, es_gap_diagnostic=severity)
