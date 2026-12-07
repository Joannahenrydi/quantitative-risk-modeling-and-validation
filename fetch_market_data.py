"""Download and audit the frozen Yahoo Finance adjusted-price panel."""

from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parent


def fetch(config):
    symbols = list(config["weights"])
    exclusive_end = date.fromisoformat(config["evaluation_end"]) + timedelta(days=1)
    raw = yf.download(symbols, start=config["fetch_start"], end=exclusive_end.isoformat(),
                      auto_adjust=False, keepna=True, progress=False, threads=False)
    if raw.empty or "Adj Close" not in raw:
        raise ValueError("Yahoo Finance returned no adjusted closes")
    prices = raw["Adj Close"].reindex(columns=symbols)
    prices = prices.dropna(how="all").sort_index()
    if prices.empty or prices.index.has_duplicates:
        raise ValueError("Expected distinct dated price observations")
    coverage = {}
    for symbol in symbols:
        values = prices[symbol].dropna()
        if values.empty or not np.isfinite(values).all() or not (values > 0).all():
            raise ValueError(f"Invalid adjusted closes for {symbol}")
        coverage[symbol] = dict(first=str(values.index[0].date()), last=str(values.index[-1].date()),
                                observations=len(values))
    start = max(row["first"] for row in coverage.values())
    end = min(row["last"] for row in coverage.values())
    if end != config["evaluation_end"]:
        raise ValueError(f"Latest common date {end} does not meet cutoff {config['evaluation_end']}")
    aligned = prices.loc[start:end]
    missing = aligned.isna().sum()
    if missing.any():
        raise ValueError(f"Missing observations within common panel: {missing.to_dict()}")
    return aligned, coverage


def main():
    config = json.loads((ROOT / "config/empirical.json").read_text())
    aligned, coverage = fetch(config)
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    path = data / "empirical_prices.csv"
    aligned.to_csv(path, index_label="session", float_format="%.12g", lineterminator="\n")
    audit = dict(source="Yahoo Finance Adj Close", source_client=f"yfinance {yf.__version__}",
                 retrieval_date=str(date.today()), ticker_coverage=coverage,
                 common_first=str(aligned.index[0].date()), common_last=str(aligned.index[-1].date()),
                 aligned_sessions=len(aligned), missing_within_common_panel=0,
                 input_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (data / "download_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
