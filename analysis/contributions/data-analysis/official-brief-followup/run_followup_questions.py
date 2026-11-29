"""Reproducible analyses for the remaining official HealthOptima brief questions.

The supplied challenge data are official synthetic records.  This script makes
no simulated records, never changes data/raw, and rounds only exported displays.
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
RAW, LOCAL = ROOT / "data" / "raw", ROOT / "data" / "processed" / "data-analysis-followup"
HERE, FIG = Path(__file__).resolve().parent, Path(__file__).resolve().parent / "visualizations"
SOURCE = {
    "category": "official_synthetic",
    "title": "Official HealthOptima synthetic challenge dataset",
    "locator": "country.csv; date.csv; health_system.csv; fact_health_performance.csv; workforce.csv",
    "version": "SHA-256 fingerprints documented in docs/DATA_AUDIT.md",
    "attribution": "HealthOptima official synthetic challenge dataset.",
}


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    countries = pd.read_csv(RAW / "country.csv")
    dates = pd.read_csv(RAW / "date.csv")
    systems = pd.read_csv(RAW / "health_system.csv")
    perf = pd.read_csv(RAW / "fact_health_performance.csv")
    work = pd.read_csv(RAW / "workforce.csv")
    dimensions = systems.merge(countries, on="country_id", validate="many_to_one")
    performance = perf.merge(dimensions, on=["system_id", "country_id"], validate="many_to_one").merge(dates, on="date_id", validate="many_to_one")
    workforce = work.merge(dimensions, on=["system_id", "country_id"], validate="many_to_one").merge(dates[["date_id", "year", "year_quarter"]], on="date_id", validate="many_to_one")
    return performance, workforce


def footer(fig: plt.Figure, task: str, method: str, period: str) -> None:
    fig.text(0.01, 0.012, f"{task} | Source: Official synthetic HealthOptima challenge dataset | {method} | {period}\nNo additional simulated records were generated.", fontsize=7.2, ha="left", va="bottom", color="#303030")


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def country_year(frame: pd.DataFrame, metric: str) -> pd.DataFrame:
    return frame.groupby(["country_name", "iso3", "year"], as_index=False)[metric].mean()


def result(id: str, question: str, metric: str, value: float, unit: str, period: dict[str, str], geography: str, grain: str, observations: int, method: str, weighting: str, limitation: str) -> dict[str, object]:
    return {"id": id, "question": question, "metric": metric, "value": float(value), "unit": unit, "period": period, "geography": geography, "filters": {}, "grain": grain, "observations": int(observations), "denominator": "Underlying patient and bed denominators are unavailable in the synthetic challenge dataset.", "method": method, "weighting": weighting, "source": SOURCE, "assumptions": ["Official synthetic records are comparable within their documented grain."], "limitations": [limitation]}


def respiratory(perf: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    phases = perf.groupby("pandemic_phase", as_index=False).respiratory_illness_pct.mean()
    ordered = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]
    phases["pandemic_phase"] = pd.Categorical(phases.pandemic_phase, categories=ordered, ordered=True)
    phases = phases.sort_values("pandemic_phase")
    baseline = float(phases.loc[phases.pandemic_phase.eq("Pre-Pandemic"), "respiratory_illness_pct"].iloc[0])
    quarter = (perf.groupby(["year", "quarter", "year_quarter", "pandemic_phase"], as_index=False)
               .respiratory_illness_pct.mean().sort_values(["year", "quarter"]).reset_index(drop=True))
    # The recovery rule starts only once the pandemic has begun.  Pre-pandemic
    # variation must not be mistaken for a pandemic rise.
    rise_rows = quarter.loc[quarter.pandemic_phase.ne("Pre-Pandemic") & quarter.respiratory_illness_pct.gt(baseline)]
    after_rise = int(rise_rows.index[0]) if not rise_rows.empty else None
    subsequent = quarter.loc[(quarter.index > after_rise) & quarter.respiratory_illness_pct.le(baseline)] if after_rise is not None else quarter.iloc[0:0]
    first_return = subsequent.iloc[0] if not subsequent.empty else None
    reversals = 0 if first_return is None else int(quarter.loc[(quarter.index > first_return.name) & quarter.respiratory_illness_pct.gt(baseline)].shape[0])
    phases.round(6).to_csv(LOCAL / "respiratory_illness_by_phase.csv", index=False)
    quarter.round(6).to_csv(LOCAL / "respiratory_illness_quarterly.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5)); sns.lineplot(quarter, x="year_quarter", y="respiratory_illness_pct", marker="o", ax=ax, color="#28755c"); ax.axhline(baseline, linestyle="--", color="#555", label="Pre-pandemic mean"); ax.set(title="Respiratory illness trend and recovery rule", xlabel="", ylabel="Mean recorded consultation share (%)"); ax.tick_params(axis="x", rotation=45); ax.legend(); footer(fig, "Question 1", "Arithmetic mean of health-system-quarter records; return is first later quarter at or below baseline", "2018 Q1–2024 Q4"); fig.tight_layout(rect=(0, .08, 1, 1)); save(fig, "respiratory_recovery.png")
    ret = float(first_return.respiratory_illness_pct) if first_return is not None else float("nan")
    quarter_ends = ("03-31", "06-30", "09-30", "12-31")
    period = ({"start": f"{int(first_return.year)}-{(int(first_return.quarter) - 1) * 3 + 1:02d}-01", "end": f"{int(first_return.year)}-{quarter_ends[int(first_return.quarter) - 1]}"} if first_return is not None else {"start": "2018-01-01", "end": "2024-12-31"})
    return [result("F-01", "Did respiratory illness return to baseline?", "Pre-pandemic respiratory illness mean", baseline, "percent", {"start": "2018-01-01", "end": "2020-03-31"}, "All challenge countries", "health-system quarter", int(perf.pandemic_phase.eq("Pre-Pandemic").sum()), "Arithmetic mean", "none", "Recorded prevalence may reflect access and recording as well as illness."), result("F-02", "When did respiratory illness first return to baseline?", "Respiratory illness at first return quarter", ret, "percent", period, "All challenge countries", "health-system quarter", 212, "First later quarter at or below pre-pandemic mean after an above-baseline quarter", "none", "The return rule is an explicit analytical choice; later reversals remain possible."), result("F-15", "Did respiratory illness rise again after its first return?", "Later above-baseline quarters", float(reversals), "quarters", {"start": "2020-01-01", "end": "2024-12-31"}, "All challenge countries", "health-system quarter", int(len(quarter)), "Count later aggregate quarters above the pre-pandemic mean after first return", "none", "A later rise is not evidence of a causal reversal or of disease severity.")], {"baseline": baseline, "first_return_quarter": None if first_return is None else first_return.year_quarter, "later_above_baseline_quarters": reversals}


def icu_and_waits(perf: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    phase = perf.loc[perf.pandemic_phase.isin(["Pre-Pandemic", "Acute Pandemic"])].groupby(["country_name", "pandemic_phase"], as_index=False).icu_occupancy_pct.mean()
    pivot = phase.pivot(index="country_name", columns="pandemic_phase", values="icu_occupancy_pct").reset_index(); pivot["change_pp"] = pivot["Acute Pandemic"] - pivot["Pre-Pandemic"]
    pivot.sort_values("change_pp", ascending=False).round(6).to_csv(LOCAL / "country_icu_pre_vs_acute.csv", index=False)
    waits = country_year(perf.loc[perf.year.isin([2019, 2021])], "elective_wait_weeks").pivot(index=["country_name", "iso3"], columns="year", values="elective_wait_weeks").reset_index(); waits["change_weeks"] = waits[2021] - waits[2019]
    overall = float(waits.change_weeks.mean()); waits["similar_half_week"] = waits.change_weeks.sub(overall).abs().le(.5); waits["similar_one_week"] = waits.change_weeks.sub(overall).abs().le(1.0); waits["similar_two_weeks"] = waits.change_weeks.sub(overall).abs().le(2.0); waits.sort_values("change_weeks", ascending=False).round(6).to_csv(LOCAL / "elective_waits_2019_vs_2021.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(13, 6)); shown = pivot.sort_values("change_pp"); axes[0].barh(shown.country_name, shown.change_pp, color="#b84a40"); axes[0].axvline(0, color="#333", linewidth=.8); axes[0].set(title="ICU occupancy: acute minus pre-pandemic", xlabel="Percentage points", ylabel=""); shown_waits = waits.sort_values("change_weeks"); axes[1].barh(shown_waits.country_name, shown_waits.change_weeks, color="#4a78a8"); axes[1].axvline(0, color="#333", linewidth=.8); axes[1].set(title="Elective waits: 2021 minus 2019", xlabel="Weeks", ylabel=""); footer(fig, "Questions 2–3", "Country arithmetic means; country values weighted equally for overall wait comparison", "2018 Q1–2021 Q4"); fig.tight_layout(rect=(0, .08, 1, 1)); save(fig, "icu_and_elective_wait_comparisons.png")
    return [result("F-03", "How did country ICU occupancy differ in the acute phase?", "Mean country acute-minus-pre-pandemic ICU change", float(pivot.change_pp.mean()), "percentage points", {"start": "2018-01-01", "end": "2021-09-30"}, "32 challenge countries", "country-period", len(pivot), "Country acute-phase mean minus country pre-pandemic mean, then equal-country mean", "each country equally", "ICU occupancy is a regional percentage; ICU-bed denominators are unavailable."), result("F-04", "How did elective waits change between 2019 and 2021?", "Equal-country mean waiting-time change", overall, "weeks", {"start": "2019-01-01", "end": "2021-12-31"}, "32 challenge countries", "country-year", len(waits), "2021 country mean minus 2019 country mean", "each country equally", "Regional medians cannot be interpreted as patient-level mean waits."), result("F-05", "How many countries had a similar elective-wait increase?", "Countries within one week of overall increase", float(waits.similar_one_week.sum()), "countries", {"start": "2019-01-01", "end": "2021-12-31"}, "32 challenge countries", "country-year", len(waits), "Absolute country change within 1 week of equal-country overall change", "each country equally", "The one-week similarity band is an analytical convention, not a clinical threshold."), result("F-16", "How sensitive is the similar-wait count to the selected band?", "Countries within half a week of overall increase", float(waits.similar_half_week.sum()), "countries", {"start": "2019-01-01", "end": "2021-12-31"}, "32 challenge countries", "country-year", len(waits), "Sensitivity scenario: absolute country change within 0.5 week of equal-country overall change", "each country equally", "This is a descriptive sensitivity calculation, not a clinical threshold."), result("F-17", "How sensitive is the similar-wait count to the selected band?", "Countries within two weeks of overall increase", float(waits.similar_two_weeks.sum()), "countries", {"start": "2019-01-01", "end": "2021-12-31"}, "32 challenge countries", "country-year", len(waits), "Sensitivity scenario: absolute country change within 2 weeks of equal-country overall change", "each country equally", "This is a descriptive sensitivity calculation, not a clinical threshold.")], {"overall_wait_change": overall, "similar_country_count": int(waits.similar_one_week.sum()), "similar_country_count_half_week": int(waits.similar_half_week.sum()), "similar_country_count_two_weeks": int(waits.similar_two_weeks.sum())}


def nordics_and_uk(perf: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    peers = ["Sweden", "Norway", "Denmark", "Finland", "Germany"]
    trend = perf.loc[perf.country_name.isin(peers) & perf.year.ge(2022)].groupby(["country_name", "year", "quarter", "year_quarter"], as_index=False).elective_wait_weeks.mean()
    reference = perf.loc[perf.country_name.isin(peers) & perf.year.eq(2019)].groupby("country_name", as_index=False).elective_wait_weeks.mean().rename(columns={"elective_wait_weeks": "wait_2019"})
    latest = trend.loc[trend.year.eq(2024)].groupby("country_name", as_index=False).elective_wait_weeks.mean().merge(reference, on="country_name"); latest["gap_2024_vs_2019"] = latest.elective_wait_weeks - latest.wait_2019
    trend.round(6).to_csv(LOCAL / "nordic_germany_recovery_quarterly.csv", index=False)
    uk = country_year(perf, "elective_wait_weeks").query("iso3 == 'GBR'").rename(columns={"elective_wait_weeks": "uk_wait"})
    eu = country_year(perf.query("is_eu_member"), "elective_wait_weeks").groupby("year", as_index=False).elective_wait_weeks.mean().rename(columns={"elective_wait_weeks": "eu_wait"})
    spend_uk = country_year(perf, "health_spend_per_capita_usd").query("iso3 == 'GBR'").rename(columns={"health_spend_per_capita_usd": "uk_spend"})
    spend_eu = country_year(perf.query("is_eu_member"), "health_spend_per_capita_usd").groupby("year", as_index=False).health_spend_per_capita_usd.mean().rename(columns={"health_spend_per_capita_usd": "eu_spend"})
    benchmark = uk[["year", "uk_wait"]].merge(eu[["year", "eu_wait"]], on="year").merge(spend_uk[["year", "uk_spend"]], on="year").merge(spend_eu[["year", "eu_spend"]], on="year"); benchmark["wait_gap"] = benchmark.uk_wait - benchmark.eu_wait; benchmark["spend_gap"] = benchmark.uk_spend - benchmark.eu_spend; benchmark.round(6).to_csv(LOCAL / "uk_vs_eu_waits_and_spending.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5)); sns.lineplot(trend, x="year_quarter", y="elective_wait_weeks", hue="country_name", marker="o", ax=axes[0]); axes[0].set(title="Recovery: Sweden, Norway, Denmark, Finland and Germany", xlabel="", ylabel="Mean elective wait (weeks)"); axes[0].tick_params(axis="x", rotation=45); sns.lineplot(benchmark.melt("year", value_vars=["uk_wait", "eu_wait"], var_name="series", value_name="wait"), x="year", y="wait", hue="series", marker="o", ax=axes[1]); axes[1].set(title="UK versus equal-country EU elective waits", ylabel="Mean elective wait (weeks)"); footer(fig, "Questions 4–5", "Arithmetic country-year means; EU comparator averages one value per member country", "2019–2024"); fig.tight_layout(rect=(0, .08, 1, 1)); save(fig, "recovery_and_uk_eu_benchmark.png")
    return [result("F-06", "How did Sweden, Norway, Denmark, Finland and Germany recover after 2021?", "Mean 2024 elective-wait gap versus 2019", float(latest.gap_2024_vs_2019.mean()), "weeks", {"start": "2019-01-01", "end": "2024-12-31"}, "Sweden, Norway, Denmark, Finland and Germany", "country-year", len(latest), "2024 country mean minus 2019 country mean; then equal-country mean", "each country equally", "Elective wait is a regional median; patient distribution and queue size are unavailable."), result("F-07", "How do UK waits compare with EU members?", "Mean UK-minus-EU waiting-time gap", float(benchmark.wait_gap.mean()), "weeks", {"start": "2018-01-01", "end": "2024-12-31"}, "United Kingdom versus ten EU challenge countries", "country-year", len(benchmark), "UK annual country mean minus equal-country EU annual mean", "each EU member equally", "Cross-country waits are descriptive and not case-mix adjusted."), result("F-08", "How does UK healthcare expenditure compare with EU members?", "Mean UK-minus-EU annualised spending gap", float(benchmark.spend_gap.mean()), "USD per person", {"start": "2018-01-01", "end": "2024-12-31"}, "United Kingdom versus ten EU challenge countries", "country-year", len(benchmark), "Annual country means of quarterly annualised USD per person; UK minus equal-country EU", "each EU member equally", "Current USD figures are not price-, exchange-rate-, case-mix- or volume-adjusted.")], {"five_country_2024_wait_gap": float(latest.gap_2024_vs_2019.mean()), "uk_eu_wait_gap": float(benchmark.wait_gap.mean()), "uk_eu_spend_gap": float(benchmark.spend_gap.mean())}


def workforce(perf: pd.DataFrame, work: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    corr = float(work.vacancy_rate_pct.corr(work.burnout_index))
    uk = work.query("iso3 == 'GBR'").groupby("survey_year", as_index=False).vacancy_rate_pct.mean().rename(columns={"vacancy_rate_pct": "uk_vacancy"})
    eu = work.query("is_eu_member").groupby(["country_name", "survey_year"], as_index=False).vacancy_rate_pct.mean().groupby("survey_year", as_index=False).vacancy_rate_pct.mean().rename(columns={"vacancy_rate_pct": "eu_vacancy"})
    vacancy = uk.merge(eu, on="survey_year"); vacancy["gap"] = vacancy.uk_vacancy - vacancy.eu_vacancy
    high = work.query("income_group == 'High income' and iso3 != 'GBR' and survey_year >= 2022").groupby(["country_name", "survey_year"], as_index=False).burnout_index.mean().groupby("survey_year", as_index=False).burnout_index.mean().rename(columns={"burnout_index": "high_income_peer_burnout"})
    uk_burn = work.query("iso3 == 'GBR' and survey_year >= 2022").groupby("survey_year", as_index=False).burnout_index.mean().rename(columns={"burnout_index": "uk_burnout"})
    burnout = uk_burn.merge(high, on="survey_year"); burnout["gap"] = burnout.uk_burnout - burnout.high_income_peer_burnout
    vacancy.round(6).to_csv(LOCAL / "uk_vs_eu_vacancies.csv", index=False); burnout.round(6).to_csv(LOCAL / "uk_vs_high_income_burnout.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5)); sns.regplot(work, x="vacancy_rate_pct", y="burnout_index", scatter_kws={"alpha": .28, "s": 14}, line_kws={"color": "#b84a40"}, ax=axes[0]); axes[0].set(title=f"Vacancy and burnout (Pearson r = {corr:.3f})", xlabel="Vacancy rate (%)", ylabel="Burnout index"); sns.lineplot(vacancy.melt("survey_year", value_vars=["uk_vacancy", "eu_vacancy"], var_name="series", value_name="vacancy"), x="survey_year", y="vacancy", hue="series", marker="o", ax=axes[1]); axes[1].set(title="UK versus equal-country EU vacancy rate", xlabel="", ylabel="Mean vacancy rate (%)"); footer(fig, "Questions 6–7", "Pearson correlation of annual health-system survey records; country-peer comparisons calculated before peer averaging", "2018–2024"); fig.tight_layout(rect=(0, .08, 1, 1)); save(fig, "workforce_comparisons.png")
    return [result("F-09", "What is the vacancy and burnout association?", "Pearson vacancy-burnout correlation", corr, "correlation coefficient", {"start": "2018-10-01", "end": "2024-12-31"}, "All challenge health systems", "health-system annual survey", len(work), "Pearson correlation of paired survey records", "none; every survey record contributes equally", "Repeated observations and unmeasured factors mean this is descriptive, not causal."), result("F-10", "How do UK vacancies compare with EU members?", "Mean UK-minus-EU vacancy gap", float(vacancy.gap.mean()), "percentage points", {"start": "2018-10-01", "end": "2024-12-31"}, "United Kingdom versus ten EU challenge countries", "country-year", len(vacancy), "UK annual country mean minus equal-country EU annual mean", "each EU member equally", "Vacancy definitions are assumed comparable within the synthetic scenario."), result("F-11", "How does UK burnout compare with other high-income countries after 2022?", "Mean UK-minus-peer burnout gap", float(burnout.gap.mean()), "index points", {"start": "2022-10-01", "end": "2024-12-31"}, "United Kingdom versus 18 other high-income challenge countries", "country-year", len(burnout), "UK annual country mean minus equal-country high-income peer annual mean", "each peer country equally", "Burnout is a synthetic index, not a clinical diagnosis or prevalence estimate.")], {"vacancy_burnout_correlation": corr, "uk_eu_vacancy_gap": float(vacancy.gap.mean()), "uk_peer_burnout_gap": float(burnout.gap.mean())}


def diseases(perf: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    annual_country = perf.groupby(["country_name", "who_region", "income_group", "year"], as_index=False)[["cardiovascular_prevalence_pct", "diabetes_prevalence_pct", "cancer_incidence_per_100k"]].mean()
    who = annual_country.groupby(["who_region", "year"], as_index=False)[["cardiovascular_prevalence_pct", "diabetes_prevalence_pct"]].mean(); cancer = annual_country.groupby(["income_group", "year"], as_index=False).cancer_incidence_per_100k.mean()
    who.round(6).to_csv(LOCAL / "disease_trends_by_who_region.csv", index=False); cancer.round(6).to_csv(LOCAL / "cancer_incidence_by_income_group.csv", index=False)
    highlow = cancer.query("income_group in ['High income', 'Low income']").pivot(index="year", columns="income_group", values="cancer_incidence_per_100k").reset_index(); highlow["high_minus_low"] = highlow["High income"] - highlow["Low income"]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5)); sns.lineplot(who, x="year", y="cardiovascular_prevalence_pct", hue="who_region", marker="o", ax=axes[0]); axes[0].set(title="Cardiovascular prevalence", ylabel="Mean crude prevalence (%)"); sns.lineplot(who, x="year", y="diabetes_prevalence_pct", hue="who_region", marker="o", ax=axes[1]); axes[1].set(title="Diabetes prevalence", ylabel="Mean age-adjusted adult prevalence (%)"); sns.lineplot(cancer, x="year", y="cancer_incidence_per_100k", hue="income_group", marker="o", ax=axes[2]); axes[2].set(title="Cancer incidence by income group", ylabel="Mean crude incidence per 100,000"); footer(fig, "Question 8", "Country-year arithmetic means, then equal-country group mean", "2018–2024"); fig.tight_layout(rect=(0, .08, 1, 1)); save(fig, "disease_trends.png")
    return [result("F-12", "How did cardiovascular disease vary by WHO region?", "2024 spread of WHO-region cardiovascular prevalence", float(who.query("year == 2024").cardiovascular_prevalence_pct.max() - who.query("year == 2024").cardiovascular_prevalence_pct.min()), "percentage points", {"start": "2018-01-01", "end": "2024-12-31"}, "WHO regions in the challenge countries", "country-year", int(annual_country.groupby(["country_name", "year"]).ngroups), "Country-year means, then equal-country WHO-region means", "each country equally", "Crude cardiovascular prevalence depends on age composition and recording."), result("F-13", "How did diabetes vary by WHO region?", "2024 spread of WHO-region diabetes prevalence", float(who.query("year == 2024").diabetes_prevalence_pct.max() - who.query("year == 2024").diabetes_prevalence_pct.min()), "percentage points", {"start": "2018-01-01", "end": "2024-12-31"}, "WHO regions in the challenge countries", "country-year", int(annual_country.groupby(["country_name", "year"]).ngroups), "Country-year means, then equal-country WHO-region means", "each country equally", "Age-adjusted comparative prevalence among adults aged 20–79; synthetic recorded measure."), result("F-14", "How did cancer incidence compare in high- and low-income countries?", "Mean 2018–2024 high-minus-low-income cancer incidence gap", float(highlow.high_minus_low.mean()), "per 100,000 population", {"start": "2018-01-01", "end": "2024-12-31"}, "High- versus low-income challenge countries", "country-year", len(highlow), "Annual country means followed by equal-country income-group means", "each country equally", "Recorded incidence can reflect detection, access and age differences; it is not a measure of underlying risk alone.")], {"cancer_high_low_gap": float(highlow.high_minus_low.mean())}



def required_comparisons(perf: pd.DataFrame, work: pd.DataFrame) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Explicit ED trough, annual burnout peak, and baseline/change comparisons."""
    ed = perf.groupby(["year", "quarter", "year_quarter"], as_index=False).ed_4hr_pct.mean().sort_values(["year", "quarter"])
    worst = ed.loc[ed.ed_4hr_pct.idxmin()]
    annual = work.groupby("survey_year", as_index=False).burnout_index.mean()
    peak = annual.loc[annual.burnout_index.idxmax()]
    uk = country_year(perf, "elective_wait_weeks").query("iso3 == 'GBR'").copy()
    uk["gap_vs_2019"] = uk.elective_wait_weeks - float(uk.loc[uk.year.eq(2019), "elective_wait_weeks"].iloc[0])
    uk_gap = float(uk.loc[uk.year.eq(2024), "gap_vs_2019"].iloc[0])
    peer = work.query("income_group == 'High income' and iso3 != 'GBR'").groupby(["iso3", "survey_year"]).burnout_index.mean().groupby("survey_year").mean()
    uk_b = work.query("iso3 == 'GBR'").groupby("survey_year").burnout_index.mean()
    uk_change = float(uk_b.loc[2024] - uk_b.loc[2022])
    peer_change = float(peer.loc[2024] - peer.loc[2022])
    ed.round(6).to_csv(LOCAL / "ed_quarterly.csv", index=False)
    annual.round(6).to_csv(LOCAL / "annual_burnout.csv", index=False)
    uk.round(6).to_csv(LOCAL / "uk_waits_vs_2019.csv", index=False)
    pd.DataFrame({"uk_burnout": uk_b, "peer_burnout": peer, "uk_change_vs_2022": uk_b - uk_b.loc[2022], "peer_change_vs_2022": peer - peer.loc[2022]}).loc[2022:2024].round(6).to_csv(LOCAL / "burnout_change_after_2022.csv")
    records = [
        result("F-18", "When did ED four-hour performance fall furthest?", "Lowest quarterly mean ED four-hour performance", float(worst.ed_4hr_pct), "percent", {"start": f"{int(worst.year)}-{(int(worst.quarter)-1)*3+1:02d}-01", "end": f"{int(worst.year)}-{('03-31','06-30','09-30','12-31')[int(worst.quarter)-1]}"}, "All challenge countries", "health-system quarter", int(perf.year_quarter.eq(worst.year_quarter).sum()), "Minimum of 28 unweighted quarterly system means", "none", "Not weighted by ED patient counts."),
        result("F-19", "When did annual burnout peak?", "Highest annual mean burnout", float(peak.burnout_index), "index points", {"start": f"{int(peak.survey_year)}-10-01", "end": f"{int(peak.survey_year)}-12-31"}, "All challenge systems", "health-system annual survey", int(work.survey_year.eq(peak.survey_year).sum()), "Maximum of seven unweighted annual survey means", "none", "Synthetic staff index; not a clinical diagnosis."),
        result("F-20", "How did UK elective waits change relative to 2019?", "UK 2024 minus 2019 wait gap", uk_gap, "weeks", {"start": "2019-01-01", "end": "2024-12-31"}, "United Kingdom", "country-year comparison", 1, "2024 country mean minus 2019 country mean", "none", "Mean of regional median waits, not a patient-level median."),
        result("F-21", "How did UK burnout change after 2022?", "UK burnout change 2022 to 2024", uk_change, "index points", {"start": "2022-10-01", "end": "2024-12-31"}, "United Kingdom", "country-year comparison", 1, "2024 mean minus 2022 mean", "none", "Annual synthetic survey index."),
        result("F-22", "How did high-income peer burnout change after 2022?", "High-income peer burnout change 2022 to 2024", peer_change, "index points", {"start": "2022-10-01", "end": "2024-12-31"}, "18 high-income challenge countries excluding UK", "country-year comparison", int(work.query("income_group == 'High income' and iso3 != 'GBR'").iso3.nunique()), "Equal-country mean of 2024 minus 2022 country changes", "each peer equally", "Annual synthetic survey index; not a causal estimate."),
        result("F-23", "How does UK spending compare across the full period?", "UK mean annualised health spending", float(country_year(perf, "health_spend_per_capita_usd").query("iso3 == 'GBR'").health_spend_per_capita_usd.mean()), "USD per person", {"start":"2018-01-01","end":"2024-12-31"}, "United Kingdom", "country-year", 7, "Mean of annual country means", "each year equally", "Current USD; not adjusted for purchasing power."),
        result("F-24", "How does EU spending compare across the full period?", "EU mean annualised health spending", float(country_year(perf.query("is_eu_member"), "health_spend_per_capita_usd").health_spend_per_capita_usd.mean()), "USD per person", {"start":"2018-01-01","end":"2024-12-31"}, "Ten EU challenge countries", "country-year", 70, "Equal-country and equal-year mean of annual country means", "each country-year equally", "Current USD; not adjusted for purchasing power."),
    ]
    return records, {"worst_ed_quarter": str(worst.year_quarter), "worst_ed_pct": float(worst.ed_4hr_pct), "peak_burnout_year": int(peak.survey_year), "peak_burnout": float(peak.burnout_index), "uk_wait_2024_vs_2019": uk_gap, "uk_burnout_change": uk_change, "peer_burnout_change": peer_change, "uk_spend_mean": records[-2]["value"], "eu_spend_mean": records[-1]["value"]}


