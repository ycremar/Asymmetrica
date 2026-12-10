# Source registry

Candidate sources; coverage, terms, licensing and historical vintages must be
verified before automated ingestion or redistribution.

| Factor | Source | Identifier / reference | Cadence |
|---|---|---|---|
| Index close | FRED | SP500; limited history, obtain licensed longer series | Daily |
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
