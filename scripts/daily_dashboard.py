"""Collect latest public observations and render a Markdown dashboard."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from supplier_cash import comparison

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
    from providers import observe
    return observe(series, log=lambda text: print(text, flush=True))


def main():
    now = datetime.now(timezone.utc)
    lines = ["# Asymmetrica | Daily intelligence", "",
             f"Retrieved: {now.isoformat()}",
             "Public observations; release lags apply. Not a live closing tape.", "",
             "| Signal | Latest | Observation date | Age (days) | Source |",
             "|---|---:|---|---:|---|"]
    with ThreadPoolExecutor(max_workers=len(SERIES)) as pool:
        results = list(pool.map(fetch, SERIES))
    for (series, (name, unit)), result in zip(SERIES.items(), results):
        if result is None:
            lines.append(f"| {name} | NA | NA | NA | unavailable |")
            continue
        (day, value), source, url = result
        age = (now.date() - date.fromisoformat(day)).days
        lines.append(f"| {name} | {value:,.3f} {unit} | {day} | {age} | [{source}]({url}) |")
    lines += ["", "## Drawdown monitor", "",
              "Fixed 2026 anchor: not verified. Barrier probabilities: NA (not calibrated).",
              "", "## Research radar", "",
              "[AI Venture](../research/ai-venture/README.md) · [Longevity](../research/longevity/README.md)",
              "", "Daily news, prediction markets and earnings revisions are not yet automated."]
    lines += ["", "### Supplier cash review · December 19, 2026", "",
              "Operating cash flow less gross cash PP&E purchases, USD millions.",
              "Compare with the corresponding prior-year period for each issuer.", "",
              "| Issuer | Months | Period end | Cash | Margin | YoY change |",
              "|---|---:|---|---:|---:|---:|"]
    for r in comparison():
        lines.append(f"| [{r['entity']}]({r['source_url']}) | {r['months']} | "
                     f"{r['period_end']} | {r['cash']:,.2f} | {r['margin']:.2f}% | "
                     f"{r['change_pp']:+.2f} pp |")
    target = Path("dashboard/latest.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
