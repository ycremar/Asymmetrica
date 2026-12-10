"""Build public snapshot with provider failover and last-known-good cache."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from daily_dashboard import SERIES
from providers import providers

CACHE = Path(".market-cache/last-good.json")
# Third-party series may require redistribution permission. Fetch only government
# series for public output until the remaining licenses have been verified.
PUBLIC = {"DGS10","DFII10","SOFR","IORB","WRESBAL","NFCI"}

def collect(entry, previous):
    series, (name, unit) = entry
    item = dict(series=series, name=name, unit=unit, value=None, date=None,
                source=None, source_url=None, status="unavailable", age_days=None)
    if series not in PUBLIC:
        item["status"] = "license_pending"
        return item
    old = previous.get(series, {})
    for adapter in providers(series):
        try:
            (day,value), source,url = adapter()
            if old.get("date") and day < old["date"]:
                continue
            age = (datetime.now(timezone.utc).date()-date.fromisoformat(day)).days
            item.update(value=value,date=day,source=source,source_url=url,
                        age_days=age,status="delayed" if age> (10 if series in ("WRESBAL","NFCI") else 4) else "observed")
            return item
        except Exception as exc:
            print(series, type(exc).__name__, flush=True)
    if old.get("value") is not None and old.get("date"):
        item.update(old)
        item["status"]="cached"
        item["age_days"]=(datetime.now(timezone.utc).date()-date.fromisoformat(old["date"])).days
    return item

def main():
    try:
        previous=json.loads(CACHE.read_text())
    except (OSError, ValueError):
        previous={}
    with ThreadPoolExecutor(max_workers=5) as pool:
        metrics=list(pool.map(lambda e:collect(e,previous), SERIES.items()))
    for m in metrics:
        if m["value"] is not None:
            previous[m["series"]]=m
    CACHE.parent.mkdir(parents=True,exist_ok=True)
    CACHE.write_text(json.dumps(previous,allow_nan=False))
    count=sum(m["value"] is not None for m in metrics)
    status="unavailable" if not count else "partial" if any(m["status"]!="observed" for m in metrics) else "ok"
    target=Path("site/snapshot.json")
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(dict(retrieved_at=datetime.now(timezone.utc).isoformat(),status=status,metrics=metrics),allow_nan=False),encoding="utf-8")
    print(f"Published {count}/{len(metrics)} observations (including cached values)")

if __name__=="__main__":
    main()
