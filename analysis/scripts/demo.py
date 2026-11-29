"""Create a public demonstration snapshot entirely from authored formulas.

Country labels make the existing selector and comparisons familiar. No input
files are read. All regions, measurements and illustrative cohorts are invented.
"""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

from snapshot import SCHEMA, publish_snapshot


def panels():
    european = "European Region"
    examples = [
        ("GBR", "United Kingdom", european, "High income", False),
        ("CAN", "Canada", "Region of the Americas", "High income", False),
        ("SWE", "Sweden", european, "High income", True),
        ("NOR", "Norway", european, "High income", False),
        ("DNK", "Denmark", european, "High income", True),
        ("FIN", "Finland", european, "High income", True),
        ("DEU", "Germany", european, "High income", True),
        ("XAA", "Cedar Republic (fictional)", "Illustrative region", "Low income", False),
        ("XBB", "Juniper Republic (fictional)", "Illustrative region", "Lower middle income", False),
    ]
    countries, dates, regions, quarters, surveys = [], [], [], [], []
    pressure = (0, 0, 0, 0, 0, 0, 0, 0, 0, 6, 9, 13, 12, 10, 8, 7, 6, 5, 4, 3, 2, 2, 1, 1, 0, 1, 0, 0)
    for t, shock in enumerate(pressure):
        year, quarter = 2018 + t // 4, t % 4 + 1
        phase = "Pre-Pandemic" if t < 9 else "Acute Pandemic" if t < 15 else "Recovery" if t < 20 else "Post-Pandemic"
        dates.append(dict(date_id=t+1, year=year, year_quarter=f"{year} Q{quarter}", pandemic_phase=phase))
    for n, (iso3, name, region, income, eu) in enumerate(examples):
        countries.append(dict(country_id=n+1, iso3=iso3, country_name=name, who_region=region,
                              income_group=income, is_eu_member=eu))
        for lane in range(3):
            system = dict(system_id=len(regions)+1, country_id=n+1, system_code=f"DEMO-{iso3}-{lane+1:02}")
            regions.append(system)
            identity = {k: system[k] for k in ("system_id", "country_id")}
            for t, (date, shock) in enumerate(zip(dates, pressure, strict=True)):
                wave = ((t + 2 * lane + n) % 5 - 2) * 0.4
                backlog = (max(0, t-8) / 8 if n == 0 else (max(0, t-8) % 8) / 5) + shock * (0.12 + n * 0.035)
                quarters.append(dict(
                    **identity, **date,
                    icu_occupancy_pct=57 + 1.7*n + lane + shock*1.5 + wave,
                    ed_4hr_pct=95 - 0.9*n - lane - shock*1.3 - backlog*2 + wave,
                    elective_wait_weeks=4 + n*0.8 + lane*0.6 + backlog + wave*0.5,
                    respiratory_illness_pct=4 + n*0.2 + lane*0.15 + shock*0.45 + wave*0.3,
                    health_spend_per_capita_usd=6200 - n*380 + t*(19+n) + lane*60,
                    cardiovascular_prevalence_pct=3.9 + n*0.55 + lane*0.1 + t*0.025,
                    diabetes_prevalence_pct=4.2 + n*0.38 + lane*0.15 + t*0.04,
                    cancer_incidence_per_100k=530 - n*31 + lane*9 + t*(1.1+0.18*n),
                ))
            for y, shock in enumerate((0, 1, 5, 9, 10, 7, 4)):
                vacancies = 4 + (8-n)*0.42 + lane*1.2 + shock*0.24 + (2 if n == 0 else 0)
                surveys.append(dict(
                    **identity, survey_year=2018+y,
                    vacancy_rate_pct=vacancies,
                    burnout_index=31 + vacancies*2.0 + shock + (5 if n == 0 else 0) + ((n+y+lane)%4 - 1.5)*1.6,
                    doctors_per_1000=4.9 - n*0.38 + lane*0.12 + y*0.03,
                    nurses_per_1000=11 - n*0.72 + lane*0.25 + y*0.07,
                ))
    return dict(country=countries, date=dates, health_system=regions,
                fact_health_performance=quarters, workforce=surveys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    args = parser.parse_args()
    data = panels()
    hashes = {key: sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()
              for key, values in data.items()}
    work = pd.DataFrame(data["workforce"])
    manifest = {
        "version": "demo-" + sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "schemaVersion": 1,
        "category": "demo_synthetic",
        "sha256": hashes,
        "records": {key: len(values) for key, values in data.items()},
        "vacancyBurnoutPearson": float(np.corrcoef(work.vacancy_rate_pct, work.burnout_index)[0, 1]),
    }
    args.db.parent.mkdir(parents=True, exist_ok=True)
    # Protect the official snapshot and keep a fresh database layout for each build.
    with args.db.open("xb"):
        pass
    with closing(sqlite3.connect(args.db)) as db:
        db.executescript(SCHEMA)
        publish_snapshot(db, pd.DataFrame(data["country"]), pd.DataFrame(data["health_system"]),
                         pd.DataFrame(data["fact_health_performance"]), work, manifest)
    print(manifest["version"])


if __name__ == "__main__":
    main()
