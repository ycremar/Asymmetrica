"""Independent source adapters for public macro observations."""
import csv
import io
import json
import os
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from math import isfinite

def request(url):
    with urlopen(Request(url, headers={"User-Agent":"Mozilla/5.0 (compatible; Asymmetrica research)","Accept":"*/*"}), timeout=12) as response:
        return response.read().decode("utf-8-sig")

def latest(rows):
    valid = []
    for d,v in rows:
        try:
            day = date.fromisoformat(str(d)[:10])
            value = float(v)
            if isfinite(value) and day <= datetime.now(timezone.utc).date():
                valid.append((day.isoformat(), value))
        except (ValueError, TypeError):
            continue
    return max(valid, key=lambda x:x[0])

def treasury(series):
    real = series == "DFII10"
    kind = "daily_treasury_real_yield_curve" if real else "daily_treasury_yield_curve"
    field = "TC_10YEAR" if real else "BC_10YEAR"
    url = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?" + urlencode({"data":kind,"field_tdr_date_value":datetime.now(timezone.utc).year})
    root = ET.fromstring(request(url))
    rows = []
    for element in root.iter():
        if element.tag.endswith("}properties"):
            fields = {x.tag.split("}")[-1]:x.text for x in element}
            rows.append((fields.get("NEW_DATE"),fields.get(field)))
    return latest(rows), "US Treasury", url

def sofr():
    url = "https://markets.newyorkfed.org/api/rates/secured/sofr/last/10.json"
    rows = json.loads(request(url))["refRates"]
    return latest((r["effectiveDate"],r["percentRate"]) for r in rows), "New York Fed", url

def fred_api(series):
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise ValueError("FRED API key not configured")
    url = "https://api.stlouisfed.org/fred/series/observations?" + urlencode(dict(series_id=series,api_key=key,file_type="json",sort_order="desc",limit=20))
    rows = json.loads(request(url))["observations"]
    return latest((r["date"],r["value"]) for r in rows), "FRED API", "https://fred.stlouisfed.org/series/"+series

def fred_csv(series):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?" + urlencode(dict(id=series,cosd=f"{datetime.now(timezone.utc).year-1}-01-01"))
    rows = csv.reader(io.StringIO(request(url)))
    next(rows)
    return latest((r[0],r[1]) for r in rows if len(r)>=2), "FRED CSV", "https://fred.stlouisfed.org/series/"+series

def providers(series):
    if series in ("DGS10","DFII10"):
        yield lambda: treasury(series)
    if series == "SOFR":
        yield sofr
    if os.environ.get("FRED_API_KEY"):
        yield lambda: fred_api(series)
    yield lambda: fred_csv(series)
