"""Publish unvalidated V0 historical barrier-touch frequencies for the site.

The series is the Kenneth French Data Library daily US market return
(1926 onward), compounded into a total-return index: a proxy for, not a copy
of, the S&P 500, published with a lag of several weeks. It is fetched at
build time and used only to derive frequencies; no history is written to
the site. On any failure the last published
file is reused, and if there is none the monitor stays NA.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from asymmetrica.data import parse_closes  # noqa: E402
from asymmetrica.drawdown import observations  # noqa: E402
from drawdown_baseline import THRESHOLDS, report  # noqa: E402
from fetch_french import LIBRARY, download, market_index  # noqa: E402

SERIES = "FF_MKT"
CACHE = Path(".market-cache/drawdown.json")
TARGET = Path("site/drawdown.json")
EDGES = [i / 20 for i in range(11)]  # 0%, 5%, ... 50%; the last bin is open


def distribution(sample, current=None, bandwidth=.05):
    """Share of dates by deepest drawdown reached in the labelled horizon."""
    depths = [o.forward_drawdown for o in sample if current is None
              or abs(o.current_drawdown - current) <= bandwidth]
    if not depths:
        return None
    counts = [0] * len(EDGES)
    for depth in depths:
        counts[min(int((depth + 1e-12) * 20), len(EDGES) - 1)] += 1
    return {"count": len(depths), "median": median(depths),
            "shares": [c / len(depths) for c in counts]}


DEPTHS = [i / 100 for i in range(61)]  # 0%, 1%, ... 60%


def exceedance(sample, current=None, bandwidth=.05):
    """Share of dates whose deepest drawdown reached at least each depth."""
    depths = [o.forward_drawdown for o in sample if current is None
              or abs(o.current_drawdown - current) <= bandwidth]
    if not depths:
        return None
    return [sum(depth + 1e-12 >= d for depth in depths) / len(depths)
            for d in DEPTHS]


def build():
    _, text = download()
    series = parse_closes({"date": str(d), "close": repr(v)}
                          for d, v, _ in market_index(text))
    r = report(series)
    conditional = r["conditional"] or {}
    intervals = r["conditional_interval_90"] or {}
    sample = observations(series.closes, stride=21)
    return {
        "status": "unvalidated_historical_frequency",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "series": SERIES, "source": "Kenneth R. French Data Library",
        "source_url": LIBRARY,
        "as_of": r["as_of"],
        "window": [r["coverage"]["first"], r["coverage"]["last"]],
        "sessions": r["coverage"]["sessions"],
        "labelled_observations": r["historical_sample_count"],
        "approx_independent_windows": r["approx_independent_windows"],
        "anchor_type": r["anchor_type"],
        "current_drawdown": r["current_drawdown"],
        "conditional_sample_count": r["conditional_sample_count"],
        "distribution": {
            "edges": EDGES,
            "all": distribution(sample),
            "similar": distribution(sample, r["current_drawdown"]),
        },
        "exceedance": {
            "depths": DEPTHS,
            "all": exceedance(sample),
            "similar": exceedance(sample, r["current_drawdown"]),
        },
        "barriers": [{
            "threshold": d,
            "frequency": r["unconditional"][d],
            "interval_90": r["unconditional_interval_90"][d],
            "conditional_frequency": conditional.get(d),
            "conditional_interval_90": intervals.get(d),
            "already_breached": d in r["already_breached"],
        } for d in THRESHOLDS],
    }


def main():
    try:
        text = json.dumps(build(), allow_nan=False)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(text, encoding="utf-8")
        print("Drawdown frequencies rebuilt")
    except Exception as exc:
        print("drawdown:", type(exc).__name__, exc, flush=True)
        try:
            text = CACHE.read_text(encoding="utf-8")
            json.loads(text)
            print("Reusing last published drawdown frequencies")
        except (OSError, ValueError):
            TARGET.unlink(missing_ok=True)
            print("No drawdown frequencies available; monitor stays NA")
            return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
