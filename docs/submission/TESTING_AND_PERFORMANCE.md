# Testing and performance

Run from the repository root with the official files and Python environment available.

```bash
pnpm lint
pnpm format:check
pnpm typecheck
pnpm test
pnpm build
diff -u docs/DATA_AUDIT.md <(.venv/bin/python analysis/scripts/audit.py)
pnpm dev
```

Use `WEB_PORT=5174 PORT=3101 pnpm dev` when the defaults are occupied. The preflight identifies the occupied service before starting the workspace processes. Use the readiness route to confirm the dev proxy reaches the current official snapshot.

Run the container checks on the production build with the official snapshot supplied as a read-only mount. The script sends **240 requests with 12 concurrent workers** across capacity and the five intelligence endpoints, including filtered and unfiltered workforce. It validates the shell, origin headers, release provenance, negative paths and supported filter bounds.

```bash
node scripts/check-release.mjs http://127.0.0.1:13100
docker exec healthoptima cat /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.max
docker restart healthoptima
node scripts/check-release.mjs http://127.0.0.1:13100
```

## Evidence package

- [Executive overview](screenshots/executive.png), [Capacity & recovery](screenshots/capacity-and-recovery.png), [Country benchmarking](screenshots/country-benchmarking.png), [Expenditure](screenshots/expenditure.png), [Workforce](screenshots/workforce.png), [Disease](screenshots/disease-trends.png)
- [Sustainability](screenshots/sustainability.png), [Prevention](screenshots/waste-prevention.png), [Eligible diversion](screenshots/eligible-diversion.png), [Inventory](screenshots/inventory.png), [Evidence guide](screenshots/evidence-and-methodology.png)
- [Mobile executive](screenshots/mobile.png), [Mobile workforce](screenshots/mobile-workforce.png), [Board exhibit](board-exhibit.pdf)

The standard audit covers all 16 reference checks. Application integration tests cover every official intelligence view and the separate quarterly and annual grains. Official PR #1 and PR #3 batches pass the application Zod schema. The private corrected PR #2 batch passes and is validated outside the submission directory.

## Release checkpoint results

- Formatting, lint, strict TypeScript, all 17 automated tests, the production build and a frozen-install Docker build passed. The reproducible official audit matched the stored reference byte for byte. Independent CSV calculations reproduced the ED trough and survey correlation. The Docker build reported a bundle-size advisory and two ignored annotation comments from Zod.
- Local development served both default ports and the alternate pair 3101/5174. The occupied-port test failed before launching dependent processes and named the API listener and `PORT` setting.
- Headless Chrome passed the workspace walkthrough against the development and final production entry points. The production run covered the scenario demonstrations, manual inventory entry, disease and workforce filters, both board export formats and 390 px navigation. The PDF is one page. Screenshots represent the final Docker run.
- Local Docker ran as `node` with a read-only root and snapshot, one CPU, a 512 MiB cgroup limit and no extra swap. The image served on injected `PORT=8080` bound to `0.0.0.0`. Readiness reached healthy and the snapshot checksum and release fingerprint matched after restart. Private and raw asset paths returned 404. Invalid filters returned 400.
- The 240-request workload recorded **176.85 ms p95** before restart and **198.56 ms p95** after restart. Peak cgroup memory was **65.8 MiB** across verification, with zero OOM events. Measurements are for the local container and include normal health probes. RumptyCloud runtime performance awaits the authorized rollout.
- Application Zod validation accepted 13 results from PR #1, 24 from PR #3 and 423 from Avni's corrected private PR #2 batch. The original PR #2 timestamp fails Zod. The corrected charts and input files remain outside the submission package.

## Official competition image verification

- Two fresh builds from the validated Python ingest produced the same 448 KiB serving artifact and checksum. The SQLite integrity check passed and the manifest matched the audited source hashes. The bundled snapshot reproduced the ED trough of 64.642% in 2022 Q3, ICU peak of 84.358% in 2021 Q1, and pooled vacancy–burnout correlation of 0.579804.
- Docker rejected a deliberately incorrect checksum. The artifact stage contained only the official snapshot, its checksum and the empty directory marker. The final image served only the approved database contents through analytical routes. HTTP requests for the database and private data paths returned 404.
- The official build ran on port 8080 as the non-root user with a read-only filesystem, zero mounts, one CPU and 512 MiB of memory. It passed readiness after restart. Two runs of 240 requests at concurrency 12 measured 324 ms and 417 ms p95. Peak cgroup memory was 62 MiB with zero OOM events. The same image passed the demo-mode checks.
- Chrome exercised the official analytics, filters, capacity recommendations, board PDF and text downloads, the reviewed sustainability evidence, scenario tools and mobile navigation. Both exported reports showed the official synthetic-data label. The PDF was one page.
- Lint, formatting, typecheck, all 18 tests, the production build and the byte-for-byte reference audit passed. The private corrected ERIC/JMP batch also passed Zod validation. Only the reviewed evidence listed in the [publication review](SUSTAINABILITY_SOURCES.md) is shown.
