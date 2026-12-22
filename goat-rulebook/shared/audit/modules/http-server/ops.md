# OPS — http-server module

## Health & readiness contract

- **[OPS-READINESS-PUBLIC-CONTRACT] Readiness follows a single public contract** — Readiness is exposed at the single documented public path, separate from any other endpoint and without authentication or a split namespace, answers `200` when ready and `503` otherwise; authentication applies to business endpoints only.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [17], project: @decision
- **[OPS-READINESS-REQUIRED-DEPENDENCIES] Readiness checks only required dependencies** — Readiness evaluates only checks for dependencies the process cannot serve without and matches the documented dependency-check inventory; infrastructure resource, queue and unrelated external-service probes are excluded.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [1], project: @decision
- **[OPS-FAILED-READINESS-NO-INTERNAL-DETAIL] Failed readiness exposes no internal detail** — A failed readiness response answers `503` with only the documented generic error body, and the detailed cause is logged server-side first.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [17], project: @decision
- **[OPS-HEAD-HEALTH-MIRRORS-GET] HEAD health mirrors GET without a body** — The `HEAD` health method performs the same readiness checks as `GET` and returns the same status and application headers with no body.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision

## Structured logs

- **[OPS-LOG-NDJSON-BASE-SCHEMA] NDJSON records with a stable base schema** — Every server log record is one JSON line on stdout carrying an ISO-8601 timestamp, a numeric severity level, the service name and an event name; production emits plain JSON while local development may pretty-print, and no file or worker-thread log transport is configured.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], [6], [18], project: @decision
- **[OPS-LOG-CLOSED-EVENT-NAMES] Closed event-name catalogue** — Every warning or error log call passes a member of the closed event-name enumeration in the documented event-name form, with no free-text event names or interpolated messages.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], project: @decision
- **[OPS-APPLICATION-LOGS-STRUCTURED-LOGGER] All application logs use the structured logger** — Server code logs only through the structured logger, and every configured linter runs the console rule at error severity on application source, so `console` calls are limited to the documented exceptions.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Src: [3], [4], [6], [19], project: @decision
- **[OPS-REQUEST-LOG-REQUEST-CONTEXT] Every request log carries request context** — Every HTTP request is logged automatically at info severity with request context (request id, method, request URL as the documented logging policy allows, status and duration) propagated to logs emitted while handling the request, so each log line is attributable to its request.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [18], project: @decision
- **[OPS-REQUEST-ID-LIFECYCLE] Request ID lifecycle** — The server accepts an inbound request-id header only when it matches a bounded length and charset, otherwise generates one, forwards it on every outbound service call and returns it in the response header.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [5], [1]
- **[OPS-LOG-LEVEL-DISCIPLINE] Log level discipline** — Unexpected failures log at error severity, degraded states (for example a lost dependency connection, an upstream failure or tolerated contract drift) at warning severity and routine startup at info; expected client errors are never logged as errors and a failure already logged by one path is not logged again.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [4], [6], project: @decision
- **[OPS-LOGGING-NEVER-FAILS-REQUEST] Logging never fails a request** — A logger write never throws into the request path or changes a response: writes are asynchronous, a failed write falls back to at most one console error, error handlers never throw and an unknown error is still answered `500` after logging.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[OPS-ERROR-LOGS-ATTRIBUTED-NO-RAW-MESSAGES] Error logs attribute failures without raw messages** — Every server-side error log carries a non-request-derived error identity and the route pattern, and adds frame location only when the error carries a stack. A non-error throw logs only the fixed error class and route pattern with no frame location, and no error log includes the raw message, so failures can be counted and attributed by type when logs are aggregated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [3], [6]

## SLIs, SLOs and alerting

