import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from supplier_cash import ROOT, calculate, comparison  # noqa: E402


def test_comparison_is_paired_and_uses_gross_cash_purchases():
    rows = {r["entity"]: r for r in comparison()}
    assert len(rows) == 7
    assert rows["JBL"]["cash"] == 424
    assert rows["JBL"]["prior_cash"] == 228
    assert rows["AAOI"]["cash"] == -778.802
    assert rows["DHR"]["cash"] == 3981
    assert rows["RGEN"]["change_pp"] == pytest.approx(.5437433)
    assert rows["MRVI"]["prior_cash"] == -45.106
    for key, value in [("ppe", "-1"), ("revenue", "0"), ("prior_cfo", "NaN"),
                       ("reported", "2025-12-16"), ("source_url", "")]:
        with pytest.raises(ValueError):
            calculate(dict(rows["JBL"], **{key: value}))


def test_evidence_shape_and_order_source():
    for track in ("ai-venture", "longevity"):
        with (ROOT / "research" / track / "evidence.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        assert all(None not in r and r["caveat"] for r in rows)
        for row in rows:
            if row["entity"] == "DHR" and row["metric"] == "bioprocessing orders growth":
                assert row["verification"] == "secondary-only"
