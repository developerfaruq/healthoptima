# HealthOptima analysis

Run the complete reproducible analysis from the repository root:

```bash
python3 analysis/contributions/data-analysis/pandemic-resilience/run_tasks_a_to_e.py
```

The script reads only from `data/raw/`, writes local derived CSVs to
`data/processed/data-analysis/`, and updates the cleared charts and JSON result
in this contribution folder. It does not modify the original datasets.

## Task definitions

| Task | Question answered | Main output |
|---|---|---|
| A | How did core service pressure differ across pandemic phases? | Population-weighted ICU, ED, waits and excess mortality by phase |
| B | How did workforce capacity and pressure change over time? | Annual weighted workforce trends |
| C | What associations are visible between spending and outcomes? | Country-year correlation table and scatter plot |
| D | Which countries faced the most operational pressure in 2024? | Equal-weight standardized benchmark index |
| E | Did services recover to their pre-pandemic baseline? | Pre/post gap table and quarterly trend |

## Data note

All analyses use the supplied official synthetic challenge dataset only. This
contribution creates no additional simulated records. The benchmark in Task D
is a transparent descriptive index, not a clinical risk score or causal model.