- **[OPS-GOLDEN-SIGNALS-MEASURABLE] Golden signals measurable** — Request rate, error rate by class, latency distribution (p50/p95/p99) and saturation (for example in-flight requests and memory) of the business routes are emitted per request through logs or a metrics endpoint.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], project: @decision
- **[OPS-SLI-SPECIFICATION] SLI specification** — The decision doc defines availability as good responses over total valid requests and latency as a documented percentile of requests, each with its measurement source, window and aggregation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [10], project: @decision
- **[OPS-SLO-TARGETS-DEFINED] Numeric SLO targets are defined** — The decision doc states numeric SLO targets for availability and latency, each with an owner, an error-budget policy and the action taken when the budget is exhausted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [9], [11], [7], project: @decision
- **[OPS-BURN-RATE-ALERTING] Burn-rate alerting** — Alerts fire on SLO burn rate with a fast window and a slow window (multi-window), or a documented simpler equivalent.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11], project: @decision

## Uptime monitoring

- **[OPS-MONITOR-INVENTORY] Monitor inventory per environment and probe** — The decision doc lists the external monitor inventory: one monitor for each probe endpoint in each environment, with URL, method, expected result and interval.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [1], project: @decision
- **[OPS-MONITOR-KEYWORD-ASSERTIONS] Keyword assertions match probe bodies** — Each documented monitor asserts the documented success status (HTTP `200` for readiness) plus a body keyword, never an open port, and the asserted keywords match the bodies the probe endpoints actually return.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [17], project: @decision
- **[OPS-MONITORS-ACTIVE-EXTERNAL] Monitors active outside the host** — The monitoring provider account has every documented monitor active, probing from outside the host that serves the application, with names that include the environment and the probe type.
  Evidence: `manual` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [8], project: @decision
- **[OPS-ALERT-DELIVERY-TESTED] Alert delivery tested** — Monitor alerts reach a primary and an escalation contact, and a test alert was delivered and acknowledged.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [7], [8]
- **[OPS-SYNTHETIC-USER-JOURNEY] Synthetic user journey** — A scripted external check periodically exercises a documented core journey in production (a primary user interaction or business call), not only the probe endpoints.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11], [8], project: @decision
- **[OPS-CERT-DOMAIN-EXPIRY-MONITORED] Certificate and domain expiry monitoring** — TLS certificate expiry for every deployed host and the domain registration expiry are monitored with lead-time alerts.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [12]
- **[OPS-MONITORING-HEARTBEAT] Monitoring heartbeat** — A missing heartbeat from the monitoring path (dead-man's switch) raises an alert, so a silent monitor or alert channel is itself detected.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [12]

## Runbooks and incidents

- **[OPS-DEPLOY-ROLLBACK-RUNBOOK] Deploy and rollback runbook** — The decision doc documents how a release reaches every environment of the documented deployment model and the manual rollback (redeploying the previous immutable version) with copy-pasteable commands and expected verification; any data migration step is documented as running once after a verified backup and before the application is recreated, with a failed migration leaving the previous release running.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], [13], project: @decision
- **[OPS-SECRET-ROTATION-RUNBOOK] Secret rotation runbook** — The decision doc documents, for each operational secret the application or its delivery uses, where it lives, how to rotate it and how to verify the rotation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[OPS-UPSTREAM-OUTAGE-RUNBOOK] Upstream outage runbook** — The decision doc documents, for each critical upstream dependency, how to confirm its outage (readiness probe failure, monitor alert, error log events), its user-visible effect, the contact and how to verify recovery.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [14], project: @decision
- **[OPS-RUNBOOK-COMMANDS-CURRENT] Runbook commands stay current** — Every command, script path, environment variable, endpoint, URL and log query in the decision doc exists today.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], project: @decision
- **[OPS-ROLLBACK-REHEARSED] Rollback rehearsed** — The previous release's immutable version was redeployed (staging or production) and the time to recover was recorded.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [7], [13]
- **[OPS-INCIDENT-CONTACTS] Incident contacts** — The repository names the service owner, the escalation path and the contact of each critical upstream dependency.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7]
- **[OPS-DEPENDENCY-INVENTORY] Dependency inventory** — The decision doc lists every runtime dependency (for example databases or upstream APIs, error tracking, uptime monitoring, the host, the image registry and the DNS/TLS provider) with its owner, plan limits and known SLA.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], [7], project: @decision
- **[OPS-FAILURE-MODE-TABLE] Failure-mode table** — The decision doc states, for each documented failure mode (at least dependency down, network partition to a dependency, container kill or out-of-memory, host disk full and error tracking unreachable), the expected system behaviour and the monitor, alert or log line that detects it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [12], [8], [15], project: @decision
- **[OPS-AIM-FAILURE-MODES-EXERCISED] Failure modes exercised in a game day** — Each failure mode in the documented failure-mode table is deliberately triggered in staging at least once, and the detection, alert and recovery time observed are recorded against the table's expectations.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [12], [7], project: @decision

