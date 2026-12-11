import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fetch_french import market_index  # noqa: E402

SAMPLE = """This file was created by using the 202610 CRSP database.
The Tbill return is the simple daily rate.

,Mkt-RF,SMB,HML,RF
19260701,    0.09,   -0.23,   -0.28,    0.01
19260702,   -1.01,   -0.34,   -0.03,    0.01

Copyright 2026 Eugene F. Fama and Kenneth R. French
"""


def test_compounds_market_return_and_skips_preamble_and_footer():
    rows = market_index(SAMPLE)
    assert [r[0] for r in rows] == [date(1926, 7, 1), date(1926, 7, 2)]
    assert rows[0][1] == pytest.approx(100 * 1.001)
    assert rows[1][1] == pytest.approx(100 * 1.001 * 0.99)
    assert rows[1][2] == pytest.approx(100 * 1.0001 ** 2)


def test_missing_return_is_an_error():
    with pytest.raises(ValueError, match="missing"):
        market_index(SAMPLE.replace("   -1.01", "  -99.99"))


def test_out_of_order_dates_are_an_error():
    with pytest.raises(ValueError, match="increasing"):
        market_index(SAMPLE.replace("19260702", "19260701"))


def test_header_is_required():
    with pytest.raises(ValueError, match="header"):
        market_index("19260701, 0.09, 0.01\n")
