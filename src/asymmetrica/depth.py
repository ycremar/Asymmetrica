"""Exploratory distribution forecasts of fixed-anchor drawdown depth."""
from math import fsum, isfinite
from statistics import mean

from .drawdown import Observation
from .evaluation import block_bootstrap


def crps(depths, actual):
    """Exact CRPS for an equal-weight empirical distribution, in depth units."""
    values = sorted(depths)
    n = len(values)
    if not n or not 0 <= actual <= 1 or any(not 0 <= v <= 1 for v in values):
        raise ValueError("expected depths in [0, 1] and a nonempty sample")
    # E|X-y| - E|X-X'|/2. Sorted ranks avoid a quadratic pairwise sum.
    return fsum(abs(x - actual) - (2*i + 1 - n)*x/n
                for i, x in enumerate(values)) / n


def distributions(train, current, bandwidth=.05, min_matches=5):
    """Map each historical additional loss onto the forecast origin's close."""
    if not 0 <= current < 1 or min_matches < 1 or not train or not (
            isfinite(bandwidth) and bandwidth > 0):
        raise ValueError("invalid sample or parameters")
    near = [o for o in train if abs(o.current_drawdown - current) <= bandwidth]
    chosen = near if len(near) >= min_matches else train
    reference, rebased = [], []
    for o in chosen:
        if not 0 <= o.current_drawdown <= o.forward_drawdown <= 1 or o.current_drawdown == 1:
            raise ValueError("invalid training observation")
        reference.append(max(current, o.forward_drawdown))
        extra = (o.forward_drawdown - o.current_drawdown) / (1 - o.current_drawdown)
        rebased.append(current + (1 - current) * extra)
    return reference, rebased, len(near)


def evaluate(series, sample: list[Observation], horizon=252, stride=21,
             min_train=24, draws=1000):
    """Paired, expanding-window evaluation. Retain origin order for resampling."""
    if min(horizon, stride, min_train, draws) < 1 or any(
            b.index-a.index != stride for a, b in zip(sample, sample[1:])):
        raise ValueError("expected a regular origin grid and positive parameters")
    rows = []
    for origin in sample:
        train = [s for s in sample if s.index + horizon <= origin.index]
        if len(train) < min_train:
            continue
        base, candidate, n = distributions(train, origin.current_drawdown)
        day = str(series.rows[origin.index][0])
        rows.append((day, crps(base, origin.forward_drawdown),
                     crps(candidate, origin.forward_drawdown), n < 5))

    def summarize(group):
        if not group:
            return None
        gaps = [b-a for _, a, b, _ in group]
        block = (horizon + stride - 1) // stride
        ci = block_bootstrap(gaps, lambda x: sum(x)/len(x), block, draws) if (
            len(group) >= 2 * block) else None
        return dict(first=group[0][0], last=group[-1][0], origins=len(group),
                    fallbacks=sum(r[3] for r in group),
                    reference=mean(r[1] for r in group),
                    rebased=mean(r[2] for r in group), gap=mean(gaps),
                    interval_90=ci)

    return {"full": summarize(rows),
            "since_2000": summarize([r for r in rows if r[0] >= "2000-01-01"])}
