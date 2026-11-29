"""Publish validated fact panels as a transactionally replaced serving snapshot."""
import json

import pandas as pd
from intelligence import build_views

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


def publish_snapshot(db, country, systems, perf, workforce, manifest):
    countries = country.set_index("country_id").iso3
    for fact in [perf, workforce]:
        fact["iso3"] = fact.country_id.map(countries)
    capacity = summaries(perf, ["year_quarter", "pandemic_phase"], METRICS)
    annual = summaries(workforce, ["survey_year"], ["burnout_index", "vacancy_rate_pct"])
    views = build_views(perf, workforce, country, systems, manifest["version"], manifest["category"])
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
