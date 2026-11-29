# Submit an analytical finding

Copy the decision folder into your workstream and replace its example. The sample describes a fictional 1,000 kg waste scenario. Every example value is hypothetical.

```sh
cp -R analysis/templates/decision analysis/contributions/data-analysis/my-question
python3 analysis/scripts/validate_submission.py analysis/contributions/data-analysis/my-question
```

Avni can use `analysis/contributions/sustainability/my-question` for both paths. This command uses standard Python and works without the app or official datasets.

1. Open observations.csv in a spreadsheet. Save as UTF-8 CSV with the original header. Use one row per value and a unique ID. Keep one ISO3 code or ALL, one period (YYYY, YYYY Qn or YYYY-MM), metric, unit and source category per row. For a UK subnational measure use GBR and specify the exact geography in its method. Store only cleared aggregates in the submission.
2. Open metadata.json in a text editor. Update your name and analysis version. Each reference records a source title, locator, release, clearance status and category. Each method explains the formula, grain, actual geography, denominator, weighting, assumptions and limitations. Put the corresponding reference and method IDs in the CSV.
3. Link findings, charts and recommendations to observation IDs. Their values come from the CSV. Chart order follows the listed IDs. An unused section may be an empty list. Record a decision owner, proposed action, expected benefit, monitoring measure and caveat for each recommendation.
4. Include your script or cleared notebook, exact reproduction command, input fingerprints and dependencies. A reviewer with authorised inputs should be able to regenerate the table. Keep originals and private extracts in the ignored data folders.
5. Run the validator and fix the named row or field. Open a PR to dev with the command and findings. Validation confirms structure. A reviewer still checks the calculation, interpretation and redistribution permission. Passing validation does not activate an import or publish a result.

Use the categories official_synthetic, observed_external, published_estimate, user_operational and hypothetical. Use elective_wait_weeks (weeks), ed_4hr_pct (%), icu_occupancy_pct (%), burnout_index (points) and vacancy_rate_pct (%) for the corresponding official measures. Give additional metrics stable lower-case identifiers and document their units. For a hypothetical result, list every input, unit and source in the method, including any conversion or time assumption.
