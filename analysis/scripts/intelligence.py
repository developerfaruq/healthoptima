"""Build official decision views from validated quarterly and annual facts."""
import pandas as pd

QUARTERLY = {
    "icu_occupancy_pct": ("ICU occupancy", "%"),
    "ed_4hr_pct": ("ED within four hours", "%"),
    "elective_wait_weeks": ("Elective waits", "weeks"),
    "respiratory_illness_pct": ("Recorded respiratory consultations", "%"),
    "health_spend_per_capita_usd": ("Annualized spending per person", "USD"),
    "cardiovascular_prevalence_pct": ("Recorded cardiovascular prevalence", "% · crude"),
    "diabetes_prevalence_pct": ("Diabetes prevalence, ages 20–79", "% · age-adjusted"),
    "cancer_incidence_per_100k": ("Annualized recorded cancer incidence", "per 100,000 · crude"),
}
ANNUAL = {
    "burnout_index": ("Burnout", "index points"),
    "vacancy_rate_pct": ("Funded vacancies", "%"),
    "doctors_per_1000": ("Practising doctors", "per 1,000"),
    "nurses_per_1000": ("Practising nurses and midwives", "per 1,000"),
}
SOURCE = "fact_health_performance.csv · country.csv · date.csv"
SURVEY = "workforce.csv · country.csv · health_system.csv"
RECORD = "Arithmetic mean of available regional records in each displayed period."
PEER = "Mean of regional records per country, then equal weight per country in each group."
WAIT = "Waits are means of regional medians in weeks."
SPEND = "USD per person is an annualized rate averaged over the period. Annual rates are not summed or adjusted for prices."
DISEASE = "Recording, detection and access affect comparisons. Crude cardiovascular and cancer measures also reflect age composition. Each cohort covers only countries in the dataset."


def series(id, title, unit, time, group, values, method, source=SOURCE, chart=True):
    return dict(id=id, title=title, unit=unit, time=time, group=group, method=method,
                source=source, chart=chart, rows=values)


def grouped(frame, period, metric, cohort="group", country_weight=False):
    result = []
    for (time, group), rows in frame.groupby([period, cohort], sort=False):
        valid = rows.dropna(subset=[metric])
        if valid.empty:
            continue
        values = valid.groupby("iso3")[metric].mean() if country_weight else valid[metric]
        result.append(dict(period=str(time), group=str(group), value=float(values.mean()),
                           records=len(valid), countries=valid.iso3.nunique()))
    return result


def metric_series(metric, frame, period, group, method, *, id=None, title=None,
                  equal=False, chart=True, source=SOURCE):
    name, unit = (QUARTERLY | ANNUAL)[metric]
    return series(id or metric, title or name, unit, period.replace("_", " "), group,
                  grouped(frame, period, metric, country_weight=equal), method, source, chart)


def uk_eu(frame):
    return frame[frame.is_eu_member | frame.iso3.eq("GBR")].assign(
        group=lambda f: f.iso3.map(lambda code: "UK" if code == "GBR" else "EU peers"))


