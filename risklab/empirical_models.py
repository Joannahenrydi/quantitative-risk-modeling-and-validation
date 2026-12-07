"""One-session-ahead marginal risk forecasts for a fixed-weight portfolio."""

import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import gammaln
from scipy.stats import norm, t as student_t

from .tail import empirical_tail


MODELS = ("historical", "gaussian", "ewma", "garch_t", "filtered_historical")


def student_tail(confidence, degrees):
    """Quantile and ES for a centered Student t with unit variance."""
    raw = student_t.ppf(confidence, degrees)
    scale = np.sqrt((degrees - 2) / degrees)
    es = ((degrees + raw**2) / (degrees - 1) * student_t.pdf(raw, degrees)
          / (1 - confidence))
    return np.array([scale * raw, scale * es])


def _garch_fit(history):
    squares = np.square(history * 100)
    initial = squares.mean()

    def likelihood(parameters):
        omega, persistence, share, degrees = parameters
        alpha, beta = persistence * share, persistence * (1 - share)
        h = lfilter([1], [1, -beta], np.r_[initial, omega + alpha * squares[:-1]])
        log_constant = (gammaln((degrees + 1) / 2) - gammaln(degrees / 2)
                        - .5 * np.log((degrees - 2) * np.pi))
        return float(np.sum(.5 * np.log(h)
                            + (degrees + 1) / 2 * np.log1p(squares / (h * (degrees - 2)))
                            - log_constant))

    bounds = ((1e-8, max(10., initial * 10)), (.001, .995), (.001, .999), (2.1, 100.))
    fits = [minimize(likelihood, start, method="L-BFGS-B", bounds=bounds)
            for start in ((max(initial * .04, 1e-8), .96, .08, 8.),
                          (max(initial * .12, 1e-8), .88, .16, 20.))]
    valid = [fit for fit in fits if fit.success and np.isfinite(fit.fun)]
    if not valid:
        raise RuntimeError("Both GARCH likelihood starts failed")
    omega, persistence, share, degrees = min(valid, key=lambda fit: fit.fun).x
    alpha, beta = persistence * share, persistence * (1 - share)
    # The last input is the first forecast variance after the fitting sample.
    h = lfilter([1], [1, -beta], np.r_[initial, omega + alpha * squares])[-1]
    return omega, alpha, beta, degrees, h, len(valid)


def forecast(losses, first, config):
    """Return ordered forecast arrays [date, confidence, (VaR, ES)] and fit logs."""
    levels = np.asarray(config["confidence_levels"])
    Gaussian = np.column_stack((norm.ppf(levels), norm.pdf(norm.ppf(levels)) / (1 - levels)))
    minimum, maximum = config["min_history"], config["max_history"]
    if first <= minimum or first >= len(losses):
        raise ValueError("Insufficient warm-up or evaluation observations")
    output = {model: [] for model in MODELS}
    fits = []
    decay = config["ewma_decay"]
    ewma = np.mean(np.square(losses[:minimum]))
    filtered = []

    for index in range(minimum, len(losses)):
        if index >= first:
            history = losses[max(0, index - maximum):index]
            normal = Gaussian * history.std(ddof=1) + history.mean()
            if (index - first) % config["garch_refit_sessions"] == 0:
                omega, alpha, beta, degrees, garch, converged = _garch_fit(history)
                t_factors = np.array([student_tail(level, degrees) for level in levels])
                fits.append(dict(index=index, history=len(history), omega=float(omega),
                                 alpha=float(alpha), beta=float(beta), degrees=float(degrees),
                                 converged_starts=converged))
            sigma = np.sqrt(ewma)
            residuals = filtered[-maximum:]
            predictions = (
                [empirical_tail(history, level)[:2] for level in levels],
                normal,
                Gaussian * sigma,
                t_factors * np.sqrt(garch) / 100,
                [np.multiply(empirical_tail(residuals, level)[:2], sigma) for level in levels],
            )
            for model, prediction in zip(MODELS, predictions, strict=True):
                output[model].append(prediction)
            garch = omega + alpha * (100 * losses[index])**2 + beta * garch
        filtered.append(losses[index] / np.sqrt(ewma))
        ewma = decay * ewma + (1 - decay) * losses[index]**2

    return {name: np.asarray(series) for name, series in output.items()}, fits
