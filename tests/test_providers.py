import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import providers  # noqa: E402


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(providers, "today", lambda: date(2026, 12, 10))


def test_latest_skips_missing_future_and_non_finite():
    rows = [("2026-12-08", "1.5"), ("2026-12-09", "."), ("2026-12-10", "nan"),
            ("2026-12-11", "9"), ("12/07/2026", "1,234.5")]
    assert providers.latest(rows) == ("2026-12-08", 1.5)


def test_latest_requires_an_observation():
    with pytest.raises(ValueError):
        providers.latest([("2026-12-09", "")])


def test_parse_cboe():
    text = "DATE,OPEN,HIGH,LOW,CLOSE\n12/09/2026,22.7,23.3,20.4,20.73\n12/10/2026,21.7,26.5,19.8,26.23\n"
    assert providers.parse_cboe(text) == ("2026-12-10", 26.23)


def test_parse_nasdaq():
    rows = [{"date": "12/09/2026", "close": "24,063.38"},
            {"date": "12/08/2026", "close": "24,026.10"}]
    text = json.dumps({"data": {"tradesTable": {"rows": rows}},
                       "status": {"rCode": 200}})
    assert providers.parse_nasdaq(text) == ("2026-12-09", 24063.38)
    with pytest.raises(ValueError):
        providers.parse_nasdaq(json.dumps({"data": None, "status": {"rCode": 400}}))


def test_parse_ddp_selects_series_by_identifier():
    text = ('"Series Description","IOER","IORB"\n"Unit:","Percent","Percent"\n'
            '"Unique Identifier: ","P/RESBME_N.D","P/RESBM_N.D"\n'
            '"Time Period","RESBME_N.D","RESBM_N.D"\n'
            "2026-12-09,,3.90\n2026-12-10,,4.15\n")
    assert providers.parse_ddp(text, "RESBM_N.D") == ("2026-12-10", 4.15)


def test_parse_fred_csv_and_chicago_fed():
    assert providers.parse_fred_csv(
        "observation_date,SP500\n2026-12-08,7257.08\n2026-12-09,\n") == ("2026-12-08", 7257.08)
    assert providers.parse_chicago_fed(
        "Friday_of_Week,NFCI,ANFCI\n12/04/2026,-0.422,-0.4\n") == ("2026-12-04", -0.422)


def test_observe_prefers_fresh_source_over_stale_and_failed(monkeypatch):
    def broken():
        raise TimeoutError("down")
    stale = lambda: (("2026-04-24", 1.0), "Stale", "u1")
    fresh = lambda: (("2026-12-09", 2.0), "Fresh", "u2")
    never = lambda: pytest.fail("should stop at the first fresh source")
    monkeypatch.setattr(providers, "providers",
                        lambda series: iter([broken, stale, fresh, never]))
    logged = []
    assert providers.observe("SOFR", log=logged.append)[1] == "Fresh"
    assert len(logged) == 1


def test_observe_keeps_stale_value_when_nothing_newer(monkeypatch):
    stale = lambda: (("2026-04-24", 1.0), "Stale", "u1")
    monkeypatch.setattr(providers, "providers", lambda series: iter([stale]))
    assert providers.observe("SOFR", log=lambda _: None)[0] == ("2026-04-24", 1.0)
    monkeypatch.setattr(providers, "providers", lambda series: iter([]))
    assert providers.observe("SOFR") is None


def test_fred_table_includes_deferred_rows_and_ignores_missing():
    text = """<th scope="row" class="pe-5">2026-12-07</th>
    <td class="pe-5">4.21</td>
    <div id="extra-rows">
    #2026-12-08|-0.315
    #2026-12-09|.
    #2099-12-10|123
    </div>"""
    assert providers.parse_fred_table(text.split("<div")[0]) == ("2026-12-07", 4.21)
    assert providers.parse_fred_table(text) == ("2026-12-08", -0.315)
    with pytest.raises(ValueError):
        providers.parse_fred_table("Provider unavailable")
