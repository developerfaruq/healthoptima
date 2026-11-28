# Official brief follow-up analysis

This contribution completes the remaining official challenge questions:
respiratory recovery, ICU occupancy, elective waits, five-country recovery,
UK/EU comparisons, workforce vacancy and burnout comparisons, and disease
trends.

Run from the repository root:

```bash
python3 analysis/contributions/data-analysis/official-brief-followup/run_followup_questions.py
```

Inputs are the official synthetic CSVs in `data/raw/`. The script does not
modify them. Local derived CSVs are written below `data/processed/`, while
cleared figures and contract-shaped findings remain in this contribution.

Every comparison uses the grain declared in its machine-readable result.
Country peer comparisons first calculate a country-period value, then give
each peer country equal weight. Association results are descriptive only.
