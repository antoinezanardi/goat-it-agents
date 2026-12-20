# OPS — Observability & operations

Operating the deployed Goat It web game (a server-rendered application behind a Nitro proxy, one container per environment on a VPS, production and staging): error-tracking setup and noise control, structured server logs, SLIs/SLOs and alerting (or their explicit deferral), external uptime monitoring of the liveness and readiness probes, runbooks and incident readiness, and post-deploy verification in the deploy workflows. It checks that failures are detected, attributed and actionable, not what data may be collected or how probes are designed.

The professional bar is an operation where every failure reaches a named owner with enough context to act, recovery is rehearsed and every deploy is verified before it is trusted. Platinum aims (section 7) add exercised-failure and automated-alerting targets beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** Sentry PII, data collection and scrubbing → PRIV · what may be logged, log redaction, secrets in logs, public source-map exposure → SEC · deprecated SDK options → STACK · RUM web-vitals → PERF · probe design (liveness/readiness semantics, container health checks, shutdown, immutable image tags) → PLAT · timeouts, retries, degradation matrix, capacity and load, zero-downtime deploy → REL · deploy workflow hardening and credentials → CICD. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Error tracking](#1-error-tracking)
- [2. Structured logs](#2-structured-logs)
- [3. SLIs, SLOs and alerting](#3-slis-slos-and-alerting)
- [4. Uptime monitoring](#4-uptime-monitoring)
- [5. Runbooks and incidents](#5-runbooks-and-incidents)
- [6. Post-deploy verification](#6-post-deploy-verification)
- [7. Platinum aims](#7-platinum-aims)
- [Sources](#sources)

## 1. Error tracking

- **[OPS-SENTRY-CONDITIONAL-INIT] Conditional error-tracking initialization** — The client and server error-tracking SDKs initialize only when the build is not a dev build, error tracking is not disabled, the environment label names a documented deployed environment and the trimmed DSN is non-empty, because disabling the SDK through an option alone does not remove its overhead (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [12], [14], project: docs/operations.md
- **[OPS-SENTRY-SERVER-NO-PRELOAD] Server SDK self-initializes without preload** — The production start command launches the built server directly, with no preload hook, because the SDK bundles the server configuration into the server build and initializes at server start (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `Dockerfile`, `package.json`, `sentry.*.config.ts` · Src: [20]
- **[OPS-TEST-BUILD-NO-SENTRY] Test builds never contact Sentry** — The test build disables error tracking in both the framework configuration and the test environment file, so no unit or acceptance run sends an event.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `envs/.env.test` · Src: project: docs/operations.md
- **[OPS-SENTRY-EXPLICIT-ENVIRONMENT] Explicit environment label** — Every initialized SDK sets its environment label explicitly, resolved from the site environment variable to a documented deployed environment, never relies on the SDK default and does not use a separate error-tracking environment variable (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**`, `nuxt.config.ts` · Src: [14], project: docs/operations.md
- **[OPS-CLIENT-LABEL-MATCHES-DEPLOY] Client label matches the deploy target** — Each deploy workflow builds its image with a site environment equal to its own target, because the client label is resolved at build time and the server label at runtime; an image is never promoted to another environment without a rebuild.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml` · Src: [14], project: docs/operations.md
- **[OPS-SENTRY-RELEASE-TAG] Release tag on both runtimes** — Client and server initialization set the release to the deployed immutable version (release tag or git SHA), injected at build time for the client and at runtime for the server, so regressions are attributable to a deploy (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `nuxt.config.ts`, `.github/workflows/deploy-*.yml` · Src: [14], [16], project: docs/operations.md
- **[OPS-SOURCE-MAP-STRATEGY] Documented source-map strategy** — Sentry source maps are either uploaded from CI with a token that never reaches the client bundle and deleted after upload, or disabled with the resulting limitation (minified client stack traces) documented (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `docs/operations.md` · Src: [13], [20], project: docs/operations.md
- **[OPS-ERROR-SAMPLE-RATE-DELIBERATE] Deliberate error sample rate** — The error sample rate keeps its send-every-error default or is set explicitly with a quota rationale recorded in the decision doc (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [14], [15], project: docs/operations.md
- **[OPS-TRACE-SAMPLING-EXCLUDES-PROBES] Trace sampling excludes probes** — When tracing is enabled, the trace sample rate is explicit and probe spans are dropped before sending, because transaction-level filters do not apply under default span streaming (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `sentry.*.config.ts`, `shared/utils/helpers/sentry/**` · Src: [14], [15], [20]
- **[OPS-CLIENT-NOISE-FILTERS] Client noise filters** — Shared client noise filters cover aborted requests, ResizeObserver loop warnings and browser-extension script URLs, and the SDK's default event-filters integration that applies them stays enabled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/sentry/**` · Src: [14], project: docs/security.md
- **[OPS-EXPECTED-TRAFFIC-DROPPED] Expected traffic dropped before send** — The pre-send filter drops expected 4xx responses, probe traffic and aborted upstream requests, and the breadcrumb filter drops health-check fetch breadcrumbs, so issue volume reflects real failures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/sentry/**`, `sentry.*.config.ts` · Src: [14], project: docs/security.md
- **[OPS-ONE-CAPTURE-PER-FAILURE] One capture per failure** — Server failures are captured only by the SDK's server error hook, with no second capture path and no error-tracking call from the error-logging plugin, and the client reporting boundary reports only client-only unexpected errors, never network errors, errors carrying an HTTP status or aborted and timed-out requests (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/plugins/error-logging/**`, `app/utils/core/sentry/**`, `sentry.*.config.ts` · Src: [14], project: docs/security.md
- **[OPS-ISSUE-ALERTS-OWNED] Issue alerts routed to an owner** — The Sentry project has alert rules for new issues, regressions and event-frequency spikes, filtered by environment, each notifying a named owner channel, and every configured alert (Sentry or uptime provider) is actionable, classified as page or notification and names the runbook section to follow.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17], [2]
- **[OPS-SPIKE-PROTECTION-NOTIFIED] Spike protection with notification** — Sentry Spike Protection is enabled for the project and a notification action is added, because enabling it sends no notification by default and it does not apply during a trial.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [18]

## 2. Structured logs

- **[OPS-LOG-NDJSON-BASE-SCHEMA] NDJSON records with a stable base schema** — Every server log record is one JSON line on stdout carrying an ISO-8601 timestamp, a numeric severity level, the service name and an event name, and no file or worker-thread transport is configured.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**` · Src: [9], [19], project: docs/operations.md
- **[OPS-LOG-CLOSED-EVENT-NAMES] Closed event-name catalogue** — Every warning or error log call passes a member of the closed event-name enumeration in the documented event-name form, with no free-text event names or interpolated messages.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/utils/goat-it-api/**` · Src: [9], [19]
- **[OPS-REQUEST-ID-LIFECYCLE] Request ID lifecycle** — The server accepts an inbound request-id header only when it matches a bounded length and charset, otherwise generates one, forwards it on the upstream API call and returns it in the response header.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/middleware/**`, `server/utils/goat-it-api/**` · Src: [8], [11]
- **[OPS-LOG-SENTRY-CORRELATION] Log and error-event correlation** — The request id is included in every request-scoped log record and attached as a tag on server error events, so one id joins a log line and an issue.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `sentry.*.config.ts` · Src: [8], [14]
- **[OPS-LOG-LEVEL-DISCIPLINE] Log level discipline** — Unexpected 5xx failures log at `error`, upstream API failures and additive schema drift at `warn`, and the server error hook skips expected 4xx responses and proxy failures already logged by the upstream error path.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/plugins/error-logging/**` · Src: [9], [19], project: docs/operations.md
- **[OPS-LOGGING-NEVER-FAILS-REQUEST] Logging never fails a request** — Logger writes never throw into the request path and fall back to a single console error on failure, and the server error hook never throws.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/plugins/error-logging/**` · Src: project: docs/operations.md
- **[OPS-NO-STRAY-CONSOLE] No stray console calls** — Console output is forbidden at error level for application, server and shared code in every configured linter (only error-level console output allowed), with overrides limited to scripts and tests, and server code logs through the structured logging helpers; browser-only diagnostic console calls are a documented scope decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/**`, `oxlint.config.jsonc` · Src: [19], project: AGENTS.md
- **[OPS-LOG-RETENTION-DOCUMENTED] Log rotation and retention documented** — The decision doc states the container log rotation on the VPS (for example `max-size` and `max-file`, or an equivalent driver setting) and how long stdout logs are retained.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [5], [9]

## 3. SLIs, SLOs and alerting

- **[OPS-GOLDEN-SIGNALS-MEASURABLE] Golden signals measurable** — Request rate, error rate by class, latency distribution (p50/p95/p99) and saturation (for example in-flight requests and memory) of the proxied API routes are emitted per request through logs or a metrics endpoint.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/middleware/**` · Src: [2], project: docs/operations.md
- **[OPS-SLI-SPECIFICATION] SLI specification** — The decision doc defines availability as good proxy responses over total valid requests and latency as a documented percentile of proxied requests, each with its measurement source, window and aggregation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [3], [10]
- **[OPS-SLO-TARGETS-OR-DEFERRAL] SLO targets or explicit deferral** — The decision doc states numeric SLO targets with an owner or an explicit deferral with its rationale and revisit trigger, and when numeric SLOs exist it also states the action taken when the error budget is exhausted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [3], [5], project: docs/operations.md
- **[OPS-BURN-RATE-ALERTING] Burn-rate alerting** — When numeric SLOs exist, alerts fire on burn rate with a fast window and a slow window (multi-window), or a documented simpler equivalent.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [4]

## 4. Uptime monitoring

- **[OPS-MONITOR-INVENTORY] Monitor inventory per environment and probe** — The decision doc lists one external monitor for each probe endpoint in each environment, with URL, method, expected result and interval.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/operations.md` · Src: [11], [2], project: docs/operations.md
- **[OPS-MONITOR-KEYWORD-ASSERTIONS] Keyword assertions match probe bodies** — Each monitor asserts HTTP 2xx plus a body keyword, not an open port, and the documented keywords match the bodies returned by the probe route handlers.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `server/routes/**` · Src: [11]
- **[OPS-MONITORS-ACTIVE-EXTERNAL] Monitors active outside the host** — The provider account has every documented monitor active, probing from outside the VPS, with names that include the environment and the probe type.
  Evidence: `manual` · Diff: ✗ · Core: ✓ · Severity: high · Src: [11], [2], project: docs/operations.md
- **[OPS-ALERT-DELIVERY-TESTED] Alert delivery tested** — Monitor alerts reach a primary and an escalation contact, and a test alert was delivered and acknowledged.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [5], [2]
- **[OPS-SYNTHETIC-USER-JOURNEY] Synthetic user journey** — A scripted external check periodically exercises a core user journey in production (load the home page and complete one primary interaction).
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [4], [2]
- **[OPS-CERT-DOMAIN-EXPIRY-MONITORED] Certificate and domain expiry monitoring** — TLS certificate expiry for every deployed host and the domain registration expiry are monitored with lead-time alerts.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1]
- **[OPS-MONITORING-HEARTBEAT] Monitoring heartbeat** — A missing heartbeat from the monitoring path (dead-man's switch) raises an alert, so a silent monitor or alert channel is itself detected.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1]

## 5. Runbooks and incidents

- **[OPS-DEPLOY-ROLLBACK-RUNBOOK] Deploy and rollback runbook** — The decision doc documents how a release reaches staging and production and the manual rollback (redeploying the previous immutable image tag on the VPS) with copy-pasteable commands and the expected verification.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/operations.md` · Src: [5], [7]
- **[OPS-RESTART-RATE-LIMITER-RUNBOOK] Restart and rate-limiter recovery runbook** — The decision doc documents a safe container restart that honors the stop grace period and how to clear the in-process rate-limiter state when legitimate players are throttled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [5], project: docs/security.md
- **[OPS-SECRET-ROTATION-RUNBOOK] Secret rotation runbook** — The decision doc documents, for each operational secret (the upstream API key, the Sentry DSN, the deploy SSH keys and the registry credentials), where it lives, how to rotate it and how to verify the rotation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [5]
- **[OPS-UPSTREAM-OUTAGE-RUNBOOK] Upstream outage runbook** — The decision doc documents how to confirm an upstream API outage (readiness probe failure, monitor alert, upstream-error log events), its user-visible effect, the upstream contact and how to verify recovery.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [5], [6]
- **[OPS-RUNBOOK-COMMANDS-CURRENT] Runbook commands stay current** — Every command, script path, environment variable, endpoint and URL in the decision doc exists today (for example the post-deploy health-check script, the logger-level variable and the `jq` filter on the log `level` field).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `scripts/**`, `server/utils/logging/**` · Src: [5]
- **[OPS-ROLLBACK-REHEARSED] Rollback rehearsed** — The previous release's image tag was redeployed (staging or production) and the time to recover was recorded.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [5], [7]
- **[OPS-INCIDENT-CONTACTS] Incident contacts** — The repository names the service owner, the escalation path and the upstream API contact.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [5]
- **[OPS-DEPENDENCY-INVENTORY] Dependency inventory** — The decision doc lists every runtime dependency (for example the upstream API, error tracking, uptime monitoring, the VPS host, the image registry and the DNS/TLS provider) with its owner, plan limits and known SLA.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [6], [5]
- **[OPS-FAILURE-MODE-TABLE] Failure-mode table** — The decision doc states, for upstream down, network partition to the upstream, container kill or OOM, host disk full and error tracking unreachable, the expected system behavior and the monitor, alert or log that detects it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/operations.md` · Src: [1]

## 6. Post-deploy verification

- **[OPS-POST-DEPLOY-GATE] Post-deploy gate in every deploy workflow** — Every deploy workflow runs the health-check action as a separate step after the deploy step against the site liveness probe, and a gate failure fails the deployment job; traffic switches to the new container only after it answers 200 on that probe (the old one keeps serving on failure), or the restart gap of a single-container deploy is documented as accepted.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/actions/health-check/**` · Src: [5], [11], project: docs/operations.md
- **[OPS-GATE-BOUNDED-STRICT] Bounded gate with strict success** — The post-deploy health-check script uses a bounded budget (attempts, interval and per-request timeout), treats only HTTP `200` as success, retries any other status, timeout or connection error, and exits non-zero with an error annotation after the last attempt.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `scripts/post-deploy-health-check.sh`, `.github/actions/health-check/**` · Src: [11], project: docs/operations.md
- **[OPS-SMOKE-BEYOND-LIVENESS] Smoke beyond liveness** — Post-deploy verification also checks the readiness probe, the home page and one real proxied API call, not only the liveness probe.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml`, `.github/actions/health-check/**` · Src: [5], [11], project: docs/operations.md
- **[OPS-AUTO-ROLLBACK-ON-FAILURE] Automatic rollback on failed verification** — A failed post-deploy gate automatically redeploys the previous image tag.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `.github/workflows/deploy-*.yml`, `.github/actions/deploy/**` · Src: [5], project: docs/operations.md

## 7. Platinum aims

- **[OPS-AIM-FAILURE-MODES-EXERCISED] Failure modes exercised in a game day** — Each failure mode in the documented failure-mode table is deliberately triggered in staging at least once, and the detection, alert and recovery time observed are recorded against the table's expectations.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: medium · Src: [1], [5]
- **[OPS-AIM-SLO-BURN-ALERTS-AUTOMATED] Automated multi-window SLO burn alerts** — Numeric SLOs are evaluated continuously from the measured SLIs and multi-window burn-rate alerts route to the owner channel with the runbook section attached.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: medium · Src: [3], [4]

## Sources

[1] Appendix E — Launch Coordination Checklist (Google SRE Book) — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (2017)
[2] Ch.6 — Monitoring Distributed Systems (Google SRE Book) — https://sre.google/sre-book/monitoring-distributed-systems/ — fetched 2026-10-31 (2017)
[3] Ch.4 — Service Level Objectives (Google SRE Book) — https://sre.google/sre-book/service-level-objectives/ — fetched 2026-10-31 (2017)
[4] Ch.5 — Alerting on SLOs (Google SRE Workbook) — https://sre.google/workbook/alerting-on-slos/ — fetched 2026-10-31 (2018)
[5] Mercari Production Readiness Checklist — Pre-production Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[6] Mercari Production Readiness Checklist — Design Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/design-checklist.md — fetched 2026-10-31 (repo master)
[7] Mercari Production Readiness Checklist — Zero downtime deploy — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/zero-downtime-deploy.md — fetched 2026-10-31 (repo master)
[8] Mercari Production Readiness Checklist — Request ID — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/request-id.md — fetched 2026-10-31 (repo master)
[9] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-10-31 (repo master)
[10] Mercari Production Readiness Checklist — SLOs — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/slo.md — fetched 2026-10-31 (repo master)
[11] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-10-31 (undated article)
[12] Sentry — Nuxt guide — https://docs.sentry.io/platforms/javascript/guides/nuxt/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[13] Sentry — Source Maps for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/sourcemaps/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[14] Sentry — Options for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/configuration/options/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[15] Sentry — Sampling for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/sampling/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[16] Sentry — Releases & Health — https://docs.sentry.io/platforms/javascript/configuration/releases/ — fetched 2026-10-31 (current docs)
[17] Sentry — Alerts — https://docs.sentry.io/product/monitors-and-alerts/alerts/ — fetched 2026-10-31 (current docs)
[18] Sentry — Spike Protection — https://docs.sentry.io/pricing/quotas/spike-protection/ — fetched 2026-10-31 (current docs)
[19] OpenTelemetry — Logs concept — https://opentelemetry.io/docs/concepts/signals/logs/ — fetched 2026-10-31 (current docs)
[20] sentry-javascript — MIGRATION.md (v10 to v11) — https://github.com/getsentry/sentry-javascript/blob/11.6.0/MIGRATION.md — fetched 2026-10-31 (tag 11.6.0; library @sentry/nuxt 11.9)
