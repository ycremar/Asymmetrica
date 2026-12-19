![Asymmetrica](assets/logo.svg)

# Asymmetrica

**Asymmetric by design.**

[Live terminal](https://ycremar.github.io/Asymmetrica/) · [Dashboard notes](dashboard/latest.md) · [Dashboard setup](dashboard/README.md) · [Research roadmap](docs/roadmap.md)

An evidence-driven investment research laboratory spanning frontier technology, macroeconomic intelligence, probabilistic risk modeling and capital allocation.

[Research archive](research/archive/README.md)

## December 19 review

- [Future touches and distribution scores](docs/drawdown-methodology.md#2026-12-19--future-only-rates-and-a-distribution-experiment)
- [AI Venture · Capacity funding and customer concentration](research/ai-venture/2026-12-19.md)
- [Biotech · Cash conversion and the BioLife hurdle](research/longevity/2026-12-19.md)

## Research tracks

- **AI Venture:** second-order opportunities in compute, physical validation, infrastructure, manufacturing and capacity bottlenecks.
- **Longevity:** scientific translation, clinical evidence, regulatory milestones, financing and commercialization.
- **Macro & drawdowns:** historical base rates, valuation, earnings, funding liquidity, credit and policy expectations.
- **Capital allocation:** probability-driven cash deployment, opportunity cost and tail-risk constraints.

## Principles

- Distinguish observations, hypotheses, forecasts and decisions.
- Prefer primary sources, point-in-time data and reproducible experiments.
- Start with simple baselines; require out-of-sample evidence before adding complexity.
- Report uncertainty, missing data and failed experiments.
- Research only: no automatic order placement or personalized holdings in this repository.

## Structure

- `research/` — research theses and evidence
- `docs/` — methodology, sources and roadmap
- `src/asymmetrica/` — reusable models and data utilities
- `scripts/` — reproducible entry points
- `tests/` — model invariants and regression tests
- `data/` — metadata and local snapshots (raw data kept out of Git)

## First milestone

Build an empirical 12-month fixed-anchor barrier-touch baseline, then test whether valuation, earnings, liquidity, credit and policy expectations improve calibration. Prediction markets are initially observation-only.

Status: the baseline is built and evaluated on a 100-year proxy with a reserved test period. Conditioning on the current drawdown improves the forecast; a volatility-scaled refinement and a cash-allocation rule did not hold up out of sample. See [methodology and results](docs/drawdown-methodology.md).

This public repository contains research infrastructure, not investment advice. No proprietary data, credentials, personal portfolio details or restricted source datasets should be committed.
