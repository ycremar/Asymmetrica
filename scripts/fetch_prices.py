"""Download a FRED daily series to data/raw/ (gitignored) with provenance.

Run: python scripts/fetch_prices.py [SP500]
FRED carries roughly ten years of S&P 500 history; index levels are licensed
by S&P Dow Jones Indices, so the file stays local and is never committed.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from providers import FRED_PAGE, request


def main():
    p = argparse.ArgumentParser()
    p.add_argument("series", nargs="?", default="SP500")
    p.add_argument("--out", default="data/raw")
    args = p.parse_args()
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?" + urlencode(
        dict(id=args.series))
    text = request(url, headers={}, timeout=90)
    header, *lines = text.strip().splitlines()
    if len(header.split(",")) != 2 or not lines:
        raise SystemExit("unexpected response from FRED")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{args.series}.csv"
    target.write_text("date,close\n" + "\n".join(lines) + "\n", encoding="utf-8")
    (out / f"{args.series}.meta.json").write_text(json.dumps({
        "series": args.series, "source": "FRED", "source_url": url,
        "reference": FRED_PAGE + args.series,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "rows": len(lines), "transformations": ["renamed columns to date,close"],
        "status": "raw; missing values retained as blanks",
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{target}: {len(lines)} rows, {lines[0][:10]} to {lines[-1][:10]}")


if __name__ == "__main__":
    main()
