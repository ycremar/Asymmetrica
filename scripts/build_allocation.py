"""Publish the cash-allocation backtest for the site.

Rebuilds the walk-forward V0 forecasts on the Kenneth French daily market
series, applies the fixed rule from `asymmetrica.allocation` at the 20%
barrier, and writes month-spaced growth curves to site/allocation.json. On
any failure the last published file is reused.
"""
import json
import sys
from bisect import bisect_left
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from asymmetrica.allocation import periods, summary, weights  # noqa: E402
from asymmetrica.voldistance import compare, states  # noqa: E402
from fetch_french import LIBRARY, download, market_index  # noqa: E402

THRESHOLDS = [.15, .20, .25, .30, .35, .40, .50]
BARRIER, MODEL, COST, TEST_START = .20, "drawdown", .001, date(2000, 1, 1)
CACHE = Path(".market-cache/allocation.json")
TARGET = Path("site/allocation.json")


def curves(rows, draws=200):
    """Month-spaced levels and summaries from [(date, market, cash)] rows."""
    days = [r[0] for r in rows]
    closes = [r[1] for r in rows]
    cash = [r[2] for r in rows]
    sample = states(closes, include_open=True)
    records = compare(sample, THRESHOLDS)
    breached = [s.index for s in sample
                if s.current_drawdown + 1e-12 >= BARRIER]
    schedule = weights(records, MODEL, BARRIER, breached)
    start, end = min(schedule), len(days) - 1
    split = bisect_left(days, TEST_START)
    points = [{"date": str(days[start]), "market": 1.0, "rule": 1.0,
               "cash": 1.0, "weight": schedule[start]}]
    level, index = 1.0, start
    for chunk in periods(closes, cash, schedule, start, end, COST):
        for change, _, _ in chunk:
            level *= 1 + change
        index += len(chunk)
        points.append({
            "date": str(days[index]), "rule": level,
            "market": closes[index] / closes[start],
            "cash": cash[index] / cash[start],
            "weight": schedule.get(index, points[-1]["weight"])})

    def stats(first):
        return summary(periods(closes, cash, schedule, first, end, COST),
                       12, draws)

    latest = max(schedule)
    return {
        "as_of": str(days[-1]), "first": str(days[start]),
        "test_start": str(days[split]), "barrier": BARRIER, "cost": COST,
        "current_weight": schedule[latest],
        "current_weight_date": str(days[latest]),
        "points": points,
        "summary": {"holdout": stats(split), "full": stats(start)},
    }


def build():
    _, text = download()
    data = curves(market_index(text))
    data.update(retrieved_at=datetime.now(timezone.utc).isoformat(),
                source="Kenneth R. French Data Library", source_url=LIBRARY)
    return data


def main():
    try:
        text = json.dumps(build(), allow_nan=False)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(text, encoding="utf-8")
        print("Allocation backtest rebuilt")
    except Exception as exc:
        print("allocation:", type(exc).__name__, exc, flush=True)
        try:
            text = CACHE.read_text(encoding="utf-8")
            json.loads(text)
            print("Reusing last published allocation backtest")
        except (OSError, ValueError):
            TARGET.unlink(missing_ok=True)
            print("No allocation backtest available")
            return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
