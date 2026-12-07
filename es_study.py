"""Backtest rolling ES and benchmark the test on known Gaussian forecasts."""

import json

import numpy as np

from experiment import synthetic_inputs
from risklab.es_backtesting import es_backtest
from risklab.validation import gaussian_reference, rolling_var_es


def run():
    exposures, mean, covariance, _, components = synthetic_inputs()
    historical = components.sum(axis=1)
    window = 250
    lags = (0, 10, 25, 50)
    results = {}
    for confidence in (.975, .99):
        var, es = rolling_var_es(historical, window, confidence)
        results[str(confidence)] = {
            "mean_var": float(var.mean()), "mean_es": float(es.mean()),
            "tests_by_hac_lags": {str(lag): es_backtest(historical[window:], var, es,
                                                      confidence, lags=lag) for lag in lags},
        }

    # The Gaussian DGP and its synthetic volatility shock are known here.
    confidence = .975
    var, es = gaussian_reference(exposures, mean, covariance, confidence)
    scale = np.ones(len(historical))
    scale[750:850] = 2.5
    oracle_var = var * scale[window:]
    oracle_es = es * scale[window:]
    underforecast = oracle_var + .5 * (oracle_es - oracle_var)
    controls = {name: es_backtest(historical[window:], oracle_var, forecasts,
                                  confidence, lags=10)
                for name, forecasts in (("gaussian_oracle", oracle_es),
                                        ("same_var_half_es_gap", underforecast))}
    return dict(data="synthetic", seed=20261207, window=window, primary_confidence=.975,
                primary_hac_lags=10, rolling_historical=results, known_dgp_controls=controls)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
