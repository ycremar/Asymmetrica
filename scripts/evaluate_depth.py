"""Run the exploratory CRPS comparison on an explicit vintage."""
import argparse
import json
from datetime import date

from asymmetrica.data import load_closes
from asymmetrica.depth import evaluate
from asymmetrica.drawdown import observations

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--as-of", required=True, type=date.fromisoformat)
    args = p.parse_args()
    series = load_closes(args.csv).until(args.as_of)
    print(json.dumps(evaluate(series, observations(series.closes)), indent=2))
