"""Volatility-scaled distance to the barrier: one price-state theme.

The only inputs are the index's own closes. Each (origin, barrier) pair is
reduced to one coordinate,

    z = ln(close / barrier level) / (sigma * sqrt(horizon)),

the distance to the barrier in units of the volatility expected over the
horizon. The analytic variant maps z to a touch probability with the
reflection principle for a driftless random walk, 2 * Phi(-z), and fits
nothing. The calibrated variant replaces that map with the walk-forward
touch frequency of past pairs with a similar z, pooled across barriers, so
deep barriers borrow strength from shallow ones.

Nothing here is estimated on the evaluation origin or on labels that overlap
it; see `compare` for the purging rule.
"""
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from math import erfc, floor, isfinite, log, sqrt

from .evaluation import EPS, block_bootstrap

SIGMAS = ("long", "year", "blend")
BASELINES = ("unconditional", "drawdown")
MODELS = BASELINES + tuple(
    f"{kind}_{sigma}" for kind in ("analytic", "calibrated")
    for sigma in SIGMAS)
BIN = 0.05        # width of the z bins used by the calibrated variant
HALF_BINS = 5     # bins either side of the origin's bin: about +/- 0.25


@dataclass(frozen=True)
class State:
    index: int
    anchor: float
    close: float
    current_drawdown: float
    forward_drawdown: float | None  # None: forward window not yet closed
    vol_long: float     # per-session, all returns up to the origin
    vol_year: float     # per-session, trailing 252 returns
    vol_quarter: float  # per-session, trailing 63 returns

    def sigma(self, kind: str) -> float:
        if kind == "long":
            return self.vol_long
        if kind == "year":
            return self.vol_year
        if kind == "blend":  # clustering now, mean reversion over the year
            return sqrt((self.vol_quarter ** 2 + self.vol_long ** 2) / 2)
        raise ValueError(f"unknown sigma {kind!r}")


def states(closes: Sequence[float], lookback: int = 252, horizon: int = 252,
           stride: int = 21, include_open: bool = False) -> list[State]:
    """Origins as in `drawdown.observations`, plus trailing volatilities.

    Volatility is the root mean square of log returns (zero-mean), using
    only returns up to and including the origin session. With
    `include_open`, origins whose forward window has not closed are kept,
    with no label, so that they can be forecast but never scored or trained on.
    """
    if min(lookback, horizon, stride) < 1:
        raise ValueError("window sizes must be positive")
    if lookback < 3:
        raise ValueError("lookback too short to estimate volatility")
    if any(not isfinite(x) or x <= 0 for x in closes):
        raise ValueError("closes must be finite and positive")
    squares = [0.0]  # squares[k] = sum of squared log returns 1..k
    for a, b in zip(closes, closes[1:]):
        squares.append(squares[-1] + log(b / a) ** 2)

    def vol(i, window):
        start = max(0, i - window)
        return sqrt((squares[i] - squares[start]) / (i - start))

    out = []
    last = len(closes) if include_open else len(closes) - horizon
    for i in range(lookback - 1, last, stride):
        anchor = max(closes[i-lookback+1:i+1])
        closed = i + horizon < len(closes)
        out.append(State(
            i, anchor, closes[i], 1 - closes[i] / anchor,
            1 - min(closes[i:i+horizon+1]) / anchor if closed else None,
            vol(i, i), vol(i, 252), vol(i, 63)))
    return out


def distance(state: State, threshold: float, sigma: str,
             horizon: int = 252) -> float:
    """z for a barrier not yet breached; infinite if volatility is zero."""
    gap = log(state.close / (state.anchor * (1 - threshold)))
    scale = state.sigma(sigma) * sqrt(horizon)
    return gap / scale if scale > 0 else float("inf")


def analytic(z: float) -> float:
    """Driftless reflection-principle touch probability, 2 * Phi(-z)."""
    return 1.0 if z <= 0 else erfc(z / sqrt(2))


@dataclass(frozen=True)
class Record:
    index: int
    threshold: float
    outcome: int | None  # None for an origin whose window is still open
    probabilities: dict


