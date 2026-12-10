import pytest
from asymmetrica.drawdown import observations, survival


def test_fixed_anchor_and_future_label():
    sample = observations([100, 90, 80, 110, 70], lookback=2,
                          horizon=2, stride=1)
    assert sample[0].anchor == 100
    assert sample[0].current_drawdown == pytest.approx(.1)
    assert sample[0].forward_drawdown == pytest.approx(.2)
    assert sample[1].anchor == 90
    assert sample[1].forward_drawdown == pytest.approx(1 - 70/90)


def test_no_partial_horizons():
    assert observations([100, 90, 80], lookback=2, horizon=2) == []


def test_monotone_survival():
    sample = observations([100, 90, 80, 110, 70], 2, 2, 1)
    assert list(survival(sample, [.1, .2, .3]).values()) == [1, 1, 0]


def test_empty_condition():
    with pytest.raises(ValueError):
        survival([], [.2])


def test_invalid_prices():
    with pytest.raises(ValueError):
        observations([100, 0], 1, 1)
