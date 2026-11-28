"""HealthOptima analysis Tasks A-E.

This script reads only from ``datasets/`` and writes derived outputs to
``processed_data/`` and ``visualizations/``.  It does not overwrite source
files.  All outputs are descriptive analyses of the supplied dataset; no
records are simulated.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

# Force a non-interactive renderer so the analysis also runs on machines
# without a graphical display.
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# This contribution lives at analysis/contributions/data-analysis/pandemic-resilience.
# The team repository keeps the authorised, immutable input CSVs in data/raw.
ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "data-analysis"
FIG = Path(__file__).resolve().parent / "visualizations"
REPORT = Path(__file__).resolve().parent

PHASE_ORDER = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]


def weighted_mean(frame: pd.DataFrame, metric: str, weight: str = "population_thousands") -> float:
    """Return a population-weighted mean without changing the input table."""
    usable = frame[[metric, weight]].dropna()
    return float(np.average(usable[metric], weights=usable[weight]))


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read source tables and return performance and workforce analytic views."""
    country = pd.read_csv(DATA / "country.csv")
    dates = pd.read_csv(DATA / "date.csv")
    systems = pd.read_csv(DATA / "health_system.csv")
    performance = pd.read_csv(DATA / "fact_health_performance.csv")
    workforce = pd.read_csv(DATA / "workforce.csv")

    dimensions = systems.merge(country, on="country_id", validate="many_to_one")
    perf = (
        performance
        .merge(dimensions, on=["system_id", "country_id"], validate="many_to_one")
        .merge(dates, on="date_id", validate="many_to_one")
    )
    work = (
        workforce
        .merge(dimensions, on=["system_id", "country_id"], validate="many_to_one")
        .merge(dates[["date_id", "year", "year_quarter", "pandemic_phase"]], on="date_id", validate="many_to_one")
    )
    return perf, work


def task_a_pandemic_service_pressure(perf: pd.DataFrame) -> dict[str, float]:
    """Task A: compare core service metrics across pandemic phases."""
    metrics = [
        "icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks",
        "excess_mortality_per_100k",
    ]
    rows = []
    for phase in PHASE_ORDER:
        subset = perf.loc[perf["pandemic_phase"].eq(phase)]
        row = {"pandemic_phase": phase, "records": len(subset)}
        for metric in metrics:
            row[metric] = weighted_mean(subset, metric)
        rows.append(row)
    result = pd.DataFrame(rows).round(2)
    result.to_csv(OUT / "task_a_pandemic_service_pressure.csv", index=False)

    acute = result.set_index("pandemic_phase").loc["Acute Pandemic"]
    pre = result.set_index("pandemic_phase").loc["Pre-Pandemic"]
    findings = {
        "acute_icu_change_pp": round(float(acute["icu_occupancy_pct"] - pre["icu_occupancy_pct"]), 2),
        "acute_ed_change_pp": round(float(acute["ed_4hr_pct"] - pre["ed_4hr_pct"]), 2),
        "acute_wait_change_weeks": round(float(acute["elective_wait_weeks"] - pre["elective_wait_weeks"]), 2),
        "acute_excess_mortality_change": round(float(acute["excess_mortality_per_100k"] - pre["excess_mortality_per_100k"]), 2),
    }

    plot = result.melt("pandemic_phase", value_vars=["icu_occupancy_pct", "ed_4hr_pct"],
                       var_name="metric", value_name="percent")
    plt.figure(figsize=(10, 5.5))
    sns.lineplot(plot, x="pandemic_phase", y="percent", hue="metric", marker="o", linewidth=2.5)
    plt.title("Task A: ICU occupancy and ED four-hour performance by phase")
    plt.xlabel("")
    plt.ylabel("Population-weighted percentage")
    plt.xticks(rotation=10)
    plt.tight_layout()
    plt.savefig(FIG / "task_a_pandemic_service_pressure.png", dpi=180)
    plt.close()
    return findings


