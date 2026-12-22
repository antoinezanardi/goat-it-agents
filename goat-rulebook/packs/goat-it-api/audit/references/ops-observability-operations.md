# OPS — Observability & operations

Scope: operating the API — the public readiness contract and its sanitized failure behavior, structured request logging and level discipline, error attribution and tracking, service objectives and external uptime monitoring, runbooks and post-deploy verification, and operational probes for containers and test databases.

The professional bar: every failure is detected, attributed and actionable through documented, verified operational paths; health signals distinguish liveness from readiness; and rollback, runbook and monitoring procedures are executable and current. Data-collection design and request guarding belong to neighboring categories.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** what may be logged, secrets in logs → SEC · error-tracker PII and data collection → PRIV · timeouts, retries, backoff → REL · Docker image build and immutable tags → PLAT · deploy workflow hardening and credentials → CICD · rate-limiting abuse → SEC

## Contents

- [1. Health & readiness contract](#1-health--readiness-contract)
- [2. Structured logs](#2-structured-logs)
- [3. Error tracking, SLOs and alerts](#3-error-tracking-slos-and-alerts)
- [4. Runbooks & post-deploy verification](#4-runbooks--post-deploy-verification)
- [5. Docker & database operational checks](#5-docker--database-operational-checks)
- [Sources](#sources)

## 1. Health & readiness contract

- **[OPS-READINESS-PUBLIC-CONTRACT] Readiness follows a single public contract** — Readiness is exposed at the single documented public path without authentication or a split namespace, answers `200` when ready and `503` otherwise, and leaves the root metadata endpoint separate.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/health/**`, `src/app/controllers/**` · Src: [1], [11], project: docs/operations.md, project: docs/api-contract.md
- **[OPS-READINESS-REQUIRED-DEPENDENCIES] Readiness checks only required dependencies** — Readiness evaluates only checks for dependencies the process cannot serve without and matches the documented dependency-check inventory; infrastructure resource, queue and unrelated external-service probes are excluded.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/health/**` · Src: [1], project: docs/operations.md
- **[OPS-FAILED-READINESS-NO-INTERNAL-DETAIL] Failed readiness exposes no internal detail** — A failed readiness response returns `503` with only the documented generic error body; dependency error text, URLs, connection strings, stack traces and component details are never exposed, and the detailed cause is logged server-side first.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/health/**` · Src: [1], [11], project: docs/operations.md
- **[OPS-HEALTH-RESPONSES-NEVER-CACHEABLE] Health responses are never cacheable** — Both health methods send `Cache-Control: no-store` from a single shared definition, so clients, browsers, proxies and intermediaries never cache a readiness result.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [1], project: docs/operations.md
- **[OPS-HEAD-HEALTH-MIRRORS-GET] HEAD health mirrors GET without a body** — The `HEAD` health method performs the same readiness checks as `GET` and returns the same status and application headers with no body (verified: fastify 5.12.8).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [12], project: docs/operations.md
- **[OPS-READINESS-CHECKS-BOUNDED] Readiness checks complete within documented bounds** — Every readiness check has an explicit timeout or documented bound, matching the documented limits, so readiness cannot hang on an unreachable dependency.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**`, `src/infrastructure/database/constants/**` · Src: [11], project: docs/operations.md
- **[OPS-READINESS-UNAUTHENTICATED-NO-SENSITIVE-DATA] Readiness is unauthenticated and exposes no sensitive data** — The readiness endpoint requires no credential and returns no sensitive operational data; authentication applies to business endpoints only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**`, `src/infrastructure/api/auth/**` · Src: [1], project: docs/operations.md
- **[OPS-HEALTHY-READINESS-BODY-CONTRACT] Healthy readiness body matches the documented contract** — The healthy readiness body matches the documented response contract: an aggregated status over the documented health states and a details entry per executed check.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [11], project: docs/operations.md, project: docs/api-contract.md

## 2. Structured logs

- **[OPS-STARTUP-LOGS-BUFFERED-STRUCTURED-LOGGER] Startup logging is buffered and wired to the structured logger** — The application is created with log buffering enabled and the structured logger installed as the application logger, so startup logs wait for the logger and every later application log uses it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/app/**` · Src: [10], project: docs/security.md
- **[OPS-LOG-RECORDS-JSON-SCHEMA] Log records are single-line JSON with a stable base schema** — Each log record is one JSON line on stdout with the numeric level and timestamp; production emits plain JSON while local development pretty-prints, and no file or worker-thread log transport is configured (verified: pino 10.3.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/helpers/**`, `src/infrastructure/api/server/**` · Src: [9], [8], project: docs/security.md
- **[OPS-APPLICATION-LOGS-STRUCTURED-LOGGER] All application logs use the structured logger** — Application source output cannot bypass the structured logger: the lint configurations reject direct console usage and every application log passes through the structured logger.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `oxlint.config.jsonc`, `configs/eslint/**`, `src/**` · Src: [9], [8], project: AGENTS.md
- **[OPS-REQUEST-LOG-REQUEST-CONTEXT] Every request log carries request context** — Every HTTP request is logged automatically at info severity with request context (request id, method, URL, status and duration) propagated to logs emitted while handling the request, so each log line is attributable to its request.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/**`, `src/infrastructure/api/server/**` · Src: [10], [8]
- **[OPS-LOG-LEVELS-SEVERITY-DISCIPLINE] Log levels follow severity discipline** — Unexpected failures log at error severity, degraded states such as a lost database connection at warn, routine startup at info, and expected client errors are not logged as errors.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/infrastructure/database/**` · Src: [9], project: docs/security.md
- **[OPS-LOGS-EXCLUDE-REQUEST-DATA-SECRETS] Logging policy keeps request data and secrets out of logs** — No code path logs request bodies or headers, and credential secrets are removed from the process environment at boot, matching the documented logging policy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/**`, `src/infrastructure/api/config/**` · Src: [9], project: docs/security.md
- **[OPS-LOGGING-FAILURES-NEVER-AFFECT-RESPONSES] Logging failures never affect request responses** — A logger write never changes a response: structured log writes are asynchronous and do not throw into the request path, and the exception filter still answers `500` after logging an unknown error.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/app/helpers/**` · Src: [9], project: docs/security.md

## 3. Error tracking, SLOs and alerts

- **[OPS-UNKNOWN-ERRORS-LOGGED-REDACTED] Unknown errors are logged and tracked without raw messages** — Every unknown `500` is logged server-side with a non-request-derived error identity and frame lines when present before the generic response is sent, and reported as a redacted event to the privacy-reviewed error tracker; the raw message, its string form and the stack header never appear in the log or event.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**` · Src: [9], project: docs/security.md
- **[OPS-ERROR-TRACKER-5XX-ALERTS-PRIVACY-ALLOWLIST] Error tracking raises 5xx spike alerts under the privacy allow-list** — An error-tracking service is configured with `5xx` spike alerts, and the tracker enforces the PII-scrubbing allow-list owned by the privacy guide. Manual verification: the maintainer confirms via an exported tracker alert/PII configuration or a recorded check against the tracker; repository files alone prove only client wiring and documented policy.
  Evidence: `manual` · Diff: ✗ · Severity: high · Look: `package.json`, `src/app/app.module.ts`, `docs/security.md`, `docs/privacy.md` · Src: [2], [5], project: docs/security.md
- **[OPS-ERROR-LOGS-ATTRIBUTED-NO-RAW-MESSAGES] Error logs attribute failures without raw messages** — Every server-side error log carries a non-request-derived error identity and the route pattern, and adds frame location only when the error carries a stack. A non-error throw logs only the fixed error class and route pattern with no frame location, and no error log includes the raw message, so failures can be counted and attributed by type when logs are aggregated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/infrastructure/database/**` · Src: [9], [8]
- **[OPS-UPTIME-MONITOR-INVENTORY-DOCUMENTED] Uptime monitor inventory is documented** — The operations guide documents the external uptime monitor inventory for every environment, including probe method, URL, expected result and cadence.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `docs/operations.md` · Src: [2], [1], project: docs/operations.md
- **[OPS-MONITOR-ASSERTIONS-READINESS-RESPONSE] Monitor assertions match the readiness response** — The documented monitor asserts HTTP `200` plus the documented body keyword on the readiness endpoint, never an open port, and the asserted keyword matches what the readiness endpoint actually returns.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `src/infrastructure/api/health/**` · Src: [1], [11], project: docs/operations.md
- **[OPS-NUMERIC-SLOS-OWNER-ERROR-BUDGET] Numeric SLOs have an owner and an error budget** — The operations guide states numeric SLO targets with an owner and an error-budget policy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [3], [4], project: docs/operations.md

## 4. Runbooks & post-deploy verification

- **[OPS-DEPLOY-ROLLBACK-RUNBOOK-DOCUMENTED] Deploy and rollback runbook is documented** — The operations guide documents how a release reaches staging and production, the manual rollback procedure with executable commands and expected verification, and the one-shot migration step that runs after a verified backup before the API is recreated while a failed migration leaves the previous API running.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/operations.md`, `docs/migrations.md` · Src: [6], [7], project: docs/operations.md
- **[OPS-DEPLOY-WORKFLOWS-VERIFY-HEALTH] Every deploy workflow verifies health after deployment** — Every deployment workflow runs a post-deploy health verification step after the remote deploy, probing its environment's API URL, and a failed verification fails the deployment job.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/actions/health-check/**` · Src: [6], [1], project: docs/ci-cd.md
- **[OPS-POST-DEPLOY-VERIFICATION-BOUNDED-FAIL-CLOSED] Post-deploy verification is bounded and fail-closed** — The post-deploy verification script uses a bounded budget from documented constants, treats only the documented success status as success, retries every other status, timeout or connection error, and exits non-zero with an error annotation after the last attempt.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/deploy/post-deploy-health-check.sh` · Src: [1], project: docs/operations.md
- **[OPS-POST-DEPLOY-GATE-LIVENESS-TARGET] Post-deploy gate probes the documented liveness target** — The post-deploy gate probes the documented liveness URL, matching the container health-check signal, and the operations guide documents what the probe proves and does not prove.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/actions/health-check/**`, `docs/operations.md` · Src: [1], [14], project: docs/operations.md
- **[OPS-POST-DEPLOY-SMOKE-READINESS-SCOPE] Post-deploy smoke covers readiness or records its narrower scope** — Post-deploy verification also exercises the readiness endpoint and an authenticated business call, not only the liveness target, or the liveness-only scope is a documented decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `docs/operations.md` · Src: [1], project: docs/operations.md
- **[OPS-FAILURE-MODE-MATRIX-BEHAVIOUR-DETECTION] Failure-mode matrix names expected behaviour and detection** — The operations guide states, for each documented failure mode, the expected system behaviour and the monitor, alert or log line that detects it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/operations.md` · Src: [5], [2], project: docs/operations.md
- **[OPS-FAILED-POST-DEPLOY-GATE-AUTO-ROLLBACK] Failed post-deploy gates roll back automatically** — A failed post-deploy gate in the infra broker redeploys the previous image tag without manual intervention, and the workflow records the recovered version from the broker summary.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/actions/report-deployment/**`, `docs/operations.md` · Src: [7], project: docs/operations.md

## 5. Docker & database operational checks

- **[OPS-CONTAINER-HEALTHCHECK-SEPARATE-READINESS] Container health check is separated from readiness monitoring** — The production image health check probes the documented liveness target with a real GET and the documented timings, never the readiness endpoint while that endpoint drives readiness monitoring.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `Dockerfile`, `docs/operations.md` · Src: [1], [14], project: docs/operations.md
- **[OPS-ACCEPTANCE-DATABASE-HEALTHCHECK-DISPOSABLE] Acceptance database is health-checked and disposable** — The acceptance database service declares a bounded health check, pins its image, and its data is removed at teardown or reset per run, so the test database fails visibly when unhealthy and stays disposable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docker/goat-it-api-acceptance-tests/**`, `package.json` · Src: [13], project: docs/data-model.md

## Sources

[1] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[2] Google SRE Book, Ch.6 — Monitoring Distributed Systems — https://sre.google/sre-book/monitoring-distributed-systems/ — fetched 2026-11-04 (2017)
[3] Google SRE Book, Ch.4 — Service Level Objectives — https://sre.google/sre-book/service-level-objectives/ — fetched 2026-11-04 (2017)
[4] Google SRE Workbook, Ch.5 — Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/ — fetched 2026-11-04 (2018)
[5] Google SRE Book, Appendix E — Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (2017)
[6] Mercari Production Readiness Checklist — Pre-production Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-11-04 (repo master)
[7] Mercari Production Readiness Checklist — Zero downtime deploy — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/zero-downtime-deploy.md — fetched 2026-11-04 (repo master)
[8] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-11-04 (repo master)
[9] Pino — API documentation (level, redact, timestamp) — https://github.com/pinojs/pino/blob/v10.3.1/docs/api.md — fetched 2026-11-04 (docs v10.3.1; library pino 10.3.1)
[10] nestjs-pino — README (LoggerModule, pinoHttp, bufferLogs) — https://github.com/iamolegga/nestjs-pino — fetched 2026-11-04 (repo master; library nestjs-pino 5.3.1)
[11] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[12] Fastify — Server options — https://fastify.dev/docs/latest/Reference/Server/ — fetched 2026-11-04 (docs v5.12; library fastify 5.12.8)
[13] Docker Compose — Services healthcheck — https://docs.docker.com/reference/compose-file/services/ — fetched 2026-11-04 (current docs)
[14] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
