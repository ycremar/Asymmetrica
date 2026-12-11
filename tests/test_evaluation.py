import pytest
from asymmetrica.drawdown import Observation
from asymmetrica.evaluation import block_bootstrap, score, walk_forward


def obs(index, current, forward):
    return Observation(index, 100.0, current, forward)


def test_training_labels_are_purged():
    # Horizon 10: index 0 and 5 are realized by origin 15; index 10 is not.
    sample = [obs(0, 0, .30), obs(5, 0, .30), obs(10, 0, .0), obs(15, 0, .0)]
    forecasts = walk_forward(sample, [.2], horizon=10, min_train=2,
                             min_matches=1)
    assert [f.index for f in forecasts] == [15]
    assert forecasts[0].train == 2
    assert forecasts[0].unconditional == 1.0
    assert forecasts[0].outcome == 0


def test_already_breached_origins_and_training_rows_are_excluded():
    sample = [obs(0, .25, .40), obs(1, 0, .0), obs(2, 0, .0), obs(20, .25, .3),
              obs(21, 0, .3)]
    forecasts = walk_forward(sample, [.2], horizon=10, min_train=2,
                             min_matches=1)
    assert [f.index for f in forecasts] == [21]
    assert forecasts[0].train == 2 and forecasts[0].unconditional == 0.0


def test_conditional_uses_band_and_falls_back_when_sparse():
    sample = [obs(0, .00, .0), obs(1, .01, .0), obs(2, .12, .3), obs(3, .13, .3),
              obs(20, .12, .3)]
    near = walk_forward(sample, [.2], horizon=10, bandwidth=.02, min_train=2,
                        min_matches=2)[0]
    assert (near.unconditional, near.conditional, near.matches) == (.5, 1.0, 2)
    sparse = walk_forward(sample, [.2], horizon=10, bandwidth=.02, min_train=2,
                          min_matches=3)[0]
    assert sparse.conditional is None


def test_score_rewards_the_better_conditional_forecast():
    sample = [obs(0, .00, .0), obs(1, .01, .0), obs(2, .12, .3), obs(3, .13, .3),
              obs(20, .12, .3), obs(21, .00, .0)]
    forecasts = walk_forward(sample, [.2], horizon=10, bandwidth=.02,
                             min_train=2, min_matches=2)
    result = score(forecasts, block=1, draws=50)[.2]
    assert result["origins"] == 2 and result["events"] == 1
    assert result["brier_unconditional"] == pytest.approx(.25)
    assert result["brier_conditional"] == pytest.approx(0)
    assert result["skill"] == pytest.approx(1)
    assert result["fallbacks_to_unconditional"] == 0


def test_bootstrap_is_reproducible_and_brackets_the_mean():
    items = [0, 1] * 30
    mean = lambda xs: sum(xs) / len(xs)
    first = block_bootstrap(items, mean, block=4, draws=300, seed=7)
    assert first == block_bootstrap(items, mean, block=4, draws=300, seed=7)
    assert first[0] <= .5 <= first[1]


def test_bootstrap_constant_series_and_undefined_statistic():
    assert block_bootstrap([3] * 10, lambda xs: sum(xs) / len(xs), 3) == (3, 3)
    assert block_bootstrap([1, 2], lambda xs: None, 1, draws=5) is None
    with pytest.raises(ValueError):
        block_bootstrap([], len, 1)
