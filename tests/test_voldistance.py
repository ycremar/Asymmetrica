from math import erfc, log, sqrt

import pytest
from asymmetrica.voldistance import (MODELS, State, analytic, compare,
                                     distance, reliability, score, states)


def state(index, current, forward, close=None, vol=.01):
    close = 100 * (1 - current) if close is None else close
    return State(index, 100.0, close, current, forward, vol, vol, vol)


def test_states_use_only_past_returns_for_volatility():
    closes = [100, 110, 100, 110, 100, 50, 100]
    a = states(closes, lookback=3, horizon=2, stride=1)
    b = states(closes[:5] + [500, 1], lookback=3, horizon=2, stride=1)
    assert [s.index for s in a] == [2, 3, 4]
    assert [(s.vol_long, s.vol_year) for s in a] == [
        (s.vol_long, s.vol_year) for s in b]
    assert a[0].vol_long == pytest.approx(abs(log(1.1)))
    assert a[2].forward_drawdown == pytest.approx(1 - 50 / 110)


def test_blend_averages_quarter_and_long_variance():
    s = State(0, 100, 100, 0, 0, vol_long=.03, vol_year=.5, vol_quarter=.04)
    assert s.sigma("blend") == pytest.approx(sqrt((.03**2 + .04**2) / 2))
    with pytest.raises(ValueError):
        s.sigma("other")


def test_distance_and_analytic_probability():
    s = state(0, 0, 0, vol=.01)
    z = distance(s, .2, "year", horizon=100)
    assert z == pytest.approx(log(1 / .8) / (.01 * 10))
    assert analytic(z) == pytest.approx(erfc(z / sqrt(2)))
    assert analytic(0) == 1.0 and analytic(-1) == 1.0
    assert analytic(1) > analytic(2) > 0
    assert distance(state(0, 0, 0, vol=0), .2, "year") == float("inf")


def test_compare_purges_and_skips_breached_pairs():
    sample = [state(0, 0, .30), state(5, 0, .30), state(10, 0, 0),
              state(15, .25, .40), state(16, 0, 0)]
    records = compare(sample, [.2], horizon=10, min_train=2, min_matches=1,
                      min_pairs=1)
    assert [r.index for r in records] == [16]
    r = records[0]
    assert set(r.probabilities) == set(MODELS)
    assert r.probabilities["unconditional"] == 1.0  # index 10 not yet realized
    assert r.probabilities["calibrated_year"] == 1.0
    assert r.outcome == 0


def test_calibrated_falls_back_to_analytic_when_pairs_are_sparse():
    sample = [state(0, 0, .30), state(5, 0, .30), state(20, 0, 0)]
    r = compare(sample, [.2], horizon=10, min_train=2, min_pairs=3)[0]
    assert r.probabilities["calibrated_long"] == r.probabilities["analytic_long"]


def test_score_gap_sign_and_reliability():
    sample = [state(i, 0, .30 if i // 10 % 2 else 0,
                    vol=.2 if i // 10 % 2 else .001)
              for i in range(0, 400, 10)]
    records = compare(sample, [.2], horizon=10, min_train=2)
    table = score(records, block=2, draws=50)["pooled"]["models"]
    assert table["analytic_year"]["gap_vs_unconditional"] < 0
    assert "gap_vs_unconditional" not in table["unconditional"]
    bands = reliability(records, "analytic_year")
    assert sum(b["pairs"] for b in bands) == len(records)


def test_open_origins_are_forecast_but_never_scored_or_trained_on():
    closes = [100.0] * 5 + [100, 90, 100, 90, 100, 90]
    closed = states(closes, lookback=3, horizon=4, stride=1)
    opened = states(closes, lookback=3, horizon=4, stride=1, include_open=True)
    assert opened[:len(closed)] == closed
    assert [s.forward_drawdown for s in opened[len(closed):]] == [None] * 4
    sample = [state(0, 0, .30), state(5, 0, .30),
              State(20, 100.0, 100.0, 0.0, None, .01, .01, .01)]
    records = compare(sample, [.2], horizon=10, min_train=2)
    assert records[0].outcome is None
    with pytest.raises(ValueError, match="unlabelled"):
        score(records, block=2, draws=5)