def main() -> None:
    for folder in (LOCAL, HERE, FIG): folder.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    perf, work = load()
    blocks = [respiratory(perf), icu_and_waits(perf), nordics_and_uk(perf), workforce(perf, work), diseases(perf), required_comparisons(perf, work)]
    records = [item for block, _ in blocks for item in block]
    # Counts refer to the actual comparison units rather than the full input table.
    comparison_meta = {"F-15":["quarter",7],"F-03":["country comparison",32],"F-04":["country comparison",32],"F-05":["country comparison",32],"F-16":["country comparison",32],"F-17":["country comparison",32],"F-06":["country comparison",5],"F-07":["annual peer comparison",7],"F-08":["annual peer comparison",7],"F-10":["annual peer comparison",7],"F-11":["annual peer comparison",3],"F-12":["country-year",32],"F-13":["country-year",32],"F-14":["annual income-group comparison",7]}
    for item in records:
        if item["id"] in comparison_meta:
            item["grain"], item["observations"] = comparison_meta[item["id"]]
        if item["id"] in ("F-12", "F-13"):
            item["period"] = {"start": "2024-01-01", "end": "2024-12-31"}
        if item["id"] == "F-15":
            item["period"] = {"start": "2023-04-01", "end": "2024-12-31"}
    summary = {"data_provenance": "official_synthetic", "additional_simulated_records_generated": False, **{f"section_{i+1}": data for i, (_, data) in enumerate(blocks)}}
    batch = {"schemaVersion": 1, "analysisVersion": "official-brief-followup-v1", "producedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "analyst": "Sindhu", "results": records, "recommendations": [{"id": "FR-01", "problem": "The remaining official comparisons identify access, workforce and recovery differences but cannot establish causes.", "evidenceIds": ["F-04", "F-07", "F-09"], "metric": "Documented comparison indicators", "priority": "high", "priorityRationale": "Waiting time, peer gaps and workforce association are decision-relevant signals.", "rule": "Use country and period comparisons to prioritise a review, then verify local denominators and context before action.", "proposedAction": "Create a quarterly review pack combining elective waits, ICU, respiratory recovery and workforce pressure.", "expectedBenefit": "A reproducible starting point for operational review rather than unsupported causal conclusions.", "source": SOURCE, "assumptions": ["The official synthetic data remain the agreed demo evidence source."], "limitations": ["This recommendation is not a clinical standard or causal-effect estimate."]}]}
    (HERE / "result_batch.json").write_text(json.dumps(batch, indent=2), encoding="utf-8")
    (HERE / "numerical_findings.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
