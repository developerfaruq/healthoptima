# Architecture

One Node.js 22 process serves the React workspace and its same-origin Express API. Vite serves development assets and proxies API requests. Drizzle and libSQL read an embedded SQLite snapshot. Shared strict TypeScript and Zod contracts validate request filters and analytical shapes. TanStack Query manages loading and retries. ECharts renders chart modules on demand. pnpm builds the workspace and Docker packages the production output.

```mermaid
flowchart LR
    User["Analyst or board reviewer"] --> Browser["React workspace"]
    Browser --> API["Express JSON API"]
    API --> Store["Read-only SQLite snapshot"]
    API --> Browser
    Browser --> Export["Print PDF or download text"]
    Browser --> Planning["Local scenario and inventory calculations"]
```

```mermaid
flowchart LR
    Official["Official synthetic CSVs"] --> Audit["Offline Python audit"]
    Audit --> Ingest["Pandas and NumPy aggregation"]
    Ingest --> Facts["Separate quarterly performance and annual survey calculations"]
    Facts --> Snapshot["Versioned official SQLite snapshot"]
    Snapshot --> API["Express capacity and intelligence domains"]
    External["NHS ERIC and WHO/UNICEF JMP releases"] --> Review["Offline provenance and Zod review"]
    Review --> Hold["Private source and analyst outputs"]
    Review --> Public["Reviewed NHS aggregates and JMP report estimates"]
```

The image has code and assets. Docker bundles the fabricated demo and, when supplied, the checksum-verified official serving snapshot. The runtime performs bounded SQLite queries and does no data downloads or spreadsheet processing. Scenario and supply inputs stay in the browser. The design does not require a second service, hosted database or user account.

[Deployment](DEPLOYMENT.md) · [Repository architecture](../ARCHITECTURE.md)
