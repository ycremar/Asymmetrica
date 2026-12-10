"""Run: python scripts/drawdown_baseline.py prices.csv --as-of 2026-12-10"""
import argparse
import csv
import json
from datetime import date
from asymmetrica.drawdown import observations, survival


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="CSV with date,close columns (trading sessions)")
    p.add_argument("--as-of", required=True)
    p.add_argument("--bandwidth", type=float, default=.05)
    args = p.parse_args()
    cutoff = date.fromisoformat(args.as_of)
    with open(args.csv, newline="", encoding="utf-8") as f:
        rows = sorted((date.fromisoformat(r["date"]), float(r["close"]))
                      for r in csv.DictReader(f))
    rows = [(d, c) for d, c in rows if d <= cutoff]
    if len({d for d, _ in rows}) != len(rows):
        p.error("duplicate dates")
    if len(rows) < 504:
        p.error("at least 504 trading-session rows required")
    closes = [c for _, c in rows]
    sample = observations(closes)
    current = 1 - closes[-1] / max(closes[-252:])
    thresholds = [.15, .20, .25, .30, .35, .40, .50]
    count = sum(abs(o.current_drawdown-current) <= args.bandwidth for o in sample)
    print(json.dumps({
        "model": "empirical-v0",
        "as_of": str(rows[-1][0]),
        "anchor_type": "trailing_252_session_high",
        "current_drawdown": current,
        "historical_sample_count": len(sample),
        "conditional_sample_count": count,
        "unconditional": survival(sample, thresholds),
        "conditional": survival(sample, thresholds, current, args.bandwidth) if count else None,
        "status": "unvalidated_overlapping_historical_frequency"
    }, indent=2))


if __name__ == "__main__":
    main()
