"""Publish unvalidated V0 historical barrier-touch frequencies for the site.

Index history is fetched at build time and used only to derive frequencies;
no price history is written to the site. On any failure the last published
file is reused, and if there is none the monitor stays NA.
"""
import csv
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from asymmetrica.data import parse_closes  # noqa: E402
from drawdown_baseline import THRESHOLDS, report  # noqa: E402
from providers import FRED_PAGE, request  # noqa: E402

SERIES = "SP500"
CACHE = Path(".market-cache/drawdown.json")
TARGET = Path("site/drawdown.json")


def build():
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?" + urlencode(
        dict(id=SERIES))
    series = parse_closes(csv.DictReader(io.StringIO(
        request(url, headers={}, timeout=90))))
    r = report(series)
    return {
        "status": "unvalidated_historical_frequency",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "series": SERIES, "source": "FRED", "source_url": FRED_PAGE + SERIES,
        "as_of": r["as_of"],
        "window": [r["coverage"]["first"], r["coverage"]["last"]],
        "sessions": r["coverage"]["sessions"],
        "labelled_observations": r["historical_sample_count"],
        "approx_independent_windows": r["approx_independent_windows"],
        "anchor_type": r["anchor_type"],
        "current_drawdown": r["current_drawdown"],
        "barriers": [{
            "threshold": d,
            "frequency": r["unconditional"][d],
            "interval_90": r["unconditional_interval_90"][d],
            "already_breached": d in r["already_breached"],
        } for d in THRESHOLDS],
    }


def main():
    try:
        text = json.dumps(build(), allow_nan=False)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(text, encoding="utf-8")
        print("Drawdown frequencies rebuilt")
    except Exception as exc:
        print("drawdown:", type(exc).__name__, exc, flush=True)
        try:
            text = CACHE.read_text(encoding="utf-8")
            json.loads(text)
            print("Reusing last published drawdown frequencies")
        except (OSError, ValueError):
            TARGET.unlink(missing_ok=True)
            print("No drawdown frequencies available; monitor stays NA")
            return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
