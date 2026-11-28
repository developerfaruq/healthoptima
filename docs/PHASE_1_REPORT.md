# Phase 1 review

**Working decision workflow.** In the synthetic UK scenario, the average regional median elective wait reached 15.02 weeks in 2024 Q4, 7.22 weeks above the 2019 regional-record mean. Selecting the UK and that quarter reproduces the comparison in the dashboard. The proposed action is for the elective care manager to review cancellations and unused staffed sessions. The exhibit records the evidence, owner, indicator, potential benefit, assumptions and limits. Actual booking capacity, patient counts and realised benefits require local operational evidence.

## Delivery

| Priority | Delivered                                                                                                                                                                                                                                                                                                                            |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| P0       | Validated all five official files; initialized and transactionally populated SQLite; implemented record-weighted calculations, country and historical quarter filters, phase comparisons, three selectable ECharts trends, numerical evidence and deterministic management review rules. Added real-source regression and API tests. |
| P1       | Inspected and privately preprocessed both supplementary releases. Added distinct observed and published-estimate contracts, a standalone editable waste scenario, methodology inspection, CSV/JSON analyst templates with validation, and printable and text management exhibits.                                                    |
| P2       | Precomputed a 118,784-byte official serving snapshot. Indexed geography and period, bounded chart requests to 28 quarters, loaded the chart library on demand, verified a read-only container, documented initialization and tested the responsive UI and keyboard-accessible exhibit.                                               |

Development started on a clean local dev branch tracking origin/dev at 0f851c0. The analyst branches and contribution directories were preserved. The working tree contains the implementation for review. No commit, push, PR merge or deployment was performed.

## Reproduce and review

From the repository root with the five official files in data/raw and the supplied dictionary in docs:

```sh
pnpm install --frozen-lockfile
python3 -m venv .venv
.venv/bin/pip install -r analysis/requirements.txt
pnpm db:init
pnpm data:ingest
pnpm data:status
pnpm data:external
pnpm analyst:validate analysis/templates/decision
pnpm dev
```

The schema, ingestion and status commands also accept `--db /absolute/path/file.sqlite`. Use that same absolute path in SQLITE_PATH. Ingestion verifies field types, references, key uniqueness, source panel completeness and Q4 survey timing before publishing one transaction. Repeated runs replace a single version of each result. The manifest preserves raw-file hashes, row counts and the version. The API reads a maximum of 28 regional-mean quarters per geography, with a separate seven-row annual query for workforce. All-country results aggregate the original regional records directly. No annual survey is repeated across quarters.

| Review location on http://127.0.0.1:5173 | What to try                                                                                                                                                                              |
| ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| /#overview                               | Select Canada and 2021 Q1, switch to ED, inspect 13 quarters of available evidence, compare the phase means and generate the board exhibit.                                              |
| /#workforce                              | Select all countries. Inspect the 2022 burnout peak and seven annual survey rows.                                                                                                        |
| /#resources                              | Restore the hypothetical example, change the reduction or time basis and inspect remaining waste and gross savings. Remove the unit cost to see how unavailable savings are represented. |
| /#evidence                               | Inspect the synthetic, observed external, published estimate, user-supplied and hypothetical categories.                                                                                 |
| /#benchmark                              | Read the clearly marked future peer-comparison workflow.                                                                                                                                 |

The API on port 3100 exposes /api/health, /api/datasets/status, /api/countries, /api/capacity, /api/recovery and /api/workforce. OpenAPI 3.1 at /api/openapi.json describes filters and response types. The official-data routes report HTTP 503 when awaiting ingestion. Invalid supported-route filters produce 400 and unknown country codes produce 404 on analytical requests.

Management comparisons use calendar 2019 as the baseline. Post-baseline review quarters start in 2020 Q1. A positive waiting-time gap takes precedence, followed by a negative ED gap and then higher ICU occupancy. This order avoids comparing unlike units with an arbitrary score. Two consecutive adverse quarters default to high review priority; the user can select one to four. These are configurable management assumptions. Benefits are qualitative until a local intervention has been evaluated.

## Numerical verification

| Calculated from the local official sources       |                                    Result |
| ------------------------------------------------ | ----------------------------------------: |
| Mean regional median elective wait, pre-pandemic |                             9.15330 weeks |
| Acute pandemic                                   |                            15.16101 weeks |
| Recovery                                         |                            15.03160 weeks |
| Post-pandemic                                    |                            12.23962 weeks |
| Lowest quarterly ED four-hour performance        |                        64.64198%, 2022 Q3 |
| Highest quarterly ICU occupancy                  |                        84.35849%, 2021 Q1 |
| Highest annual burnout                           |                     72.26038 points, 2022 |
| Vacancy–burnout Pearson correlation              | 0.579804 across 1,484 paired region-years |

