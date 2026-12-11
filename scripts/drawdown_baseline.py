"""Empirical V0 barrier-touch frequencies with block-bootstrap intervals.

Run: python scripts/drawdown_baseline.py prices.csv --as-of 2026-12-10
Add --anchor LEVEL to measure today's drawdown from a fixed, verified anchor
(for example the 2026 closing high) instead of the trailing 252-session high.
"""
import argparse
import json
from datetime import date
from math import ceil
from asymmetrica.data import audit, load_closes
from asymmetrica.drawdown import observations, survival
from asymmetrica.evaluation import block_bootstrap

THRESHOLDS = [.15, .20, .25, .30, .35, .40, .50]


def frequency(threshold, current=None, bandwidth=None):
    def statistic(sample):
        chosen = [s for s in sample if current is None
                  or abs(s.current_drawdown - current) <= bandwidth]
        if not chosen:
            return None
        return sum(s.forward_drawdown + 1e-12 >= threshold
                   for s in chosen) / len(chosen)
    return statistic


def report(series, anchor=None, bandwidth=.05, stride=21, draws=1000, seed=0):
    """V0 frequencies for a point-in-time PriceSeries; ValueError if unusable."""
    if len(series.rows) < 504:
        raise ValueError("at least 504 trading-session rows required")
    closes = series.closes
    sample = observations(closes, stride=stride)
    fixed = anchor is not None
    anchor = anchor if fixed else max(closes[-252:])
    if closes[-1] > anchor:
        raise ValueError("latest close exceeds the anchor; an anchor must be a prior high")
    current = 1 - closes[-1] / anchor
    block = ceil(252 / stride)
    count = sum(abs(o.current_drawdown-current) <= bandwidth for o in sample)

    def interval(statistic):
        result = block_bootstrap(sample, statistic, block, draws, seed)
        return list(result) if result else None

    return {
        "model": "empirical-v0",
        "as_of": str(series.rows[-1][0]),
        "coverage": audit(series).as_dict(),
        "anchor_type": "fixed" if fixed else "trailing_252_session_high",
        "anchor": anchor,
        "current_drawdown": current,
        "already_breached": [d for d in THRESHOLDS if current + 1e-12 >= d],
        "historical_sample_count": len(sample),
        "approx_independent_windows": round(len(closes) / 252, 1),
        "conditional_sample_count": count,
        "unconditional": survival(sample, THRESHOLDS),
        "unconditional_interval_90": {
            d: interval(frequency(d)) for d in THRESHOLDS},
        "conditional": survival(sample, THRESHOLDS, current, bandwidth) if count else None,
        "conditional_interval_90": {
            d: interval(frequency(d, current, bandwidth))
            for d in THRESHOLDS} if count else None,
        "interval_method": f"circular moving-block bootstrap, block={block} observations",
        "status": "unvalidated_overlapping_historical_frequency"
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="CSV with date,close columns (trading sessions)")
    p.add_argument("--as-of", required=True)
    p.add_argument("--anchor", type=float, help="fixed anchor close level")
    p.add_argument("--bandwidth", type=float, default=.05)
    p.add_argument("--stride", type=int, default=21)
    p.add_argument("--draws", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    try:
        series = load_closes(args.csv).until(date.fromisoformat(args.as_of))
        result = report(series, args.anchor, args.bandwidth, args.stride,
                        args.draws, args.seed)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
