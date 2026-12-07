"""Generate the README research figure from the repository's source results."""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.labelcolor": "#24364a",
    "text.color": "#152538",
    "grid.alpha": 0.2,
    "svg.hashsalt": "research-figure",
})

import numpy as np

from experiment import synthetic_inputs
from risklab.validation import rolling_var

_, _, _, _, components = synthetic_inputs()
losses = components.sum(axis=1)
window = 250
forecasts = rolling_var(losses, window, .99)
realized = losses[window:]
days = np.arange(window + 1, len(losses) + 1)
breaches = realized > forecasts
excess = (realized[breaches] - forecasts[breaches]) / 1000

fig, (timeline, distribution) = plt.subplots(
    2, 1, figsize=(9.4, 6.3), height_ratios=(2, 1), layout="constrained")
timeline.set_title("Rolling 99% VaR | Synthetic exceptions", loc="left")
timeline.axvspan(751, 850, color="#e9cb9c", alpha=0.45, label="Volatility shock")
timeline.plot(days, realized / 1000, color="#8396a6", linewidth=0.65, label="Realized loss")
timeline.plot(days, forecasts / 1000, color="#16697a", linewidth=1.4, label="99% VaR")
timeline.scatter(days[breaches], realized[breaches] / 1000, color="#b24435", s=24,
                 zorder=4, label="Exception")
timeline.set_ylabel("Loss (thousands)")
timeline.set_xlabel(f"Synthetic observation | {breaches.sum()} / {len(days)} exceptions ({breaches.mean():.2%})")
timeline.legend(ncol=2, frameon=False, loc="upper right")
distribution.hist(excess, bins=6, color="#b24435", edgecolor="white")
distribution.set_xlabel("Exception size above VaR (thousands)")
distribution.set_ylabel("Count")
distribution.yaxis.get_major_locator().set_params(integer=True)
for axis in (timeline, distribution):
    axis.grid(axis="y")

output = ROOT / "figures/research.svg"
output.parent.mkdir(exist_ok=True)
fig.savefig(output, facecolor="white", metadata={"Date": None})
plt.close(fig)
svg = output.read_text(encoding="utf-8")
output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n", encoding="utf-8")
