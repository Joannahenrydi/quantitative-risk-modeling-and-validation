"""Likelihood-ratio tests for one-period VaR exceedances."""

from math import erfc, exp, log, log1p, sqrt

import numpy as np

from .validation import exceedances


def _bernoulli_log_likelihood(misses, hits, probability):
    """Zero-count terms contribute zero, including at a boundary MLE."""
    return ((misses * log1p(-probability) if misses else 0.0)
            + (hits * log(probability) if hits else 0.0))


def _fitted_log_likelihood(misses, hits):
    return _bernoulli_log_likelihood(misses, hits, hits / (misses + hits))


def _test(statistic, degrees, alpha):
    if statistic is None:
        return dict(lr=None, df=degrees, p_value=None, decision="not_assessable")
    statistic = max(0.0, statistic)
    p_value = erfc(sqrt(statistic / 2)) if degrees == 1 else exp(-statistic / 2)
    return dict(lr=statistic, df=degrees, p_value=p_value,
                decision="reject" if p_value < alpha else "fail_to_reject")


def var_backtest(realized, forecasts, confidence, *, alpha=.05):
    """Test aligned signed losses against ex-ante VaR in chronological order.

    Kupiec uses every hit. The Markov likelihoods for independence and joint
    conditional coverage all condition on the first hit. Missing observations
    are rejected so row adjacency is never silently changed.
    """
    if not 0 < alpha < 1:
        raise ValueError("Significance level must lie strictly between zero and one")
    hits = exceedances(realized, forecasts, confidence)
    probability = 1 - confidence
    observations = len(hits)
    failures = int(hits.sum())
    nonfailures = observations - failures
    uc = 2 * (_fitted_log_likelihood(nonfailures, failures)
              - _bernoulli_log_likelihood(nonfailures, failures, probability))

    codes = 2 * hits[:-1].astype(np.int8) + hits[1:]
    n00, n01, n10, n11 = map(int, np.bincount(codes, minlength=4))
    independence = conditional = None
    if n00 + n01 and n10 + n11:
        markov = (_fitted_log_likelihood(n00, n01)
                  + _fitted_log_likelihood(n10, n11))
        misses, successes = n00 + n10, n01 + n11
        independence = 2 * (markov - _fitted_log_likelihood(misses, successes))
        conditional = 2 * (markov - _bernoulli_log_likelihood(misses, successes, probability))

    return {
        "confidence": confidence,
        "significance": alpha,
        "observations": observations,
        "exceptions": failures,
        "expected_exceptions": observations * probability,
        "transition_counts": {"n00": n00, "n01": n01, "n10": n10, "n11": n11},
        "kupiec_unconditional_coverage": _test(uc, 1, alpha),
        "christoffersen_independence": _test(independence, 1, alpha),
        "christoffersen_conditional_coverage": _test(conditional, 2, alpha),
    }
