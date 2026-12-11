"""Compare V0 with the volatility-distance models, with a reserved test period.

Run: python scripts/evaluate_models.py data/raw/FF_MKT.csv
Origins from --test-start onward are the reserved test period. By default
only the development period is scored: origins whose forward window closed
before the test period began. Pass --unlock-test to score the test period;
do that once, for a specification frozen beforehand, and log it in
docs/drawdown-methodology.md.
"""
import argparse
import json
from bisect import bisect_left
from datetime import date
from math import ceil
from asymmetrica.allocation import periods, summary, weights
from asymmetrica.data import audit, load_closes
from asymmetrica.voldistance import MODELS, compare, reliability, score, states

THRESHOLDS = [.15, .20, .25, .30, .35, .40, .50]
HORIZON = 252


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="CSV with date, close and cash columns")
    p.add_argument("--test-start", default="2000-01-01")
    p.add_argument("--unlock-test", action="store_true")
    p.add_argument("--stride", type=int, default=21)
    p.add_argument("--draws", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--allocation-barrier", type=float, default=.20)
    p.add_argument("--cost", type=float, default=.001)
    p.add_argument("--reliability", default=None, choices=MODELS)
    args = p.parse_args()
    try:
        series = load_closes(args.csv)
        cash = load_closes(args.csv, close_column="cash")
    except ValueError as exc:
        p.error(str(exc))
    if [d for d, _ in cash.rows] != [d for d, _ in series.rows]:
        p.error("close and cash columns cover different dates")
    days = [d for d, _ in series.rows]
    split = bisect_left(days, date.fromisoformat(args.test_start))
    sample = states(series.closes, horizon=HORIZON, stride=args.stride,
                    include_open=True)
    records = compare(sample, THRESHOLDS, horizon=HORIZON)
    if args.unlock_test:
        chosen = [r for r in records
                  if r.index >= split and r.outcome is not None]
        start, end = split, len(days) - 1
    else:
        chosen = [r for r in records if r.index + HORIZON < split]
        start, end = min(r.index for r in chosen), split - 1
    block = ceil(HORIZON / args.stride)
    breached = [s.index for s in sample
                if s.current_drawdown + 1e-12 >= args.allocation_barrier]
    allocation = {}
    for model in MODELS[1:]:
        schedule = weights(records, model, args.allocation_barrier, breached)
        held = [schedule[i] for i in sorted(schedule) if start <= i < end]
        result = summary(periods(series.closes, cash.closes, schedule, start,
                                 end, args.cost), block, args.draws, args.seed)
        result["average_weight"] = sum(held) / len(held)
        allocation[model] = result
    print(json.dumps({
        "period": "test" if args.unlock_test else "development",
        "test_start": args.test_start,
        "scored_from": str(days[min(r.index for r in chosen)]),
        "scored_to": str(days[max(r.index for r in chosen)]),
        "coverage": audit(series).as_dict(),
        "interval_method": f"circular moving-block bootstrap over origins, "
                           f"block={block}, 90%",
        "scores": score(chosen, block, args.draws, args.seed),
        "reliability": reliability(chosen, args.reliability)
        if args.reliability else None,
        "allocation": {"barrier": args.allocation_barrier, "cost": args.cost,
                       "from": str(days[start]), "to": str(days[end]),
                       "rules": allocation},
    }, indent=2))


if __name__ == "__main__":
    main()
