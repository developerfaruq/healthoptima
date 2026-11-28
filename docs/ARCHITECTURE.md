# Architecture and analyst handoff

## Runtime and processing

One Express application serves a compiled React shell and a same-origin JSON API in production. Vite proxies API requests during development. The health route probes an embedded local SQLite database through Drizzle and the local libSQL driver. Development defaults to the prepared aggregate database. Production accepts an explicit snapshot path and otherwise starts in memory. Set SQLITE_PATH to an existing directory plus filename for a persistent local database. Data ingestion, analytical queries and report generation are planned domains within the same process boundary.

Python, Pandas and NumPy run offline to inspect the immutable raw inputs. SciPy is reserved for a justified statistical method. Heavy processing and building assets belong on a workstation or build runner. Future imports will prepare indexed SQLite tables or compact aggregates for bounded queries. Use a single process, precomputed summaries, limited group sizes and lazy-loaded ECharts series. Index future queries by metric, period, geography and analysis version. Dev servers, build toolchains and Python are excluded from the production runtime stages. The container starts one non-root Node process with a 192 MiB V8 old-space ceiling. This ceiling is only part of total memory use.

## Domain ownership

| Domain                  | Boundary and decision output                                                                             |
| ----------------------- | -------------------------------------------------------------------------------------------------------- |
| Data ingestion          | Offline schema checks, fingerprints and staging. Publish one reviewed batch atomically after validation. |
| Healthcare performance  | Definitions and summaries of ED, ICU, bed density and elective waits.                                    |
| Country benchmarking    | Cohort membership, exclusions and equal-country comparison weights.                                      |
| Pandemic recovery       | Phase labels, baseline changes, persistence and named country trajectories.                              |
| Workforce intelligence  | Annual staffing, vacancy and burnout measures. Own the region-year grain.                                |
| Expenditure analytics   | Annualised per-person spending and peer context.                                                         |
| Disease trends          | Recorded incidence and prevalence with age and ascertainment caveats.                                    |
| Sustainability          | Permissioned facility or country indicators with independent geography and units.                        |
| Inventory optimization  | Cleared SKU and lot inputs, expiry, stock balance, demand, lead time and cost.                           |
| Intervention simulation | Scenario parameters, deterministic formulas, units and sensitivity ranges.                               |
| Recommendations         | Versioned transparent rules, priority rationale and links to quantified evidence.                        |
| Reporting               | Frozen analysis version, 3–5 findings, one board action, exhibits and methods.                           |

Phase 1 implements the health, dataset status, country catalogue, quarterly capacity and recovery, and annual workforce endpoints. Offline preprocessing validates both full panels and transactionally replaces the indexed aggregate snapshot. The executive exhibit and standalone waste simulator use the shared analytical functions. Introduce each domain's router, queries and measures when its first vertical slice lands. Cross-domain consumers use versioned results to preserve grain and provenance. Keep domain-specific calculations outside UI components.

## Version 1 result exchange

The executable specification is `packages/shared/src/index.ts`. An analyst submits UTF-8 JSON with schemaVersion (1), analysisVersion (a stable batch identifier), producedAt (UTC timestamp), analyst, results and recommendations. Supply at least one scalar result; a quarterly chart is a set of scoped result records, one per period and cohort. Each result has a unique ID and carries the following.

| Field group                                         | Required meaning                                                                                                                                                                     |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| question, metric, value, unit                       | The decision question and one finite numeric value. Use distinct metric names for percentages and percentage-point changes.                                                          |
| period, geography, filters                          | Inclusive ISO calendar dates, covered geography and explicit selection map. Use an empty map for an unfiltered cut.                                                                  |
| grain, observations, denominator, method, weighting | Unit of observation, number of contributing observations, underlying population or exposure, calculation and weight basis. State when the underlying patient denominator is unknown. |
| source                                              | category, title, locator (file/table or stable source URL), version (hash, release or extract date), and attribution text suitable for display.                                      |
| assumptions, limitations                            | Non-empty lists that explain what must hold and what the estimate can support.                                                                                                       |
| scenario                                            | Mandatory for hypothetical results. Include formula and each named input's finite value, unit and full source. Sources can differ between inputs.                                    |

Source categories are `official_synthetic`, `observed_external`, `published_estimate`, `user_operational` and `hypothetical`. Keep the primary result category with each value, including when different series share a chart. All estimates using assumed inputs take the hypothetical category. A recommendation has an ID, problem, evidenceIds, metric, priority, priorityRationale, rule, proposedAction, expectedBenefit, source, assumptions and limitations. Its evidence IDs must resolve within its batch. Report exports must retain categories, citations, methods and supporting result IDs per exhibit even when charts combine independent series.

Validate an analyst's candidate locally after building shared. The command exits nonzero on invalid JSON or a contract failure. Point the last argument to the candidate file.

```sh
node --input-type=module -e "import {readFileSync} from 'node:fs'; import {importSchema} from './packages/shared/dist/index.js'; importSchema.parse(JSON.parse(readFileSync(process.argv[1], 'utf8')))" /path/to/batch.json
```

The tests contain an isolated example including a hypothetical input. Schema validation cannot establish licence, correctness, identity or non-identifiability. In Phase 1, review the methods and evidence, record an input digest, reject incompatible versions, and transactionally activate one immutable version per analysis. Replays of an identical digest should succeed without duplicates. Preserve and keep serving the previous version after failed validation. Keep an import local/offline until the public data subset has been reviewed.

## Supplementary evidence

| Candidate source                        | Intended use and review before import                                                                                                                                                              |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| WHO/UNICEF JMP healthcare facility data | Facility WASH service coverage. Verify indicator definition, geography, estimates versus direct observations, years and denominator. Coverage of a water service does not measure litres consumed. |
| NHS ERIC estates collections            | Estates resource, waste and energy measures where fields support the question. Verify reporting organisation, year, units, changes in reporting and coverage within England.                       |
| WHO healthcare waste research           | Context or a cited scenario coefficient only where the setting, method, units and scope apply. Preserve whether a published figure is an estimate.                                                 |

Keep exact release, attribution, terms, permission, coverage and processing history with each external dataset. Mark published estimates in the source/method description and reserve the observed category for genuine observed indicators. Never treat literature coefficients as local measurements. External sets can be presented beside the challenge scenario. No legitimate crosswalk between fictional regions and real hospitals has been supplied. Never infer a facility mapping. No patient records, private operator uploads or identifying free text belong in public demos.

## Original implementation sequence

The [Phase 1 review](PHASE_1_REPORT.md) records the delivered scope and remaining work.

1. Re-run the audit, agree peer weights and return/similarity rules with analysts, and receive a reviewed official result batch. Implement a local transactional import, batch manifest and narrow read endpoints. Add query tests for panel coverage and official provenance.
2. Complete capacity, recovery and country benchmarks first. Wire a selectable country/period to a lazy ECharts view, evidence detail and deterministic review recommendation. Validate against the offline table and capture the initial board exhibit.
3. Add annual workforce, expenditure and disease exhibits. Reconcile the requirement map against the report, including null findings and peer exclusions.
4. Deliver one hypothetical waste or resource intervention with visible inputs, units and limitations. If approved evidence becomes available, add one separately sourced comparison or an isolated inventory ledger.
5. Assemble the board report and walk through it with each persona. Verify every visible number against the signed-off result version. Measure performance in the 512 MiB container, test mobile, keyboard and failure states and rehearse the decision workflow before submission.
