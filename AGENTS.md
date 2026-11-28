# HealthOptima project instructions

- Work within the requested phase. Keep the implemented Phase 1 analytics and simulator independently reproducible. The collaborative competition report is a separate deliverable. Deployment, commits and pushes require explicit authorization.
- Start with docs/CHALLENGE_BRIEF.docx, docs/DATA_DICTIONARY.md and docs/DISCOVERY.md. Prioritise the official brief, analytical correctness, practical decisions and deadline feasibility when implementing a feature.
- Treat data/raw as immutable. Run the Python audit after any workflow change that could affect parsing, grain or aggregation. Keep generated intermediates in data/processed. Do not format or rewrite source files.
- Preserve region-quarter and annual region-survey grains. Use separate fact queries. Aggregate to a common grain before comparing. Record units, denominators, weighting, filters, period, source, assumptions and limitations.
- Shared Zod contracts govern results, scenarios and recommendations. Include source and category on every chart, result, recommendation and export. Keep confidential inputs outside public assets, Docker contexts and Git. Never map fictional regions to real facilities without documented evidence. Never collect patient-identifiable information.
- Use deterministic, documented rules. Label hypothetical outcomes and configurable assumptions. Avoid causal claims, inferred clinical standards and unsupported significance claims. Benchmark checks belong in the audit.
- Keep one modular Express service and SQLite. Use offline Python for heavy processing. Add a domain when implementing its first real decision workflow. Respect the 512 MB production target.
- Use pnpm workspaces, strict TypeScript, Zod at boundaries and the shared UI tokens. Support keyboard navigation, reduced motion, mobile layouts, evidence labels and honest loading, empty and error states.
- Run pnpm lint, pnpm format:check, pnpm typecheck, pnpm test, pnpm build and the reproducible audit before reporting completion. Test the actual development and compiled entry points after scaffold or packaging changes.
- Exclude authentication, payments, subscriptions, access-control platforms, Redis, microservices and external LLM calls. Introduce machine learning only with a justified decision problem, data and evaluation.
