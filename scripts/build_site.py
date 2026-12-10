import json
from datetime import datetime, timezone
from pathlib import Path
from math import isfinite
from daily_dashboard import SERIES, fetch

def main():
    metrics = []
    for series, (name, unit) in SERIES.items():
        item = dict(series=series, name=name, unit=unit, value=None, date=None)
        try:
            rows = [(d,v) for d,v in fetch(series) if isfinite(v)]
            item["date"], item["value"] = rows[-1]
        except Exception as exc:
            print(series, type(exc).__name__)
        metrics.append(item)
    if not any(m["value"] is not None for m in metrics):
        raise RuntimeError("All sources unavailable; preserve previous deployment")
    Path("site/snapshot.json").write_text(json.dumps(dict(retrieved_at=datetime.now(timezone.utc).isoformat(), metrics=metrics), allow_nan=False), encoding="utf-8")

if __name__ == "__main__":
    main()
