# Basel III market-risk research

This note connects the synthetic research baseline to the Basel Committee's
Fundamental Review of the Trading Book (FRTB) internal models approach (IMA).

| Basel Framework topic | Standard | Research baseline |
| --- | --- | --- |
| Expected shortfall | MAR33 specifies a one-tailed 97.5% ES, liquidity-horizon treatment, and stress calibration. | One-day 97.5% ES on a static linear portfolio. |
| Bank-wide VaR backtesting | MAR32 compares one-day 99% VaR with actual and hypothetical P&L, counted separately. | Rolling 99% VaR and a single synthetic realized loss series. |
| Trading-desk validation | MAR32 specifies desk VaR tests at 97.5% and 99%, plus a separate P&L attribution test. | Synthetic VaR coverage and independence tests plus portfolio ES attribution. Desk P&L attribution remains outside the baseline. |

A prescribed factor shock illustrates scenario loss. Regulatory stressed ES
requires the MAR33 calibration process. A regulatory implementation would also
need liquidity horizons, modellability assessment, non-modellable risk-factor
charges, eligible desk validation, P&L attribution and capital aggregation.
The Basel Framework describes international standards. Local implementation
dates and requirements depend on the jurisdiction.

- [BCBS Basel Framework MAR32 — Backtesting and P&L attribution](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/32/inforce/2023-01-01/published/2020-03-27)
- [BCBS Basel Framework MAR33 — Capital requirements calculation](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/33/inforce/2023-01-01/published/2020-06-05)

## Executable Phase 5 research example

The [advanced study](advanced-risk.md) uses the same synthetic option book
for a two-factor MAR33 illustration. Spot and implied volatility have
illustrative 10- and 20-day liquidity horizons. Each factor subset is
shocked over the same 10-day base horizon, with all other factors fixed.
The valuation holds time to expiry constant to isolate risk-factor P&L.

The liquidity-adjusted result is the square root of the sum of squared
base ES and squared nested-subset ES terms weighted by successive liquidity
horizon increments divided by 10 days. ES confidence is 97.5%. Spot is
retained in the reduced set and volatility is held fixed. Current and
stressed draws use the same random numbers with distinct synthetic
volatility and correlation assumptions. The MAR33.6 stress multiplier is
the current full-to-reduced ES ratio floored at one.

| Quantity | Synthetic value |
| --- | ---: |
| Current full 10-day ES | 753.75 |
| Current full liquidity-adjusted ES | 816.16 |
| Current reduced liquidity-adjusted ES | 620.42 |
| Stressed reduced liquidity-adjusted ES | 1,478.37 |
| Current reduced-to-full ratio | 76.02% |
| Stress multiplier | 1.3155 |
| Illustrative stress-scaled ES | 1,944.78 |

The 76.02% is a single synthetic snapshot. MAR33.5's reduced-set threshold
applies to the average ratio over the preceding 12 weeks. The example
uses a prescribed synthetic stress and does not select a historically
identified most-severe 12-month period. It omits cross-risk-class
constrained aggregation, RFET and model eligibility evidence, NMRF and DRC
charges, trading-desk P&L attribution (RTPL versus HPL), and capital
aggregation. The sensitivities shown in the option example are an
approximation check and do not implement the separate MAR21 standardised
approach. The reported amount is an ES research output, not a capital
charge or an RWA calculation.

- [BCBS MAR31 — risk factor eligibility and modellability](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/31/inforce/2023-01-01/published/2020-06-05)
- [BCBS MAR21 — standardised sensitivities-based approach](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/21/inforce/2023-01-01/published/2026-03-23)
