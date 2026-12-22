# REL — sentry module

## Graceful degradation

- **[REL-NON-CRITICAL-DEPENDENCY-ISOLATION] Error-reporting failure never fails a request** — A failure of the error-reporting transport never fails a request, a server render or a client action, because error reporting never throws into the request path; logger failures belong to the operations category.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision

## Sources

[1] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-10-31 (repo master)
