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
