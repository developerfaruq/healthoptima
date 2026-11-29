"""Initialize, validate and publish a local SQLite analytical snapshot."""
import argparse
from contextlib import redirect_stdout, closing
from hashlib import sha256
import io
import json
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
from intelligence import build_views
from audit import ROOT, TABLES, read_tables, check_panel

DEFAULT_DB = ROOT / "data/processed/healthoptima.sqlite"
METRICS = ["icu_occupancy_pct", "elective_wait_weeks", "ed_4hr_pct"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS release (singleton INTEGER PRIMARY KEY CHECK(singleton=1), manifest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS intelligence (view TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS countries (iso3 TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS capacity (
    iso3 TEXT NOT NULL, period TEXT NOT NULL, phase TEXT NOT NULL, observations INTEGER NOT NULL,
    icu_occupancy_pct REAL NOT NULL, elective_wait_weeks REAL NOT NULL, ed_4hr_pct REAL NOT NULL,
    PRIMARY KEY(iso3, period));
CREATE TABLE IF NOT EXISTS workforce_summary (
    iso3 TEXT NOT NULL, year INTEGER NOT NULL, observations INTEGER NOT NULL,
    burnout_index REAL NOT NULL, vacancy_rate_pct REAL NOT NULL, PRIMARY KEY(iso3,year));
"""


def panel(frame, dimensions, metrics):
    grouped = frame.groupby(dimensions, sort=True)
    return grouped[metrics].mean().join(grouped.size().rename("observations")).reset_index()


def summaries(frame, dimensions, metrics):
    return pd.concat([
        panel(frame, ["iso3", *dimensions], metrics),
        panel(frame, dimensions, metrics).assign(iso3="ALL"),
    ], ignore_index=True)


def publish(db):
    with redirect_stdout(io.StringIO()):
        country, date, systems, perf, workforce = read_tables()
        perf = check_panel(country, date, systems, perf, workforce)
    countries = country.set_index("country_id").iso3
    for fact in [perf, workforce]:
        fact["iso3"] = fact.country_id.map(countries)
    capacity = summaries(perf, ["year_quarter", "pandemic_phase"], METRICS)
    annual = summaries(workforce, ["survey_year"], ["burnout_index", "vacancy_rate_pct"])
    hashes = {name: sha256((ROOT / f"data/raw/{name}.csv").read_bytes()).hexdigest()
              for name, *_ in TABLES}
    manifest = {
        "version": sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "schemaVersion": 1, "category": "official_synthetic", "sha256": hashes,
        "records": {name: len(frame) for (name, *_), frame in zip(TABLES, [country, date, systems, perf, workforce], strict=True)},
        "vacancyBurnoutPearson": float(np.corrcoef(workforce.vacancy_rate_pct, workforce.burnout_index)[0, 1]),
    }
    views = build_views(perf, workforce, country, systems, manifest["version"])
    with db:
        db.execute("BEGIN IMMEDIATE")
        for table in ["release", "capacity", "workforce_summary", "countries", "intelligence"]:
            db.execute(f"DELETE FROM {table}")
        db.executemany("INSERT INTO countries VALUES (?,?)",
                       country[["iso3", "country_name"]].itertuples(index=False, name=None))
        db.executemany("INSERT INTO capacity VALUES (?,?,?,?,?,?,?)",
                       capacity[["iso3", "year_quarter", "pandemic_phase", "observations", *METRICS]].itertuples(index=False, name=None))
        db.executemany("INSERT INTO workforce_summary VALUES (?,?,?,?,?)",
                       annual[["iso3","survey_year","observations","burnout_index","vacancy_rate_pct"]].itertuples(index=False, name=None))
        db.executemany("INSERT INTO intelligence VALUES (?,?)",
                       [(key, json.dumps(view, allow_nan=False, separators=(",", ":"))) for key, view in views.items()])
        db.execute("INSERT INTO release VALUES (1,?)", (json.dumps(manifest),))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "ingest", "status"])
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    if args.command == "status":
        if not args.db.is_file():
            parser.exit(1, "Database absent. Run db:init and data:ingest.\n")
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute("SELECT manifest FROM release WHERE singleton=1").fetchone()
            if not row:
                parser.exit(1, "Database initialized, awaiting ingestion.\n")
            print(json.dumps(json.loads(row[0]), indent=2))
        return
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.db)) as db:
        db.executescript(SCHEMA)
        if args.command == "ingest":
            print(json.dumps(publish(db), indent=2))
        else:
            print(f"Schema ready at {args.db}")


if __name__ == "__main__":
    main()
