"""Reproduce the Phase 5 nonlinear option and FRTB-style synthetic lab."""

from dataclasses import asdict
import json

import numpy as np

from risklab.frtb import LIQUIDITY_HORIZONS, liquidity_adjusted_es, stress_scaled_es
from risklab.nonlinear import StraddleBook
from risklab.tail import empirical_tail


SEED = 20261207
PATHS = 100_000
DAYS_IN_YEAR = 252
CONFIDENCE = .975


def log_shocks(normals, days, spot_scale, vol_scale, correlation):
    paired = correlation * normals[:, 0] + np.sqrt(1 - correlation**2) * normals[:, 1]
    horizon = np.sqrt(days / DAYS_IN_YEAR)
    return horizon * spot_scale * normals[:, 0], horizon * vol_scale * paired


def risk_metrics(losses):
    reference = losses["full"]
    _, _, weights = empirical_tail(reference, CONFIDENCE)
    output = {}
    for method, values in losses.items():
        var, es, _ = empirical_tail(values, CONFIDENCE)
        error = values - reference
        output[method] = dict(var_975=var, es_975=es,
                              rmse_vs_full=float(np.sqrt(np.mean(error**2))),
                              mean_error_in_full_tail=float(weights @ error))
    return output


def liquidity_es(book, spot, vol, active):
    shocks = {"spot": (spot, 10), "vol": (vol, 20)}
    es_by_horizon = {}
    for horizon in LIQUIDITY_HORIZONS:
        masked = [shock if key in active and liquidity >= horizon else 0
                  for key, (shock, liquidity) in shocks.items()]
        loss = np.broadcast_to(book.losses(*masked)["full"], np.shape(spot))
        es_by_horizon[horizon] = empirical_tail(loss, CONFIDENCE)[1]
    base = es_by_horizon.pop(10)
    return dict(base_es=base, nested_subset_es=es_by_horizon,
                liquidity_adjusted_es=liquidity_adjusted_es(base, es_by_horizon))


def run():
    book = StraddleBook(spot=100, strike=100, volatility=.25, rate=.03,
                        maturity=60 / DAYS_IN_YEAR, shares=30, straddles=-100)
    normals = np.random.default_rng(SEED).standard_normal((PATHS, 2))
    current = dict(spot_scale=.25, vol_scale=.60, correlation=-.55)
    stressed = dict(spot_scale=.45, vol_scale=1.0, correlation=-.75)
    one_day = book.losses(*log_shocks(normals, 1, **current), elapsed=1 / DAYS_IN_YEAR)
    scenarios = {"selloff_vol_up": (-.15, .15), "rally_vol_up": (.15, .10),
                 "vol_only": (0, .15)}
    stress = {}
    for name, (spot_return, vol_shift) in scenarios.items():
        losses = book.losses(np.log1p(spot_return), np.log1p(vol_shift / book.volatility),
                             elapsed=1 / DAYS_IN_YEAR)
        stress[name] = dict(spot_return=spot_return, vol_shift=vol_shift,
                            losses={key: float(value) for key, value in losses.items()})

    current_shocks = log_shocks(normals, 10, **current)
    stressed_shocks = log_shocks(normals, 10, **stressed)
    fc = liquidity_es(book, *current_shocks, active=("spot", "vol"))
    rc = liquidity_es(book, *current_shocks, active=("spot",))
    rs = liquidity_es(book, *stressed_shocks, active=("spot",))
    full, reduced, stress_reduced = [entry["liquidity_adjusted_es"] for entry in (fc, rc, rs)]
    return {
        "data": "synthetic", "seed": SEED, "paths": PATHS, "confidence": CONFIDENCE,
        "book": asdict(book), "initial_greeks": book.greeks(book.maturity),
        "factor_assumptions": {"current": current, "stressed": stressed},
        "nonlinear_one_day": risk_metrics(one_day), "prescribed_stress": stress,
        "frtb_style_example": {
            "current_full": fc, "current_reduced": rc, "stressed_reduced": rs,
            "point_in_time_reduced_to_full_ratio": reduced / full,
            **stress_scaled_es(full, reduced, stress_reduced),
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
