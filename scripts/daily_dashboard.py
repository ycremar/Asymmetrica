"""Collect latest public FRED observations and render a Markdown dashboard."""
import csv
import io
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen, Request

SERIES = {
    "SP500": ("S&P 500", "points"),
    "NASDAQCOM": ("Nasdaq Composite", "points"),
    "VIXCLS": ("VIX", "points"),
    "DGS10": ("10Y Treasury", "%"),
    "DFII10": ("10Y real yield", "%"),
    "BAMLH0A0HYM2": ("High-yield OAS", "%"),
    "SOFR": ("SOFR", "%"),
    "IORB": ("IORB", "%"),
    "WRESBAL": ("Bank reserves", "USD millions"),
    "NFCI": ("Financial conditions", "index"),
}


def fetch(series):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    with urlopen(Request(url, headers={"User-Agent": "Asymmetrica research"}), timeout=20) as response:
        rows = list(csv.reader(io.StringIO(response.read().decode("utf-8"))))
    values = []
    for row in rows[1:]:
        try:
            values.append((row[0], float(row[1])))
        except (ValueError, IndexError):
            continue
    return sorted(values)


def main():
    now = datetime.now(timezone.utc)
    lines = ["# Asymmetrica | Daily intelligence", "",
             f"Retrieved: {now.isoformat()}",
             "Public observations; release lags apply. Not a live closing tape.", "",
             "| Signal | Latest | Prior observation change | Observation date | Age (days) | Source |",
             "|---|---:|---:|---|---:|---|"]
    for series, (name, unit) in SERIES.items():
        source = f"[FRED](https://fred.stlouisfed.org/series/{series})"
        try:
            rows = fetch(series)
            date, value = rows[-1]
            age = (now.date() - datetime.fromisoformat(date).date()).days
            change = f"{value-rows[-2][1]:+.3f}" if len(rows)>1 else "NA"
            lines.append(f"| {name} | {value:,.3f} {unit} | {change} | {date} | {age} | {source} |")
        except Exception as exc:
            print(f"{series}: {type(exc).__name__}")
            lines.append(f"| {name} | NA | NA | NA | NA | {source} |")
    lines += ["", "## Drawdown monitor", "",
              "Fixed 2026 anchor: not verified. Barrier probabilities: NA (not calibrated).",
              "", "## Research radar", "",
              "[AI Venture](../research/ai-venture/README.md) · [Longevity](../research/longevity/README.md)",
              "", "Daily news, prediction markets and earnings revisions are not yet automated."]
    target = Path("dashboard/latest.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
