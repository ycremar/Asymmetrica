"""Purged walk-forward evaluation and block-bootstrap intervals for V0.

Events are future-only: an origin whose barrier is already breached is not
scored for that barrier, and such observations are excluded from its
training pool. Overlapping forward windows make observations dependent, so
intervals resample contiguous blocks rather than individual observations.
"""
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import ceil

from .drawdown import Observation

EPS = 1e-12


@dataclass(frozen=True)
class Forecast:
    index: int
    threshold: float
    unconditional: float
    conditional: float | None  # None: too few matches, scored as unconditional
    train: int
    matches: int
    outcome: int


def _rate(pool: Sequence[Observation], threshold: float) -> float:
    return sum(s.forward_drawdown + EPS >= threshold for s in pool) / len(pool)


def risk_sets(train, current, threshold, bandwidth=.05):
    """Eligible and matched origins for a future-only touch of one barrier."""
    pool = [s for s in train if s.current_drawdown + EPS < threshold]
    return pool, [s for s in pool if abs(s.current_drawdown-current) <= bandwidth]


def walk_forward(sample: Sequence[Observation], thresholds: Sequence[float],
                 horizon: int = 252, bandwidth: float = 0.05,
                 min_train: int = 24, min_matches: int = 5) -> list[Forecast]:
    """Forecast each origin using only labels fully realized before it.

    Purging: a training observation is admitted only if its forward window
    has closed by the origin (index + horizon <= origin index), so no
    training label overlaps the period being forecast.
    """
    if horizon < 1 or bandwidth <= 0 or min_train < 1 or min_matches < 1:
        raise ValueError("invalid evaluation parameters")
    ordered = sorted(sample, key=lambda s: s.index)
    out = []
    for origin in ordered:
        train = [s for s in ordered if s.index + horizon <= origin.index]
        for d in sorted(set(thresholds)):
            if origin.current_drawdown + EPS >= d:
                continue
            pool, near = risk_sets(train, origin.current_drawdown, d, bandwidth)
            if len(pool) < min_train:
                continue
            out.append(Forecast(
                origin.index, d, _rate(pool, d),
                _rate(near, d) if len(near) >= min_matches else None,
                len(pool), len(near),
                int(origin.forward_drawdown + EPS >= d)))
    return out


def block_bootstrap(items: Sequence, statistic: Callable[[list], float | None],
                    block: int, draws: int = 1000, seed: int = 0,
                    level: float = 0.9) -> tuple[float, float] | None:
    """Percentile interval from a circular moving-block bootstrap.

    `items` must be in time order. Resamples where the statistic is
    undefined (returns None) are dropped; None is returned if all are.
    """
    if not items:
        raise ValueError("nothing to resample")
    if block < 1 or draws < 1 or not 0 < level < 1:
        raise ValueError("invalid bootstrap parameters")
    n, rng, stats = len(items), random.Random(seed), []
    for _ in range(draws):
        resample = []
        while len(resample) < n:
            start = rng.randrange(n)
            resample.extend(items[(start + k) % n] for k in range(block))
        value = statistic(resample[:n])
        if value is not None:
            stats.append(value)
    if not stats:
        return None
    stats.sort()
    last = len(stats) - 1
    return (stats[int((1 - level) / 2 * last)],
            stats[ceil((1 + level) / 2 * last)])


def _brier_gap(forecasts: Sequence[Forecast]) -> float | None:
    """Mean Brier(conditional) - Brier(unconditional); negative favours it."""
    if not forecasts:
        return None
    return sum(
        ((f.unconditional if f.conditional is None else f.conditional)
         - f.outcome) ** 2 - (f.unconditional - f.outcome) ** 2
        for f in forecasts) / len(forecasts)


def score(forecasts: Sequence[Forecast], block: int, draws: int = 1000,
          seed: int = 0, level: float = 0.9) -> dict[float, dict]:
    """Per-barrier Brier scores of conditional V0 against unconditional V0."""
    out = {}
    for d in sorted({f.threshold for f in forecasts}):
        rows = sorted((f for f in forecasts if f.threshold == d),
                      key=lambda f: f.index)
        n = len(rows)
        base = sum((f.unconditional - f.outcome) ** 2 for f in rows) / n
        gap = _brier_gap(rows)
        interval = block_bootstrap(rows, _brier_gap, block, draws, seed, level)
        out[d] = {
            "origins": n,
            "events": sum(f.outcome for f in rows),
            "fallbacks_to_unconditional": sum(
                f.conditional is None for f in rows),
            "brier_unconditional": base,
            "brier_conditional": base + gap,
            "brier_gap": gap,
            "brier_gap_interval": list(interval) if interval else None,
            "skill": None if base == 0 else -gap / base,
        }
    return out
