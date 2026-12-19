"""Independent source adapters for public market and macro observations.

Each series lists the publisher's own feed first and FRED last, so one
provider outage does not blank the tile. Every adapter returns
((iso_date, value), source_name, source_url).

FRED note: fred.stlouisfed.org drops requests that carry a browser-style
"Mozilla/..." User-Agent and takes ~10 s to answer, so FRED calls use the
default urllib agent and a generous timeout.
"""
import csv
import io
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from math import isfinite
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BROWSER = {"User-Agent": "Mozilla/5.0 (compatible; Asymmetrica research)",
           "Accept": "*/*"}
FRED_PAGE = "https://fred.stlouisfed.org/series/"
DDP = "https://www.federalreserve.gov/datadownload/Output.aspx?"
# Federal Reserve Board Data Download Program packages. The Board has
# announced the DDP will be retired in 2027; FRED remains the fallback.
DDP_SERIES = {
    "IORB": ("PRATES", "c27939ee810cb2e929a920a6bd77d9f6", "RESBM_N.D"),
    "WRESBAL": ("H41", "f52e72511be65e16f71d4f5858951312", "RESH4R_XAW_N.WW"),
}


def today():
    return datetime.now(timezone.utc).date()


def request(url, headers=BROWSER, timeout=20):
    with urlopen(Request(url, headers=headers), timeout=timeout) as response:
        return response.read().decode("utf-8-sig")


def iso(text):
    """Accept YYYY-MM-DD (optionally with a time) or MM/DD/YYYY."""
    text = str(text).strip()
    if "/" in text:
        return datetime.strptime(text[:10], "%m/%d/%Y").date()
    return date.fromisoformat(text[:10])


def latest(rows):
    """Most recent finite observation that is not dated in the future."""
    valid = []
    for d, v in rows:
        try:
            day = iso(d)
            value = float(str(v).replace(",", ""))
        except (ValueError, TypeError):
            continue
        if isfinite(value) and day <= today():
            valid.append((day.isoformat(), value))
    if not valid:
        raise ValueError("no valid observations")
    return max(valid, key=lambda x: x[0])


# --- parsers (pure functions over response text; covered by tests) ---------

def parse_treasury(text, field):
    rows = []
    for element in ET.fromstring(text).iter():
        if element.tag.endswith("}properties"):
            fields = {x.tag.split("}")[-1]: x.text for x in element}
            rows.append((fields.get("NEW_DATE"), fields.get(field)))
    return latest(rows)


def parse_sofr(text):
    return latest((r["effectiveDate"], r["percentRate"])
                  for r in json.loads(text)["refRates"])


def parse_cboe(text):
    rows = csv.DictReader(io.StringIO(text))
    return latest((r.get("DATE"), r.get("CLOSE")) for r in rows)


def parse_nasdaq(text):
    payload = json.loads(text)
    if payload.get("status", {}).get("rCode") != 200 or not payload.get("data"):
        raise ValueError("Nasdaq returned no data")
    rows = payload["data"]["tradesTable"]["rows"]
    return latest((r.get("date"), r.get("close")) for r in rows)


def parse_chicago_fed(text):
    rows = csv.DictReader(io.StringIO(text))
    return latest((r.get("Friday_of_Week"), r.get("NFCI")) for r in rows)


def parse_ddp(text, identifier):
    """Board DDP CSV: header rows, one of which holds series identifiers."""
    rows = list(csv.reader(io.StringIO(text)))
    header = next(r for r in rows if r and r[0].strip() == "Time Period")
    column = header.index(identifier)
    body = rows[rows.index(header) + 1:]
    return latest((r[0], r[column]) for r in body if len(r) > column)


def parse_fred_csv(text):
    rows = csv.reader(io.StringIO(text))
    next(rows)
    return latest((r[0], r[1]) for r in rows if len(r) >= 2)


def parse_fred_api(text):
    return latest((r["date"], r["value"])
                  for r in json.loads(text)["observations"])


# --- adapters --------------------------------------------------------------

def treasury(series):
    real = series == "DFII10"
    kind = ("daily_treasury_real_yield_curve" if real
            else "daily_treasury_yield_curve")
    url = ("https://home.treasury.gov/resource-center/data-chart-center/"
           "interest-rates/pages/xml?" + urlencode(
               {"data": kind, "field_tdr_date_value": today().year}))
    field = "TC_10YEAR" if real else "BC_10YEAR"
    return parse_treasury(request(url), field), "US Treasury", url


