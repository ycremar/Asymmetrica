"""Price-series ingestion, validation and coverage audit.

Input is a CSV of trading-session closes. Missing values are counted and
dropped, never forward-filled. Anything that would silently corrupt a label
(duplicate dates, non-positive or non-finite closes) is an error.
"""
import csv
from dataclasses import dataclass
from datetime import date
from math import isfinite

DATE_COLUMNS = ("date", "observation_date")
MISSING = {"", ".", "na", "nan", "null"}


@dataclass(frozen=True)
class PriceSeries:
    rows: tuple[tuple[date, float], ...]
    missing: int

    @property
    def closes(self) -> list[float]:
        return [close for _, close in self.rows]

    def until(self, cutoff: date) -> "PriceSeries":
        """Point-in-time view: discard everything after the cutoff."""
        return PriceSeries(tuple(r for r in self.rows if r[0] <= cutoff),
                           self.missing)


@dataclass(frozen=True)
class Coverage:
    first: date
    last: date
    sessions: int
    missing: int
    weekend_dates: tuple[date, ...]
    gaps: tuple[tuple[date, date, int], ...]

    def as_dict(self) -> dict:
        return {
            "first": str(self.first),
            "last": str(self.last),
            "sessions": self.sessions,
            "years": round((self.last - self.first).days / 365.25, 2),
            "missing_values_dropped": self.missing,
            "weekend_dates": [str(d) for d in self.weekend_dates],
            "calendar_gaps": [{"after": str(a), "before": str(b), "days": n}
                              for a, b, n in self.gaps],
        }


def parse_closes(records, date_column=None, close_column=None) -> PriceSeries:
    """Validate an iterable of mapping rows into a sorted PriceSeries.

    With no explicit columns, the date column is `date` or `observation_date`
    and the close column is `close`, or the only remaining column (FRED
    exports name it after the series).
    """
    rows, missing, seen = [], 0, set()
    for number, record in enumerate(records, start=2):
        fields = {k.strip().lower(): (v or "").strip()
                  for k, v in record.items() if k}
        dcol = (date_column or next(
            (c for c in DATE_COLUMNS if c in fields), None))
        if dcol is None or dcol.lower() not in fields:
            raise ValueError("no date column found")
        dcol = dcol.lower()
        if close_column:
            ccol = close_column.lower()
        elif "close" in fields:
            ccol = "close"
        else:
            others = [c for c in fields if c != dcol]
            if len(others) != 1:
                raise ValueError("ambiguous close column; pass close_column")
            ccol = others[0]
        if ccol not in fields:
            raise ValueError(f"no {ccol!r} column found")
        try:
            day = date.fromisoformat(fields[dcol][:10])
        except ValueError:
            raise ValueError(f"row {number}: invalid date {fields[dcol]!r}")
        if fields[ccol].lower() in MISSING:
            missing += 1
            continue
        try:
            close = float(fields[ccol])
        except ValueError:
            raise ValueError(f"row {number}: invalid close {fields[ccol]!r}")
        if not isfinite(close) or close <= 0:
            raise ValueError(f"row {number}: close must be finite and positive")
        if day in seen:
            raise ValueError(f"row {number}: duplicate date {day}")
        seen.add(day)
        rows.append((day, close))
    if not rows:
        raise ValueError("no valid observations")
    return PriceSeries(tuple(sorted(rows)), missing)


def load_closes(path, date_column=None, close_column=None) -> PriceSeries:
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return parse_closes(csv.DictReader(handle), date_column, close_column)


def audit(series: PriceSeries, max_gap_days: int = 5) -> Coverage:
    """Describe coverage; gaps and weekend dates are reported, not repaired.

    A normal long weekend spans four calendar days, so the default flags
    anything longer for manual review (exchange closures or missing data).
    """
    days = [d for d, _ in series.rows]
    gaps = tuple((a, b, (b - a).days) for a, b in zip(days, days[1:])
                 if (b - a).days > max_gap_days)
    return Coverage(days[0], days[-1], len(days), series.missing,
                    tuple(d for d in days if d.weekday() >= 5), gaps)