## Post-deploy verification

- **[OPS-POST-DEPLOY-GATE] Post-deploy gate in every deploy workflow** — Every deploy workflow of the documented deployment model runs a health verification step after the deploy step against its environment's liveness probe, and a failed verification fails the deployment job; traffic switches to the new version only after it passes that probe (the old one keeps serving on failure), or the restart gap of a single-instance deploy is documented as accepted.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [7], [1], project: @decision
- **[OPS-POST-DEPLOY-GATE-LIVENESS-TARGET] Post-deploy gate probes the documented liveness target** — The post-deploy gate probes the documented liveness URL, matching the container health-check signal, and the operations guide documents what the probe proves and does not prove.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [16], project: @decision
- **[OPS-GATE-BOUNDED-STRICT] Bounded gate with strict success** — The post-deploy verification uses a bounded budget from documented constants (attempts, interval and per-request timeout), treats only the documented success status (`200`) as success, retries any other status, timeout or connection error, and exits non-zero with an error annotation after the last attempt.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision
- **[OPS-SMOKE-BEYOND-LIVENESS] Smoke beyond liveness** — Post-deploy verification also checks the readiness probe, one real authenticated or upstream-backed business call and each documented entry page the application serves, not only the liveness probe.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [7], project: @decision
- **[OPS-AUTO-ROLLBACK-ON-FAILURE] Automatic rollback on failed verification** — A failed post-deploy gate automatically redeploys the previous immutable version without manual intervention, and the workflow records the recovered version.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [13], [7], project: @decision

## Sources

[1] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[2] Fastify — Server options — https://fastify.dev/docs/latest/Reference/Server/ — fetched 2026-11-04 (docs v5.12; library fastify 5.12.8)
[3] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-11-04 (repo master)
[4] OpenTelemetry — Logs concept — https://opentelemetry.io/docs/concepts/signals/logs/ — fetched 2026-10-31 (current docs)
[5] Mercari Production Readiness Checklist — Request ID — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/request-id.md — fetched 2026-10-31 (repo master)
[6] Pino — API documentation (level, redact, timestamp) — https://github.com/pinojs/pino/blob/v10.3.1/docs/api.md — fetched 2026-11-04 (docs v10.3.1; library pino 10.3.1)
[7] Mercari Production Readiness Checklist — Pre-production Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[8] Ch.6 — Monitoring Distributed Systems (Google SRE Book) — https://sre.google/sre-book/monitoring-distributed-systems/ — fetched 2026-10-31 (2017)
[9] Ch.4 — Service Level Objectives (Google SRE Book) — https://sre.google/sre-book/service-level-objectives/ — fetched 2026-10-31 (2017)
[10] Mercari Production Readiness Checklist — SLOs — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/slo.md — fetched 2026-10-31 (repo master)
[11] Google SRE Workbook, Ch.5 — Alerting on SLOs — https://sre.google/workbook/alerting-on-slos/ — fetched 2026-11-04 (2018)
[12] Appendix E — Launch Coordination Checklist (Google SRE Book) — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (2017)
[13] Mercari Production Readiness Checklist — Zero downtime deploy — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/zero-downtime-deploy.md — fetched 2026-11-04 (repo master)
[14] Mercari Production Readiness Checklist — Design Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/design-checklist.md — fetched 2026-10-31 (repo master)
[15] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-11-04 (repo master)
[16] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
[17] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[18] nestjs-pino — README: https://github.com/iamolegga/nestjs-pino (fetched 2026-11-04)
[19] Oxlint — Documentation: https://oxc.rs/docs/guide/usage/linter.html (fetched 2026-11-04)
