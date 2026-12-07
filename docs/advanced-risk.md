# Phase 5 | Advanced risk validation

Phase 5 consists of three research deliverables: [ES backtesting](es-backtesting.md),
a full-revaluation versus sensitivity approximation study on a nonlinear
book, and an illustrative [FRTB liquidity-horizon and stress-scaling lab](basel-iii-market-risk.md).
The [empirical ETF study](empirical-results.md) also runs the joint VaR–ES
test on actual market returns.

## Nonlinear option portfolio

The synthetic book holds 30 shares and is short 100 calls and 100 puts.
The European options share strike 100 and have 60 business days to maturity
at inception. Initial spot is 100, volatility is 25% and the flat rate is 3%.
The underlying pays no dividend. For one-day P&L, first roll maturity by
one business day. Then reprice the option book on 100,000 paired spot and
volatility shocks. Both shocks are Gaussian in log units with annualized
scales 25% and 60%, correlation −0.55, and no log drift. Every method uses
exact carry and the same scenarios.

- **Full revaluation** recomputes Black–Scholes prices after both shocks.
- **Delta–Vega** approximates the post-carry mark using first-order spot and
  volatility sensitivities.
- **Delta–Gamma–Vega** includes half of spot Gamma times squared spot change.
  Volga, Vanna and higher-order terms are outside this approximation.

### One-day risk

| Method | 97.5% VaR | 97.5% ES | Scenario RMSE vs full value | Mean error in the full-revaluation loss tail |
| --- | ---: | ---: | ---: | ---: |
| Full revaluation | 135.54 | 168.68 | 0.00 | 0.00 |
| Delta–Vega | 111.49 | 134.72 | 14.02 | −36.19 |
| Delta–Gamma–Vega | 136.43 | 170.71 | 0.56 | +2.03 |

ES for each method uses that method's own ranked losses. Error in the
full-revaluation tail instead uses the same worst full-revaluation scenarios
for all methods. The two measures answer different questions. Positive
errors mean the approximation overstates loss.

### Prescribed shocks

| Scenario | Full revaluation | Delta–Vega | Delta–Gamma–Vega |
| --- | ---: | ---: | ---: |
| Spot −15%, volatility +15 percentage points | 1,332.86 | 875.42 | 1,612.26 |
| Spot +15%, volatility +10 percentage points | 534.44 | 66.83 | 803.67 |
| Spot unchanged, volatility +15 percentage points | 566.57 | 566.96 | 566.96 |

The spot-Gamma term substantially improves the approximation under the
ordinary synthetic draws and overstates loss in the joint prescribed
stress scenarios. Tests check analytical Greeks against price bumps, the
zero-shock carry, exact revaluation in the linear stock-only limit, and
the discrepancy under joint stress.

## Reproduce

```sh
python -m unittest discover -s tests -v
python es_study.py
python advanced_study.py
```

The [machine-readable results](../results/advanced_risk.json) record the
seed, book assumptions, nonlinear risk and FRTB-style components. This
study uses synthetic shocks and a vanilla book. It excludes volatility
surface dynamics, interim hedging, funding and trading costs, and
production-level regulatory validation.