def task_b_workforce_pressure(work: pd.DataFrame) -> dict[str, float]:
    """Task B: show workforce capacity and pressure from 2018 to 2024."""
    metrics = ["doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index"]
    rows = []
    for year, subset in work.groupby("survey_year"):
        row = {"year": int(year), "records": len(subset)}
        for metric in metrics:
            row[metric] = weighted_mean(subset, metric)
        rows.append(row)
    result = pd.DataFrame(rows).sort_values("year").round(2)
    result.to_csv(OUT / "task_b_workforce_trends.csv", index=False)

    first, last = result.iloc[0], result.iloc[-1]
    findings = {
        "doctor_change_per_1000": round(float(last["doctors_per_1000"] - first["doctors_per_1000"]), 2),
        "nurse_change_per_1000": round(float(last["nurses_per_1000"] - first["nurses_per_1000"]), 2),
        "vacancy_change_pp": round(float(last["vacancy_rate_pct"] - first["vacancy_rate_pct"]), 2),
        "burnout_change_points": round(float(last["burnout_index"] - first["burnout_index"]), 2),
    }

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    sns.lineplot(result, x="year", y="vacancy_rate_pct", marker="o", ax=axes[0], color="#b63b32")
    axes[0].set_title("Vacancy rate")
    axes[0].set_ylabel("Population-weighted %")
    sns.lineplot(result, x="year", y="burnout_index", marker="o", ax=axes[1], color="#7c3f98")
    axes[1].set_title("Burnout index")
    axes[1].set_ylabel("Population-weighted index")
    for axis in axes:
        axis.set_xlabel("")
    fig.suptitle("Task B: Workforce pressure over time", y=1.03, fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG / "task_b_workforce_pressure.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return findings


def task_c_spending_outcomes(perf: pd.DataFrame) -> dict[str, float]:
    """Task C: describe country-level associations between spending and outcomes."""
    metric_cols = ["health_spend_per_capita_usd", "ed_4hr_pct", "elective_wait_weeks", "mortality_per_1000"]
    country_year = perf.groupby(["country_name", "year"], as_index=False).agg(
        {metric: "mean" for metric in metric_cols}
    )
    correlations = country_year[metric_cols].corr().round(3)
    correlations.to_csv(OUT / "task_c_spending_outcome_correlations.csv")
    country_year.to_csv(OUT / "task_c_country_year_outcomes.csv", index=False)

    findings = {
        "spend_ed_correlation": float(correlations.loc["health_spend_per_capita_usd", "ed_4hr_pct"]),
        "spend_wait_correlation": float(correlations.loc["health_spend_per_capita_usd", "elective_wait_weeks"]),
        "spend_mortality_correlation": float(correlations.loc["health_spend_per_capita_usd", "mortality_per_1000"]),
    }
    plt.figure(figsize=(8, 5.7))
    sns.regplot(country_year, x="health_spend_per_capita_usd", y="ed_4hr_pct",
                scatter_kws={"alpha": 0.55, "s": 30}, line_kws={"color": "#1f6f54"})
    plt.title("Task C: Health spending and ED four-hour performance")
    plt.xlabel("Mean health spending per capita (USD)")
    plt.ylabel("Mean ED four-hour performance (%)")
    plt.tight_layout()
    plt.savefig(FIG / "task_c_spending_vs_ed_performance.png", dpi=180)
    plt.close()
    return findings


def task_d_country_benchmark(perf: pd.DataFrame, work: pd.DataFrame) -> dict[str, str | float]:
    """Task D: rank 2024 country operating pressure using an explicit equal-weight index."""
    perf_2024 = perf.loc[perf["year"].eq(2024)]
    work_2024 = work.loc[work["survey_year"].eq(2024)]
    perf_summary = perf_2024.groupby("country_name", as_index=False).agg(
        ed_4hr_pct=("ed_4hr_pct", "mean"),
        icu_occupancy_pct=("icu_occupancy_pct", "mean"),
        elective_wait_weeks=("elective_wait_weeks", "mean"),
    )
    workforce_summary = work_2024.groupby("country_name", as_index=False).agg(
        vacancy_rate_pct=("vacancy_rate_pct", "mean"),
        burnout_index=("burnout_index", "mean"),
    )
    result = perf_summary.merge(workforce_summary, on="country_name", validate="one_to_one")
    # Higher pressure is worse: low ED performance is inverted; all five measures get equal weight.
    z = pd.DataFrame({
        "low_ed": -result["ed_4hr_pct"],
        "icu": result["icu_occupancy_pct"],
        "wait": result["elective_wait_weeks"],
        "vacancy": result["vacancy_rate_pct"],
        "burnout": result["burnout_index"],
    })
    result["operating_pressure_index"] = z.apply(lambda col: (col - col.mean()) / col.std(ddof=0)).mean(axis=1)
    result["pressure_rank"] = result["operating_pressure_index"].rank(ascending=False, method="min").astype(int)
    result = result.sort_values("pressure_rank").round(2)
    result.to_csv(OUT / "task_d_country_pressure_benchmark_2024.csv", index=False)

    top = result.iloc[0]
    plt.figure(figsize=(9, 8))
    ordered = result.sort_values("operating_pressure_index")
    sns.barplot(ordered, x="operating_pressure_index", y="country_name", color="#b64d3b")
    plt.axvline(0, color="#4a4a4a", linewidth=0.8)
    plt.title("Task D: 2024 operating-pressure benchmark")
    plt.xlabel("Equal-weight standardized index (higher = greater pressure)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(FIG / "task_d_country_pressure_benchmark.png", dpi=180)
    plt.close()
    return {"highest_pressure_country": str(top["country_name"]), "highest_pressure_index": float(top["operating_pressure_index"])}


def task_e_recovery_gap(perf: pd.DataFrame) -> dict[str, float | str]:
    """Task E: quantify the post-pandemic service recovery gap against baseline."""
    metrics = ["ed_4hr_pct", "icu_occupancy_pct", "elective_wait_weeks", "excess_mortality_per_100k"]
    summary_rows = []
    for phase in ["Pre-Pandemic", "Post-Pandemic"]:
        subset = perf.loc[perf["pandemic_phase"].eq(phase)]
        row = {"pandemic_phase": phase}
        for metric in metrics:
            row[metric] = weighted_mean(subset, metric)
        summary_rows.append(row)
    summary = pd.DataFrame(summary_rows).set_index("pandemic_phase")
    gap = (summary.loc["Post-Pandemic"] - summary.loc["Pre-Pandemic"]).rename("post_minus_pre")
    output = pd.concat([summary, gap], axis=1).round(2).reset_index().rename(columns={"index": "metric"})
    output.to_csv(OUT / "task_e_post_pandemic_recovery_gap.csv", index=False)

    quarterly = perf.groupby("year_quarter", as_index=False).apply(
        lambda group: pd.Series({
            "ed_4hr_pct": weighted_mean(group, "ed_4hr_pct"),
            "elective_wait_weeks": weighted_mean(group, "elective_wait_weeks"),
        }), include_groups=False,
    )
    quarterly["sort_year"] = quarterly["year_quarter"].str[:4].astype(int)
    quarterly["sort_quarter"] = quarterly["year_quarter"].str[-1].astype(int)
    quarterly = quarterly.sort_values(["sort_year", "sort_quarter"])
    quarterly.to_csv(OUT / "task_e_quarterly_service_recovery.csv", index=False)

    fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    sns.lineplot(quarterly, x="year_quarter", y="ed_4hr_pct", marker="o", ax=axes[0], color="#1f6f54")
    axes[0].set_title("ED four-hour performance")
    axes[0].set_ylabel("Population-weighted %")
    sns.lineplot(quarterly, x="year_quarter", y="elective_wait_weeks", marker="o", ax=axes[1], color="#b64d3b")
    axes[1].set_title("Elective wait time")
    axes[1].set_ylabel("Population-weighted weeks")
    axes[1].set_xlabel("")
    for axis in axes:
        axis.tick_params(axis="x", rotation=45)
    fig.suptitle("Task E: Service recovery trajectory", y=1.01, fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG / "task_e_service_recovery_trajectory.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    return {
        "post_ed_gap_pp": round(float(gap["ed_4hr_pct"]), 2),
        "post_wait_gap_weeks": round(float(gap["elective_wait_weeks"]), 2),
        "post_excess_mortality_gap": round(float(gap["excess_mortality_per_100k"]), 2),
    }


def main() -> None:
    for directory in (OUT, FIG, REPORT):
        directory.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    perf, work = load_data()
    findings = {
        "data_scope": {
            "performance_records": int(len(perf)),
            "workforce_records": int(len(work)),
            "countries": int(perf["country_name"].nunique()),
            "systems": int(perf["system_id"].nunique()),
            "period": "2018 Q1 to 2024 Q4",
            "simulated_data_used": False,
        },
        "task_a": task_a_pandemic_service_pressure(perf),
        "task_b": task_b_workforce_pressure(work),
        "task_c": task_c_spending_outcomes(perf),
        "task_d": task_d_country_benchmark(perf, work),
        "task_e": task_e_recovery_gap(perf),
    }
    with (REPORT / "numerical_findings.json").open("w", encoding="utf-8") as file:
        json.dump(findings, file, indent=2)
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
