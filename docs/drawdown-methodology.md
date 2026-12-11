# Drawdown probability research

## Target

For a fixed anchor A known at forecast time t, estimate
P(min(close[t:t+252]) <= A*(1-d) | information available at t).
Use the 2026 maximum closing level for the live research cohort once verified.
The historical baseline uses a trailing 252-session maximum as a reproducible
proxy, not an identical cohort. Record historical realized trough separately.
Include the origin close; distinguish already-breached from future-only events.

## Baselines and progression

V0: unconditional and drawdown-conditioned empirical barrier frequencies.
V1: scenario mixture (soft landing 13±5%, tightening 25±7%, recession 35±9%,
crisis 50±10%); illustrative assumptions, NOT estimated probabilities.
V2: regularized ordinal model over non-overlapping drawdown bins. Shrink toward
the empirical baseline. Five groups: valuation, earnings revisions, funding
liquidity, credit, macro/policy. Choose representative variables before testing.
V3: test market-implied signals as incremental features, not independent priors.
V4: simulate cash deployment under utility, opportunity-cost and tail constraints.

## Validation

Use point-in-time releases and vintages; never revise old features in place.
Purge training labels whose forward windows overlap the validation origin.
Use chronological walk-forward splits, crisis/cycle sensitivity and block
bootstrap. Compare threshold Brier scores, calibration and distribution CRPS
with V0. Report sample coverage and effective dependence; do not use naive
binomial intervals. No daily refits or retrospective feature shopping.
Record hyperparameters before evaluation, retain a final untouched test period.

## Market-implied inputs

Fed futures/OIS primarily identify an expected path; a full distribution requires
assumptions or option prices. Match prediction-market outcome, time, settlement
and horizon; record liquidity, spread and quote timestamp. Do not compare a
meeting-specific rate change to the post-meeting target range. Risk-neutral
terminal probabilities are not physical path-touch probabilities.

## Status

Implemented: validated CSV ingestion and coverage audit (`asymmetrica.data`),
fixed-anchor inference (`scripts/drawdown_baseline.py --anchor`), purged
walk-forward scoring of future-only touches and circular moving-block
bootstrap intervals (`asymmetrica.evaluation`, `scripts/evaluate_baseline.py`).

First real-data run (FRED SP500, 2016-12-12 to 2026-12-09, 2,512 sessions,
96 monthly-stride labels, about ten independent 252-session windows):
conditioning on the current drawdown did not beat the unconditional frequency.
Brier gaps (conditional minus unconditional) were +0.006, +0.020 and +0.009 at
the 15%, 20% and 25% barriers, with 90% block-bootstrap intervals spanning
zero. No 35%+ touch occurs in this window, so those frequencies are zero with
degenerate intervals: an artefact of coverage, not evidence of zero risk.

Second run, long proxy (Kenneth French Data Library daily market return,
`scripts/fetch_french.py`, 1926-07-01 to 2026-10-30, 26,360 sessions, 1,232
monthly-stride labels, about 105 independent 252-session windows). The series
is a value-weighted, dividend-reinvested index of all CRSP US firms, not the
S&P 500 price index, so levels and drawdown depths are not interchangeable
with the first run. Conditioning on the current drawdown beat the
unconditional frequency: Brier gaps were -0.039, -0.030, -0.024, -0.014,
-0.014 and -0.014 at the 15% to 40% barriers (skill 15% to 19%), with 90%
block-bootstrap intervals excluding zero. At 50% the gap was -0.002 with an
interval spanning zero.

Subsample sensitivity, run after seeing the full-sample result and therefore
exploratory: from June 1952 (no Saturday sessions) the gap stays negative
with intervals excluding zero at 15% to 30% only; from 1990 only at 15% and
20%. The advantage at 35% and deeper depends on the 1929-1942 period.

V0 remains unvalidated: no untouched test period was reserved before these
runs, so the result is exploratory. The terminal still shows the unconditional
FRED SP500 frequencies from the ten-year window, rebuilt daily by
`scripts/build_drawdown.py` and labelled as unvalidated, not as forecasts. Open
tasks: reserve an untouched test period, decide whether the terminal should
use the long proxy, a verified fixed 2026 anchor, calibration diagnostics,
CRPS, and a check against a licensed S&P 500 price series.
