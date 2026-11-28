# HealthOptima

**Engineering a sustainable future** · ImpactForge · 10Alytics Global Hackathon 2026 · Health · SDG 12

HealthOptima supports operational decisions about care capacity, recovery, workforce pressure and responsible resource use. Phase 0 supplies a decision workspace, evidence guide, audited source data, analyst handoff contracts and a runnable full-stack foundation. Reviewed findings, intervention calculations and report exports are later milestones.

## Run locally

Use Node 22.13 or later in the 22.x line and pnpm 10.4.1. The application, tests and build run from a fresh clone without datasets or Python. From the repository root run

```sh
pnpm install --frozen-lockfile
pnpm dev
```

Open http://127.0.0.1:5173. The workspace starts the API at http://127.0.0.1:3100/api/health and serves OpenAPI 3.1 at http://127.0.0.1:3100/api/openapi.json. The health check executes a SQLite query and returns HTTP 503 when the database is unavailable. Vite proxies requests from the shell to the API. Press Ctrl+C to stop the development group.

Defaults work without an environment file. Copy .env.example to .env to customise HOST, PORT, NODE_ENV or SQLITE_PATH. Use an absolute filesystem path for a persistent SQLite file and create its parent directory first. Development listens on loopback by default.

```sh
pnpm typecheck
pnpm lint
pnpm format:check
pnpm test
pnpm build
NODE_ENV=production pnpm start
```

The compiled server serves both the application and API on port 3100. Build the production image on a development machine or CI runner. For a local container smoke check use:

```sh
docker build -t healthoptima:phase0 .
docker run --rm --memory=512m -p 127.0.0.1:3100:3100 healthoptima:phase0
```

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
