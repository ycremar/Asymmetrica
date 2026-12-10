"""Empirical fixed-anchor forward barrier-touch baseline.

Observations are trading-session closes; no price adjustment is performed here.
Use a consistent price index, not a mixture of price and total-return indices.
"""
from dataclasses import dataclass
from math import isfinite
from collections.abc import Sequence


@dataclass(frozen=True)
class Observation:
    index: int
    anchor: float
    current_drawdown: float
    forward_drawdown: float


def observations(closes: Sequence[float], lookback: int = 252,
                 horizon: int = 252, stride: int = 21) -> list[Observation]:
    """Construct labels using a trailing anchor and future closes only.

    The forward label includes the origin close: a barrier already at or
    below the current close is satisfied at time zero. It does NOT count
    earlier historical touches if the index has recovered.
    """
    if min(lookback, horizon, stride) < 1:
        raise ValueError("window sizes must be positive")
    if any(not isfinite(x) or x <= 0 for x in closes):
        raise ValueError("closes must be finite and positive")
    out = []
    for i in range(lookback - 1, len(closes) - horizon, stride):
        anchor = max(closes[i-lookback+1:i+1])
        current = 1 - closes[i] / anchor
        future = 1 - min(closes[i:i+horizon+1]) / anchor
        out.append(Observation(i, anchor, current, future))
    return out


def survival(sample: Sequence[Observation], thresholds: Sequence[float],
             current_drawdown: float | None = None,
             bandwidth: float = 0.05) -> dict[float, float]:
    """Historical frequency; optionally condition by a fixed-width drawdown band.

    These overlapping observations are NOT independent. Sample frequency
    is not a calibrated forecast or a confidence interval.
    """
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    if current_drawdown is not None and not 0 <= current_drawdown < 1:
        raise ValueError("invalid current drawdown")
    if any(not 0 <= d < 1 for d in thresholds):
        raise ValueError("thresholds must be fractions in [0, 1)")
    selected = [s for s in sample if current_drawdown is None or
                abs(s.current_drawdown - current_drawdown) <= bandwidth]
    if not selected:
        raise ValueError("no matching historical observations")
    return {d: sum(s.forward_drawdown + 1e-12 >= d for s in selected)
            / len(selected) for d in sorted(set(thresholds))}
