"""Purged walk-forward evaluation of conditional V0 against unconditional V0.

Run: python scripts/evaluate_baseline.py prices.csv
Scores future-only barrier touches; a negative brier_gap favours conditioning
on the current drawdown. Intervals come from a block bootstrap over origins.
"""
import argparse
import json
from math import ceil
from asymmetrica.data import audit, load_closes
from asymmetrica.drawdown import observations
from asymmetrica.evaluation import score, walk_forward

THRESHOLDS = [.15, .20, .25, .30, .35, .40, .50]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="CSV with date,close columns (trading sessions)")
    p.add_argument("--bandwidth", type=float, default=.05)
    p.add_argument("--stride", type=int, default=21)
    p.add_argument("--min-train", type=int, default=24)
    p.add_argument("--min-matches", type=int, default=5)
    p.add_argument("--draws", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    try:
        series = load_closes(args.csv)
    except ValueError as exc:
        p.error(str(exc))
    sample = observations(series.closes, stride=args.stride)
    forecasts = walk_forward(sample, THRESHOLDS, bandwidth=args.bandwidth,
                             min_train=args.min_train,
                             min_matches=args.min_matches)
    block = ceil(252 / args.stride)
    print(json.dumps({
        "model": "empirical-v0",
        "coverage": audit(series).as_dict(),
        "labelled_observations": len(sample),
        "approx_independent_windows": round(len(series.rows) / 252, 1),
        "parameters": {k: getattr(args, k) for k in (
            "bandwidth", "stride", "min_train", "min_matches", "draws", "seed")},
        "interval_method": f"circular moving-block bootstrap, block={block} origins, 90%",
        "by_threshold": score(forecasts, block, args.draws, args.seed),
        "status": "exploratory; no untouched test period has been reserved",
    }, indent=2))


if __name__ == "__main__":
    main()
