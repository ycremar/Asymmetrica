from datetime import date

import pytest
from asymmetrica.data import audit, load_closes, parse_closes


def rows(*pairs, close="close"):
    return [{"date": d, close: v} for d, v in pairs]


def test_sorts_and_counts_missing_without_filling():
    series = parse_closes(rows(("2026-01-06", "102"), ("2026-01-05", "100"),
                               ("2026-01-07", "."), ("2026-01-08", "")))
    assert series.rows == ((date(2026, 1, 5), 100.0), (date(2026, 1, 6), 102.0))
    assert series.missing == 2
    assert series.closes == [100.0, 102.0]


def test_fred_export_columns(tmp_path):
    path = tmp_path / "SP500.csv"
    path.write_text("observation_date,SP500\n2026-01-05,100\n2026-01-06,\n")
    assert load_closes(path).rows == ((date(2026, 1, 5), 100.0),)


@pytest.mark.parametrize("bad", [
    rows(("2026-01-05", "100"), ("2026-01-05", "101")),
    rows(("2026-01-05", "0")),
    rows(("2026-01-05", "-3")),
    rows(("2026-01-05", "inf")),
    rows(("2026-01-05", "abc")),
    rows(("not-a-date", "100")),
    rows(("2026-01-07", ".")),
    [{"date": "2026-01-05", "open": "1", "high": "2"}],
])
def test_rejects_corrupt_input(bad):
    with pytest.raises(ValueError):
        parse_closes(bad)


def test_until_is_point_in_time():
    series = parse_closes(rows(("2026-01-05", "100"), ("2026-01-06", "101")))
    assert series.until(date(2026, 1, 5)).closes == [100.0]


def test_audit_reports_gaps_and_weekends():
    series = parse_closes(rows(("2026-01-02", "100"), ("2026-01-03", "100"),
                               ("2026-01-05", "101"), ("2026-01-20", "102")))
    coverage = audit(series)
    assert (coverage.first, coverage.last, coverage.sessions) == (
        date(2026, 1, 2), date(2026, 1, 20), 4)
    assert coverage.weekend_dates == (date(2026, 1, 3),)
    assert coverage.gaps == ((date(2026, 1, 5), date(2026, 1, 20), 15),)
    assert coverage.as_dict()["calendar_gaps"][0]["days"] == 15
