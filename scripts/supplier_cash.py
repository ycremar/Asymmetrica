"""Build the dated research comparison from each track's primary-source data."""
import csv
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def calculate(row):
    """CFO less cash PP&E, USD millions. No netting of disposals or M&A."""
    if date.fromisoformat(row["reported"]) < date.fromisoformat(row["period_end"]):
        raise ValueError("report precedes period end")
    if int(row["months"]) not in (3, 6, 9, 12) or not row["source_url"].startswith("https://"):
        raise ValueError("invalid period or source")

    def period(prefix):
        revenue, cfo, ppe = (Decimal(row[prefix + k]) for k in ("revenue", "cfo", "ppe"))
        if not all(x.is_finite() for x in (revenue, cfo, ppe)) or revenue <= 0 or ppe < 0:
            raise ValueError("expected positive sales and unsigned PP&E payments")
        return cfo - ppe, 100 * (cfo - ppe) / revenue

    cash, margin = period("")
    prior, previous = period("prior_")
    return dict(row, cash=float(cash), prior_cash=float(prior), margin=float(margin),
                change_pp=float(margin - previous))


def comparison():
    results = []
    for track in ("ai-venture", "longevity"):
        with (ROOT / "research" / track / "cash-2026-12.csv").open(
                newline="", encoding="utf-8") as handle:
            results.extend(dict(calculate(row), track=track) for row in csv.DictReader(handle))
    return results


if __name__ == "__main__":
    print(json.dumps(comparison(), indent=2, allow_nan=False))
