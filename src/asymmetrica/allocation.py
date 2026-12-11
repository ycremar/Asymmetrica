"""Probability-triggered cash allocation: does a risk forecast earn anything?

One rule, no tuned parameters: at each origin hold

    weight = min(1, base rate / model probability)

of the market and the rest in Treasury bills, where both probabilities refer
to the same barrier. Exposure is cut only when the model sees more risk than
the walk-forward base rate; there is no leverage. The weight is set at the
origin close and applies from the next session until the next origin.
"""
from collections.abc import Sequence
from math import sqrt

from .evaluation import block_bootstrap


def weights(records, model: str, threshold: float,
            breached: Sequence[int] = (),
            baseline: str = "unconditional") -> dict[int, float]:
    """Origin index -> market weight, for origins the model could score.

    `breached` lists origins already at or below the barrier, which carry no
    record: their touch probability is 1, so they get the latest base rate.
    """
    out, base = {}, None
    rows = {r.index: r for r in records if r.threshold == threshold}
    for index in sorted(set(rows) | set(breached)):
        if index in rows:
            p = rows[index].probabilities[model]
            base = rows[index].probabilities[baseline]
            out[index] = 1.0 if p <= base or p <= 0 else base / p
        elif base is not None:
            out[index] = base
    return out


def periods(closes: Sequence[float], cash: Sequence[float],
            schedule: dict[int, float], start: int, end: int,
            cost: float = 0.001) -> list[list[tuple[float, float, float]]]:
    """Per-holding-period lists of (strategy, market, cash) daily returns.

    `schedule` maps a rebalance index to the weight held from the following
    session. Sessions from start+1 to end are covered; before the first
    scheduled origin the weight is 1. `cost` is charged on the absolute
    change in weight on the first session after each rebalance.
    """
    if len(closes) != len(cash):
        raise ValueError("market and cash series differ in length")
    if not 0 <= start < end < len(closes):
        raise ValueError("invalid backtest range")
    out, weight, charge = [[]], 1.0, 0.0
    for i in range(start, end):
        if i in schedule:
            charge = cost * abs(schedule[i] - weight)
            weight = schedule[i]
            if out[-1]:
                out.append([])
        market = closes[i+1] / closes[i] - 1
        safe = cash[i+1] / cash[i] - 1
        out[-1].append((weight * market + (1 - weight) * safe - charge,
                        market, safe))
        charge = 0.0
    return out


def _max_drawdown(returns):
    level = peak = 1.0
    worst = 0.0
    for r in returns:
        level *= 1 + r
        peak = max(peak, level)
        worst = max(worst, 1 - level / peak)
    return worst


def _sharpe(excess):
    n = len(excess)
    mean = sum(excess) / n
    var = sum((x - mean) ** 2 for x in excess) / (n - 1)
    return mean / sqrt(var) * sqrt(252) if var > 0 else None


def _regression(chunks):
    """(annualized alpha, beta) of strategy excess on market excess return."""
    rows = [r for chunk in chunks for r in chunk]
    if len(rows) < 3:
        return None
    s = [a - c for a, _, c in rows]
    m = [b - c for _, b, c in rows]
    ms, mm = sum(s) / len(s), sum(m) / len(m)
    var = sum((x - mm) ** 2 for x in m)
    if var <= 0:
        return None
    beta = sum((x - mm) * (y - ms) for x, y in zip(m, s)) / var
    return (ms - beta * mm) * 252, beta


def _alpha(chunks):
    fit = _regression(chunks)
    return None if fit is None else fit[0]


def _sharpe_gap(chunks):
    rows = [r for chunk in chunks for r in chunk]
    if len(rows) < 3:
        return None
    a = _sharpe([s - c for s, _, c in rows])
    b = _sharpe([m - c for _, m, c in rows])
    return None if a is None or b is None else a - b


def summary(chunks, block: int = 12, draws: int = 1000, seed: int = 0) -> dict:
    """Strategy against buy-and-hold over the same sessions."""
    rows = [r for chunk in chunks for r in chunk]
    years = len(rows) / 252

    def growth(returns):
        level = 1.0
        for r in returns:
            level *= 1 + r
        return level ** (1 / years) - 1

    strategy = [s for s, _, _ in rows]
    market = [m for _, m, _ in rows]
    safe = [c for _, _, c in rows]
    fit = _regression(chunks)

    def side(returns):
        return {"cagr": growth(returns),
                "sharpe": _sharpe([r - c for r, c in zip(returns, safe)]),
                "max_drawdown": _max_drawdown(returns)}

    def interval(statistic):
        result = block_bootstrap(chunks, statistic, block, draws, seed)
        return list(result) if result else None

    return {
        "years": round(years, 1),
        "strategy": side(strategy), "market": side(market),
        "cash_cagr": growth(safe),
        "beta": fit[1] if fit else None,
        "alpha_annual": fit[0] if fit else None,
        "alpha_annual_interval_90": interval(_alpha),
        "sharpe_gap": _sharpe_gap(chunks),
        "sharpe_gap_interval_90": interval(_sharpe_gap),
    }
