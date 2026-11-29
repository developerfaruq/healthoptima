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

See the [workspace feature guide](docs/submission/FEATURES.md) for all pages and the [demo script](docs/submission/DEMO_SCRIPT.md) for a walkthrough. If the default ports are occupied, set separate values such as `PORT=3101 WEB_PORT=5174 pnpm dev`. The Vite proxy follows the API port.

The default API port is 3100. See `/api/openapi.json` for the endpoint contract. `/api/health` checks connectivity, `/api/health/ready` checks the official snapshot, and `/api/datasets/status` identifies the analytical release.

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

The default Docker image is a self-contained public demonstration. It
generates a fabricated SQLite snapshot during the build and serves it without
a persistent volume. Set `DATA_MODE=demo`; Docker already defaults to it.
For a local demo without Docker, run
`.venv/bin/python analysis/scripts/demo.py --db data/processed/healthoptima-demo.sqlite`
once and start `DATA_MODE=demo pnpm dev`.

For approved official data, set `DATA_MODE=official` in the production runtime.
The approved competition snapshot and SHA-256 file can be bundled into the Docker image at build time. Generate them with `.venv/bin/python analysis/scripts/prepare_competition.py`. Docker verifies the checksum, and the non-root runtime opens the snapshot read-only in official mode. The [deployment runbook](docs/submission/DEPLOYMENT.md) gives the required RumptyCloud settings, private artifact provisioning and rollback steps. The [technical handoff](docs/submission/APPLICATION_OVERVIEW.md) links to the methodology, demo, screenshots and representative board exhibit.

## Supplementary evidence and analyst handoff

Place the ERIC release under `data/external/nhs-eric/` and JMP workbooks under `data/external/who-unicef-jmp/`. `pnpm data:external` inspects those directories recursively and writes `data/processed/external-private.json` locally. Each source has its own extraction status. Private values have no public API route. The competition page uses a separate, explicitly reviewed subset of licensed ERIC aggregates and published JMP estimates.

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
