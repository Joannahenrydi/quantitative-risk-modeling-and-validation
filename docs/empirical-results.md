# Empirical market risk validation | Five-model comparison

The [protocol](empirical-protocol.md) and [configuration](../config/empirical.json)
were committed at `7dda839` before model execution. The study uses the fixed
portfolio of SPY, QQQ, TLT, HYG, GLD and EEM with weights of 30%, 15%, 20%,
15%, 10% and 10%. Losses are one-day returns with their signs reversed.
The portfolio is reset to target weights at each close and excludes costs.

## Data and forecast audit

Yahoo Finance Adj Close was retrieved on December 7, 2026. The common
panel starts on April 11, 2007, the first available HYG observation, and
ends on December 4, 2026. It contains 4,946 common price observations and
no missing values within the common panel. There are 183 warm-up returns
and **4,762 sequential one-day forecasts** from January 2, 2008 through
December 4, 2026. The full [summary JSON](../results/empirical_summary.json)
records the source, per-ticker coverage, input SHA-256, GARCH fit parameters,
scores and test outputs. Raw and daily reconstructed data stay local.
Source dates are the union of the six feeds, so simultaneous source
omissions would require a separate exchange-calendar audit.

GARCH completed 227 scheduled fits with both likelihood starts reporting
convergence each time. The fitted degrees of freedom ranged from 5.60 to
71.89. The earliest filtered historical forecasts have 33 standardized
past residuals, so their empirical 99% tail effectively uses the largest
available residual. This is an initial sample-size limitation.

## Full-sample comparison

Quantile losses are in basis points of portfolio return. Lower scores are
better. Expected hit counts are 119.05 at 97.5% and 47.62 at 99%.

| Model | 97.5% VaR hits | 99% VaR hits | 97.5% quantile loss (bp) | 99% quantile loss (bp) | 97.5% FZ0 | Mean absolute daily 99% VaR change (bp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical | 124 | 55 | 5.873 | 3.107 | −3.787 | 0.22 |
| Gaussian | 145 | 90 | 5.824 | 3.221 | −3.733 | 0.25 |
| EWMA Gaussian | 164 | 102 | 4.996 | 2.590 | −3.949 | 5.05 |
| GARCH(1,1)-t | 141 | 68 | **4.825** | **2.386** | **−4.026** | 9.87 |
| Filtered historical | 124 | 55 | 5.035 | 2.501 | −3.986 | 6.42 |

| Model | 97.5% VaR Monte Carlo UC / IND / CC p-values | 99% VaR Monte Carlo UC / IND / CC p-values | 97.5% joint VaR–ES p-value |
| --- | --- | --- | ---: |
| Historical | 0.6738 / 0.00005 / 0.00010 | 0.3120 / 0.00005 / 0.00015 | 0.7782 |
| Gaussian | 0.0213 / 0.00005 / 0.00005 | 0.00005 / 0.00005 / 0.00005 | 0.0126 |
| EWMA Gaussian | 0.00015 / 0.3600 / 0.00030 | 0.00005 / 0.00315 / 0.00005 | 0.0005 |
| GARCH(1,1)-t | 0.0518 / 0.4086 / 0.1215 | 0.00525 / 0.0365 / 0.00270 | 0.1642 |
| Filtered historical | 0.6738 / 0.0401 / 0.0965 | 0.3120 / 0.01065 / 0.03745 | 0.4486 |

GARCH-t had the lowest three mean scores, but 99% VaR undercoverage and
dependence were both rejected against the calibrated IID-hit null. At
97.5%, its Kupiec asymptotic p-value was 0.0476 while the Monte Carlo p-value
was 0.0518, illustrating a borderline decision that depends on calibration.
Filtered historical matched the historical model's hit counts while
generating smaller dependence statistics. It still rejected independence at
both confidence levels under the Monte Carlo calibration. Both Gaussian
models also showed positive ES gap diagnostics with one-sided p-values below 5%.
GARCH-t's one-sided gap test gave p = 0.0394 while its joint Wald test did not
reject. These tests address different alternatives. The lowest attainable
Monte Carlo p-value here is 1/20,001, reported as 0.00005.

## Crisis windows and response

| Model | 2008–Q1 2009 99% hits / FZ0 | Feb–Jun 2020 99% hits / FZ0 | 2022 99% hits / FZ0 |
| --- | ---: | ---: | ---: |
| Historical | 16 / −2.670 | 10 / +1.301 | 2 / −3.577 |
| Gaussian | 23 / −2.341 | 11 / +3.671 | 5 / −3.526 |
| EWMA Gaussian | 7 / −3.430 | 8 / −1.474 | 7 / −3.508 |
| GARCH(1,1)-t | 8 / −3.407 | 5 / −2.296 | 4 / −3.551 |
| Filtered historical | 6 / −3.379 | 4 / −2.205 | 0 / −3.546 |

The windows contain 314, 93 and 251 sessions. On March 12, 2020, the
portfolio lost 6.12%. The historical 99% VaR forecast was 1.72%, compared
with 5.86% for GARCH-t and 6.01% for filtered historical. Dynamic forecasts
adjusted faster in that episode but were more variable over the full
sample. Filtered historical recorded zero hits during 2022, which alone
does not establish better calibration. The JSON includes the five-session
VaR movement and worst-day forecasts for all three windows.

## Reproduce

```sh
python -m pip install -r requirements.txt -r requirements-empirical.txt
python fetch_market_data.py
OPENBLAS_NUM_THREADS=1 python empirical_study.py
python -m unittest discover -s tests -v
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests_empirical -v
```

Yahoo may revise historical data. Compare the downloaded hash against the
recorded summary before expecting the same numbers. The results compare
historical predictive scores on a fixed portfolio. They neither establish
significant score dominance nor provide prospective evidence or a
production-level regulatory model approval.
