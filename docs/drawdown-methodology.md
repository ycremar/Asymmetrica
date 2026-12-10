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

V0 code is a starter, not calibrated or validated on real historical data.
Data ingestion, historical coverage audit, fixed-anchor live inference,
confidence intervals and walk-forward evaluation are open tasks.
