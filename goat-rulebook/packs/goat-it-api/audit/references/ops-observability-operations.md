# OPS — Observability & operations

Scope: operating the API — the public readiness contract and its sanitized failure behavior, structured request logging and level discipline, error attribution and tracking, service objectives and external uptime monitoring, runbooks and post-deploy verification, and operational probes for containers and test databases.

The professional bar: every failure is detected, attributed and actionable through documented, verified operational paths; health signals distinguish liveness from readiness; and rollback, runbook and monitoring procedures are executable and current. Data-collection design and request guarding belong to neighboring categories.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** what may be logged, secrets in logs → SEC · error-tracker PII and data collection → PRIV · timeouts, retries, backoff → REL · Docker image build and immutable tags → PLAT · deploy workflow hardening and credentials → CICD · rate-limiting abuse → SEC

## Contents

- [1. Health & readiness contract](#1-health--readiness-contract)
- [2. Structured logs](#2-structured-logs)
- [3. Post-deploy verification](#3-post-deploy-verification)
- [4. Error tracking](#4-error-tracking)
- [Sources](#sources)

## 1. Health & readiness contract

- **[OPS-HEALTHY-READINESS-BODY-CONTRACT] Healthy readiness body matches the documented contract** — The healthy readiness body matches the documented response contract: an aggregated status over the documented health states and a details entry per executed check.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [1], project: docs/operations.md, project: docs/api-contract.md

## 2. Structured logs

- **[OPS-CONSOLE-CALLS-ABSENT] Console calls are absent from application source** — The lint configurations reject direct console usage in application source, and console calls are absent from production code outside the documented overrides.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `oxlint.config.jsonc`, `configs/eslint/**`, `src/**`, `src/**/*.ts` · Src: [2], [3], [4], project: AGENTS.md

## 3. Post-deploy verification

- **[OPS-SMOKE-AUTHENTICATED-BUSINESS-CALL] Post-deploy verification makes an authenticated call** — Post-deploy verification also exercises the readiness endpoint and an authenticated business call, not only the liveness target.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `docs/operations.md` · Src: [7], project: docs/operations.md

## 4. Error tracking

- **[OPS-UNKNOWN-ERRORS-LOGGED-REDACTED] Unknown errors are logged and tracked without raw messages** — Every unknown server error (`500`) is logged server-side with a non-request-derived error identity and frame lines when present before the generic response is sent, and reported as a redacted event to the privacy-reviewed error tracker; the raw message, its string form and the stack header never appear in the log or event.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/shared/application/dto/api-response-exception/**` · Src: [2], [5], [6], project: docs/security.md, project: docs/privacy.md

## Sources

[1] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[2] Pino — API documentation (level, redact, timestamp) — https://github.com/pinojs/pino/blob/v10.3.1/docs/api.md — fetched 2026-11-04 (docs v10.3.1; library pino 10.3.1)
[3] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-11-04 (repo master)
[4] Oxlint — Documentation: https://oxc.rs/docs/guide/usage/linter.html (fetched 2026-11-04)
[5] GDPR.eu — Art. 5 GDPR: Principles relating to processing of personal data: https://gdpr.eu/article-5-how-to-process-personal-data/ (fetched 2026-11-04)
[6] OWASP — Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html (fetched 2026-11-04)
[7] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
