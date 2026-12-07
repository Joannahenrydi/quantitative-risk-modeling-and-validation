# Finite-sample size and power of VaR backtests

The study applies the repository's existing Kupiec and Christoffersen tests
at nominal 5% significance for 99% VaR. It runs 20,000 independent
replications per setting across 250, 1,250 and 5,000 observations
(180,000 sequences in total). The experiment evaluates the existing
asymptotic decision rules without retuning their critical values.

## Data-generating processes

| Process | Marginal hit probability | Hit after non-hit | Hit after hit | Nulls under test |
| --- | ---: | ---: | ---: | --- |
| IID nominal | 1% | 1% | 1% | Coverage and independence hold |
| IID excess | 2% | 2% | 2% | Nominal coverage fails, independence holds |
| Stationary clustered | 1% | 0.7576% | 25% | Nominal marginal coverage holds, independence fails |

For the clustered process, the initial hit is sampled from the stationary
distribution. If the marginal hit probability is `p` and the hit-after-hit
probability is `p11`, the hit-after-non-hit probability is
`p01 = p × (1 − p11) / (1 − p)`. This separates marginal frequency from
clustering.

## Results

Figures below are percentages of **all** replications. An unassessable
Markov sequence contributes no rejection and is counted separately. The
[full CSV](../results/var_power_study.csv) also contains rates conditional
on assessability and 95% Wilson intervals for Monte Carlo uncertainty.
Those intervals describe the uncertainty in the rejection frequency, not
the uncertainty in the original VaR model.

| Process | Observations | Kupiec UC | Christoffersen IND | Christoffersen CC | IND/CC unassessable |
| --- | ---: | ---: | ---: | ---: | ---: |
| IID nominal | 250 | 9.35% | 1.32% | 1.15% | 7.95% |
| IID nominal | 1,250 | 6.28% | 1.12% | 2.56% | 0.00% |
| IID nominal | 5,000 | 4.58% | 1.73% | 3.41% | 0.00% |
| IID excess | 250 | 24.23% | 1.67% | 16.79% | 0.62% |
| IID excess | 1,250 | 86.78% | 1.85% | 76.40% | 0.00% |
| IID excess | 5,000 | 99.98% | 7.99% | 99.97% | 0.00% |
| Stationary clustered | 250 | 19.45% | 33.56% | 21.97% | 15.12% |
| Stationary clustered | 1,250 | 14.99% | 81.35% | 82.82% | 0.01% |
| Stationary clustered | 5,000 | 11.77% | 99.94% | 99.97% | 0.00% |

- **Size.** At 250 observations, only 2.5 hits are expected at the nominal
  rate. Kupiec over-rejects, while both Christoffersen tests under-reject.
  At 1,250 observations, the independence and conditional-coverage tests
  remain conservative despite all runs being assessable in this experiment.
  Summing exact binomial probability over the Kupiec rejection set independently
  gives 9.48%, 6.38% and 4.63% at lengths 250, 1,250 and 5,000, respectively.
  Each lies within the associated Monte Carlo interval.
- **Power against excess exceptions.** At 1,250 observations, Kupiec detects the
  2% IID alternative in 86.78% of runs. Independence still holds here, so
  the IND result measures its size under a different hit frequency.
- **Power against clustering.** At 1,250 observations, IND detects the
  specified clustered alternative in 81.35% of runs even though its
  marginal hit rate is 1%. Kupiec's 14.99% rejection rate here illustrates
  sensitivity of the iid count reference to serial dependence.
- These are DGP-specific rejection rates. The results do not calibrate new
  critical values or establish power against all forms of misspecification.

## Reproduce

```sh
python -m unittest discover -s tests -v
python power_study.py
python -m pip install matplotlib==3.11.2
python plot_power_study.py
```

See the [VaR backtesting methodology](var-backtesting.md) for likelihood
definitions, treatment of the initial observation and primary references.
