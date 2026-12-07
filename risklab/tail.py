"""Positive-loss VaR, integrated empirical ES and portfolio attribution."""

import numpy as np


def empirical_tail(losses, confidence):
    losses = np.asarray(losses, dtype=float)
    if losses.ndim != 1 or losses.size == 0 or not np.isfinite(losses).all():
        raise ValueError("Require a nonempty finite loss vector")
    if not 0 < confidence < 1:
        raise ValueError("Confidence must lie strictly between zero and one")

    ordered = np.sort(losses)
    index = min(int(np.ceil(confidence * losses.size)) - 1, losses.size - 1)
    var = ordered[index]
    tail_mass = (1 - confidence) * losses.size
    beyond = losses > var
    tied = losses == var
    weights = beyond.astype(float)
    weights[tied] = np.clip((tail_mass - beyond.sum()) / tied.sum(), 0, 1)
    weights /= weights.sum()
    return float(var), float(weights @ losses), weights


def component_tail(component_losses, confidence):
    """Port the existing shared portfolio-tail attribution to loss units."""
    components = np.asarray(component_losses, dtype=float)
    if components.ndim != 2 or components.shape[1] == 0:
        raise ValueError("Require a scenario-by-component matrix")
    var, es, weights = empirical_tail(components.sum(axis=1), confidence)
    return var, es, weights @ components