def sofr():
    url = "https://markets.newyorkfed.org/api/rates/secured/sofr/last/10.json"
    return parse_sofr(request(url)), "New York Fed", url


def cboe_vix():
    url = ("https://cdn.cboe.com/api/global/us_indices/daily_prices/"
           "VIX_History.csv")
    return (parse_cboe(request(url)), "Cboe",
            "https://www.cboe.com/tradable_products/vix/vix_historical_data/")


def nasdaq_composite():
    url = "https://api.nasdaq.com/api/quote/COMP/historical?" + urlencode(dict(
        assetclass="index", fromdate=today() - timedelta(days=14),
        todate=today(), limit=20))
    return (parse_nasdaq(request(url)), "Nasdaq",
            "https://www.nasdaq.com/market-activity/index/comp/historical")


def chicago_fed_nfci():
    url = ("https://www.chicagofed.org/-/media/publications/nfci/"
           "nfci-data-series-csv.csv")
    return (parse_chicago_fed(request(url)), "Chicago Fed",
            "https://www.chicagofed.org/research/data/nfci/current-data")


def fed_board(series):
    release, package, identifier = DDP_SERIES[series]
    url = DDP + urlencode(dict(
        rel=release, series=package, lastobs=10, filetype="csv",
        label="include", layout="seriescolumn", type="package"))
    return parse_ddp(request(url), identifier), "Federal Reserve Board", url


def fred_api(series):
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise ValueError("FRED API key not configured")
    url = "https://api.stlouisfed.org/fred/series/observations?" + urlencode(
        dict(series_id=series, api_key=key, file_type="json",
             sort_order="desc", limit=20))
    return (parse_fred_api(request(url, headers={}, timeout=30)),
            "FRED API", FRED_PAGE + series)


def fred_csv(series):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?" + urlencode(
        dict(id=series, cosd=today() - timedelta(days=120)))
    return (parse_fred_csv(request(url, headers={}, timeout=45)),
            "FRED", FRED_PAGE + series)


def parse_fred_table(text):
    """FRED table data pages use both visible cells and deferred data rows."""
    cells = re.findall(
        r'<th\b[^>]*>\s*(\d{4}-\d\d-\d\d)\s*</th>\s*<td\b[^>]*>([^<]+)</td>',
        text, re.I)
    deferred = re.findall(r'^\s*#(\d{4}-\d\d-\d\d)\|([^\s<]+)', text, re.M)
    return latest(cells + deferred)


def fred_table(series):
    url = "https://fred.stlouisfed.org/data/" + series + ".txt"
    return parse_fred_table(request(url, headers={}, timeout=30)), "FRED table", url


DIRECT = {
    "NASDAQCOM": nasdaq_composite,
    "VIXCLS": cboe_vix,
    "DGS10": lambda: treasury("DGS10"),
    "DFII10": lambda: treasury("DFII10"),
    "SOFR": sofr,
    "IORB": lambda: fed_board("IORB"),
    "WRESBAL": lambda: fed_board("WRESBAL"),
}
# The Chicago Fed's own CSV has been observed months stale, so it is only
# consulted after FRED.
LAST_RESORT = {"NFCI": chicago_fed_nfci}
WEEKLY = {"WRESBAL", "NFCI"}


def providers(series):
    """Adapters for a series, in order of preference."""
    if series in DIRECT:
        yield DIRECT[series]
    if os.environ.get("FRED_API_KEY"):
        yield lambda: fred_api(series)
    yield lambda: fred_csv(series)
    if series in {"SP500", "NFCI", "BAMLH0A0HYM2"}:
        yield lambda: fred_table(series)
    if series in LAST_RESORT:
        yield LAST_RESORT[series]


def age_days(day):
    return (today() - date.fromisoformat(day)).days


def is_fresh(series, day):
    return age_days(day) <= (10 if series in WEEKLY else 4)


def observe(series, log=print):
    """Newest observation across adapters, stopping at the first fresh one.

    A source that answers with stale data does not end the search, so a
    frozen feed cannot mask a current one. Failures are logged, never
    replaced with invented values. Returns None if every adapter fails.
    """
    best = None
    for adapter in providers(series):
        try:
            result = adapter()
        except Exception as exc:
            log(f"{series}: {type(exc).__name__} {exc}")
            continue
        if best is None or result[0][0] > best[0][0]:
            best = result
        if is_fresh(series, best[0][0]):
            break
    return best
