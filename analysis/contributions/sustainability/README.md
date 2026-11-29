# Sustainability analysis

Avni owns this workspace on `feature/sustainability`. Group each source or decision question in a named subdirectory here. Keep original releases under `data/external/` and working outputs under `data/processed/sustainability/`. Document the release, coverage, units and reuse terms alongside the script that reads each source.

Use the [supplementary evidence notes](../../../docs/ARCHITECTURE.md#supplementary-evidence) and the [analyst handoff](../../../CONTRIBUTING.md#analyst-handoff) when opening a pull request into `dev`.

## Phase 2 private review of PR #2

Avni's original report, notebook, script, batch and six figures remain at PR
head `184220c`. Use `review.py` for the corrected batch. The original
workflow required differently named input directories, created its own
SQLite database and copied outputs. The replacement uses the shared private
extractor for ERIC and JMP releases and writes one batch to an explicit,
unused local path.

- ERIC England totals remain publisher aggregates. Sample reporting fields
  are separate from national aggregates. Site-level cost ratios use paired
  nonnegative cost and positive tonnage, with trust/site as the key. Coverage
  distinguishes missing and Not Applicable entries. Ratios describe reported
  costs, never marginal tariffs. ERIC experimental fields are excluded from
  the replacement batch. The data definitions include domestic incineration
  and on-site processing alongside landfill and recycling, plus separate
  food collection categories. A landfill-versus-recycling ratio alone cannot
  characterize total recycling and the review does not publish such a ratio.
- Reuse adoption uses Yes divided by Yes plus No. The trust questionnaire
  supports the report's 44.5% rounded figure. Original figures and
  recommendations also used inconsistent 44.3% and 55.7% references.
  Scheme-provider savings are reported values with publication-level scope.
- JMP keeps each country/indicator's latest nonmissing estimate and actual
  observation year. Cross-country summaries carry reporting counts, missing
  members and year range. Each country receives equal weight, independent of
  its number of facilities.
- The original global waste, tariff savings and carbon projections, the
  NHS extrapolation described as verified savings, and the reuse scale-up
  extrapolation are withdrawn from the replacement evidence. No local
  eligibility observations support them. WHO's waste fact sheet describes
  hazardous waste, which cannot establish a treatment-eligible share. The
  original per-bed coefficient, clinical fraction, general occupancy
  assumption, exchange rate and emission factor are not used. The public
  simulator instead uses verified local inputs supplied by its operator.
- The WHO COVID-19 waste report and WHO 2014 waste handbook were confirmed.
  The cited OECD wasteful spending report is from 2017. The review excludes
  the original secondary numerical claims about shortages, expiry,
  procurement costs, facility intensity and emissions because their cited
  sources and boundaries did not establish their use in the model.
- The original Python assertions passed a timestamp containing an offset
  rejected by the real application schema. The new batch uses UTC Z format.
  Schema validation checks structure. Competition-use and redistribution
  clearance still require review.

Primary references include the [NHS ERIC release](https://digital.nhs.uk/data-and-information/publications/statistical/estates-returns-information-collection/summary-page-and-dataset-for-eric-2023-24),
[JMP 2026 release](https://washdata.org/index.php/reports/jmp-2026-wash-hcf),
[WHO fact sheet](https://www.who.int/en/news-room/fact-sheets/detail/health-care-waste),
[WHO COVID-19 waste report](https://www.who.int/publications/i/item/9789240039612),
[WHO handbook](https://www.who.int/publications/i/item/9789241548564/),
and the [OECD report](https://doi.org/10.1787/9789264266414-en).

```sh
pnpm --filter @healthoptima/shared build
phase2_private_dir=$(mktemp -d /tmp/healthoptima-review.XXXXXX)
python3 analysis/contributions/sustainability/review.py --output "$phase2_private_dir/result_batch.json"
node analysis/scripts/validate-import.mjs "$phase2_private_dir/result_batch.json"
```

The corrected output is local and access-restricted. Keep the original
analyst figures and derived files on the contribution ref while clearance
and the figure revisions are pending.

The Phase 3 review can generate a private chart pack from the same validated
result batch by adding `--charts "$phase2_private_dir/charts.html"`.
Its paired stream cost, trust adoption, and unweighted JMP charts supersede
the corresponding original PR charts for internal review. The original
global scenario chart remains archived and withdrawn. Keep the HTML output
with the private batch, outside the competition submission and runtime.

## Competition release update

The administrator has since approved properly referenced supplementary
research. Three reviewed ERIC aggregates and selected global estimates from
the licensed JMP report are approved for the competition application. The
private batch, workbook extracts, internal charts and projections remain
outside the release. See the [publication review](../../../docs/submission/SUSTAINABILITY_SOURCES.md).