def compare(sample: Sequence[State], thresholds: Sequence[float],
            horizon: int = 252, bandwidth: float = 0.05, min_train: int = 24,
            min_matches: int = 5, min_pairs: int = 20) -> list[Record]:
    """Purged walk-forward probabilities from every model on the same pairs.

    A training state is admitted once its forward window has closed
    (index + horizon <= origin index). Pairs whose barrier is already
    breached are neither scored nor used for training, as in
    `evaluation.walk_forward`, whose two V0 forecasts are reproduced here as
    the `unconditional` and `drawdown` baselines.
    """
    if horizon < 1 or bandwidth <= 0 or min(min_train, min_matches,
                                            min_pairs) < 1:
        raise ValueError("invalid evaluation parameters")
    ordered = sorted(sample, key=lambda s: s.index)
    levels = sorted(set(thresholds))
    bins = {k: defaultdict(lambda: [0, 0]) for k in SIGMAS}
    train, matured, out = [], 0, []
    for origin in ordered:
        while (matured < len(ordered)
               and ordered[matured].index + horizon <= origin.index):
            s = ordered[matured]
            train.append(s)
            for d in levels:
                if s.current_drawdown + EPS >= d:
                    continue
                hit = int(s.forward_drawdown + EPS >= d)
                for k in SIGMAS:
                    z = distance(s, d, k, horizon)
                    if isfinite(z):
                        cell = bins[k][floor(z / BIN)]
                        cell[0] += 1
                        cell[1] += hit
            matured += 1
        for d in levels:
            if origin.current_drawdown + EPS >= d:
                continue
            pool = [s for s in train if s.current_drawdown + EPS < d]
            if len(pool) < min_train:
                continue
            hits = [s.forward_drawdown + EPS >= d for s in pool]
            base = sum(hits) / len(pool)
            near = [h for s, h in zip(pool, hits) if abs(
                s.current_drawdown - origin.current_drawdown) <= bandwidth]
            p = {"unconditional": base,
                 "drawdown": sum(near) / len(near)
                 if len(near) >= min_matches else base}
            for k in SIGMAS:
                z = distance(origin, d, k, horizon)
                p[f"analytic_{k}"] = analytic(z)
                n = h = 0
                if isfinite(z):
                    centre = floor(z / BIN)
                    for b in range(centre - HALF_BINS, centre + HALF_BINS + 1):
                        cell = bins[k].get(b)
                        if cell:
                            n += cell[0]
                            h += cell[1]
                p[f"calibrated_{k}"] = (h / n if n >= min_pairs
                                        else p[f"analytic_{k}"])
            out.append(Record(
                origin.index, d, None if origin.forward_drawdown is None
                else int(origin.forward_drawdown + EPS >= d), p))
    return out


def _by_origin(records: Sequence[Record]) -> list[list[Record]]:
    groups = defaultdict(list)
    for r in records:
        groups[r.index].append(r)
    return [groups[i] for i in sorted(groups)]


def _gap(model: str, baseline: str):
    def statistic(origins):
        rows = [r for group in origins for r in group]
        if not rows:
            return None
        return sum((r.probabilities[model] - r.outcome) ** 2
                   - (r.probabilities[baseline] - r.outcome) ** 2
                   for r in rows) / len(rows)
    return statistic


def score(records: Sequence[Record], block: int, draws: int = 1000,
          seed: int = 0, level: float = 0.9) -> dict:
    """Brier score per model, pooled over barriers and per barrier.

    Gaps are model minus baseline (negative favours the model). Intervals
    resample whole origins in contiguous blocks, keeping each origin's
    barriers together.
    """
    def table(rows):
        origins = _by_origin(rows)
        out = {"pairs": len(rows), "origins": len(origins),
               "events": sum(r.outcome for r in rows), "models": {}}
        for m in MODELS:
            entry = {"brier": sum((r.probabilities[m] - r.outcome) ** 2
                                  for r in rows) / len(rows)}
            for b in BASELINES:
                if m == b:
                    continue
                gap = _gap(m, b)
                interval = block_bootstrap(origins, gap, block, draws, seed,
                                           level)
                entry[f"gap_vs_{b}"] = gap(origins)
                entry[f"gap_vs_{b}_interval"] = (
                    list(interval) if interval else None)
            out["models"][m] = entry
        return out

    if not records:
        raise ValueError("nothing to score")
    if any(r.outcome is None for r in records):
        raise ValueError("unlabelled records cannot be scored")
    return {"pooled": table(records),
            "by_threshold": {d: table([r for r in records if r.threshold == d])
                             for d in sorted({r.threshold for r in records})}}


def reliability(records: Sequence[Record], model: str,
                edges=(0.05, 0.1, 0.2, 0.3, 0.5, 0.7)) -> list[dict]:
    """Mean forecast against realized frequency in fixed probability bands."""
    bounds = (0.0,) + tuple(edges) + (1.0 + EPS,)
    out = []
    for low, high in zip(bounds, bounds[1:]):
        rows = [r for r in records if low <= r.probabilities[model] < high]
        if rows:
            out.append({
                "band": [low, min(high, 1.0)], "pairs": len(rows),
                "mean_forecast": sum(
                    r.probabilities[model] for r in rows) / len(rows),
                "realized": sum(r.outcome for r in rows) / len(rows)})
    return out
