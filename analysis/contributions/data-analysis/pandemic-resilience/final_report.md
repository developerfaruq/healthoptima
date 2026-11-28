# HealthOptima: Health System Resilience Analysis

## Executive summary

This analysis uses the supplied **official synthetic HealthOptima challenge dataset** from **2018 Q1 to 2024 Q4**: 5,936 health-performance records, 1,484 workforce records, 212 health systems, and 32 countries. All findings are descriptive. **This contribution generated no additional simulated records.**

The data show a clear pandemic shock followed by incomplete service recovery. During the acute pandemic, population-weighted ICU occupancy increased by **9.65 percentage points**, ED four-hour performance fell by **4.43 percentage points**, and elective waits increased by **5.31 weeks** relative to the pre-pandemic baseline. By the post-pandemic period, ED performance remained **12.98 percentage points below** the pre-pandemic level and elective waits remained **3.16 weeks higher**.

## Data and method

| Table | Records | Use in analysis |
|---|---:|---|
| `country.csv` | 32 | Country, region, income group and healthcare model |
| `health_system.csv` | 212 | Health-system population and area type |
| `date.csv` | 28 quarters | Year, quarter and pandemic phase |
| `fact_health_performance.csv` | 5,936 | Service delivery, outcomes and spending indicators |
| `workforce.csv` | 1,484 | Staffing, vacancy and burnout indicators |

The analysis joins the fact tables to their country, system and date dimensions. Tasks A, B, D and E use population-weighted averages based on each system's `population_thousands`; Task C uses unweighted country-year averages before calculating correlations. Calculations retain full precision and only final displayed values are rounded.

## Task A: Pandemic service pressure

| Metric | Pre-pandemic | Acute pandemic | Change |
|---|---:|---:|---:|
| ICU occupancy | 69.40% | 79.05% | +9.65 percentage points |
| ED four-hour performance | 77.67% | 73.24% | -4.43 percentage points |
| Elective waiting time | 10.08 weeks | 15.39 weeks | +5.31 weeks |
| Excess mortality | -0.73 per 100k | 28.34 per 100k | +29.06 per 100k |

**Finding:** The acute phase placed simultaneous pressure on critical-care capacity, emergency flow, planned care and mortality outcomes.

## Task B: Workforce pressure

| Metric | 2018 | 2024 | Change |
|---|---:|---:|---:|
| Doctors per 1,000 people | 1.69 | 1.77 | +0.08 |
| Nurses per 1,000 people | 4.08 | 4.34 | +0.27 |
| Vacancy rate | 8.40% | 10.11% | +1.72 percentage points |
| Burnout index | 59.21 | 64.26 | +5.05 points |

**Finding:** Staffing density improved slightly, but vacancy and burnout were still worse than the 2018 baseline. More staff alone did not fully remove workforce strain.

## Task C: Spending and outcome associations

| Comparison | Correlation | Plain-language interpretation |
|---|---:|---|
| Spending and ED four-hour performance | +0.401 | Moderate positive association |
| Spending and elective wait weeks | -0.349 | Moderate inverse association |
| Spending and mortality per 1,000 | +0.326 | Moderate positive association |

**Finding:** Higher spending is associated with better ED performance and shorter waits in this dataset, but the result does not prove that spending caused those outcomes. Country demographics, care models, case mix and reporting practices may also affect the relationship.

## Task D: 2024 operational-pressure benchmark

The country benchmark combines five equally weighted standardized measures: low ED four-hour performance, ICU occupancy, elective waits, vacancy rate and burnout. A higher score means more operational pressure. It is a transparent descriptive comparison, **not** a clinical risk score.

The highest pressure score in 2024 was for the **United Kingdom (1.32)**. Its observed values were 76.62% ED four-hour performance, 80.37% ICU occupancy, 15.42 elective-wait weeks, 13.46% vacancy and a 69.84 burnout index.

**Finding:** The benchmark identifies where several operational pressures appear together, so decision-makers can investigate the component measures rather than react to one number alone.

## Task E: Post-pandemic recovery gap

| Metric | Pre-pandemic | Post-pandemic | Post-pandemic gap |
|---|---:|---:|---:|
| ED four-hour performance | 77.67% | 64.70% | -12.98 percentage points |
| ICU occupancy | 69.40% | 69.58% | +0.18 percentage points |
| Elective waiting time | 10.08 weeks | 13.25 weeks | +3.16 weeks |
| Excess mortality | -0.73 per 100k | 9.85 per 100k | +10.57 per 100k |

**Finding:** ICU occupancy largely returned to baseline, but emergency flow, elective-care waits and excess mortality did not fully return to their pre-pandemic positions.

## Recommendations

1. **Target backlog reduction:** Focus planned-care recovery on systems with long waits and poor ED performance. Track both measures together so one service is not improved by shifting pressure to another.
2. **Treat workforce pressure as an operational risk:** Pair staffing expansion with vacancy reduction, retention and burnout support. The data indicate that headcount growth alone did not restore the 2018 workforce position.
3. **Use the benchmark for investigation:** Start with countries or systems at the high-pressure end of the benchmark, then inspect the five underlying measures before deciding action.
4. **Monitor recovery quarterly:** Continue tracking ED performance, elective waits and excess mortality against the pre-pandemic baseline, not only against last quarter.
5. **Study spending in context:** Use the spending associations to prioritize further investigation. Do not use the correlations alone to claim that a spending increase will cause a specific outcome improvement.

## Limitations

- The supplied data are aggregated system and country records, not patient-level clinical data.
- Correlations are observational and do not establish cause and effect.
- Population weighting represents the people covered by each health system, but it does not adjust for disease severity, age, data quality or local policy.
- The Task D index uses equal weights chosen for a clear demonstration. It is useful for screening, not for clinical decisions or funding allocations.
- Source datasets contain no stated clinical thresholds, so this report does not label any value as safe, unsafe or clinically acceptable.
- The official dataset is synthetic. This contribution generated no additional simulated records. Any future synthetic scenarios must be stored separately and clearly labelled.

## Files created

- Processed CSV results: local `data/processed/data-analysis/task_a_*.csv` through `task_e_*.csv`
- Visuals: `visualizations/task_a_*.png` through `visualizations/task_e_*.png`
- Machine-readable findings: `result_batch.json` and `numerical_findings.json`
- Reproducible code: `run_tasks_a_to_e.py`

## Hackathon presentation suggestion

Use a five-slide story:

1. **Problem:** Healthcare systems faced pandemic pressure and may still have recovery gaps.
2. **Data:** 5,936 performance records, 1,484 workforce records, 212 systems and 32 countries, covering 2018–2024. Explain population weighting in one sentence.
3. **Shock:** Show the Task A chart and call out ICU +9.65 points and waiting time +5.31 weeks during the acute phase.
4. **Incomplete recovery:** Show the Task E chart and call out ED performance still 12.98 points below baseline.
5. **Action:** Show the Task D benchmark and recommend targeted backlog work, workforce support and quarterly monitoring.

Be precise when presenting: say “associated with” for Task C, and describe the Task D score as an “operational-pressure benchmark”, not a diagnosis or ranking of healthcare quality.
