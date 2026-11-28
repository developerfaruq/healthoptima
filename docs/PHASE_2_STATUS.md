# Phase 2 review checkpoint

## Coverage

| Challenge question                                            | Workspace and calculation                                                                                                                                                                                                                                                                               |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ICU by country, peak periods, ED low and respiratory recovery | Capacity & recovery. Country pre/acute means and differences, region-quarter-weighted quarterly extremes, steepest ED decline, respiratory phase means and first post-rise return at or below the pre-period mean with later reversals.                                                                 |
| Elective shock and recovery                                   | Country benchmarking. Equal-country 2019 and 2021 comparison, country differences, positive changes within one week of the overall mean plus half-week and two-week sensitivity, five-country quarterly recovery from 2022 and 2024 relative to 2019, UK versus equal-weighted EU and UK 2019 baseline. |
| Annual and full-period spending                               | Expenditure intelligence. UK versus ten equal-weighted EU countries, annualized rates averaged across quarters and the complete panel, paired with annual waits, ED and ICU for the selected year. These are descriptive comparisons.                                                                   |
| Burnout, vacancies and staffing                               | Workforce intelligence. Separate annual Q4 survey means, peak year, filterable survey scatter and paired Pearson r, UK versus EU vacancies and 2022–2024 burnout change versus 18 other high-income countries.                                                                                          |
| Cardiovascular disease, diabetes and cancer                   | Disease trends. Annual means within country followed by equal-country WHO region or income-group averages. Diabetes uses the source's age-adjusted adult measure. Cardiovascular prevalence and recorded annualized cancer incidence are crude.                                                         |
| Board findings and actions                                    | Executive overview. Three current-versus-baseline findings, one headline action and additional adverse capacity reviews. Preserve printable and text exports. Workforce and spending views include management actions with evidence and owners.                                                         |
| Supply, waste and environmental impact                        | Browser-local inventory review, waste prevention, eligible treatment diversion and disposal cost scenarios. Optional sourced factors support hypothetical emissions. Official stock and environmental observations are unavailable. Private ERIC/JMP evidence is withheld pending clearance.            |

The [measurement methodology](METHODOLOGY.md) defines the comparisons. Source
denominators and limitations are visible in the analytical charts and tables.
Country-year means and regional-record means are distinct. A typical year is
calendar January–December. Workforce observations are never joined to quarterly
records.

## Integration

Local development began at `75e6874`. The fetch found PR #1 at `9034da1` in
local dev, PR #2 at `184220c`, and official follow-up PR #3 at `771b46f`
in `origin/dev` at `f657d3d`. The newer origin/dev files are all in its
official follow-up directory and do not overlap these working-tree changes.
The PR #2 correction is an attributed, offline replacement for review.
Original research assets remain on the PR ref. See the
[private review instructions](../analysis/contributions/sustainability/README.md).

Rebuild older SQLite snapshots with `pnpm data:ingest`. A Phase 1 snapshot
continues serving Phase 1 endpoints. The new endpoints return 503 until
re-ingestion. No new deployment dependencies or runtime data sources were added.

## Reproduce

```sh
pnpm install --frozen-lockfile
pnpm db:init
pnpm data:ingest
diff -u docs/DATA_AUDIT.md <(.venv/bin/python analysis/scripts/audit.py)
pnpm lint
pnpm format:check
pnpm typecheck
pnpm test
pnpm build
pnpm dev
NODE_ENV=production PORT=3200 SQLITE_PATH="$PWD/data/processed/healthoptima.sqlite" pnpm start
```

The official CSVs, dictionary and Python environment are prerequisites for
ingestion and the numerical regression tests. The compiled service serves the
web build on port 3200 in this example.

API routes added under `/api/intelligence/` are `recovery`, `benchmark`,
`expenditure`, `workforce` and `disease`. The scatter endpoint accepts
`country=GBR&year=2024`. Existing API routes remain available. The OpenAPI
specification is served at `/api/openapi.json`.

Remaining review items are external clearance, refinement of original research
figures and the separate collaborative competition submission. The inventory
MVP uses manual entry with demonstration data. Aggregate stock measurements,
observed resource outcomes and local intervention effects require separately
supplied evidence.

## Verified at the checkpoint

- The official audit matches the reference byte for byte. Numerical tests cover
  the five intelligence views, country/year pairing, scenario rules and
  inventory expiry. Actual Zod validation passes for PR #1 (13 results),
  PR #3 (24) and the corrected private PR #2 batch (423).
- Headless Chrome exercised all navigation destinations, country and year
  selection, scatter filtering, scenario calculations, inventory demonstration
  and the board exhibit through the development entry point. The board PDF
  rendered as one page, and a 390 px viewport had no page-level horizontal
  overflow. [Executive screenshot](../presentation/phase2/executive.png) ·
  [Mobile screenshot](../presentation/phase2/mobile.png) ·
  [Example board PDF](../presentation/phase2/canada-board-exhibit.pdf).
- The compiled service served the production shell, assets and API against a
  448 KiB official snapshot. Private and raw data routes returned 404. Over
  100 sequential loopback requests across the five views and a filtered survey
  query, p95 was 35.1 ms and peak process RSS was 123.4 MiB. This was a local
  process smoke test. Container enforcement and concurrent load were outside
  this checkpoint.
- The repository format check excludes named analyst handoff files so their
  reviewed bytes remain intact across the local and incoming branches.
