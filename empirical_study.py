"""Run the frozen empirical market-risk comparison and write audit outputs."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from power_study import TESTS, hit_batch
from risklab.backtesting import var_backtest
from risklab.empirical_models import forecast
from risklab.es_backtesting import es_backtest


ROOT = Path(__file__).resolve().parent


def null_reference(n, confidence, draws, seed):
    rng = np.random.default_rng(seed)
    zero = np.zeros(n)
    values = {test: [] for test in TESTS}
    for start in range(0, draws, 256):
        p = 1 - confidence
        for hits in hit_batch(rng, min(256, draws - start), n, p, p):
            result = var_backtest(hits, zero, confidence)
            for test in TESTS:
                statistic = result[test]["lr"]
                if statistic is not None:
                    values[test].append(statistic)
    return {test: np.asarray(series) for test, series in values.items()}


def calibrated_var(losses, var, confidence, reference, alpha):
    result = var_backtest(losses, var, confidence, alpha=alpha)
    for test, series in reference.items():
        statistic = result[test]["lr"]
        p_value = None
        if statistic is not None and len(series):
            count = np.count_nonzero((series > statistic)
                                     | np.isclose(series, statistic, rtol=1e-10, atol=1e-12))
            p_value = (int(count) + 1) / (len(series) + 1)
        result[test]["mc_p_value"] = p_value
        result[test]["mc_assessable"] = len(series)
    return result


def metrics(losses, paths):
    var97, es97 = paths[:, 0, :].T
    var99 = paths[:, 1, 0]
    if np.any(es97 <= 0):
        raise ValueError("The chosen FZ0 loss requires strictly positive ES")
    worst = int(losses.argmax())
    excess = losses - var97
    fz0 = np.maximum(excess, 0) / (.025 * es97) + var97 / es97 + np.log(es97) - 1
    return dict(
        observations=len(losses),
        quantile_loss_975=float(np.mean(excess * (.975 - (excess < 0)))),
        quantile_loss_99=float(np.mean((losses - var99) * (.99 - (losses < var99)))),
        fz0_975=float(fz0.mean()),
        mean_var_975=float(var97.mean()), mean_var_99=float(var99.mean()),
        mean_es_975=float(es97.mean()),
        mean_abs_daily_var_99_move=float(np.abs(np.diff(var99)).mean()),
        exceptions_975=int(np.sum(losses > var97)), exceptions_99=int(np.sum(losses > var99)),
        max_loss_minus_var_99=float(np.max(losses - var99)),
        worst_realized_loss=float(losses[worst]), var_99_on_worst_day=float(var99[worst]),
        var_99_change_first_five_sessions=float(var99[4] - var99[0]),
    )


def run(config, prices, audit):
    weights = pd.Series(config["weights"])
    if (not prices.index.is_monotonic_increasing or prices.index.has_duplicates
            or not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any()):
        raise ValueError("Expected sorted, unique sessions with finite positive prices")
    losses = -(prices.loc[:, weights.index].pct_change().iloc[1:] @ weights)
    first = int(losses.index.searchsorted(config["evaluation_start"]))
    dates = losses.index[first:]
    if str(dates[-1].date()) != config["evaluation_end"]:
        raise ValueError("Price end date differs from frozen protocol")
    forecasts, fits = forecast(losses.to_numpy(), first, config)
    realized = losses.to_numpy()[first:]
    refs = {confidence: null_reference(len(realized), confidence, config["null_simulations"],
                                       np.random.SeedSequence([config["seed"], index]))
            for index, confidence in enumerate(config["confidence_levels"])}
    models = {}
    for name, paths in forecasts.items():
        if not np.isfinite(paths).all() or np.any(paths[:, :, 1] < paths[:, :, 0]):
            raise ValueError(f"Invalid forecasts for {name}")
        periods = {}
        for label, (start, end) in config["crises"].items():
            mask = (dates >= start) & (dates <= end)
            subset = realized[mask]
            summary = metrics(subset, paths[mask])
            periods[label] = dict(worst_day=str(dates[mask][subset.argmax()].date()), **summary)
        models[name] = {
            "overall": metrics(realized, paths),
            "var_backtests": {
                str(confidence): calibrated_var(realized, paths[:, index, 0], confidence,
                                                refs[confidence], config["significance"])
                for index, confidence in enumerate(config["confidence_levels"])
            },
            "joint_es_backtest": es_backtest(realized, *paths[:, 0, :].T, .975,
                                           lags=config["es_hac_lags"], alpha=config["significance"]),
            "crises": periods,
        }
    panel = pd.DataFrame({"realized_loss": realized}, index=dates)
    for name, paths in forecasts.items():
        panel[[name + suffix for suffix in ("_var_975", "_es_975", "_var_99")]] = paths[:, (0, 0, 1), (0, 1, 0)]
    for fit in fits:
        fit["forecast_date"] = str(losses.index[fit["index"]].date())
    return dict(data=audit, forecast_first=str(dates[0].date()), forecast_last=str(dates[-1].date()),
                observations=len(realized), warmup_observations=first,
                garch_fits=fits, models=models), panel


def main():
    config = json.loads((ROOT / "config/empirical.json").read_text())
    path = ROOT / "data/empirical_prices.csv"
    audit = json.loads((ROOT / "data/download_audit.json").read_text())
    if hashlib.sha256(path.read_bytes()).hexdigest() != audit["input_sha256"]:
        raise ValueError("Price snapshot differs from its audit hash")
    prices = pd.read_csv(path, index_col="session", parse_dates=["session"])
    results, panel = run(config, prices, audit)
    (ROOT / "results/empirical_summary.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n")
    panel.to_csv(ROOT / "data/empirical_forecasts.csv", index_label="session", float_format="%.12g")


if __name__ == "__main__":
    main()
