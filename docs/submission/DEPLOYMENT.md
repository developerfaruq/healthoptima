# RumptyCloud deployment

## Official competition release

The hackathon administrator approved public application use of the official
challenge dataset and properly referenced supplementary research. The app still
labels official measurements as synthetic. It serves a precomputed SQLite
snapshot outside the public assets directory. The snapshot is never offered as
an HTTP download.

### Prepare the GitHub build artifact

From the repository root, use Node 22, pnpm 10.4.1 and the project Python
environment. Place the original CSVs and supplied data dictionary in their
ignored local paths. Run the validated offline ingest, audit, integrity checks
and checksum generation together.

```bash
pnpm install --frozen-lockfile
python3 -m venv .venv
.venv/bin/pip install -r analysis/requirements.txt
.venv/bin/python analysis/scripts/prepare_competition.py
(cd data/processed && sha256sum --strict --check healthoptima-competition.sqlite.sha256)
pnpm test
docker build -t healthoptima:competition .
```

The proposed private-repository exception covers exactly two paths:

- `data/processed/healthoptima-competition.sqlite`
- `data/processed/healthoptima-competition.sqlite.sha256`

Include both files in the authorized release revision so the GitHub builder
receives them. The database contains only the five serving tables. It keeps
the synthetic region-year survey fields needed by the interactive chart.
Its checksum file must contain one SHA-256 entry with the exact artifact
filename. Docker verifies the pair and copies the database as read-only for
the non-root runtime. Local SQLite files, sidecars, the raw CSVs, credentials,
private extracts and all other generated files stay excluded.

### RumptyCloud configuration

Once authorized, build the release revision from the private GitHub
repository using these settings. [RumptyCloud GitHub deployments](https://docs.rumptycloud.com/deployments/github-deploy/) · [Ports and health checks](https://docs.rumptycloud.com/deployments/ports/)

| Setting         | Official competition release                                        |
| --------------- | ------------------------------------------------------------------- |
| Application     | Web Service/Backend                                                 |
| Build           | Dockerfile at repository root, default target                       |
| Memory          | 512 MiB                                                             |
| Port            | 8080. RumptyCloud injects `PORT`.                                   |
| Environment     | `DATA_MODE=official`, `NODE_ENV=production`, `HOST=0.0.0.0`         |
| SQLite override | Remove `SQLITE_PATH` to use the bundled approved artifact.          |
| Readiness check | `/api/health/ready`                                                 |
| Start command   | Retain the image default.                                           |
| Storage         | None for a new service. An existing empty `/data` mount can remain. |

Readiness expects an official release and all five official analytical views.
A missing or mismatched artifact leaves readiness at HTTP 503. After a
deployment, confirm `/api/health/ready` returns 200, `/api/config` returns
`{"mode":"official"}`, and `/api/datasets/status` identifies the expected
manifest and source hashes. Check the executive view and one board export.
Roll back the image to restore its matching snapshot. No runtime download,
data ingestion, or persistent volume is required.

### Local container verification

```bash
docker run --rm --read-only --memory=512m --memory-swap=512m \\
  -p 127.0.0.1:13100:8080 -e PORT=8080 -e DATA_MODE=official healthoptima:competition
# In another terminal
node scripts/check-release.mjs http://127.0.0.1:13100
```

## Demo and local official modes

The Dockerfile retains the independently fabricated demo build, even when the
official pair is absent. Set `DATA_MODE=demo` to select the bundled demo and its
demo labels. An old `SQLITE_PATH` is ignored in demo mode. Locally the API still
defaults to official mode and uses `pnpm data:ingest` and `pnpm dev`. An explicit
`SQLITE_PATH` remains available in official mode for an authorized separate
snapshot.

## Supplementary sources

The public competition page shows an allowlisted NHS ERIC summary and
published WHO/UNICEF JMP estimates, separate from the official challenge
data. Workbooks, country-level extracts, unreviewed results and global impact
projections stay outside the release. [Publication review](SUSTAINABILITY_SOURCES.md)
