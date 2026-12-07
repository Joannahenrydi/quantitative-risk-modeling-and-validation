# Quantitative Risk Modeling and Validation

A reproducible market-risk research project covering historical Value at Risk
(VaR), Expected Shortfall (ES), Gaussian Monte Carlo, deterministic stress
scenarios, rolling VaR backtesting, and Basel III market-risk research.

## Methods and provenance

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

## Reproduce

Recorded with Python 3.13.3 and NumPy 2.5.3.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python experiment.py
```

## Synthetic baseline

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
