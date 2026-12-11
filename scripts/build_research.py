"""Publish the research-track dashboards' data from the repository's ledgers.

Reads research/<track>/candidates.csv and evidence.csv and writes
site/research-<track>.json. Nothing is fetched: the dashboards are as current
as the files in the repository.
"""
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

TRACKS = {
    "ai-venture": ("AI Venture", "AI shifts scarcity from software to physical "
                   "capacity. Each candidate is tracked from hypothesis to "
                   "realized cash flow."),
    "longevity": ("Longevity", "AI speeds up biological design, so the "
                  "bottleneck moves to measurement, quality control and "
                  "manufacturing. Each supplier is tracked against its next "
                  "test."),
}
STAGES = ["E0", "E1", "E2", "E3", "E4", "E5", "E6"]
JUDGMENTS = {"advance", "monitor", "downgrade"}
LEVELS = ["verified-primary", "primary-extract", "secondary-only",
          "contradicted"]


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(text):
    try:
        return float(text)
    except ValueError:
        return None


def candidates(rows):
    out = []
    for row in rows:
        stage = row["stage"].strip() or None
        if stage is not None and stage not in STAGES:
            raise ValueError(f"{row['candidate']}: unknown stage {stage!r}")
        if row["judgment"] not in JUDGMENTS:
            raise ValueError(f"{row['candidate']}: unknown judgment "
                             f"{row['judgment']!r}")
        out.append({
            "candidate": row["candidate"], "name": row["name"],
            "bottleneck": row["bottleneck"], "stage": stage,
            "judgment": row["judgment"],
            "growth_pct": number(row["growth_pct"]),
            "growth_basis": row["growth_basis"] or None,
            "next_test": row["next_test"]})
    return out


def ledger(rows):
    """Counts by evidence stage and verification level, plus flagged rows."""
    matrix = {s: {level: 0 for level in LEVELS + ["other"]}
              for s in STAGES + ["other"]}
    totals = {level: 0 for level in LEVELS + ["other"]}
    counter, contradicted = [], []
    for row in rows:
        stage = row["evidence_stage"] if row["evidence_stage"] in STAGES \
            else "other"
        level = row["verification"] if row["verification"] in LEVELS \
            else "other"
        matrix[stage][level] += 1
        totals[level] += 1
        item = {"period": row["event_period"], "entity": row["entity"],
                "metric": row["metric"], "value": row["value"],
                "unit": row["unit"], "source_url": row["source_url"] or None,
                "note": re.split(r"(?<=[.;]) ", row["caveat"])[0][:220]}
        if "ounterevidence" in row["caveat"]:
            counter.append(item)
        if level == "contradicted":
            contradicted.append(item)
    return {"rows": len(rows), "by_stage": matrix, "by_level": totals,
            "counterevidence": counter, "contradicted": contradicted,
            "latest_period": max(r["event_period"] for r in rows)}


def build(track, root=Path("research")):
    title, thesis = TRACKS[track]
    folder = root / track
    return {"track": track, "title": title, "thesis": thesis,
            "built_at": datetime.now(timezone.utc).isoformat(),
            "stages": STAGES, "levels": LEVELS + ["other"],
            "candidates": candidates(read(folder / "candidates.csv")),
            "ledger": ledger(read(folder / "evidence.csv"))}


def main():
    Path("site").mkdir(exist_ok=True)
    for track in TRACKS:
        data = build(track)
        Path(f"site/research-{track}.json").write_text(
            json.dumps(data, allow_nan=False), encoding="utf-8")
        print(f"{track}: {len(data['candidates'])} candidates, "
              f"{data['ledger']['rows']} ledger rows")


if __name__ == "__main__":
    main()
