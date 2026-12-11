import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_allocation  # noqa: E402
import build_research  # noqa: E402


@pytest.mark.parametrize("track", list(build_research.TRACKS))
def test_repository_ledgers_build_into_dashboard_data(track):
    data = build_research.build(track, ROOT / "research")
    ledger = data["ledger"]
    assert data["candidates"] and ledger["rows"] > 0
    assert sum(ledger["by_level"].values()) == ledger["rows"]
    assert sum(sum(v.values()) for v in ledger["by_stage"].values()) \
        == ledger["rows"]
    assert {c["judgment"] for c in data["candidates"]} \
        <= build_research.JUDGMENTS


def test_candidate_rows_are_validated():
    row = dict(candidate="X", name="X", bottleneck="b", stage="E9",
               judgment="monitor", growth_pct="", growth_basis="",
               next_test="t")
    with pytest.raises(ValueError, match="stage"):
        build_research.candidates([row])
    with pytest.raises(ValueError, match="judgment"):
        build_research.candidates([dict(row, stage="", judgment="buy")])
    ok = build_research.candidates([dict(row, stage="", growth_pct="4.5")])[0]
    assert ok["stage"] is None and ok["growth_pct"] == 4.5


def test_allocation_curves_cover_the_series_to_its_last_day():
    start, level, cash, rows = date(1996, 1, 1), 100.0, 100.0, []
    for i in range(2200):
        level *= 0.97 if 900 <= i < 915 else 1.0006 + (0.004 if i % 2 else -0.004)
        cash *= 1.0001
        rows.append((start + timedelta(days=i), level, cash))
    data = build_allocation.curves(rows, draws=5)
    points = data["points"]
    assert points[0]["market"] == points[0]["rule"] == 1.0
    assert points[-1]["date"] == data["as_of"] == str(rows[-1][0])
    first = next(i for i, r in enumerate(rows) if str(r[0]) == data["first"])
    assert points[-1]["market"] == pytest.approx(rows[-1][1] / rows[first][1])
    assert all(0 < p["weight"] <= 1 for p in points)
    assert 0 < data["current_weight"] <= 1
