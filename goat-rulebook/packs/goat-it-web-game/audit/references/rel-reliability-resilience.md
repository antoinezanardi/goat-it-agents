# REL — Reliability & resilience

How the web game behaves when a hop is slow, failing, cancelled or overloaded: timeouts and the end-to-end budget from the browser through the Nitro proxy to the Goat It API, method-aware retries and backoff, cooperative cancellation and the latest-wins async lanes, graceful degradation (a failure is never rendered as empty data or success), bounded collections and caps at every boundary, upstream contract compatibility with the shared schemas package, and capacity under load.

The professional bar is a bounded, observable request path: every hop has a documented timeout inside a written end-to-end budget, only one layer retries idempotent calls, superseded work is silent, failures never masquerade as success, every boundary is capped, upstream drift is detected rather than absorbed, and overload sheds load instead of crashing.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** game-specific races and invariants, seen-question dedup, persisted-state evolution → LOGIC · error UX and copy → UX · abuse, rate-limit keying, body-size guard, upstream response size cap → SEC · memory leaks and heap analysis → PERF · probe design, graceful shutdown, scale-out state → PLAT · monitors, alerts, runbooks, logging schema → OPS · dependency pinning hygiene → SUP. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Timeouts & end-to-end budget](#1-timeouts--end-to-end-budget)
- [2. Retries & backoff](#2-retries--backoff)
- [3. Cancellation & latest-wins](#3-cancellation--latest-wins)
- [4. Graceful degradation](#4-graceful-degradation)
- [5. Limits at boundaries](#5-limits-at-boundaries)
- [6. Upstream contract compatibility](#6-upstream-contract-compatibility)
- [Sources](#sources)

## 1. Timeouts & end-to-end budget

- **[REL-CLIENT-LANE-TIMEOUT] Client lanes pass an explicit timeout** — Every async lane that wraps a network call passes an explicit timeout taken from the shared client options, and repositories never set their own timeout.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/stores/**`, `app/composables/**` · Src: [1], project: docs/architecture.md §4.4
- **[REL-UPSTREAM-TIMEOUT-SIGNAL] Upstream timeout is carried by the signal** — Every proxy-to-upstream call applies its timeout through the request signal composed with the disconnect signal, and no call combines the fetch client's timeout option with a signal, because the client ignores the timeout when a signal is present (verified: ofetch 1.5.1).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**`, `server/api/goat-it-api/**` · Src: [7], [9], project: docs/security.md
- **[REL-END-TO-END-BUDGET-ARITHMETIC] End-to-end budget arithmetic is written down** — The client timeout exceeds the proxy worst case (one upstream signal created per inbound request and shared by every attempt and retry delay) plus proxy overhead, and the documented arithmetic matches the configured values.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/security.md`, `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [1], [3], project: docs/security.md
- **[REL-TIMEOUT-RUNTIME-BEHAVIOUR] Upstream delay ends in a bounded error** — With the upstream delayed beyond the proxy timeout, a proxy call answers the documented upstream-timeout error within the documented tolerance of that timeout and the client lane ends in error before the client budget, with no endless pending state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], project: docs/security.md

## 2. Retries & backoff

- **[REL-RETRY-POLICY-REAL-METHOD] Retry policy follows the method actually sent** — Every proxy handler derives the retry policy and the upstream call from the same method value, so the policy cannot diverge from the method sent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/api/goat-it-api/**` · Src: [2], project: docs/security.md

## 3. Cancellation & latest-wins

- **[REL-LATEST-WINS-LANE] Overlapping executions go through one latest-wins lane** — Overlapping executions of one operation go through a single shared latest-wins mechanism that aborts the previous request and clears its timer before starting the next, and no hand-rolled request id or abort-controller bookkeeping exists outside it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/core/useAsyncAction/**`, `app/stores/**`, `app/composables/domain/**` · Src: [3], project: docs/architecture.md §4.2
- **[REL-TIMEOUT-DISTINCT-FROM-SUPERSEDE] A timeout is an error and a supersede is not** — A lane timeout resolves as a failure (error status, error handler called), distinct from a supersede abort, and no code treats the two reasons as the same outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/core/useAsyncAction/**` · Src: [1], project: docs/architecture.md §4.2
- **[REL-DISCONNECT-ABORTS-UPSTREAM] Client disconnect aborts the upstream call** — The upstream signal aborts when the inbound response closes before it was fully sent, freeing the upstream call, and a request whose response was already sent is never aborted.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [3], project: docs/security.md
- **[REL-SIGNAL-FORWARDED-END-TO-END] The abort signal is forwarded end to end** — Every data-access method forwards the request signal unchanged to the network call, and every caller forwards the signal it receives from its async lane, so no network call inside a lane drops the signal.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/repositories/goat-it-api/**`, `app/stores/**` · Src: [3], project: docs/architecture.md §4.4
- **[REL-SEPARATE-LANES-INDEPENDENT-OPS] Independent operations use separate lanes** — Operations that may legitimately run concurrently (for example a batch load and a lookup by identifiers) use distinct lane instances, so one never cancels the other.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**` · Src: project: docs/architecture.md §4.3
- **[REL-SUPERSEDED-SILENT-NOOP] A superseded result is a silent no-op** — A superseded result writes no fetch status, state or error, sets no fetch-error, exhaustion or no-matching-filters flag and calls no error handler, and every consumer returns before any flag write, state write or toast, so a cancellation never produces a toast or an error log.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/**`, `app/stores/**`, `shared/types/async-result.types.ts`, `app/composables/domain/**`, `app/App.vue` · Src: [3], project: docs/architecture.md §4.3
- **[REL-CANCELLATION-RUNTIME-BEHAVIOUR] Rapid re-triggering cancels the previous request** — Rapidly re-triggering an action (changing settings, restarting a flow, navigating away) shows the previous request as cancelled in the browser network log, and only the latest response reaches the UI.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [10]

## 4. Graceful degradation

- **[REL-PROXY-FAILURE-STATUSES] Upstream failures map to the error contract** — Upstream failures (upstream 5xx, authentication refusal, redirect, network failure, contract drift, timeout) map to the documented error contract, each with its documented error code, and the proxy never answers 200 with an empty or partial body after an upstream failure.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-error/**` · Src: [4], project: docs/security.md
- **[REL-PARTIAL-BATCH-POLICY-EXPLICIT] The partial-batch policy is explicit** — When an upstream batch contains an item that fails validation, the documented policy applies (whole-batch rejection, or dropping invalid items with a warning log), and items are never silently truncated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-validation/**` · Src: [4], project: docs/security.md
- **[REL-DEGRADATION-MATRIX-FAILURE-MODES] The degradation matrix covers the named failures** — The project docs map upstream 5xx, timeout, contract drift, rate limit and client offline each to its HTTP status and error code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `docs/security.md` · Src: [4], [11], project: docs/operations.md

## 5. Limits at boundaries

- **[REL-EXCLUSION-LIST-FITS-BODY-GUARD] The exclusion list fits the body guard** — The client caps the exclusion list it sends with a named maximum, so the worst-case payload stays under the request body guard and within the upstream array maximum, and a long session never exceeds the body limit.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionFeed/**` · Src: [5], project: docs/security.md
- **[REL-RESPONSE-ARRAY-CONSTANTS-SHARED-PACKAGE] Nested response bounds come from the shared schemas package** — Shared domain schemas used by repositories reuse the constants of the shared schemas package for nested array maxima.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**` · Src: [8]

## 6. Upstream contract compatibility

- **[REL-ADDITIVE-DRIFT-TOLERATED] Additive drift is tolerated and other drift is rejected** — Upstream responses go through one validation helper: when every issue is an unrecognized key, the keys are stripped from a clone and the payload is re-parsed with a schema-drift warning, and any other issue becomes the documented upstream error.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-validation/**`, `server/api/goat-it-api/**` · Src: [8], project: docs/security.md
- **[REL-DRIFT-OBSERVABLE] Contract drift is observable** — Every tolerated drift logs the stripped paths at warning level and every rejected drift logs the failing issue paths before answering `502`, so an upstream contract change is visible before users report it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/**` · Src: [4], project: docs/operations.md
- **[REL-NEW-ENUM-VALUES-HANDLED] New upstream enum values are handled** — The behaviour when the upstream adds an enum value (for example a question category, a difficulty or a locale) is decided and documented (whole-batch `502` or a mapped fallback), and a unit spec of the validation path covers it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**`, `shared/schemas/**` · Src: [4], [8], project: docs/operations.md
- **[REL-SCHEMA-PACKAGE-PINNED] The schemas package is pinned** — The manifest pins the shared schemas package to an exact version or a range that admits a single version and the lockfile resolves it, so contract changes arrive only through a reviewed upgrade backed by a documented procedure.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `pnpm-lock.yaml` · Src: [6], [8]

## Sources

[1] AWS Builders' Library — Timeouts, retries, and backoff with jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — fetched 2026-10-31 (published 2019-12-05)
[2] AWS Builders' Library — Making retries safe with idempotent APIs — https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — fetched 2026-10-31 (online article)
[3] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
[4] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-10-31 (repo master)
[5] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-10-31 (repo master)
[6] Mercari Production Readiness Checklist — Pre-production checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[7] ofetch v1 — README (retry, retryDelay, timeout defaults) — https://github.com/unjs/ofetch/blob/v1/README.md — fetched 2026-10-31 (library ofetch 1.5.1)
[8] Zod — Defining schemas (objects, `.extend()`, `.catch()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (docs v4.6, library zod 4.6)
[9] ofetch 1.5.1 source — request timeout guard — https://github.com/unjs/ofetch/blob/1a4ce48ea02c6ddbe6abd1f39aea2dfc0631f487/src/fetch.ts#L179-L191 — fetched 2026-12-22 (library ofetch 1.5.1; source/dist verified)
[10] Nuxt 4.x — useAsyncData API — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[11] Google SRE Book, Appendix E — Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (2017)
