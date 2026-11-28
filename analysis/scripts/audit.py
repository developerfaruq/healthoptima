"""Read the original CSVs and dictionary. Emit the Phase 0 audit as Markdown."""
from hashlib import sha256
from pathlib import Path
import re

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TABLES = [
    ("country", 32, "country_id", ["iso3"]),
    ("date", 28, "date_id", ["year_quarter"]),
    ("health_system", 212, "system_id", ["system_code"]),
    ("fact_health_performance", 5936, "perf_id", ["system_id", "date_id"]),
    ("workforce", 1484, "workforce_id", ["system_id", "survey_year"]),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_tables():
    dictionary = (ROOT / "docs/DATA_DICTIONARY.md").read_text().replace("\\_", "_")
    columns_pattern = r"^\| (\w+) \| (integer|boolean|text|decimal|date) \|"
    headers = dictionary.split("| Column | Type |")[1:]
    require(len(headers) == len(TABLES), "dictionary field tables")
    schemas = {
        table[0]: dict(re.findall(columns_pattern, block, re.M))
        for table, block in zip(TABLES, headers, strict=True)
    }
    tables = {}
    for name, count, key, natural in TABLES:
        path = ROOT / f"data/raw/{name}.csv"
        df = pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
        types = schemas[name]
        require(set(df.columns) == set(types), f"{name} fields differ from dictionary")
        missing = df.apply(lambda s: s.str.strip().eq("").sum()).sum()
        dup = df.duplicated().sum()
        key_dup = df.duplicated(key).sum()
        grain_dup = df.duplicated(natural).sum()
        print(f"| {name} | {len(df)} | {key} | {', '.join(natural)} | {missing} | {dup} | {key_dup} | {grain_dup} |")
        require((len(df), missing, dup, key_dup, grain_dup) == (count, 0, 0, 0, 0), name)
        for col, series in df.items():
            kind = types[col]
            if kind == "integer":
                require(series.str.fullmatch(r"-?\d+").all(), col)
                df[col] = series.astype("int64")
            elif kind == "decimal":
                df[col] = pd.to_numeric(series, errors="raise")
                require(np.isfinite(df[col]).all(), col)
            elif kind == "date":
                df[col] = pd.to_datetime(series, format="%Y-%m-%d", errors="raise")
            elif kind == "boolean":
                require(series.isin(["TRUE", "FALSE"]).all(), col)
                df[col] = series == "TRUE"
            if col.endswith("_pct") or col == "burnout_index":
                require(df[col].between(0, 100).all(), col)
        tables[name] = df
    print("\n## Verified field types and input fingerprints\n")
    for name, df in tables.items():
        types = schemas[name]
        print(f"- **{name}**. " + ". ".join(f"{kind} — {', '.join(c for c in df if types[c] == kind)}"
              for kind in dict.fromkeys(types[c] for c in df)) + ".")
        print(f"  SHA-256 `{sha256((ROOT / f'data/raw/{name}.csv').read_bytes()).hexdigest()}`")
    return tables.values()


def check_panel(country, date, system, perf, workforce):
    require(system.country_id.isin(country.country_id).all(), "region country FK")
    for fact in [perf, workforce]:
        for dim, key in [(country, "country_id"), (date, "date_id"), (system, "system_id")]:
            require(fact[key].isin(dim[key]).all(), f"orphan {key}")
        require(fact.system_id.map(system.set_index("system_id").country_id).equals(fact.country_id),
                "fact country differs from region")
    quarters = pd.period_range("2018Q1", "2024Q4", freq="Q")
    d = date.sort_values("quarter_start_date")
    phases = ["Pre-Pandemic"] * 9 + ["Acute Pandemic"] * 6 + ["Recovery"] * 5 + ["Post-Pandemic"] * 8
    for col, expected in [
        ("quarter_start_date", quarters.start_time), ("quarter_end_date", quarters.end_time.normalize()),
        ("year", quarters.year), ("quarter", quarters.quarter),
        ("year_quarter", [f"{q.year} Q{q.quarter}" for q in quarters]),
        ("pandemic_phase", phases), ("is_acute_pandemic", [p == "Acute Pandemic" for p in phases])
    ]:
        require(list(d[col]) == list(expected), col)
    annual = workforce.merge(date, on="date_id", validate="many_to_one")
    require((annual.quarter.eq(4) & annual.year.eq(annual.survey_year)).all(), "survey date")
    for fact, time, expected in [(perf, "date_id", set(date.date_id)), (annual, "survey_year", set(quarters.year))]:
        require(all(set(group[time]) == expected for _, group in fact.groupby("system_id")), time)
    print("\nAll seven foreign keys resolve. Both fact country paths agree for every record. "
          "Every region has all 28 quarters and seven annual Q4 surveys. Calendar boundaries, "
          "phase labels and acute flags agree with the brief. All percentage fields and burnout "
          "are within 0–100. Signed excess mortality values are retained.")
    return perf.merge(date, on="date_id", validate="many_to_one")


def references(perf, workforce):
    print("\n## Independent reference checks\n"
          "Each row is an unweighted mean of region-quarter records. Cells show calculated value "
          "(reference), before display rounding. Wait is a mean of regional medians.\n\n"
          "| Phase | Records | Wait, weeks | ED within 4 hours, % | ICU occupancy, % |\n"
          "|---|---:|---:|---:|---:|")
    cols = ["elective_wait_weeks", "ed_4hr_pct", "icu_occupancy_pct"]
    targets = {"Pre-Pandemic": [9.15, 81.09, 72.31], "Acute Pandemic": [15.16, 77.43, 81.81],
               "Recovery": [15.03, 65.09, 76.28], "Post-Pandemic": [12.24, 70.28, 72.15]}
    for phase, expected in targets.items():
        group = perf[perf.pandemic_phase == phase]
        values = group[cols].mean()
        print(f"| {phase} | {len(group)} | " + " | ".join(f"{v:.5f} ({r:.2f})" for v, r in zip(values, expected)) + " |")
        require(np.allclose(values, expected, atol=0.005, rtol=0), phase)
    quarter = perf.groupby("year_quarter")[cols].mean()
    burnout = workforce.groupby("survey_year").burnout_index.mean()
    print("\n| Check | Period / sample | Calculated | Reference |\n|---|---|---:|---:|")
    for label, series, extreme, period, ref in [
        ("Lowest ED, %", quarter.ed_4hr_pct, "min", "2022 Q3", 64.64),
        ("Highest ICU, %", quarter.icu_occupancy_pct, "max", "2021 Q1", 84.36),
        ("Peak burnout, index points", burnout, "max", 2022, 72.26),
    ]:
        idx = getattr(series, "idx" + extreme)()
        val = series[idx]
        print(f"| {label} | {idx} (212 regions) | {val:.5f} | {ref} |")
        require(idx == period and abs(val - ref) <= .005, label)
    corr = np.corrcoef(workforce.vacancy_rate_pct, workforce.burnout_index)[0, 1]
    print(f"| Vacancy and burnout, Pearson r | {len(workforce)} region-years | {corr:.6f} | 0.580 |")
    require(abs(corr - .580) <= .0005, "Pearson correlation")
    print("\nAll 16 reference checks agree within half a unit of the supplied display precision. "
          "Pearson r uses paired survey records. Repeated regions limit inference. No significance tests performed.")


if __name__ == "__main__":
    print("# Dataset quality audit\n\nSource category — synthetic official challenge data. "
          "Country attributes provide reference context. Run `.venv/bin/python analysis/scripts/audit.py` "
          "from the repository. The audit reads inputs without rewriting them.\n\n"
          "| File stem | Rows | Primary key | Natural or panel key | Missing cells | Duplicate rows | Duplicate PK | Duplicate grain |\n"
          "|---|---:|---|---|---:|---:|---:|---:|")
    country, date, system, perf, workforce = read_tables()
    quarterly = check_panel(country, date, system, perf, workforce)
    references(quarterly, workforce)
