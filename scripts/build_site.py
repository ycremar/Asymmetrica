"""Build a dated snapshot; unavailable data must never be fabricated."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from math import isfinite
from daily_dashboard import SERIES, fetch

def collect(entry):
    series, (name, unit) = entry
    item = dict(series=series, name=name, unit=unit, value=None, date=None)
    try:
        rows = [(d,v) for d,v in fetch(series) if isfinite(v)]
        item["date"], item["value"] = rows[-1]
    except Exception as exc:
        print(series, type(exc).__name__, flush=True)
    return item

def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        metrics = list(pool.map(collect, SERIES.items()))
    count = sum(m["value"] is not None for m in metrics)
    status = "ok" if count == len(metrics) else "partial" if count else "unavailable"
    if not count:
        print("::warning::All data providers unavailable; publishing explicit missing-data state")
    target = Path("site/snapshot.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(dict(retrieved_at=datetime.now(timezone.utc).isoformat(), status=status, metrics=metrics), allow_nan=False), encoding="utf-8")

if __name__ == "__main__":
    main()
