"""Emit deterministic synthetic market-risk benchmarks as JSON."""

import json

import numpy as np

from risklab.backtesting import var_backtest
from risklab.tail import component_tail, empirical_tail
from risklab.validation import (
    exception_summary, gaussian_losses, gaussian_reference, rolling_var, scenario_losses,
)


def synthetic_inputs():
    rng = np.random.default_rng(20261207)
    exposures = np.array([600_000, 400_000])
    mean = np.zeros(2)
    covariance = np.array([[.000144, .000024], [.000024, .000064]])
    losses = gaussian_losses(exposures, mean, covariance, 100_000, rng)
    observations = rng.multivariate_normal(mean, covariance, size=1500)
    scale = np.ones(len(observations))
    scale[750:850] = 2.5
    components = -observations * scale[:, None] * exposures
    return exposures, mean, covariance, losses, components


def run():
    exposures, mean, covariance, losses, components = synthetic_inputs()
    confidence = .975
    simulation = empirical_tail(losses, confidence)[:2]
    reference = gaussian_reference(exposures, mean, covariance, confidence)
    historical = components.sum(axis=1)
    window = 250
    forecasts = rolling_var(historical, window, .99)
    historical_var, historical_es, attributed = component_tail(components[:window], confidence)
    return {
        "data": "synthetic",
        "seed": 20261207,
        "confidence": confidence,
        "monte_carlo_paths": int(losses.size),
        "gaussian_var_es": reference,
        "monte_carlo_var_es": simulation,
        "historical_var_es_first_window": [historical_var, historical_es],
        "component_es_first_window": attributed.tolist(),
        "stress_losses": {
            "joint_selloff": float(scenario_losses(exposures, [-.12, -.06])),
            "equal_selloff": float(scenario_losses(exposures, [-.08, -.08])),
        },
        "rolling_99pct_var": exception_summary(historical[window:], forecasts, .99),
        "formal_var_backtest": var_backtest(historical[window:], forecasts, .99),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
