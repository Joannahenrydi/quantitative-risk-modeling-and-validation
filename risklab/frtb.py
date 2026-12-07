"""Illustrative FRTB modelled-factor ES calculations from MAR33."""

import math


LIQUIDITY_HORIZONS = (10, 20, 40, 60, 120)


def liquidity_adjusted_es(base_es, nested_es):
    """Aggregate 10-day subset ES values keyed by the longer liquidity horizons."""
    if set(nested_es) != set(LIQUIDITY_HORIZONS[1:]):
        raise ValueError("Supply one nested-subset ES per longer liquidity horizon")
    amounts = (base_es, *nested_es.values())
    if any(not math.isfinite(value) or value < 0 for value in amounts):
        raise ValueError("Require finite nonnegative ES inputs")
    increments = zip(LIQUIDITY_HORIZONS[:-1], LIQUIDITY_HORIZONS[1:], strict=True)
    return math.sqrt(base_es**2 + sum(
        nested_es[end]**2 * (end - start) / 10 for start, end in increments))


def stress_scaled_es(full_current, reduced_current, reduced_stressed):
    """Apply the MAR33.6 floor to the full-to-reduced current ES multiplier."""
    amounts = (full_current, reduced_current, reduced_stressed)
    if any(not math.isfinite(value) or value < 0 for value in amounts) or reduced_current == 0:
        raise ValueError("Require nonnegative ES and strictly positive reduced current ES")
    multiplier = max(1.0, full_current / reduced_current)
    return {"multiplier": multiplier, "stress_scaled_es": reduced_stressed * multiplier}
