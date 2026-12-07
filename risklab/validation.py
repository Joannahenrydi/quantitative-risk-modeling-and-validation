"""Single-period linear risk simulation, stress testing and VaR validation."""

from statistics import NormalDist

import numpy as np

from .tail import empirical_tail


def scenario_losses(exposures, shocks):
    return -np.asarray(shocks, dtype=float) @ np.asarray(exposures, dtype=float)


def gaussian_losses(exposures, mean, covariance, paths, rng):
    shocks = rng.multivariate_normal(mean, covariance, size=paths, check_valid="raise")
    return scenario_losses(exposures, shocks)


def gaussian_reference(exposures, mean, covariance, confidence):
    z = NormalDist().inv_cdf(confidence)
    location = -np.dot(exposures, mean)
    scale = np.sqrt(exposures @ covariance @ exposures)
    return (float(location + scale * z),
            float(location + scale * NormalDist().pdf(z) / (1 - confidence)))


def rolling_var_es(losses, window, confidence):
    """Return aligned one-step VaR and ES forecasts using only prior losses."""
    losses = np.asarray(losses, dtype=float)
    if losses.ndim != 1 or not np.isfinite(losses).all():
        raise ValueError("Require a one-dimensional finite loss history")
    if not isinstance(window, (int, np.integer)) or not 1 <= window < len(losses):
        raise ValueError("Window must be a positive integer shorter than the sample")
    estimates = np.array([empirical_tail(losses[t-window:t], confidence)[:2]
                          for t in range(window, len(losses))])
    return estimates[:, 0], estimates[:, 1]


def rolling_var(losses, window, confidence):
    return rolling_var_es(losses, window, confidence)[0]


def exceedances(realized, forecasts, confidence):
    realized = np.asarray(realized, dtype=float)
    forecasts = np.asarray(forecasts, dtype=float)
    if (realized.ndim != 1 or realized.size == 0 or realized.shape != forecasts.shape
            or not np.isfinite(realized).all() or not np.isfinite(forecasts).all()
            or not 0 < confidence < 1):
        raise ValueError("Require aligned finite vectors and a valid confidence level")
    return realized > forecasts


def exception_summary(realized, forecasts, confidence):
    breaches = exceedances(realized, forecasts, confidence)
    return {
        "observations": int(breaches.size),
        "exceptions": int(breaches.sum()),
        "exception_rate": float(breaches.mean()),
        "nominal_rate": 1 - confidence,
        "adjacent_exceptions": int(np.count_nonzero(breaches[1:] & breaches[:-1])),
    }
