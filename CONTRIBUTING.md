# Contributing to HealthOptima

The ImpactForge team lead owns software, architecture, integration and deployment. Sindhu leads official dataset analysis and Avni leads supplementary analysis and sustainability research. Both analysts collaborate on interpretation, the competition report and presentation. The software calculates its own metrics from source inputs; analyst submissions support independent verification and interpretation.

## Branches and pull requests

| Branch                   | Purpose                                      | Pull request base               |
| ------------------------ | -------------------------------------------- | ------------------------------- |
| `main`                   | Stable production release                    | Receives release PRs from `dev` |
| `dev`                    | Development and integration                  | Receives feature PRs            |
| `feature/data-analysis`  | Sindhu's official challenge analysis         | `dev`                           |
| `feature/sustainability` | Avni's supplementary sustainability analysis | `dev`                           |

After the initial commit on `main`, the maintainer can create `dev` from it, then create both analyst branches from `dev`. In a clone with these branches published, run `git fetch origin` and `git switch feature/data-analysis` or `git switch feature/sustainability`. Incorporate changes from `origin/dev` before opening the PR. Use a focused branch from `dev` for other changes.

Keep each PR focused on one decision question or implementation change. Describe the change, reproduction commands, checks run and any inputs a reviewer needs separately. Request review from a teammate. The reviewer checks the evidence, reruns the relevant verification and merges into `dev`. Promote a verified release from `dev` to `main` in a separate PR.

## Analyst handoff

Use [Sindhu's workspace](analysis/contributions/data-analysis/README.md) or [Avni's workspace](analysis/contributions/sustainability/README.md). Give each contribution a descriptive subdirectory. Shared audit code and common dependency pins belong in `analysis/scripts/` and `analysis/requirements.txt`.

| Artifact          | What to submit                                                                                                                                                                                                                                                                                                                                                                                                  |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scripts           | Include the Python source, repo-relative input and output paths, pinned dependencies and the exact command to run from the repository root. Read originals without modifying them.                                                                                                                                                                                                                              |
| Notebooks         | Include the reproducible .ipynb source. Restart the kernel and run all cells locally to verify execution order. Clear outputs, embedded attachments and sensitive metadata before submission.                                                                                                                                                                                                                   |
| Processed results | Write intermediates to the ignored `data/processed/<workstream>/`. For a cleared aggregate, include a versioned JSON batch in the contribution directory, build `@healthoptima/shared` and validate the file using the command in the [result exchange specification](docs/ARCHITECTURE.md#version-1-result-exchange). If clearance is pending, submit the generation command and describe the expected output. |
| Charts            | Include the plotting code. A cleared PNG or SVG exhibit may accompany it. Label the metric, units, period, geography, source and provenance category. Check exports for embedded input data.                                                                                                                                                                                                                    |
| Findings          | In findings.md, name the decision, measured value, comparator and limitations. Reference the corresponding result IDs and chart filenames. Distinguish an observed association from a proposed action or hypothetical benefit.                                                                                                                                                                                  |
| Methodology       | In methodology.md, give source and release or fingerprint, provenance category, reuse status, grain, filters, period, units, denominator, weighting, formula, assumptions and checks. Specify how to obtain authorised inputs and reproduce the result.                                                                                                                                                         |

Official performance is synthetic and quarterly. Workforce data is synthetic and annual with Q4 fieldwork. Aggregate to a common grain before comparing measures across these facts. Supplementary sources retain their own coverage and geography. Document any valid mapping before combining data. The [measurement rules](docs/METHODOLOGY.md) and [shared contracts](packages/shared/src/index.ts) apply across both workstreams.

## Files and checks before review

Store official CSVs in `data/raw/`, supplementary originals in `data/external/` and local working files in `data/processed/`. Obtain inputs through an authorised channel. Keep private source archives, credentials and operational records out of source, PR text, issue attachments and Git LFS. Record clearance and attribution before including a derived result or chart. Use `.env` for local environment values and the root `.env.example` for public defaults.

From the root, run the following checks. The [README](README.md#reproduce-discovery) lists the additional audit check for contributors with authorised source files.

```sh
pnpm install --frozen-lockfile
pnpm lint
pnpm format:check
pnpm typecheck
pnpm test
pnpm build
```

Before committing, inspect `git status --short --untracked-files=all`, `git diff` and `git diff --cached`. Stage only intended paths and check the staged diff again. Use `git check-ignore -v PATH` to identify the rule covering a local input. If a file or notebook includes a credential or raw data, remove it from the proposed change before sharing.

For the Phase 1 CSV and JSON handoff, copy the [analyst template](analysis/templates/README.md). The template includes chart data, findings, references, recommendations and method notes, with a standalone Python validation command.
