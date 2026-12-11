import pytest
from asymmetrica.allocation import periods, summary, weights
from asymmetrica.voldistance import Record


def record(index, model, base):
    return Record(index, .2, 0, {"m": model, "unconditional": base})


def test_weight_cuts_exposure_only_when_model_exceeds_base_rate():
    w = weights([record(0, .1, .2), record(1, .4, .2), record(3, 0, .2)],
                "m", .2, breached=[2])
    assert w == {0: 1.0, 1: .5, 2: .2, 3: 1.0}


def test_breached_origin_before_any_record_gets_no_weight():
    assert weights([record(5, .4, .2)], "m", .2, breached=[1]) == {5: .5}


def test_weight_applies_from_the_next_session_and_costs_turnover():
    closes = [100, 110, 99, 99]
    cash = [100, 100, 100, 100]
    chunks = periods(closes, cash, {1: 0.0}, 0, 3, cost=.01)
    flat = [r for chunk in chunks for r in chunk]
    assert flat[0][0] == pytest.approx(.10)      # fully invested before origin
    assert flat[1][0] == pytest.approx(-.01)     # in cash, pays the switch
    assert flat[2][0] == pytest.approx(0.0)
    assert len(chunks) == 2


def test_summary_of_always_invested_strategy_matches_market():
    closes = [100 * (1.01 if i % 3 else .98) ** i for i in range(60)]
    cash = [100 * 1.0001 ** i for i in range(60)]
    s = summary(periods(closes, cash, {}, 0, 59), block=2, draws=20)
    assert s["beta"] == pytest.approx(1.0)
    assert s["alpha_annual"] == pytest.approx(0.0, abs=1e-9)
    assert s["sharpe_gap"] == pytest.approx(0.0)


def test_invalid_range_is_rejected():
    with pytest.raises(ValueError):
        periods([1, 2], [1, 2], {}, 1, 1)
