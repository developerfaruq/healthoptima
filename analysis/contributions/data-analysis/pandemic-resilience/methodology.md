# Methodology

## Inputs and provenance

The analysis uses the authorised synthetic challenge inputs placed locally in `data/raw/`: `country.csv`, `date.csv`, `health_system.csv`, `fact_health_performance.csv` and `workforce.csv`. Raw inputs are read only and are deliberately not committed to Git.

## Grain and joins

Performance is at health-system-quarter grain. Workforce is at health-system-survey-year grain, with annual Q4 fieldwork. The script joins each fact table independently to the country, health-system and date dimensions. It does not directly combine quarterly performance values with workforce values before aggregating.

## Calculations

- Tasks A and E: population-weighted means by pandemic phase. For a metric `m`, the calculation is `sum(m × population_thousands) / sum(population_thousands)`.
- Task B: population-weighted annual workforce means using the same formula.
- Task C: Pearson correlations between country-year mean spending and outcome measures. These are descriptive associations only.
- Task D: 2024 country pressure index. It averages five standardized measures: inverted ED four-hour performance, ICU occupancy, elective waits, vacancy rate and burnout index. Higher index values indicate greater operational pressure.

## Checks

The script produces five result sets, five charts and one JSON findings file. It confirms the expected 32-country benchmark and marks `simulated_data_used` as false in the result file. All generated working CSVs are written to `data/processed/data-analysis/`, which remains local and ignored by Git.

## Reproduction

From the repository root, after placing authorised inputs in `data/raw/` and installing the analysis dependencies:

```sh
python3 analysis/contributions/data-analysis/pandemic-resilience/run_tasks_a_to_e.py
```
