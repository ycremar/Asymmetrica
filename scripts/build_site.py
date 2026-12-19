"""Build public snapshot with provider failover and last-known-good cache."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from daily_dashboard import SERIES
from supplier_cash import comparison
from providers import age_days as age, is_fresh, observe

CACHE = Path(".market-cache/last-good.json")
# Rights holders for third-party index data. Only the latest daily value is
# shown, with attribution and a link to the source; no history is republished.
RIGHTS = {
    "SP500": "© S&P Dow Jones Indices LLC",
    "NASDAQCOM": "© Nasdaq, Inc.",
    "VIXCLS": "© Cboe Global Markets",
    "BAMLH0A0HYM2": "© ICE Data Indices, LLC",
}


def collect(entry, previous):
    series, (name, unit) = entry
    item = dict(series=series, name=name, unit=unit, value=None, date=None,
                source=None, source_url=None, status="unavailable",
                age_days=None, rights=RIGHTS.get(series))
    old = previous.get(series, {})
    result = observe(series, log=lambda text: print(text, flush=True))
    if result and not (old.get("date") and result[0][0] < old["date"]):
        (day, value), source, url = result
        item.update(value=value, date=day, source=source, source_url=url,
                    age_days=age(day),
                    status="observed" if is_fresh(series, day) else "delayed")
        return item
    if old.get("value") is not None and old.get("date"):
        item.update(old)
        item.update(status="cached", age_days=age(old["date"]),
                    rights=RIGHTS.get(series))
    return item


def main():
    try:
        previous = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        previous = {}
    with ThreadPoolExecutor(max_workers=len(SERIES)) as pool:
        metrics = list(pool.map(lambda e: collect(e, previous), SERIES.items()))
    for m in metrics:
        if m["value"] is not None:
            previous[m["series"]] = m
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(previous, allow_nan=False))
    count = sum(m["value"] is not None for m in metrics)
    status = ("unavailable" if not count else "partial"
              if any(m["status"] != "observed" for m in metrics) else "ok")
    target = Path("site/snapshot.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(dict(
        retrieved_at=datetime.now(timezone.utc).isoformat(), status=status,
        metrics=metrics, suppliers=comparison()), allow_nan=False), encoding="utf-8")
    print(f"Published {count}/{len(metrics)} observations (including cached values)")


if __name__ == "__main__":
    main()
