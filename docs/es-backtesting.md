# Expected Shortfall backtesting

This synthetic experiment evaluates one-day 97.5% VaR and ES forecasts
from a 250-observation rolling empirical window. It also reports 99% VaR–ES
as a sensitivity. Every forecast uses only losses before the forecast date.
The observations, including the temporary volatility shock, match the
original VaR experiment.

## Method

For signed loss L, upper-tail probability p = 1 − confidence, forecast
V = VaR and E = ES, use the two calibration moments

- Hit residual: `1{L > V} − p`.
- Tail-loss gap: `max(L − V, 0) / p − (E − V)`.

At a correctly calibrated VaR–ES pair under a continuous loss model, both
moments have zero conditional mean. The test here uses constant instruments
and checks their **unconditional means**. The joint Wald statistic uses the
Bartlett HAC long-run covariance and an asymptotic chi-squared reference
with two degrees of freedom. The main setting uses 10 lags. Lag counts of
0, 25 and 50 illustrate sensitivity. This HAC diagnostic does not explicitly
adjust for rolling-parameter estimation error or establish finite-sample size.

The one-sided ES-gap diagnostic checks for a positive mean using a HAC
standard error and a normal reference. A positive gap can reflect an
underestimated tail loss or an incorrect accompanying VaR. The test cannot
attribute a joint rejection solely to ES. Constant hit histories are
unassessable, as is the joint test with singular moment covariance. Strict
exceedances match the repository's VaR convention. Discrete loss models
with mass at the forecast quantile require separate treatment.

## Results

Values use the same 1,250 realized losses and 10 HAC lags.

| Forecast | Confidence | VaR hits | Mean tail-loss gap | Joint Wald p-value | One-sided gap p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rolling historical | 97.5% | 34 | 1,139.74 | 0.7287 | 0.2169 |
| Rolling historical | 99% | 13 | 2,324.30 | 0.3872 | 0.1596 |
| Known Gaussian DGP | 97.5% | 27 | 307.33 | 0.3062 | 0.3783 |
| Same Gaussian VaR, half of the ES–VaR spread | 97.5% | 27 | 2,122.57 | 0.0005 | 0.0153 |

The Gaussian control uses the true synthetic volatility, including the
simulated shock schedule. Reducing ES while holding VaR fixed leaves the
hit sequence unchanged. On this draw, both tests reject that deliberately
low ES specification at 5% while neither rejects the known-DGP control.
This is a controlled diagnostic on one sample rather than a power estimate.
The rolling forecasts fail to reject at 5% for all reported lag choices.
Sparse tail observations, especially at 99%, limit inference. The results
provide no empirical market or regulatory validation.

## Reproduce

```sh
python -m unittest discover -s tests -v
python es_study.py
```

See the [machine-readable results](../results/es_backtest.json) and
[Nolde and Ziegel's joint identification framework](https://projecteuclid.org/journals/annals-of-applied-statistics/volume-11/issue-4/Elicitability-and-backtesting-Perspectives-for-banking-regulation/10.1214/17-AOAS1041.full).
