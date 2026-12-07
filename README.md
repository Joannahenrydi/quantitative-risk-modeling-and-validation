# Quantitative Risk Modeling and Validation

## Executive Summary

A reproducible synthetic benchmark covers market risk measurement, stress testing and VaR backtesting.

## Key Findings

- On the synthetic Gaussian portfolio, **100,000 Monte Carlo draws** gave 97.5% VaR and ES of **16,854.75** and **20,115.62**, versus analytical values of **16,814.62** and **20,056.11**.
- Rolling 99% VaR recorded **13 exceptions in 1,250 synthetic observations (1.04%)**. Formal coverage and independence tests and empirical validation remain pending.

## Research Figure

![Top: realized synthetic losses, 99% VaR forecasts and exception timing. Bottom: the severity of the 13 exceedances. The 1.04% exception rate is descriptive and formal coverage and independence tests remain pending.](figures/research.svg)

Top: realized synthetic losses, 99% VaR forecasts and exception timing. Bottom: the severity of the 13 exceedances. The 1.04% exception rate is descriptive and formal coverage and independence tests remain pending.

Regenerate from the repository root with `python -m pip install matplotlib==3.11.2 numpy==2.5.3` and `python plot_research.py`.

## Research Question

How do empirical and simulated tail-risk estimates compare with a Gaussian reference, and how often does rolling VaR breach?

## Mathematical Framework

VaR is the inverse empirical loss CDF. ES averages the worst tail probability with fractional cutoff weights.

## Data & Assumptions

Synthetic fixed exposures and factor shocks. The backtest sample includes a temporary volatility shock.

## Model Architecture

Tail estimators and attribution operate on losses from linear exposures. Separate validation code handles simulation, stress and exceptions.

## Experimental Design

Compare 100,000 Monte Carlo draws with the Gaussian reference, apply deterministic shocks and backtest using prior 250-observation windows.

## Results

Rolling 99% VaR recorded 13 exceptions in 1,250 synthetic observations (1.04%).

## Validation

Tests cover tail weighting, attribution reconciliation, the Gaussian reference and forecast timing.

## Failure Analysis

An exception rate near 1% provides a descriptive check. Kupiec, Christoffersen and ES tests remain pending.

## Reproducibility

See [Reproduce](#reproduce) and the [recorded results](results/synthetic.json).

## Limitations

Static linear exposures and synthetic inputs. See [Basel III implementation gaps](docs/basel-iii-market-risk.md).

## Research Status

**Synthetic baseline verified.** Formal statistical and empirical validation pending.

## Detailed Research Notes

A reproducible market-risk research project covering historical Value at Risk
(VaR), Expected Shortfall (ES), Gaussian Monte Carlo, deterministic stress
scenarios, rolling VaR backtesting, and Basel III market-risk research.

### Methods and provenance

- Positive numbers represent losses. Historical VaR uses the inverse empirical
  CDF. ES integrates the worst tail probability, with fractional weighting at
  the cutoff and equal treatment of tied losses.
- Portfolio ES attribution adapts the common portfolio-tail method in
  [Multi-Strategy Portfolio v1](https://github.com/Joannahenrydi/multi-strategy-portfolio-v1/blob/0dd46f0/scripts/evaluate_multi_strategy_v1.py).
  The adaptation uses NumPy and integrates the exact empirical tail mass.
- The Monte Carlo experiment benchmarks Gaussian factor shocks against a
  closed-form normal-loss model for a static linear portfolio.
- Stress losses apply prescribed factor shocks to fixed exposures. Each
  one-day backtest forecast uses only the preceding 250 observations. An
  exception occurs when the realized loss strictly exceeds the forecast.
- The [Basel III research note](docs/basel-iii-market-risk.md) maps these
  concepts to the Basel market-risk framework and lists implementation gaps.

### Reproduce

Recorded with Python 3.13.3 and NumPy 2.5.3.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python experiment.py
```

### Synthetic baseline

The fixed-seed experiment uses a synthetic portfolio and shocks. See the
[complete output](results/synthetic.json).

| Measure | Result |
| --- | ---: |
| 97.5% Gaussian reference VaR / ES | 16,814.62 / 20,056.11 |
| 97.5% Monte Carlo VaR / ES, 100,000 draws | 16,854.75 / 20,115.62 |
| Joint selloff / equal selloff scenario losses | 96,000 / 80,000 |
| Rolling 99% VaR exceptions | 13 / 1,250 (1.04%) |

The baseline assumes linear exposures. The simulation uses a fixed Gaussian
covariance, while the separate backtesting sample includes a temporary
volatility shock. Exception counts and adjacent exceptions are descriptive
diagnostics. Formal coverage and independence tests, nonlinear revaluation and
empirical validation are outside this release.
