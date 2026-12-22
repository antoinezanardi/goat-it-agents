# OPS — sentry module

## Error tracking

- **[OPS-SENTRY-CONDITIONAL-INIT] Conditional error-tracking initialization** — Every error-tracking SDK initializes only when the build is not a development build, error tracking is not disabled, the environment label names a documented deployed environment and the trimmed DSN is non-empty; initialization is skipped rather than disabled through an SDK option alone, which does not remove the overhead (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[OPS-TEST-BUILD-NO-SENTRY] Test runs never contact Sentry** — Every test build and test environment configuration disables error tracking, so no unit or acceptance run sends an event.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
- **[OPS-SENTRY-EXPLICIT-ENVIRONMENT] Explicit environment label** — Every initialized SDK sets its environment label explicitly, resolved from the single documented deployment-environment setting to a documented deployed environment, never relying on the SDK default or a separate error-tracking environment variable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[OPS-SENTRY-RELEASE-TAG] Release tag on every runtime** — Every SDK initialization sets the release to the deployed immutable version (release tag or git SHA), injected at build time for client bundles and at runtime for servers, so regressions are attributable to a deploy.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [3], project: @decision
- **[OPS-SOURCE-MAP-STRATEGY] Documented source-map strategy** — Error-tracking source maps are either uploaded from CI with a token that never reaches client bundles or the runtime and deleted after upload, or disabled with the resulting limitation (unreadable stack traces) documented.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4], [5], project: @decision
- **[OPS-ERROR-SAMPLE-RATE-DELIBERATE] Deliberate error sample rate** — The error sample rate keeps its send-every-error default or is set explicitly with a quota rationale recorded in the decision doc (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [2], [6], project: @decision
- **[OPS-TRACE-SAMPLING-EXCLUDES-PROBES] Trace sampling excludes probes** — When tracing is enabled, the trace sample rate is explicit and probe spans are dropped before sending by a filter that applies to the SDK's span mode (transaction-level filters do not apply under span streaming, verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [6], [5]
- **[OPS-EXPECTED-TRAFFIC-DROPPED] Expected traffic dropped before send** — The pre-send filter drops expected 4xx responses, probe traffic and aborted requests, and the breadcrumb filter drops health-check breadcrumbs, so issue volume reflects real failures.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], project: @decision
- **[OPS-LOG-SENTRY-CORRELATION] Log and error-event correlation** — The request id is included in every request-scoped log record and attached as a tag on server error events, so one id joins a log line and an issue.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [7], [2]
- **[OPS-ISSUE-ALERTS-OWNED] Issue alerts routed to an owner** — The error-tracking project has alert rules for new issues, regressions, event-frequency and `5xx` spikes, filtered by environment, each notifying a named owner channel; every configured alert (error tracker or uptime provider) is actionable, classified as page or notification and names the runbook section to follow; and the tracker enforces the documented PII-scrubbing allow-list. Manual verification: the maintainer confirms it through an exported alert and PII configuration or a recorded check against the tracker, because repository files prove only client wiring and policy.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [8], [9], [10], project: @decision
- **[OPS-SPIKE-PROTECTION-NOTIFIED] Spike protection with notification** — Sentry Spike Protection is enabled for the project and a notification action is added, because enabling it sends no notification by default and it does not apply during a trial.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [11]

## Sources

[1] Sentry — Nuxt guide — https://docs.sentry.io/platforms/javascript/guides/nuxt/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[2] Sentry — Options for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/configuration/options/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[3] Sentry — Releases & Health — https://docs.sentry.io/platforms/javascript/configuration/releases/ — fetched 2026-10-31 (current docs)
[4] Sentry — Source Maps for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/sourcemaps/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[5] sentry-javascript — MIGRATION.md (v10 to v11) — https://github.com/getsentry/sentry-javascript/blob/11.6.0/MIGRATION.md — fetched 2026-10-31 (tag 11.6.0; library @sentry/nuxt 11.9)
[6] Sentry — Sampling for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/sampling/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[7] Mercari Production Readiness Checklist — Request ID — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/request-id.md — fetched 2026-10-31 (repo master)
[8] Google SRE Book, Ch.6 — Monitoring Distributed Systems — https://sre.google/sre-book/monitoring-distributed-systems/ — fetched 2026-11-04 (2017)
[9] Google SRE Book, Appendix E — Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-11-04 (2017)
[10] Sentry — Alerts — https://docs.sentry.io/product/monitors-and-alerts/alerts/ — fetched 2026-10-31 (current docs)
[11] Sentry — Spike Protection — https://docs.sentry.io/pricing/quotas/spike-protection/ — fetched 2026-10-31 (current docs)
