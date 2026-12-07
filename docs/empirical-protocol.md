# Frozen empirical market risk protocol

Freeze the settings in [empirical.json](../config/empirical.json) before
producing forecast or evaluation outputs. The portfolio is a hypothetical
USD portfolio restored to target weights at each close, with no trading
fees. One-day loss is minus the weighted sum of adjusted-close simple
returns. Weights are 30% SPY, 15% QQQ, 20% TLT, 15% HYG, 10% GLD and 10% EEM.

## Data and timeline

Use Yahoo Finance adjusted closes, with history beginning in 2007 to seed
the models. Evaluate every common session from the first session in 2008
through December 4, 2026, the latest completed U.S. trading session at
retrieval on December 7 before the next U.S. open. Require 150 warm-up
returns and use at most 750 past observations. Align the six series before
calculating returns; reject within-panel missing or invalid prices.
The union of the six source calendars is used for alignment. A session
absent from all six feeds cannot be detected from this panel alone.
Raw prices and reconstructed daily paths are local-only. Publish the input
hash, data audit and aggregate outputs.

## Models

1. Historical simulation uses empirical VaR and fractional-tail ES.
2. Gaussian parametric uses the rolling sample mean and sample standard deviation.
3. Gaussian EWMA uses zero mean and decay 0.94. Seed the variance with the
   warm-up mean squared loss and then update with each observed loss.
4. Zero-mean GARCH(1,1) uses standardized Student-t innovations, constrained
   maximum likelihood, and a fixed 21-session refit cadence. Fit in percentage
   units to 150–750 past losses. Between refits update the conditional variance
   each day without changing parameters. Use two fixed likelihood starts,
   persistence bounded by 0.995, and degrees of freedom between 2.1 and 100.
   Skip unsuccessful optimizer starts. If neither converges, stop the run.
5. Filtered historical simulation uses prior losses standardized by their
   ex-ante EWMA volatility and rescales their empirical tail by current
   forecast volatility. Exclude initial warm-up observations used to seed
   EWMA from the residual pool. At the evaluation start, use all available
   subsequently standardized residuals, up to 750.

Forecast first, then realize the same-date loss. Report 97.5% and 99% VaR
and use 97.5% ES for joint backtesting and scoring. Student-t quantiles and
tail means are rescaled to unit innovation variance.

## Evaluation

For both confidence levels, report Kupiec and Christoffersen p-values and
finite-sample Monte Carlo p-values from 20,000 nominal IID Bernoulli paths
at the same sample length. The asymptotic test statistic and its original
boundary behavior are unchanged. Reuse each null calibration across models.
Compare the observed LR with assessable simulated statistics using the
plus-one upper-tail count and record the number assessable. This is an
IID-hit null calibration; it does not account for estimation or all forms
of serial dependence. The simulations and score comparisons are descriptive
across the family of models, with no multiple-comparison adjustment.

Apply the existing 97.5% joint VaR–ES and one-sided gap diagnostics with
Bartlett HAC lag 10. Compare mean quantile loss at both levels and FZ0 joint
score at 97.5%, where lower is better. Record average VaR and ES, absolute
day-to-day 99% VaR movement, number of exceptions and maximum realized loss
minus 99% VaR. Repeat descriptive score and risk summaries for the 2008–Q1
2009 crisis, the February–June 2020 COVID shock, and calendar 2022.
Report the first five sessions' 99% VaR change in each window and VaR
on the worst realized-loss day. Do not use crisis results for retuning.

This is a historical, sequential out-of-sample study using a retrospectively
chosen portfolio and frozen protocol. It does not supply prospective,
point-in-time vintage or bank regulatory validation.

- [Yahoo Finance adjusted-close definition](https://help.yahoo.com/kb/SLN28256.html)
- [Patton, Ziegel and Chen (2019), FZ0 joint scoring](https://public.econ.duke.edu/~ap172/Patton_Ziegel_Chen_JoE_2019.pdf)
