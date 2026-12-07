# Quantitative Risk Modeling and Validation

## Executive Summary

Reproducible synthetic benchmarks and a five-model historical study cover market risk measurement, stress testing and VaR–ES backtesting.

## Five-Phase Research Status

All five phases are complete within the published research scope.

| Phase | Completion evidence |
| --- | --- |
| 1 · Mathematical & numerical validation | Analytical Gaussian benchmark, Monte Carlo VaR/ES, stress scenarios and component ES attribution. [Synthetic output](results/synthetic.json) |
| 2 · Statistical validation | Kupiec unconditional coverage and Christoffersen independence and conditional coverage tests. [VaR report](docs/var-backtesting.md) |
| 3 · Finite-sample size & power | 180,000 simulated sequences under IID and clustered processes. [Power study](docs/var-power-study.md) |
| 4 · Empirical model validation | Five models and 4,762 historical out-of-sample forecasts on six public ETFs. [Empirical report](docs/empirical-results.md) |
| 5 · Advanced risk validation | Joint VaR–ES backtests, nonlinear option stress and full revaluation, and an executable FRTB-style ES illustration. [Advanced risk report](docs/advanced-risk.md) |

The release audit passed 28 tests and reproduced all five recorded output files byte for byte, using the original local empirical price snapshot.

## Key Findings

- On the synthetic Gaussian portfolio, **100,000 Monte Carlo draws** gave 97.5% VaR and ES of **16,854.75** and **20,115.62**, versus analytical values of **16,814.62** and **20,056.11**.
- Rolling 99% VaR recorded **13 exceptions in 1,250 synthetic observations (1.04%)**. At 5% significance, Kupiec and both Christoffersen tests failed to reject their null hypotheses. See [formal VaR backtesting](docs/var-backtesting.md).

## Research Figure

![Top: realized synthetic losses, 99% VaR forecasts and exception timing. Bottom: the severity of the 13 exceedances. The formal tests and sparse-transition caveats are documented below.](figures/research.svg)

Top: realized synthetic losses, 99% VaR forecasts and exception timing. Bottom: the severity of the 13 exceedances. The formal tests and sparse-transition caveats are documented below.

Regenerate from the repository root with `python -m pip install matplotlib==3.11.2 numpy==2.5.3` and `python plot_research.py`.

## Finite-Sample Calibration and Power

![Actual rejection rates of the VaR LR tests under three processes and three sequence lengths](figures/var_power_study.svg)

Across 180,000 simulated sequences, the nominal 5% tests showed materially different actual rejection rates in sparse samples. At 250 observations under calibrated IID hits, Kupiec rejected **9.35%**, while Christoffersen independence rejected **1.32%** and was unassessable in **7.95%**. At 1,250 observations the independence test detected the specified clustered alternative in **81.35%** of runs. [Study design, results and reproduction](docs/var-power-study.md)

## Expected Shortfall Backtesting

The 97.5% rolling VaR–ES joint calibration test gave **p = 0.7287** on 1,250 synthetic losses. In a known-Gaussian control, holding VaR fixed while halving the ES–VaR spread left all 27 VaR hits unchanged but triggered rejection by the joint test (**p = 0.0005**). [Methods, results and reproduction](docs/es-backtesting.md)

## Advanced Risk Validation

In the synthetic option book, full-revaluation 97.5% ES was **168.68** versus **134.72** under Delta–Vega and **170.71** under Delta–Gamma–Vega. Under a joint selloff and volatility shock, the quadratic approximation overstated the full-revaluation loss. The FRTB research lab demonstrates liquidity-horizon aggregation and stressed scaling on the same book. [Advanced risk study](docs/advanced-risk.md) · [FRTB research](docs/basel-iii-market-risk.md)

## Empirical Market Validation

Five VaR–ES models were compared on **4,762 sequential one-day forecasts** for a fixed-weight portfolio of six ETFs from **January 2008 to December 2026**. GARCH(1,1)-Student-t had the lowest full-sample quantile losses and joint FZ0 score, but its 99% VaR failed the finite-sample-calibrated coverage and independence tests. Filtered historical simulation came closer to the nominal hit frequency, with clustering still detectable. [Frozen protocol](docs/empirical-protocol.md) · [Data audit, results and reproduction](docs/empirical-results.md)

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

The 99% VaR lab recorded 13 hits but no consecutive hits, so inference on exception clustering is weak. The separate ES study checks tail severity using joint VaR–ES calibration. The empirical comparison is reported above.

## Reproducibility

See [Reproduce](#reproduce) and the [recorded results](results/synthetic.json).

## Limitations

Static linear exposures and synthetic inputs. See [Basel III implementation gaps](docs/basel-iii-market-risk.md).

## Research Status

**Five research phases complete.** Prospective validation and production-level regulatory validation remain outside the research scope.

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
diagnostics. Formal coverage and independence results are in the [P0 report](docs/var-backtesting.md). The [advanced risk study](docs/advanced-risk.md) adds nonlinear option revaluation. See [Empirical Market Validation](#empirical-market-validation) for the separate ETF study.
