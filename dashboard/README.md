# Daily intelligence dashboard

[Latest dashboard](latest.md) · [Source registry](../docs/sources.md) · [Model methodology](../docs/drawdown-methodology.md)

The daily dashboard is generated from public observations published by the US Treasury, Federal Reserve, New York Fed, Cboe, Nasdaq and FRED (see the adapter table in the source registry). It displays observation dates and source links, not assumed live closing prices. Missing data remains unavailable. Model probabilities are withheld until historical calibration is completed.

Run locally: `python scripts/daily_dashboard.py`.

GitHub Actions runs on weekdays at 23:30 UTC (after regular US equity trading), or manually. This is a weekday collection schedule, not an exchange calendar; on holidays the latest observation date remains unchanged. The workflow publishes a downloadable artifact, not a commit to main. To publish a reviewed dashboard in the repository, commit the generated file separately. No private portfolio data is included.