def build_views(perf, workforce, country, systems, version, category):
    attributes = country[["iso3", "country_name", "who_region", "income_group", "is_eu_member"]]
    q = perf.merge(attributes, on="iso3", validate="many_to_one").sort_values("date_id")
    w = workforce.merge(attributes, on="iso3", validate="many_to_one").merge(
        systems[["system_id", "system_code"]], on="system_id", validate="many_to_one"
    ).rename(columns={"survey_year": "year"}).sort_values("year")
    all_q, all_w = q.assign(group="All countries"), w.assign(group="All countries")
    by_country = q.assign(group=q.country_name)
    peers, workforce_peers = uk_eu(q), uk_eu(w)
    tables = {}
    facts = {}
    decisions = {}

    icu, ed, resp = "icu_occupancy_pct", "ed_4hr_pct", "respiratory_illness_pct"
    phases = by_country[by_country.pandemic_phase.isin(["Pre-Pandemic", "Acute Pandemic"])]
    def difference(table, before, after):
        baseline = {r["group"]: r for r in table["rows"] if r["period"] == before}
        return [dict(r, period=f"{after} − {before}", value=r["value"] - baseline[r["group"]]["value"],
                     records=r["records"] + baseline[r["group"]]["records"])
                for r in table["rows"] if r["period"] == after and r["group"] in baseline]

    icu_phases = metric_series(icu, phases, "pandemic_phase", "Country", RECORD, chart=False)
    icu_change = series("icu_change", "Acute minus pre-pandemic ICU occupancy", "percentage points",
                        "Comparison", "Country", difference(icu_phases, "Pre-Pandemic", "Acute Pandemic"),
                        RECORD, chart=False)
    extrema = []
    for metric, find, label in [(icu, max, "Peak ICU"), (ed, min, "Lowest ED")]:
        for _, rows in pd.concat([all_q, by_country]).groupby("group"):
            point = find(grouped(rows, "year_quarter", metric), key=lambda r: r["value"])
            extrema.append(dict(point, group=f'{point["group"]} · {label}'))
    respiratory_baseline = all_q[all_q.pandemic_phase.eq("Pre-Pandemic")][resp].mean()
    respiratory = metric_series(resp, all_q, "year_quarter", "Scope", RECORD)
    later = [r for r in respiratory["rows"] if r["period"] > "2020 Q1"]
    above = False
    first = None
    for p in later:
        if above and p["value"] <= respiratory_baseline:
            first = p
            break
        above = above or p["value"] > respiratory_baseline
    icu_peak = next(r for r in extrema if r["group"] == "All countries · Peak ICU")
    ed_worst = next(r for r in extrema if r["group"] == "All countries · Lowest ED")
    ed_series = grouped(all_q, "year_quarter", ed)
    worst_drop = min(((cur["value"] - prev["value"], cur["period"])
                      for prev, cur in zip(ed_series, ed_series[1:])))
    facts["recovery"] = [
        f'The largest quarter-to-quarter ED decline was {worst_drop[0]:.2f} percentage points in {worst_drop[1]}.',
        f'Synthetic ICU occupancy peaked at {icu_peak["value"]:.2f}% in {icu_peak["period"]}; ED four-hour performance reached its low of {ed_worst["value"]:.2f}% in {ed_worst["period"]}.',
        f'After exceeding the pre-pandemic mean of {respiratory_baseline:.2f}%, recorded respiratory consultations first returned to or below it in {first["period"]}. '
        f'{sum(p["value"] > respiratory_baseline for p in later if p["period"] > first["period"])} later quarters exceeded it again.'
        if first else f'No return to or below the pre-pandemic mean of {respiratory_baseline:.2f}% after an observed exceedance.',
        "Respiratory consultations depend on recording and access. ICU and ED rates lack bed and attendance denominators.",
    ]
    tables["recovery"] = [
        metric_series(icu, all_q, "year_quarter", "Scope", RECORD),
        metric_series(ed, all_q, "year_quarter", "Scope", RECORD),
        respiratory,
        metric_series(resp, all_q, "pandemic_phase", "Scope", RECORD, id="resp_phases"),
        icu_phases, icu_change,
        series("extrema", "Peak ICU and lowest ED quarters", "%", "Quarter", "Country and measure",
               extrema, RECORD + " Earliest quarter shown in a tie.", chart=False),
    ]

    wait, spend = "elective_wait_weeks", "health_spend_per_capita_usd"
    selected = by_country[by_country.year.isin([2019, 2021])]
    wait_years = metric_series(wait, selected, "year", "Country", RECORD + " " + WAIT, chart=False)
    changes = difference(wait_years, "2019", "2021")
    overall = sum(r["value"] for r in changes) / len(changes)
    def similar_within(threshold):
        return [r["group"] for r in changes if r["value"] > 0 and abs(r["value"] - overall) <= threshold]
    similar = similar_within(1)
    wide = q[q.year.isin([2019, 2021])].assign(group="All countries")
    baseline = float(peers[peers.group.eq("UK") & peers.year.eq(2019)][wait].mean())
    uk_wait = metric_series(wait, peers, "year", "Peer group", PEER + " " + WAIT, equal=True)
    baseline_rows = [dict(r, group="UK 2019 baseline", value=baseline,
                          records=int(len(peers[peers.group.eq("UK") & peers.year.eq(2019)])))
                     for r in uk_wait["rows"] if r["group"] == "UK"]
    uk_wait["rows"].extend(baseline_rows)
    facts["benchmark"] = [
        f'Elective waits increased by {overall:.2f} weeks from 2019 to 2021 with equal country weights. '
        f'{len(similar)} of {len(changes)} countries had a positive increase within one week of this change ({", ".join(similar)}). '
        f'The count is {len(similar_within(0.5))} at half a week and {len(similar_within(2))} at two weeks.',
    ]
    five = by_country[by_country.iso3.isin(["SWE", "NOR", "DNK", "FIN", "DEU"])]
    five_baselines = metric_series(wait, five[five.year.isin([2019, 2024])], "year", "Country", RECORD + " " + WAIT)
    tables["benchmark"] = [
        uk_wait,
        metric_series(wait, five[five.year.ge(2022)], "year_quarter", "Country", RECORD + " " + WAIT,
                      id="five_country_waits"),
        series("five_country_gap", "Recovery gap, 2024 minus 2019", "weeks", "Comparison", "Country",
               difference(five_baselines, "2019", "2024"), RECORD + " " + WAIT, chart=False),
        metric_series(wait, wide, "year", "Scope", PEER + " " + WAIT,
                      id="overall_waits", equal=True),
        wait_years,
        series("wait_change", "Country change, 2021 minus 2019", "weeks", "Comparison", "Country",
               changes, RECORD + " " + WAIT, chart=False),
    ]

    annual_spend = metric_series(spend, peers, "year", "Peer group", PEER + " " + SPEND, equal=True)
    tables["expenditure"] = [
        annual_spend,
        metric_series(spend, peers.assign(window="2018–2024"), "window", "Peer group", PEER + " " + SPEND,
                      id="full_spend", equal=True, chart=False),
        dict(uk_wait, rows=[r for r in uk_wait["rows"] if r["group"] != "UK 2019 baseline"]),
        metric_series(ed, peers, "year", "Peer group", PEER, equal=True),
        metric_series(icu, peers, "year", "Peer group", PEER, equal=True),
    ]
    full = {r["group"]: r["value"] for r in tables["expenditure"][1]["rows"]}
    facts["expenditure"] = [
        f'Across 2018–2024, annualized UK spending averaged USD {full["UK"]:,.2f} per person versus USD {full["EU peers"]:,.2f} for equal-weighted EU peers.',
        "Compare spending, waits and acute-care performance at the same annual geography grain. These comparisons do not estimate efficiency or spending effects."]

    newest = max(str(year) for year in peers.year)
    uk_row = lambda t: next(r["value"] for r in t["rows"] if r["period"] == newest and r["group"] == "UK")
    if uk_row(uk_wait) > baseline:
        decisions["expenditure"] = [{
            "evidence": f'{newest} UK elective waits averaged {uk_row(uk_wait):.2f} weeks versus {baseline:.2f} in 2019. Annualized spending averaged USD {uk_row(annual_spend):,.2f} per person in {newest}.',
            "action": "Review where expenditure is allocated alongside cancellations and existing staffed capacity.",
            "owner": "Finance and elective operations leads",
            "indicator": "Annualized spending per person, elective waits and staffed session utilization",
            "priority": "Review priority because the latest annual waits remain above the UK baseline.",
            "limitation": "The sources lack spending by service and price adjustment. The paired measures cannot identify waste or establish investment effects.",
        }]

    burnout, vacancy = "burnout_index", "vacancy_rate_pct"
    income = w[w.income_group.eq("High income") & w.year.ge(2022)].assign(
        group=lambda f: f.iso3.map(lambda code: "UK" if code == "GBR" else "Other high-income countries"))
    national_burnout = metric_series(burnout, all_w, "year", "Scope", RECORD, source=SURVEY)
    peak = max(national_burnout["rows"], key=lambda r: r["value"])
    peer_burnout = metric_series(burnout, income, "year", "Peer group", PEER, id="burnout_peers",
                                 equal=True, source=SURVEY)
    follow_up = difference(peer_burnout, "2022", "2024")
    vacancy_peers = metric_series(vacancy, workforce_peers, "year", "Peer group", PEER, equal=True, source=SURVEY)
    latest_year = max(r["period"] for r in vacancy_peers["rows"])
    latest_vacancy = {r["group"]: r["value"] for r in vacancy_peers["rows"] if r["period"] == latest_year}
    latest_burnout = {r["group"]: r["value"] for r in peer_burnout["rows"] if r["period"] == latest_year}
    if latest_vacancy["UK"] > latest_vacancy["EU peers"] and latest_burnout["UK"] > latest_burnout["Other high-income countries"]:
        decisions["workforce"] = [{
            "evidence": f'In {latest_year}, UK vacancies were {latest_vacancy["UK"]:.2f}% versus {latest_vacancy["EU peers"]:.2f}% for the EU peers. UK burnout was {latest_burnout["UK"]:.2f} versus {latest_burnout["Other high-income countries"]:.2f} points for the other high-income countries.',
            "action": "Review unfilled posts, workload and survey participation with regional roster leads.",
            "owner": "Workforce operations lead", "indicator": "Vacancy rate and burnout at the next annual survey",
            "priority": "Review priority because both measures exceed their specified peers in the latest survey.",
            "limitation": "Peer means use equal country weights. The gaps cannot establish causes or determine staffing requirements.",
        }]
    facts["workforce"] = [
        f'Annual burnout peaked at {peak["value"]:.2f} index points in {peak["period"]}.',
        "The scatter uses paired regional Q4 surveys. Pearson r is descriptive. Repeated regions, common trends and unmeasured factors can influence the association.",
    ]
    tables["workforce"] = [
        national_burnout,
        vacancy_peers,
        peer_burnout,
        series("burnout_change", "Burnout change since 2022", "index points", "Comparison", "Peer group",
               follow_up, PEER, SURVEY, chart=False),
        *[metric_series(metric, all_w, "year", "Scope", RECORD, source=SURVEY)
          for metric in ["doctors_per_1000", "nurses_per_1000"]],
    ]
    tables["disease"] = [
        metric_series(metric, q.assign(group=q[cohort]), "year", group, PEER + " " + DISEASE, equal=True)
        for metric, cohort, group in [
            ("cardiovascular_prevalence_pct", "who_region", "WHO region"),
            ("diabetes_prevalence_pct", "who_region", "WHO region"),
            ("cancer_incidence_per_100k", "income_group", "Income group"),
        ]
    ]
    cancer = tables["disease"][2]
    yearly_cancer = {(r["group"], r["period"]): r["value"] for r in cancer["rows"]}
    first_year, last_year = min(p for _, p in yearly_cancer), max(p for _, p in yearly_cancer)
    def cancer_change(group):
        return yearly_cancer[group, last_year] - yearly_cancer[group, first_year]
    facts["disease"] = [
        f'From {first_year} to {last_year}, recorded cancer incidence changed by {cancer_change("High income"):+.2f} per 100,000 in high-income countries and {cancer_change("Low income"):+.2f} in low-income countries using equal country weights.',
        DISEASE,
    ]
    surveys = w[["iso3", "country_name", "system_code", "year", *ANNUAL]].to_dict("records")
    demo = category == "demo_synthetic"
    if demo:
        for view_tables in tables.values():
            for table in view_tables:
                table["source"] = "HealthOptima demonstration generator · " + (
                    "annual survey panel" if table["source"] == SURVEY else "quarterly performance panel")
    return {
        key: dict(context=dict(category=category, version=version,
                               source=(value[0]["source"])),

                  findings=facts[key], decisions=decisions.get(key, []), tables=value, surveys=surveys if key == "workforce" else [])
        for key, value in tables.items()
    }
