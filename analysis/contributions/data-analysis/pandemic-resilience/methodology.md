# Methodology

## Inputs and provenance

The analysis uses the authorised **official synthetic challenge dataset** placed locally in `data/raw/`: `country.csv`, `date.csv`, `health_system.csv`, `fact_health_performance.csv` and `workforce.csv`. Raw inputs are read only and are deliberately not committed to Git. This contribution generated **no additional simulated records**.

## Grain and joins

Performance is at health-system-quarter grain. Workforce is at health-system-survey-year grain, with annual Q4 fieldwork. The script joins each fact table independently to the country, health-system and date dimensions. It does not directly combine quarterly performance values with workforce values before aggregating.

## Calculations

- Task A: population-weighted health-system-quarter means are calculated for each pandemic phase, then acute-pandemic values are subtracted from pre-pandemic values. For metric `m`, the mean is `sum(m × population_thousands) / sum(population_thousands)`.
- Task B: population-weighted annual health-system workforce-survey means use the same formula. The 2024 minus 2018 difference is reported.
- Task C: first calculates unweighted country-year means from quarterly performance records. It then computes Pearson correlations between spending and outcome measures. These are descriptive associations only.
- Task D: first calculates 2024 population-weighted country measures. It standardizes five components across countries: inverted ED four-hour performance, ICU occupancy, elective waits, vacancy rate and burnout. The benchmark is their equal-weight arithmetic mean. It is a descriptive benchmark, not a validated clinical risk score.
- Task E: calculates population-weighted quarterly health-system means for the trajectory, and population-weighted phase means for the post-pandemic minus pre-pandemic recovery gaps.

Observation counts describe records actually compared: 3,180 system-quarter records for Task A, 424 endpoint surveys for Task B (2018 and 2024), 224 country-years for Task C, 32 country benchmarks for Task D, and 3,604 system-quarter records for Task E (pre- and post-pandemic only). Task B and E period bounds span non-contiguous comparison periods. Population-weighted percentages are not patient-, bed-, or procedure-weighted rates.

All calculations retain full floating-point precision. Values are rounded only when written to presentation CSVs, reports and charts.

## Checks

The script produces five result sets, five charts, a summary JSON file and a schema-valid `result_batch.json`. Each structured result includes its unit, source identifier, period, aggregation method, weighting, grain, observations, denominator, assumptions and limitations. It confirms the expected 32-country benchmark and marks the provenance as `official_synthetic` and `additional_simulated_records_generated` as `false`. All generated working CSVs are written to `data/processed/data-analysis/`, which remains local and ignored by Git.

## Reproduction

From the repository root, after placing authorised inputs in `data/raw/` and installing the analysis dependencies:

```sh
python3 analysis/contributions/data-analysis/pandemic-resilience/run_tasks_a_to_e.py
```
