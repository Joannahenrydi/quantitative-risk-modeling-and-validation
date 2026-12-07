"""Full and sensitivity-based revaluation of a synthetic vanilla book."""

from dataclasses import dataclass
import math

import numpy as np


_erfc = np.vectorize(math.erfc, otypes=[float])


def _cdf(x):
    return .5 * _erfc(-x / math.sqrt(2))


@dataclass(frozen=True)
class StraddleBook:
    """Hold shares plus equal signed quantities of a European call and put."""

    spot: float
    strike: float
    volatility: float
    rate: float
    maturity: float
    shares: float
    straddles: float

    def __post_init__(self):
        inputs = (self.spot, self.strike, self.volatility, self.rate,
                  self.maturity, self.shares, self.straddles)
        if not all(map(math.isfinite, inputs)) or min(
                self.spot, self.strike, self.volatility, self.maturity) <= 0:
            raise ValueError("Require finite inputs and positive spot, strike, volatility and maturity")

    def value(self, spot, volatility, remaining):
        spot, volatility = np.asarray(spot, dtype=float), np.asarray(volatility, dtype=float)
        if (not np.isfinite(spot).all() or np.any(spot <= 0)
                or not np.isfinite(volatility).all() or np.any(volatility <= 0)
                or not math.isfinite(remaining) or remaining <= 0):
            raise ValueError("Require finite positive spot, volatility and remaining maturity")
        width = volatility * math.sqrt(remaining)
        d1 = (np.log(spot / self.strike) + self.rate * remaining) / width + width / 2
        d2 = d1 - width
        discounted_strike = self.strike * math.exp(-self.rate * remaining)
        call = spot * _cdf(d1) - discounted_strike * _cdf(d2)
        put = discounted_strike * _cdf(-d2) - spot * _cdf(-d1)
        return self.shares * spot + self.straddles * (call + put)

    def greeks(self, remaining):
        if not math.isfinite(remaining) or remaining <= 0:
            raise ValueError("Require positive remaining maturity")
        root_time = math.sqrt(remaining)
        width = self.volatility * root_time
        d1 = (math.log(self.spot / self.strike) + self.rate * remaining) / width + width / 2
        pdf = math.exp(-d1**2 / 2) / math.sqrt(2 * math.pi)
        return {
            "delta": float(self.shares + self.straddles * (2 * _cdf(d1) - 1)),
            "gamma": self.straddles * 2 * pdf / (self.spot * width),
            "vega_per_unit": self.straddles * 2 * self.spot * pdf * root_time,
        }

    def losses(self, spot_log_shock, vol_log_shock, elapsed=0):
        """Return positive-loss scenarios from full, linear and quadratic valuation."""
        if not 0 <= elapsed < self.maturity:
            raise ValueError("Scenario horizon must precede option expiry")
        remaining = self.maturity - elapsed
        spot = self.spot * np.exp(spot_log_shock)
        vol = self.volatility * np.exp(vol_log_shock)
        base = self.value(self.spot, self.volatility, self.maturity)
        carried = self.value(self.spot, self.volatility, remaining)
        sensitivities = self.greeks(remaining)
        ds, dv = spot - self.spot, vol - self.volatility
        linear = base - carried - sensitivities["delta"] * ds - sensitivities["vega_per_unit"] * dv
        return {
            "full": base - self.value(spot, vol, remaining),
            "delta_vega": linear,
            "delta_gamma_vega": linear - .5 * sensitivities["gamma"] * ds**2,
        }
