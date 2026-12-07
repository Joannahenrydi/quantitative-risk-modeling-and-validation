# P0 | Formal VaR backtesting

Each hit is 1 when realized loss strictly exceeds the corresponding ex-ante
one-day VaR forecast, and 0 otherwise. Losses and forecasts must be finite,
aligned and in chronological order with consecutive observation intervals.
The rolling historical estimator uses only the preceding 250 observations.
The synthetic study tests 99% VaR at a 5% significance level.

## Likelihood-ratio tests

- **Kupiec unconditional coverage (LRuc, 1 df).** Compare the nominal
  Bernoulli exceedance probability with the fitted exceedance rate using
  the full hit sequence.
- **Christoffersen independence (LRind, 1 df).** Compare a common exceedance
  probability with distinct probabilities after a hit and after a non-hit
  using a first-order Markov alternative.
- **Christoffersen conditional coverage (LRcc, 2 df).** Compare nominal iid
  exceedances with the fitted Markov model. Both likelihoods condition on
  the first observation. Consequently, LRcc equals LRind plus the coverage
  statistic on the transition destinations. It can differ slightly from
  the sum using the full-sample Kupiec statistic above.

The code uses log likelihoods and the limiting zero-count convention.
If an origin state never occurs, its transition probability cannot be
estimated and independence and conditional coverage are marked
`not_assessable`. The reported p-values use asymptotic chi-squared tails.

## Synthetic result

13 hits in 1,250 forecasts (1.04%) versus 12.5 expected at the nominal rate.
The transition counts were `n00=1223, n01=13, n10=13, n11=0`.

| Test | LR | df | p-value | Decision at 5% |
| --- | ---: | ---: | ---: | --- |
| Kupiec unconditional coverage | 0.0199 | 1 | 0.8877 | Fail to reject |
| Christoffersen independence | 0.2735 | 1 | 0.6010 | Fail to reject |
| Christoffersen conditional coverage | 0.2942 | 2 | 0.8632 | Fail to reject |

Only 13 transitions start from a hit, and none is followed by another hit,
so the first-order independence test has limited power and the chi-squared
approximation is fragile. These results summarize one synthetic path. They
provide neither empirical nor regulatory validation. These LR tests do not
assess higher-order dependence. The separate [VaR–ES study](es-backtesting.md)
checks tail severity.

Run `python -m unittest discover -s tests -v` and `python experiment.py`
to regenerate the [recorded results](../results/synthetic.json).

See the [finite-sample calibration and power study](var-power-study.md) for
measured rejection rates under known IID and clustered hit processes.

## References

- [Kupiec (1995), Techniques for Verifying the Accuracy of Risk Measurement Models](https://fraser.stlouisfed.org/title/finance-economics-discussion-series-1491/techniques-verifying-accuracy-risk-measurement-models-717921)
- [Christoffersen (1998), Evaluating Interval Forecasts](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf)
