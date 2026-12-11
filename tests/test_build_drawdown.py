import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from asymmetrica.drawdown import Observation  # noqa: E402
from build_drawdown import DEPTHS, EDGES, distribution, exceedance  # noqa: E402


def test_distribution_bins_depths_and_filters_by_current_drawdown():
    sample = [Observation(0, 100, .01, .02), Observation(1, 100, .02, .15),
              Observation(2, 100, .30, .62), Observation(3, 100, .03, .149)]
    everything = distribution(sample)
    assert everything["count"] == 4 and len(everything["shares"]) == len(EDGES)
    assert everything["shares"][0] == .25      # 2% falls in 0-5%
    assert everything["shares"][2] == .25      # 14.9% falls in 10-15%
    assert everything["shares"][3] == .25      # 15% opens the 15-20% bin
    assert everything["shares"][-1] == .25     # 62% falls in the open 50%+ bin
    assert abs(sum(everything["shares"]) - 1) < 1e-12
    near = distribution(sample, current=.02, bandwidth=.05)
    assert near["count"] == 3 and near["shares"][-1] == 0
    assert distribution(sample, current=.9, bandwidth=.01) is None


def test_exceedance_is_share_reaching_each_depth():
    sample = [Observation(0, 100, .01, .02), Observation(1, 100, .02, .15),
              Observation(2, 100, .30, .62), Observation(3, 100, .03, .149)]
    curve = exceedance(sample)
    assert len(curve) == len(DEPTHS) and curve[0] == 1
    assert curve[DEPTHS.index(.15)] == .5      # 15% and 62% reach 15%
    assert curve[DEPTHS.index(.6)] == .25
    assert all(a >= b for a, b in zip(curve, curve[1:]))
    assert exceedance(sample, current=.02, bandwidth=.05)[-1] == 0
    assert exceedance(sample, current=.9, bandwidth=.01) is None