Tests compare to half a unit of the supplied precision (0.005 weeks, 0.0005 percentage or index points, 0.0000005 for r). The full Phase 0 audit also reproduced byte for byte. These are descriptive results from fictional regions and simulated performance.

The waste calculation passed the 1,000 kg/month, 20%, USD 2/kg example. It returned 800 kg/month remaining, 200 kg/month and 2,400 kg/year potentially avoided, and gross savings of USD 400/month and USD 4,800/year. Equivalent annual inputs in tonnes produced identical outputs. Cost omission, zero quantities and prices, invalid percentages and numeric overflow have explicit handling. Targets are hypothetical. The UI explains safe segregation, disposal and infection prevention.

## Supplementary evidence and handoff

| Local inputs inspected                                                         | Extract and status                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| NHS ERIC 2023/24 Data Definitions workbook, Report workbook and Trust data CSV | Inspected the definition and report sheets, extracted 36 relevant England-level measures and one trust-response summary. Retained units, source sheet, reporting year, valid responses and experimental flags.                                                                                               |
| WHO/UNICEF JMP_2026_WinHCF_WLD.xlsx                                            | The July 2026 workbook identifies facility coverage as published estimates. Extracted 387 latest available geography/indicator observations across national basic water, sanitation, hygiene and waste management series. The year may differ by geography and indicator. Missing observations are excluded. |

Both releases have **pending competition-use and redistribution clearance**. Extracts are local and ignored. The workbooks, source CSV, private extract and raw challenge files are excluded from the production image. The simulator uses only its displayed inputs. No mapping to fictional regions is used. The 72,654-byte private JSON stores per-file fingerprints and extraction status. Missing and malformed workbooks were exercised separately.

The [analyst guide](../analysis/templates/README.md), [CSV example](../analysis/templates/decision/observations.csv) and [structured example](../analysis/templates/decision/metadata.json) cover numerical findings, chart observations, research references, proposed actions and methodology. The standard Python validator checks references, units, finite values, category consistency and evidence links. Submissions remain independent of runtime analytics and require human review before publication.

## Verification and files

- Frozen install, formatting, ESLint, strict TypeScript checks and production builds passed. Fourteen Vitest/Supertest tests passed with official and private data present. The official tests ingest twice into a temporary database before checking results. No new runtime or Python dependencies were required.
- Headless Chrome verified the API connection, country/quarter/metric changes, evidence rows, exhibit generation, Escape dismissal, simulator edits and validation, annual workforce view and 390-pixel mobile layout. PDF inspection confirmed a single-page exhibit with the selected country, evidence and provenance. [Example PDF](../presentation/phase1/canada-capacity-exhibit.pdf)
- The production image served the shell and static assets, the six API routes and the OpenAPI spec with a read-only filesystem and read-only snapshot mount under a 512 MiB limit. Raw and private data URLs returned 404. For 100 sequential local HTTP capacity requests cycling four geographies and four quarters, p95 was 6.87 ms and peak server-process RSS was 95,604 KiB (93.4 MiB). This test used an isolated network on the development host. No cloud concurrency or uptime claim follows.
- Build output included Vite's size advisory for the deferred ECharts chunk (173.26 kB gzip) and two ignored Zod annotation comments. The [README](../README.md#production-initialization) describes supplying an approved snapshot on persistent or ephemeral infrastructure.

The principal changes are the ingestion and workbook scripts under analysis/scripts, the handoff template under analysis/templates, analytical functions and schemas in packages/shared/src, capacity routes and OpenAPI definitions in apps/api/src, and executive, chart, workforce, exhibit and simulator components in apps/web/src/features. Environment defaults, project commands, documentation, ignore exceptions for named aggregate CSVs, tests and presentation exhibits were updated. Screenshots cover the [executive view](../presentation/phase1/executive.png), [board exhibit](../presentation/phase1/board-exhibit.png), [simulator](../presentation/phase1/waste-simulator.png) and [mobile view](../presentation/phase1/mobile.png).

## Remaining work

The final collaborative board report and presentation, external-data clearance, full peer-group benchmarking, expenditure, disease and inventory analysis remain open. Analyst validation covers structured handoff and traceability; publication and interpretation require review. Full assistive-technology testing and cloud load testing remain unverified.

Recommended commit message: `feat: deliver verified capacity decisions and waste reduction scenarios`.
