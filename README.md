# HealthOptima

**Engineering a sustainable future** · ImpactForge · 10Alytics Global Hackathon 2026 · Health · SDG 12

HealthOptima helps hospital managers review capacity against a historical baseline, inspect the evidence and export a proposed action for a board meeting. The waste simulator estimates resource and disposal-cost changes under explicit assumptions.

## Run locally

Use Node 22.13 or later in the 22.x line, pnpm 10.4.1 and Python 3.12. From the root, install the workspace and offline analysis dependencies. Place the five authorised CSVs and data dictionary at the paths in [Reproduce discovery](#reproduce-discovery).

```sh
pnpm install --frozen-lockfile
python3 -m venv .venv
.venv/bin/pip install -r analysis/requirements.txt
pnpm db:init
pnpm data:ingest
pnpm data:status
pnpm dev
```

Open http://127.0.0.1:5173/#overview. The default development database is `data/processed/healthoptima.sqlite`. For a different location, pass the same absolute path to each database command with `--db /absolute/path/file.sqlite` and set `SQLITE_PATH` to that path for the API. An old `.env` specifying `:memory:` must be updated to use the prepared database. Development listens on loopback. The shell and hypothetical simulator also work with just the frozen pnpm install and `pnpm dev`.

| Page                         | Review workflow                                                                                                                                                                                 |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/#overview` or `/#capacity` | Select country and historical quarter. Switch measures, inspect the quarterly evidence and phase means, review the proposed action and generate a printable or downloadable management exhibit. |
| `/#workforce`                | Inspect annual Q4 burnout and vacancies for a country or for all regional records.                                                                                                              |
| `/#resources`                | Change waste quantity, unit, time basis, target, optional disposal cost and currency. Inspect monthly and annual outputs.                                                                       |
| `/#evidence`                 | Inspect provenance categories and supplementary source status.                                                                                                                                  |
| `/#benchmark`                | Planned peer benchmarking workflow.                                                                                                                                                             |

The API runs on port 3100. See `/api/openapi.json` for the endpoint contract. `/api/health` checks service and SQLite connectivity; `/api/datasets/status` checks official data readiness. The default review compares the UK's last historical quarter with its 2019 mean. The country selector includes the full 32-country cohort. No live hospital capacity or patient data is used.

```sh
pnpm lint
pnpm format:check
pnpm typecheck
pnpm test
pnpm build
SQLITE_PATH="$PWD/data/processed/healthoptima.sqlite" NODE_ENV=production pnpm start
```

Use Python 3 for the handoff tests. The full official acceptance tests run when the authorised CSVs, dictionary and Python virtual environment are present. Run `pnpm data:external` before the tests to also check the generated private extract contract. A clean checkout without private data skips the corresponding data-dependent cases.

## Production initialization

Build the image on a workstation or CI runner. Prepare the versioned aggregate database offline with the commands above. Supply an approved snapshot to the runtime as a read-only file. The application does no Excel or raw CSV preprocessing at startup. For a local container check, run from the repository root:

```sh
docker build -t healthoptima:phase1 .
docker run --rm --memory=512m --read-only -p 127.0.0.1:3100:3100 \
  --mount "type=bind,src=$PWD/data/processed/healthoptima.sqlite,dst=/evidence/healthoptima.sqlite,readonly" \
  -e SQLITE_PATH=/evidence/healthoptima.sqlite healthoptima:phase1
```

On a host without persistent storage, provision the approved snapshot from a private artifact store into an ephemeral volume before starting each replica. Verify its artifact checksum and the five source hashes returned by the status endpoint. Mount it readable by the container's node user. Roll back by restarting with the previous verified artifact. The image contains code and static assets; the CSVs and private external extract remain outside the build context. Without a supplied path the production service uses memory and reports that official data awaits ingestion.

## Supplementary evidence and analyst handoff

Place the ERIC release under `data/external/nhs-eric/` and JMP workbooks under `data/external/who-unicef-jmp/`. `pnpm data:external` inspects those directories recursively and writes `data/processed/external-private.json` locally. Each source has its own extraction status. Clearance is pending for both collections. Private values have no public API route.

Use the [analyst submission guide](analysis/templates/README.md) for CSV observations and JSON findings, references, charts, methods and recommendations. Validate the example with `pnpm analyst:validate analysis/templates/decision` or plain Python. The software derives its own metrics and can be reviewed independently of analyst contributions.

## Reproduce discovery

The audit requires Python 3.12 with venv support and a local copy of the official inputs. Obtain the original files from the competition distribution or an authorised team member. Place them at the following paths relative to the repository root.

| Local location | Files                                                                                            |
| -------------- | ------------------------------------------------------------------------------------------------ |
| `data/raw/`    | `country.csv`, `date.csv`, `health_system.csv`, `workforce.csv`, `fact_health_performance.csv`   |
| `docs/`        | `DATA_DICTIONARY.md` for schema validation and `CHALLENGE_BRIEF.docx` for reviewing requirements |

Keep the original names, encoding and contents. The audit report includes SHA-256 fingerprints for all five CSVs. Supplementary downloads belong in `data/external/` and are independent of the official audit. Git excludes these inputs pending redistribution clearance.

```sh
python3 -m venv .venv
.venv/bin/pip install -r analysis/requirements.txt
.venv/bin/python analysis/scripts/audit.py > data/processed/local-audit.md
diff -u docs/DATA_AUDIT.md data/processed/local-audit.md
```

A successful reproduction gives an empty diff. The audit fails on inconsistent keys, panel coverage, field types or reference values. It reads the local inputs directly and runs independently of both application servers.

| Location           | Contents                                                                                                     |
| ------------------ | ------------------------------------------------------------------------------------------------------------ |
| apps/web           | React workspace, decision pathways, source guide, locally owned shadcn/ui Card and responsive Tailwind theme |
| apps/api           | Express entry point, validated environment, SQLite/Drizzle probe and OpenAPI description                     |
| packages/shared    | Typed and validated provenance, results, recommendations, batches and health response                        |
| analysis           | Offline scripts, Python dependency pins and separate analyst contribution workspaces                         |
| data               | Local work areas for raw, external and processed data                                                        |
| tests              | Vitest and Supertest boundary tests                                                                          |
| docs, presentation | Design and audit records, local official materials and a reserved presentation directory                     |

Start with the [requirements and workflow map](docs/DISCOVERY.md), [data quality audit](docs/DATA_AUDIT.md), [measurement rules](docs/METHODOLOGY.md) and [architecture, contracts and roadmap](docs/ARCHITECTURE.md). Project conventions live in [AGENTS.md](AGENTS.md).

The [Phase 0 completion report](docs/PHASE_0_REPORT.md) lists the deliverables, dependency versions, verification evidence and outstanding decisions.

See [CONTRIBUTING.md](CONTRIBUTING.md) for branch ownership, pull requests and analyst handoffs.

The [Phase 1 review](docs/PHASE_1_REPORT.md) includes verified numerical results, screenshots, an example board exhibit and remaining work.
