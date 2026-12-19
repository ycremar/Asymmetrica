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

## Reserved test period and frozen specification (2026-12-11)

Test period: origins from 2000-01-01 onward on the French proxy. Development
period: origins whose forward window closed before that date (1929-10 to
1998-12, 869 origins). The earlier full-sample and post-1990 runs above had
already shown V0 results inside the test period, so it is untouched only for
the comparison below, not for V0 itself.

Candidate theme, chosen before any scoring: price state only, namely the
volatility-scaled distance to the barrier (`asymmetrica.voldistance`). No
macro, valuation, credit or liquidity inputs. Six variants were declared in
advance: analytic (zero fitted parameters) or calibrated (walk-forward
frequency in z), each with long-run, trailing-252 or blended volatility.
Selection rule, also fixed in advance: lowest pooled Brier score on the
development period.

Development result (`scripts/evaluate_models.py`): pooled Brier 0.115
unconditional, 0.098 V0 drawdown-conditioned, 0.081 analytic with
trailing-252 volatility (selected), 0.084 analytic blend, 0.088 to 0.092 for
the calibrated variants. The selected model's gap was -0.034 against
unconditional and -0.017 against V0 drawdown-conditioned; both 90% intervals
exclude zero.

Allocation rule, fixed in advance (`asymmetrica.allocation`): monthly, hold
min(1, base rate / model probability) of the market at the 20% barrier and
Treasury bills otherwise, 10 bp per unit of turnover, no leverage.
Development result 1929-10 to 1999-12 for the selected model: annual alpha
+3.3% (90% interval +1.4% to +5.2%), Sharpe 0.66 against 0.44, maximum
drawdown 44% against 82%.

Frozen hypotheses for the single test-period run, selected model only:
H1 pooled Brier gap against unconditional below zero, interval excluding zero;
H2 the same against V0 drawdown-conditioned; H3 allocation alpha above zero,
interval excluding zero. The test run is logged below once executed.

## Test-period run (2026-12-11, executed once, specification a21a4d6)

Origins 2000-01-04 to 2025-10-22 (310 origins, 2,052 origin-barrier pairs,
about 25 independent windows); allocation 2000-01 to 2026-10.

| Hypothesis | Result | Verdict |
|---|---|---|
| H1 selected model beats unconditional | Brier gap -0.019, interval -0.054 to +0.008 | Not confirmed |
| H2 selected model beats V0 drawdown-conditioned | Brier gap +0.005, interval -0.013 to +0.022 | Not confirmed |
| H3 allocation alpha above zero | +1.0% a year, interval -1.5% to +3.3% | Not confirmed |

The selected model (analytic, trailing-252 volatility) was the best of six in
development and among the worst in the test period: the ranking did not
persist. It was overconfident when volatility was high: where it forecast 84%
on average, 65% of barriers were touched; where it forecast 59%, 40% were.
After 2000, volatility spikes (2008, 2020) faded faster than a trailing year
of returns implies. No variant beat V0 drawdown-conditioned in the test
period (gaps -0.002 to +0.005, all intervals spanning zero).

What did hold: V0 drawdown-conditioned beat unconditional in the test period
(pooled Brier 0.106 against 0.130, gap -0.024, interval -0.044 to -0.009).
The earlier post-1990 look means this is supportive, not a clean
confirmation.

Allocation, every rule, test period: no rule's alpha or Sharpe difference had
an interval excluding zero. All cut the maximum drawdown from 55% to 31% and
ran at a market beta of 0.53 to 0.65; compound return was 6.7% to 8.1% a year
against 8.5% for the market. The development-period alpha of about 3% a year
did not repeat.

Decisions: the volatility-distance model is not adopted and is kept only as a
documented failed experiment. V0 drawdown-conditioned is the reference
model. The forecasts describe risk; there is no evidence that they produce
excess return, only lower exposure and shallower drawdowns at a cost in
return. The test period is now spent for price-state models: any further
candidate from this theme scored on 2000 onward is exploratory by
construction. A new theme (for example valuation or credit) needs its own
pre-declared specification and should be judged mainly on data after
2026-10.

## Open tasks

A verified fixed 2026 anchor; a check of V0 against a licensed S&P 500
price series; point-in-time datasets for one further theme. The terminal
(`scripts/build_drawdown.py`) uses the French proxy and shows the
unconditional and drawdown-conditioned historical frequencies, labelled as
frequencies, not forecasts.

## 2026-12-19 · Future-only rates and a distribution experiment

### Which dates are at risk?

The terminal now separates two questions. For the **future touches** panel,
each barrier d has its own eligible history. Remove starts at or beyond d,
then match on initial depth within ±5 percentage points. This uses the same
risk sets as the V0 walk-forward Brier evaluation. The UI leaves a thin
matched rate blank where the scoring code would fall back to the base rate.
From a drawdown c the additional loss to the fixed barrier is (d−c)/(1−c).
Changing the starting depth or the history filter affects only this panel.

The **historical depth** charts retain the starting close, even when it
already satisfies a barrier. They describe one consistent distribution.
Their intervals belong to that distribution alone. On the October 2026
vintage, 371 of 1,232 starts reached 20% including time zero (30.1%).
Excluding 130 starts already there gives 241/1,102 (21.9%). Among starts
near the last proxy drawdown of 3.34%, the future-only figure is 122/886
(13.8%), or 30/226 (13.3%) restricting origins to 2000 onward. Overlapping
windows and shared crises limit the effective sample. These are estimates
for a lagged total-return proxy with a trailing high fixed at each origin.

### Can a model use the exact starting depth within a band?

For each historical pair of starting depth c and deepest depth y, the
additional fractional loss from that close is (y−c)/(1−c). At a new start
x, replay it as x + (1−x)(y−c)/(1−c). This preserves the known minimum
possible depth x. The reference uses max(x,y), a floored version of the
historical V0 distribution. Both use the same ±5 point matches or the full
pool below five matches. This comparator differs from threshold-specific
V0. A set of rates with changing denominators need not define a CDF.

We use the continuous ranked probability score (CRPS), computed exactly
as mean |X−y| minus half the mean pairwise |X−X′|. Scores are fractions
of depth. Smaller is better. All thresholds, including the unplotted tail,
contribute. Every 21 sessions, use all labels ending by that close, with
at least 24 completed windows. Both models see the same information.
Resample paired score gaps using 12-origin circular blocks, 1,000 draws,
seed 0. Intervals are descriptive, with no adjustment for model searching.

| Origin dates | n | Full-pool fallbacks | Floored V0 | Rebased | Gap and 90% interval |
|---|---:|---:|---:|---:|---:|
| 1929-10-22 to 2025-10-22 | 1,197 | 39 | 0.054704 | 0.051754 | −0.002950 [−0.004843, −0.001374] |
| 2000-01-04 to 2025-10-22 | 310 | 0 | 0.055289 | 0.054839 | −0.000449 [−0.001383, +0.000437] |

**Decision.** Keep the rebased estimator experimental. Its 5.4% relative
score improvement shrinks to 0.8% for recent origins with a gap interval
spanning zero. The periods overlap and were previously explored. There
is no new holdout, vintage history or evidence of trading profitability.
Keep future-only V0 as reference. Compare subsequent matured forecasts
before reconsidering. Do not tune the bandwidth on this comparison.

Reproduce with the October 2026 CRSP vintage (26,360 rows through October
30). The cutoff fixes the end date, while revisions to prior returns can
still change the scores on later downloads.

```sh
python scripts/fetch_french.py
PYTHONPATH=src python scripts/evaluate_depth.py data/raw/FF_MKT.csv --as-of 2026-10-30
```
