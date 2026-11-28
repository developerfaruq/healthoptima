"""Reproducible HealthOptima Tasks A-E analysis.

Inputs are official synthetic challenge data. This contribution generates no
additional simulated records and never modifies the immutable input CSVs.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[4]
DATA, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed" / "data-analysis"
HERE, FIG = Path(__file__).resolve().parent, Path(__file__).resolve().parent / "visualizations"
PHASES = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]
PERF_PERIOD, WORK_PERIOD = {"start": "2018-01-01", "end": "2024-12-31"}, {"start": "2018-10-01", "end": "2024-12-31"}
VERSION = "SHA-256: country b8d0a646; date d96c5d6a; health_system 32053d23; performance 81708649; workforce 6fed8883"


def source(locator: str) -> dict[str, str]:
    return {"category": "official_synthetic", "title": "Official HealthOptima synthetic challenge dataset", "locator": locator, "version": VERSION, "attribution": "HealthOptima official synthetic challenge dataset."}


def wmean(frame: pd.DataFrame, metric: str) -> float:
    values = frame[[metric, "population_thousands"]].dropna()
    return float(np.average(values[metric], weights=values["population_thousands"]))


def by_country(frame: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    rows = []
    for name, group in frame.groupby("country_name", sort=False):
        rows.append({"country_name": name, **{metric: wmean(group, metric) for metric in metrics}})
    return pd.DataFrame(rows)


def note(fig: plt.Figure, task: str, method: str, period: str) -> None:
    fig.text(0.01, 0.012, f"{task} | Source: Official synthetic HealthOptima challenge dataset | {method} | {period}\nNo additional simulated records were generated.", fontsize=7.3, color="#333333", ha="left", va="bottom")


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    country, dates, systems = (pd.read_csv(DATA / f) for f in ["country.csv", "date.csv", "health_system.csv"])
    perf, workforce = pd.read_csv(DATA / "fact_health_performance.csv"), pd.read_csv(DATA / "workforce.csv")
    dimensions = systems.merge(country, on="country_id", validate="many_to_one")
    performance = perf.merge(dimensions, on=["system_id", "country_id"], validate="many_to_one").merge(dates, on="date_id", validate="many_to_one")
    work = workforce.merge(dimensions, on=["system_id", "country_id"], validate="many_to_one").merge(dates[["date_id", "year", "year_quarter", "pandemic_phase"]], on="date_id", validate="many_to_one")
    return performance, work


def task_a(perf: pd.DataFrame) -> dict[str, float]:
    metrics = ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks", "excess_mortality_per_100k"]
    result = pd.DataFrame([{"pandemic_phase": phase, "records": len(perf[perf.pandemic_phase.eq(phase)]), **{m: wmean(perf[perf.pandemic_phase.eq(phase)], m) for m in metrics}} for phase in PHASES])
    result.round(2).to_csv(OUT / "task_a_pandemic_service_pressure.csv", index=False)
    indexed = result.set_index("pandemic_phase")
    result_values = {"acute_icu_change_pp": float(indexed.loc["Acute Pandemic", "icu_occupancy_pct"] - indexed.loc["Pre-Pandemic", "icu_occupancy_pct"]), "acute_ed_change_pp": float(indexed.loc["Acute Pandemic", "ed_4hr_pct"] - indexed.loc["Pre-Pandemic", "ed_4hr_pct"]), "acute_wait_change_weeks": float(indexed.loc["Acute Pandemic", "elective_wait_weeks"] - indexed.loc["Pre-Pandemic", "elective_wait_weeks"]), "acute_excess_mortality_change": float(indexed.loc["Acute Pandemic", "excess_mortality_per_100k"] - indexed.loc["Pre-Pandemic", "excess_mortality_per_100k"])}
    fig, ax = plt.subplots(figsize=(10, 5.5)); plot = result.melt("pandemic_phase", value_vars=["icu_occupancy_pct", "ed_4hr_pct"], var_name="metric", value_name="percent")
    sns.lineplot(plot, x="pandemic_phase", y="percent", hue="metric", marker="o", linewidth=2.5, ax=ax); ax.set(title="Task A: ICU occupancy and ED four-hour performance by phase", xlabel="", ylabel="Population-weighted percentage"); ax.tick_params(axis="x", rotation=10)
    note(fig, "Task A", "Population-weighted system-quarter means", "2018 Q1–2024 Q4"); fig.tight_layout(rect=(0, .075, 1, 1)); save(fig, "task_a_pandemic_service_pressure.png")
    return result_values


def task_b(work: pd.DataFrame) -> dict[str, float]:
    metrics = ["doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index"]
    result = pd.DataFrame([{"year": int(year), "records": len(group), **{m: wmean(group, m) for m in metrics}} for year, group in work.groupby("survey_year")]).sort_values("year")
    result.round(2).to_csv(OUT / "task_b_workforce_trends.csv", index=False)
    first, last = result.iloc[0], result.iloc[-1]
    values = {"doctor_change_per_1000": float(last.doctors_per_1000 - first.doctors_per_1000), "nurse_change_per_1000": float(last.nurses_per_1000 - first.nurses_per_1000), "vacancy_change_pp": float(last.vacancy_rate_pct - first.vacancy_rate_pct), "burnout_change_points": float(last.burnout_index - first.burnout_index)}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8)); sns.lineplot(result, x="year", y="vacancy_rate_pct", marker="o", ax=axes[0], color="#b63b32"); sns.lineplot(result, x="year", y="burnout_index", marker="o", ax=axes[1], color="#7c3f98")
    axes[0].set(title="Vacancy rate", xlabel="", ylabel="Population-weighted %"); axes[1].set(title="Burnout index", xlabel="", ylabel="Population-weighted index")
    fig.suptitle("Task B: Workforce pressure over time", y=.98, fontsize=14); note(fig, "Task B", "Population-weighted annual health-system survey means", "2018–2024 Q4 fieldwork"); fig.tight_layout(rect=(0, .10, 1, .94)); save(fig, "task_b_workforce_pressure.png")
    return values


def task_c(perf: pd.DataFrame) -> dict[str, float]:
    metrics = ["health_spend_per_capita_usd", "ed_4hr_pct", "elective_wait_weeks", "mortality_per_1000"]
    country_year = perf.groupby(["country_name", "year"], as_index=False)[metrics].mean(); corr = country_year[metrics].corr()
    corr.round(3).to_csv(OUT / "task_c_spending_outcome_correlations.csv"); country_year.round(6).to_csv(OUT / "task_c_country_year_outcomes.csv", index=False)
    values = {"spend_ed_correlation": float(corr.loc["health_spend_per_capita_usd", "ed_4hr_pct"]), "spend_wait_correlation": float(corr.loc["health_spend_per_capita_usd", "elective_wait_weeks"]), "spend_mortality_correlation": float(corr.loc["health_spend_per_capita_usd", "mortality_per_1000"])}
    fig, ax = plt.subplots(figsize=(8, 5.7)); sns.regplot(country_year, x="health_spend_per_capita_usd", y="ed_4hr_pct", scatter_kws={"alpha": .55, "s": 30}, line_kws={"color": "#1f6f54"}, ax=ax); ax.set(title="Task C: Health spending and ED four-hour performance", xlabel="Mean health spending per capita (USD)", ylabel="Mean ED four-hour performance (%)")
    note(fig, "Task C", "Unweighted country-year means; Pearson correlation", "2018–2024"); fig.tight_layout(rect=(0, .075, 1, 1)); save(fig, "task_c_spending_vs_ed_performance.png")
    return values


def task_d(perf: pd.DataFrame, work: pd.DataFrame) -> dict[str, float | str]:
    p = by_country(perf[perf.year.eq(2024)], ["ed_4hr_pct", "icu_occupancy_pct", "elective_wait_weeks"]); w = by_country(work[work.survey_year.eq(2024)], ["vacancy_rate_pct", "burnout_index"]); result = p.merge(w, on="country_name", validate="one_to_one")
    z = pd.DataFrame({"low_ed": -result.ed_4hr_pct, "icu": result.icu_occupancy_pct, "wait": result.elective_wait_weeks, "vacancy": result.vacancy_rate_pct, "burnout": result.burnout_index}); result["operating_pressure_index"] = z.apply(lambda col: (col-col.mean())/col.std(ddof=0)).mean(axis=1); result["pressure_rank"] = result.operating_pressure_index.rank(ascending=False, method="min").astype(int); result = result.sort_values("pressure_rank")
    result.round(2).to_csv(OUT / "task_d_country_pressure_benchmark_2024.csv", index=False); top = result.iloc[0]
    fig, ax = plt.subplots(figsize=(9, 8)); sns.barplot(result.sort_values("operating_pressure_index"), x="operating_pressure_index", y="country_name", color="#b64d3b", ax=ax); ax.axvline(0, color="#4a4a4a", linewidth=.8); ax.set(title="Task D: 2024 operating-pressure benchmark", xlabel="Equal-weight standardized index (higher = greater pressure)", ylabel="")
    note(fig, "Task D", "Population-weighted country measures; equal-weight mean of five z-scores", "2024"); fig.tight_layout(rect=(0, .075, 1, 1)); save(fig, "task_d_country_pressure_benchmark.png")
    return {"highest_pressure_country": str(top.country_name), "highest_pressure_index": float(top.operating_pressure_index)}


def task_e(perf: pd.DataFrame) -> dict[str, float]:
    metrics = ["ed_4hr_pct", "icu_occupancy_pct", "elective_wait_weeks", "excess_mortality_per_100k"]
    summary = pd.DataFrame([{"pandemic_phase": phase, **{m: wmean(perf[perf.pandemic_phase.eq(phase)], m) for m in metrics}} for phase in ["Pre-Pandemic", "Post-Pandemic"]]).set_index("pandemic_phase"); gap = summary.loc["Post-Pandemic"] - summary.loc["Pre-Pandemic"]
    pd.concat([summary.T, gap.rename("post_minus_pre")], axis=1).round(2).rename_axis("metric").reset_index().to_csv(OUT / "task_e_post_pandemic_recovery_gap.csv", index=False)
    quarters = pd.DataFrame([{"year_quarter": q, "ed_4hr_pct": wmean(g, "ed_4hr_pct"), "elective_wait_weeks": wmean(g, "elective_wait_weeks")} for q, g in perf.groupby("year_quarter")]); quarters["year"] = quarters.year_quarter.str[:4].astype(int); quarters["quarter"] = quarters.year_quarter.str[-1].astype(int); quarters = quarters.sort_values(["year", "quarter"]); quarters.round(2).to_csv(OUT / "task_e_quarterly_service_recovery.csv", index=False)
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True); sns.lineplot(quarters, x="year_quarter", y="ed_4hr_pct", marker="o", ax=axes[0], color="#1f6f54"); sns.lineplot(quarters, x="year_quarter", y="elective_wait_weeks", marker="o", ax=axes[1], color="#b64d3b")
    axes[0].set(title="ED four-hour performance", ylabel="Population-weighted %"); axes[1].set(title="Elective wait time", xlabel="", ylabel="Population-weighted weeks")
    for ax in axes: ax.tick_params(axis="x", rotation=45)
    fig.suptitle("Task E: Service recovery trajectory", y=.98, fontsize=14); note(fig, "Task E", "Population-weighted quarterly health-system means", "2018 Q1–2024 Q4"); fig.tight_layout(rect=(0, .10, 1, .94)); save(fig, "task_e_service_recovery_trajectory.png")
    return {"post_ed_gap_pp": float(gap.ed_4hr_pct), "post_wait_gap_weeks": float(gap.elective_wait_weeks), "post_excess_mortality_gap": float(gap.excess_mortality_per_100k)}


def record(id: str, question: str, metric: str, value: float, unit: str, period: dict[str, str], observations: int, method: str, weighting: str, locator: str, limitation: str) -> dict[str, object]:
    return {"id": id, "question": question, "metric": metric, "value": value, "unit": unit, "period": period, "geography": "32 HealthOptima challenge countries", "filters": {}, "grain": "health-system quarter" if "workforce" not in locator else "health-system annual survey", "observations": observations, "denominator": "Covered population in thousands for weighted measures; patient denominator is not provided", "method": method, "weighting": weighting, "source": source(locator), "assumptions": ["Official synthetic records are comparable within their documented grain."], "limitations": [limitation]}


def batch(a: dict[str, float], b: dict[str, float], c: dict[str, float], d: dict[str, float | str], e: dict[str, float], perf: pd.DataFrame, work: pd.DataFrame) -> dict[str, object]:
    weighted_limit = "Synthetic aggregated records do not establish patient-level performance or causation."
    r = [record("A-01", "How did ICU pressure change in the acute pandemic?", "ICU occupancy change", a["acute_icu_change_pp"], "percentage points", PERF_PERIOD, len(perf), "Acute minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("A-02", "How did ED performance change in the acute pandemic?", "ED four-hour performance change", a["acute_ed_change_pp"], "percentage points", PERF_PERIOD, len(perf), "Acute minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("A-03", "How did elective waits change in the acute pandemic?", "Elective wait change", a["acute_wait_change_weeks"], "weeks", PERF_PERIOD, len(perf), "Acute minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("A-04", "How did excess mortality change in the acute pandemic?", "Excess mortality change", a["acute_excess_mortality_change"], "per 100,000 population", PERF_PERIOD, len(perf), "Acute minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("B-01", "How did workforce vacancy change?", "Vacancy-rate change", b["vacancy_change_pp"], "percentage points", WORK_PERIOD, len(work), "2024 minus 2018 population-weighted annual survey mean", "population_thousands", "workforce.csv; health_system.csv; date.csv", weighted_limit), record("B-02", "How did workforce burnout change?", "Burnout-index change", b["burnout_change_points"], "index points", WORK_PERIOD, len(work), "2024 minus 2018 population-weighted annual survey mean", "population_thousands", "workforce.csv; health_system.csv; date.csv", weighted_limit), record("C-01", "What is the association between spending and ED performance?", "Pearson correlation: spending and ED performance", c["spend_ed_correlation"], "correlation coefficient", PERF_PERIOD, 224, "Pearson correlation of unweighted country-year means", "none; each country-year contributes equally", "fact_health_performance.csv; date.csv", "Correlation is descriptive and does not establish a causal spending effect."), record("C-02", "What is the association between spending and elective waits?", "Pearson correlation: spending and elective waits", c["spend_wait_correlation"], "correlation coefficient", PERF_PERIOD, 224, "Pearson correlation of unweighted country-year means", "none; each country-year contributes equally", "fact_health_performance.csv; date.csv", "Correlation is descriptive and does not establish a causal spending effect."), record("C-03", "What is the association between spending and mortality?", "Pearson correlation: spending and mortality", c["spend_mortality_correlation"], "correlation coefficient", PERF_PERIOD, 224, "Pearson correlation of unweighted country-year means", "none; each country-year contributes equally", "fact_health_performance.csv; date.csv", "Correlation is descriptive and does not establish a causal spending effect."), record("D-01", "Which country has the highest 2024 operational-pressure score?", "Highest operating-pressure benchmark score", float(d["highest_pressure_index"]), "standardized index", {"start": "2024-01-01", "end": "2024-12-31"}, 32, "Mean of five country z-scores: inverted ED performance, ICU occupancy, elective waits, vacancy and burnout", "Each component receives equal weight after country-level population weighting", "fact_health_performance.csv; workforce.csv; health_system.csv; date.csv", "Descriptive benchmark only; it is not a validated clinical risk score or quality ranking."), record("E-01", "Has ED performance returned to baseline?", "Post-pandemic ED performance gap", e["post_ed_gap_pp"], "percentage points", PERF_PERIOD, len(perf), "Post-pandemic minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("E-02", "Have elective waits returned to baseline?", "Post-pandemic elective-wait gap", e["post_wait_gap_weeks"], "weeks", PERF_PERIOD, len(perf), "Post-pandemic minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit), record("E-03", "Has excess mortality returned to baseline?", "Post-pandemic excess-mortality gap", e["post_excess_mortality_gap"], "per 100,000 population", PERF_PERIOD, len(perf), "Post-pandemic minus pre-pandemic population-weighted mean", "population_thousands", "fact_health_performance.csv; health_system.csv; date.csv", weighted_limit)]
    # Count observations actually used in each comparison.
    for item in r:
        prefix = item["id"][0]
        if prefix == "A":
            item["observations"] = int(perf.pandemic_phase.isin(["Pre-Pandemic", "Acute Pandemic"]).sum())
            item["period"] = {"start": "2018-01-01", "end": "2021-09-30"}
        elif prefix == "B":
            item["observations"] = int(work.survey_year.isin([2018, 2024]).sum())
        elif prefix == "C":
            item["grain"] = "country-year"
            item["observations"] = int(perf.groupby(["country_name", "year"]).ngroups)
            item["denominator"] = f'{item["observations"]} equally weighted country-year observations'
        elif prefix == "D":
            item["grain"] = "country"
            item["geography"] = f'{d["highest_pressure_country"]} (highest among {item["observations"]} challenge countries)'
            item["denominator"] = f'{item["observations"]} country benchmarks; five equally weighted standardized components'
        elif prefix == "E":
            item["observations"] = int(perf.pandemic_phase.isin(["Pre-Pandemic", "Post-Pandemic"]).sum())
    return {"schemaVersion": 1, "analysisVersion": "pandemic-resilience-v2", "producedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "analyst": "Sindhu", "results": r, "recommendations": [{"id": "R-01", "problem": "Post-pandemic ED performance remains below baseline and elective waits remain above baseline.", "evidenceIds": ["E-01", "E-02"], "metric": "Post-pandemic recovery gap", "priority": "high", "priorityRationale": "The observed service gaps persist across the post-pandemic period.", "rule": "Prioritise review where ED performance and waits remain worse than baseline.", "proposedAction": "Monitor ED performance, elective waits and excess mortality together each quarter.", "expectedBenefit": "Earlier identification of systems requiring operational review.", "source": source("fact_health_performance.csv; health_system.csv; date.csv"), "assumptions": ["The selected indicators remain available at quarterly frequency."], "limitations": ["This is an operational recommendation, not a causal-effect estimate."]}]}


def main() -> None:
    for directory in (OUT, FIG, HERE): directory.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    perf, work = load(); a, b, c, d, e = task_a(perf), task_b(work), task_c(perf), task_d(perf, work), task_e(perf)
    structured = batch(a, b, c, d, e, perf, work); (HERE / "result_batch.json").write_text(json.dumps(structured, indent=2), encoding="utf-8")
    summary = {"data_provenance": "official_synthetic", "additional_simulated_records_generated": False, "task_a": a, "task_b": b, "task_c": c, "task_d": d, "task_e": e}; (HERE / "numerical_findings.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__": main()
