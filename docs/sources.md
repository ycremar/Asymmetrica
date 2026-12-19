# Source registry

Candidate sources; coverage, terms, licensing and historical vintages must be
verified before automated ingestion or redistribution.

| Factor | Source | Identifier / reference | Cadence |
|---|---|---|---|
| Index close | FRED | SP500; limited history, obtain licensed longer series | Daily |
| US market proxy | Kenneth French Data Library | Daily Mkt-RF + RF from 1926; total-return CRSP market, not the S&P 500; `scripts/fetch_french.py` | Daily, monthly updates |
| Valuation / EPS | FactSet | https://insight.factset.com/ | Weekly |
| Real yield | FRED | DFII10 | Daily |
| Bank reserves | FRED | WRESBAL | Weekly |
| Fed assets | FRED | WALCL | Weekly |
| Treasury balance | FRED | WTREGEN | Weekly |
| Reverse repo | FRED | RRPONTSYD | Daily |
| Funding | FRED | SOFR, IORB | Daily |
| Credit | FRED | BAMLH0A0HYM2 | Daily |
| Financial conditions | Chicago Fed/FRED | NFCI | Weekly |
| Macro | FRED/ALFRED | UNRATE, CPIAUCSL, PCEPILFE | Monthly |
| Policy path | CME | https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html | Daily |
| Prediction markets | Polymarket | https://docs.polymarket.com/ | Daily |
| Prediction markets | Kalshi | https://docs.kalshi.com/ | Daily |
| Options | Minneapolis Fed | https://www.minneapolisfed.org/banking/current-and-historical-market--based-probabilities | As published |
| Positioning | FINRA | https://www.finra.org/investors/learn-to-invest/advanced-investing/margin-statistics | Monthly |
| Cash funds | ICI | https://www.ici.org/research/stats/mmf | Weekly |

FRED series: https://fred.stlouisfed.org/series/{id}. Vintage data:
https://alfred.stlouisfed.org/. Source timestamps and release lags matter.
No redistribution of licensed datasets without permission.

## Live terminal adapters

Order of preference per tile (`scripts/providers.py`). The newest observation
wins; a stale or failing feed falls through to the next one.

| Tile | Primary | Fallback |
|---|---|---|
| S&P 500 | FRED (SP500) | FRED table |
| Nasdaq Composite | Nasdaq historical quotes | FRED (NASDAQCOM) |
| VIX | Cboe VIX history CSV | FRED (VIXCLS) |
| 10Y Treasury, 10Y real yield | US Treasury XML | FRED |
| High-yield OAS | FRED (BAMLH0A0HYM2) | FRED table |
| SOFR | New York Fed | FRED |
| IORB, bank reserves | Federal Reserve Board DDP | FRED |
| Financial conditions | FRED (NFCI) | FRED table, then Chicago Fed CSV (seen stale) |

FRED drops requests with a browser-style User-Agent and answers in about ten
seconds; adapters use the default client agent and a long timeout. Setting a
`FRED_API_KEY` repository secret adds the keyed API ahead of the CSV endpoint.
The Board's DDP is scheduled for retirement in 2027. S&P, Nasdaq, Cboe and ICE
index values are third-party property: only the latest value is shown, with
attribution; their terms have not been reviewed for this use.
