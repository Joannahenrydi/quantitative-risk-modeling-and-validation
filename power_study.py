"""Estimate finite-sample rejection rates of the repository's VaR LR tests."""

import argparse
import csv
from math import sqrt
from pathlib import Path

import numpy as np

from risklab.backtesting import var_backtest


CONFIDENCE = .99
SIGNIFICANCE = .05
SEED = 20261208
SAMPLE_LENGTHS = (250, 1250, 5000)
# name, stationary hit probability, probability of a hit after a hit
PROCESSES = (
    ("iid_nominal", .01, .01),
    ("iid_excess", .02, .02),
    ("markov_clustered", .01, .25),
)
TESTS = (
    "kupiec_unconditional_coverage",
    "christoffersen_independence",
    "christoffersen_conditional_coverage",
)


def hit_batch(rng, replications, length, marginal, after_hit):
    """Simulate a stationary two-state Markov chain, including the iid case."""
    uniforms = rng.random((length, replications))
    if marginal == after_hit:
        return (uniforms < marginal).T
    after_no_hit = marginal * (1 - after_hit) / (1 - marginal)
    hits = np.empty_like(uniforms, dtype=bool)
    hits[0] = uniforms[0] < marginal
    for step in range(1, length):
        probability = np.where(hits[step - 1], after_hit, after_no_hit)
        hits[step] = uniforms[step] < probability
    return hits.T


def wilson_interval(successes, total):
    """95% interval for the rejection probability across independent runs."""
    z = 1.95996398454
    p = successes / total
    denominator = 1 + z**2 / total
    center = (p + z**2 / (2 * total)) / denominator
    radius = z * sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


def measure(rng, replications, length, marginal, after_hit):
    counts = {name: {"reject": 0, "fail_to_reject": 0, "not_assessable": 0}
              for name in TESTS}
    forecasts = np.zeros(length)
    for start in range(0, replications, 256):
        size = min(256, replications - start)
        for hits in hit_batch(rng, size, length, marginal, after_hit):
            # A unit loss breaches the zero threshold and a zero loss ties.
            report = var_backtest(hits, forecasts, CONFIDENCE, alpha=SIGNIFICANCE)
            for name, outcomes in counts.items():
                outcomes[report[name]["decision"]] += 1
    return counts


def study(replications, seed=SEED):
    if replications <= 0:
        raise ValueError("Require at least one replication")
    configurations = [(length, label, marginal, after_hit)
                      for length in SAMPLE_LENGTHS
                      for label, marginal, after_hit in PROCESSES]
    seeds = np.random.SeedSequence(seed).spawn(len(configurations))
    for (length, label, marginal, after_hit), child in zip(configurations, seeds, strict=True):
        counts = measure(np.random.default_rng(child), replications, length, marginal, after_hit)
        for name, stats in counts.items():
            rejects = stats["reject"]
            unavailable = stats["not_assessable"]
            assessable = replications - unavailable
            low, high = wilson_interval(rejects, replications)
            yield dict(
                process=label, observations=length, nominal_confidence=CONFIDENCE,
                significance=SIGNIFICANCE, seed=seed, replications=replications,
                marginal_hit_probability=marginal,
                hit_probability_after_no_hit=marginal * (1 - after_hit) / (1 - marginal),
                hit_probability_after_hit=after_hit, test=name,
                rejections=rejects, not_assessable=unavailable,
                not_assessable_rate=unavailable / replications,
                rejection_rate=rejects / replications, rejection_ci_low=low, rejection_ci_high=high,
                rejection_rate_among_assessable=rejects / assessable if assessable else None,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replications", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output", type=Path, default=Path("results/var_power_study.csv"))
    args = parser.parse_args()
    rows = list(study(args.replications, args.seed))
    with args.output.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
