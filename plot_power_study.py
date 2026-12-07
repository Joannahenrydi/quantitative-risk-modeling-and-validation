"""Render finite-sample size and power from the recorded Monte Carlo study."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


ROOT = Path(__file__).resolve().parent
PROCESSES = {
    "iid_nominal": "Size | IID, 1% hits",
    "iid_excess": "Coverage alternative | IID, 2% hits",
    "markov_clustered": "Clustering alternative | 1% hits",
}
STYLES = {
    "kupiec_unconditional_coverage": ("Kupiec UC", "#47647f", "o"),
    "christoffersen_independence": ("Christoffersen IND", "#ab4935", "s"),
    "christoffersen_conditional_coverage": ("Christoffersen CC", "#126d6b", "D"),
}


def main():
    with (ROOT / "results/var_power_study.csv").open(newline="") as input_file:
        rows = list(csv.DictReader(input_file))
    matplotlib.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                                "svg.hashsalt": "var-power-study"})
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    fig.suptitle("99% VaR backtests | Actual rejection rates at nominal 5%", weight="bold")
    for ax, (process, title) in zip(axes, PROCESSES.items(), strict=True):
        ax.axhline(.05, linestyle="--", color="#75818a", linewidth=1)
        for test, (label, color, marker) in STYLES.items():
            subset = [row for row in rows if row["process"] == process and row["test"] == test]
            counts = [int(row["observations"]) for row in subset]
            rates = [float(row["rejection_rate"]) for row in subset]
            low = [rate - float(row["rejection_ci_low"]) for rate, row in zip(rates, subset)]
            high = [float(row["rejection_ci_high"]) - rate for rate, row in zip(rates, subset)]
            ax.errorbar(counts, rates, yerr=[low, high], color=color, marker=marker,
                        linewidth=1.5, capsize=2, label=label)
        ax.set_title(title, fontsize=10, weight="bold")
        ax.set_xscale("log")
        ax.set_xticks(counts, labels=[f"{value:,}" for value in counts])
        ax.set_xticks([], minor=True)
        ax.set_xlabel("Observations per sequence")
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
        ax.grid(axis="y", alpha=.2)
    axes[0].set_ylabel("Rejections / all simulations")
    axes[0].set_ylim(bottom=0)
    for axis in axes[1:]:
        axis.set_ylim(0, 1.03)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(ROOT / "figures/var_power_study.svg", facecolor="white", metadata={"Date": None})
    plt.close(fig)
    output = ROOT / "figures/var_power_study.svg"
    svg = output.read_text(encoding="utf-8")
    output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
