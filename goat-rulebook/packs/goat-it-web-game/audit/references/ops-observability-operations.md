# OPS — Observability & operations

Operating the deployed Goat It web game (a server-rendered application behind a Nitro proxy, one container per environment on a VPS, production and staging): error-tracking setup and noise control, structured server logs, SLIs/SLOs and alerting (or their explicit deferral), external uptime monitoring of the liveness and readiness probes, runbooks and incident readiness, and post-deploy verification in the deploy workflows. It checks that failures are detected, attributed and actionable, not what data may be collected or how probes are designed.

The professional bar is an operation where every failure reaches a named owner with enough context to act, recovery is rehearsed and every deploy is verified before it is trusted.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** Sentry PII, data collection and scrubbing → PRIV · what may be logged, log redaction, secrets in logs, public source-map exposure → SEC · deprecated SDK options → STACK · RUM web-vitals → PERF · probe design (liveness/readiness semantics, container health checks, shutdown, immutable image tags) → PLAT · timeouts, retries, degradation matrix, capacity and load, zero-downtime deploy → REL · deploy workflow hardening and credentials → CICD. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Error tracking](#1-error-tracking)
- [2. Runbooks and incidents](#2-runbooks-and-incidents)
- [3. Structured logs](#3-structured-logs)
- [4. SLIs, SLOs and alerting](#4-slis-slos-and-alerting)
- [Sources](#sources)

## 1. Error tracking

- **[OPS-CLIENT-LABEL-MATCHES-DEPLOY] Client label matches the deploy target** — Each deploy workflow builds its image with a site environment equal to its own target, because the client label is resolved at build time and the server label at runtime; an image is never promoted to another environment without a rebuild.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `.github/workflows/deploy-*.yml` · Src: [2], project: docs/operations.md
- **[OPS-CLIENT-NOISE-FILTERS] Client noise filters** — Shared client noise filters cover aborted requests, ResizeObserver loop warnings and browser-extension script URLs, and the SDK's default event-filters integration that applies them stays enabled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/sentry/**` · Src: [2], project: docs/security.md
- **[OPS-ONE-CAPTURE-PER-FAILURE] One capture per failure** — Server failures are captured only by the SDK's server error hook, with no second capture path and no error-tracking call from the error-logging plugin, and the client reporting boundary reports only client-only unexpected errors, never network errors, errors carrying an HTTP status or aborted and timed-out requests (verified: @sentry/nuxt 11.9).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/plugins/error-logging/**`, `app/utils/core/sentry/**`, `sentry.*.config.ts` · Src: [2], project: docs/security.md

## 2. Runbooks and incidents

- **[OPS-RESTART-RATE-LIMITER-RUNBOOK] Restart and rate-limiter recovery runbook** — The decision doc documents a safe container restart that honors the stop grace period and how to clear the in-process rate-limiter state when legitimate players are throttled.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [1], project: docs/security.md

## 3. Structured logs

- **[OPS-CONSOLE-ERROR-ONLY] Only console.error is allowed** — In application, server and shared code, `console` calls are forbidden except `console.error` in TypeScript and JavaScript modules, the single-file component rule forbids console usage, and overrides disable the rule only for scripts and acceptance-test step definitions and hooks.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `configs/eslint/**`, `oxlint.config.jsonc` · Src: [3], project: AGENTS.md

## 4. SLIs, SLOs and alerting

- **[OPS-SYNTHETIC-PRIMARY-INTERACTION] The synthetic check completes a primary interaction** — The scripted external check loads the home page and completes one primary interaction.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [4], [5]

## Sources

[1] Mercari Production Readiness Checklist — Pre-production Checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[2] Sentry — Options for Nuxt — https://docs.sentry.io/platforms/javascript/guides/nuxt/configuration/options/ — fetched 2026-10-31 (docs for SDK v11; library @sentry/nuxt 11.9)
[3] OpenTelemetry — Logs concept — https://opentelemetry.io/docs/concepts/signals/logs/ — fetched 2026-10-31 (current docs)
[4] Ch.5 — Alerting on SLOs (Google SRE Workbook) — https://sre.google/workbook/alerting-on-slos/ — fetched 2026-10-31 (2018)
[5] Ch.6 — Monitoring Distributed Systems (Google SRE Book) — https://sre.google/sre-book/monitoring-distributed-systems/ — fetched 2026-10-31 (2017)
