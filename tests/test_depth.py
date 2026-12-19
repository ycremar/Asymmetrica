from datetime import date, timedelta

import pytest

from asymmetrica.data import PriceSeries
from asymmetrica.depth import crps, distributions, evaluate
from asymmetrica.drawdown import Observation


def test_empirical_crps_matches_double_sum():
    xs = [.6, .05, .2, .2]
    expected = sum(abs(x-.15) for x in xs)/4 - sum(
        abs(x-y) for x in xs for y in xs)/32
    assert crps(xs, .15) == pytest.approx(expected)
    assert crps([.3], .4) == pytest.approx(.1)
    assert crps([.2, .2], .2) == 0


@pytest.mark.parametrize("values", [[], [float("nan")], [-.1], [1.1]])
def test_invalid_depths(values):
    with pytest.raises(ValueError):
        crps(values, .3)


def test_rebase_uses_relative_loss_and_common_fallback():
    rows = [Observation(0, 100, .1, .1), Observation(1, 100, .5, .75)]
    base, candidate, matches = distributions(rows, .12)
    assert matches == 1
    assert base == [.12, .75]
    assert candidate == pytest.approx([.12, .56])
    assert distributions(rows, .12, min_matches=1) == ([.12], [.12], 1)


def test_purge_and_time_split():
    start = date(1999, 12, 28)
    series = PriceSeries(tuple((start + timedelta(days=i), 100.) for i in range(8)), 0)
    rows = [Observation(i, 100, 0, d) for i, d in enumerate([.1, .2, .8, .3, .6])]
    result = evaluate(series, rows, horizon=3, stride=1, min_train=1, draws=20)
    assert result["full"]["origins"] == 2
    assert result["full"]["first"] == "1999-12-31"
    assert result["since_2000"]["reference"] == pytest.approx(crps([.1, .2], .6))
    assert result["full"]["gap"] == 0
    assert result["full"]["interval_90"] is None
