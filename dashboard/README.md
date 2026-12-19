# Daily intelligence dashboard

[Latest dashboard](latest.md) · [Source registry](../docs/sources.md) · [Model methodology](../docs/drawdown-methodology.md)

The daily dashboard is generated from public observations published by the US Treasury, Federal Reserve, New York Fed, Cboe, Nasdaq and FRED (see the adapter table in the source registry). It displays observation dates and source links, not assumed live closing prices. Missing data remains unavailable. Model probabilities are withheld until historical calibration is completed.

Run locally: `python scripts/daily_dashboard.py`.

GitHub Actions runs on weekdays at 23:30 UTC (after regular US equity trading), or manually. This is a weekday collection schedule, not an exchange calendar; on holidays the latest observation date remains unchanged. The workflow publishes a downloadable artifact, not a commit to main. To publish a reviewed dashboard in the repository, commit the generated file separately. No private portfolio data is included.

## Terminal

From the repository root, run the same build steps used for Pages.

```sh
python scripts/build_site.py
python scripts/build_drawdown.py
cp assets/logo.svg site/logo.svg
python -m http.server --directory site 8000
```

The market snapshot and drawdown monitor have independent clocks. Fresh at
build means an observation was no more than four calendar days old, or ten
for weekly series. The French market proxy arrives weeks later. Historical
depth includes the initial close. The interactive future-touch panel excludes
initial breaches. The model comparison is exploratory.

The supplier cards use dated, manually reviewed cash flow statements. They
do not refresh with daily quotes. To update the comparison, create a paired
CSV for each track, change the dated inputs in `scripts/supplier_cash.py`,
and update the note links and review date in `site/index.html`.
