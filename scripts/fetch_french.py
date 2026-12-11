"""Build a daily US market index from the Kenneth French Data Library.

Run: python scripts/fetch_french.py
Writes data/raw/FF_MKT.csv (gitignored) with provenance. `close` compounds
the daily market return (Mkt-RF + RF) from 100; `cash` compounds the daily
Treasury-bill return (RF) from 100. It is a value-weighted,
dividend-reinvested index of all CRSP US firms: a proxy for, not a copy of,
the S&P 500 price index. Reinvested dividends make its drawdowns slightly
shallower than a price index's. The exchange held Saturday sessions before
June 1952, so a 252-session window is shorter than a calendar year there.
"""
import argparse
import io
import json
import zipfile
from datetime import date, datetime, timezone
from math import isfinite
from pathlib import Path
from urllib.request import urlopen

LIBRARY = ("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/"
           "data_library.html")
URL = ("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
       "F-F_Research_Data_Factors_daily_CSV.zip")
MISSING = {"-99.99", "-999"}


def market_index(text, base=100.0):
    """Parse the daily factors CSV into [(date, market level, cash level)].

    Daily rows are those whose first field is an eight-digit date; the
    preamble and copyright footer are skipped. A missing or implausible
    return is an error rather than a silently bridged gap.
    """
    columns, rows, level, cash, previous = None, [], base, base, None
    for line in text.splitlines():
        fields = [f.strip() for f in line.split(",")]
        if columns is None:
            if "Mkt-RF" in fields and "RF" in fields:
                columns = (fields.index("Mkt-RF"), fields.index("RF"))
            continue
        stamp = fields[0]
        if len(stamp) != 8 or not stamp.isdigit():
            continue
        day = date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))
        excess, riskfree = (fields[i] for i in columns)
        if excess in MISSING or riskfree in MISSING:
            raise ValueError(f"{day}: missing return")
        change = (float(excess) + float(riskfree)) / 100
        if not isfinite(change) or change <= -1:
            raise ValueError(f"{day}: implausible return {change}")
        if previous is not None and day <= previous:
            raise ValueError(f"{day}: dates not strictly increasing")
        level *= 1 + change
        cash *= 1 + float(riskfree) / 100
        rows.append((day, level, cash))
        previous = day
    if columns is None:
        raise ValueError("no Mkt-RF/RF header found")
    if not rows:
        raise ValueError("no daily observations")
    return rows


def download():
    """Return (member name, CSV text) of the published daily factors file."""
    with urlopen(URL, timeout=90) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    member = archive.namelist()[0]
    return member, archive.read(member).decode("utf-8-sig")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data/raw")
    args = p.parse_args()
    member, text = download()
    rows = market_index(text)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "FF_MKT.csv"
    target.write_text("date,close,cash\n" + "".join(
        f"{d},{v!r},{c!r}\n" for d, v, c in rows), encoding="utf-8")
    (out / "FF_MKT.meta.json").write_text(json.dumps({
        "series": "FF_MKT", "source": "Kenneth R. French Data Library",
        "source_url": URL, "reference": LIBRARY, "member": member,
        "vintage_note": next(
            (s.strip() for s in text.splitlines() if s.strip()), ""),
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows), "units": "index, first session return applied to 100",
        "transformations": [
            "daily total return = (Mkt-RF + RF) / 100",
            "close = 100 * cumulative product of (1 + daily total return)",
            "cash = 100 * cumulative product of (1 + RF / 100)"],
        "status": "derived proxy; total-return US market, not the S&P 500",
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{target}: {len(rows)} rows, {rows[0][0]} to {rows[-1][0]}")


if __name__ == "__main__":
    main()
