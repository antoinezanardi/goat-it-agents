# REL — Reliability & resilience

How the web game behaves when a hop is slow, failing, cancelled or overloaded: timeouts and the end-to-end budget from the browser through the Nitro proxy to the Goat It API, method-aware retries and backoff, cooperative cancellation and the latest-wins async lanes, graceful degradation (a failure is never rendered as empty data or success), bounded collections and caps at every boundary, upstream contract compatibility with the shared schemas package, and capacity under load.

The professional bar is a bounded, observable request path: every hop has a documented timeout inside a written end-to-end budget, only one layer retries idempotent calls, superseded work is silent, failures never masquerade as success, every boundary is capped, upstream drift is detected rather than absorbed, and overload sheds load instead of crashing. Platinum aims (section 8) add automated drills, retry budgets and repeatable load baselines beyond conformance; they never count toward the conformance grade.

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`).

**Not in this category:** game-specific races and invariants, seen-question dedup, persisted-state evolution → LOGIC · error UX and copy → UX · abuse, rate-limit keying, body-size guard, upstream response size cap → SEC · memory leaks and heap analysis → PERF · probe design, graceful shutdown, scale-out state → PLAT · monitors, alerts, runbooks, logging schema → OPS · dependency pinning hygiene → SUP. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Timeouts & end-to-end budget](#1-timeouts--end-to-end-budget)
- [2. Retries & backoff](#2-retries--backoff)
- [3. Cancellation & latest-wins](#3-cancellation--latest-wins)
- [4. Graceful degradation](#4-graceful-degradation)
- [5. Limits at boundaries](#5-limits-at-boundaries)
- [6. Upstream contract compatibility](#6-upstream-contract-compatibility)
- [7. Capacity & load](#7-capacity--load)
- [8. Platinum aims](#8-platinum-aims)
- [Sources](#sources)

## 1. Timeouts & end-to-end budget

- **[REL-HOP-TIMEOUT-INVENTORY] Every network hop has a named timeout** — Every network hop (browser to proxy, proxy to upstream, readiness probe) has a named timeout constant with a documented value, no hop relies on a library default, and a change adding a hop adds its constant.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `shared/constants/goat-it-api.constants.ts`, `server/utils/goat-it-api/goat-it-api.constants.ts`, `server/utils/goat-it-api/helpers/goat-it-api-readiness/**` · Src: [1], [9], project: docs/security.md
- **[REL-CLIENT-LANE-TIMEOUT] Client lanes pass an explicit timeout** — Every async lane that wraps a network call passes an explicit timeout taken from the shared client options, and repositories never set their own timeout.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/stores/**`, `app/composables/**` · Src: [1], project: docs/architecture.md §4.4
- **[REL-ASYNC-DATA-EXPLICIT-TIMEOUT] Data-fetching composables set a timeout** — Every network fetch made through the Nuxt data-fetching composables passes an explicit timeout, because the option defaults to no timeout and its expiry aborts the handler signal (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**/*.vue`, `app/composables/**` · Src: [9], [10]
- **[REL-UPSTREAM-TIMEOUT-SIGNAL] Upstream timeout is carried by the signal** — Every proxy-to-upstream call applies its timeout through the request signal composed with the disconnect signal, and no call combines the fetch client's timeout option with a signal, because the client ignores the timeout when a signal is present (verified: ofetch 1.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**`, `server/api/goat-it-api/**` · Src: [13], project: docs/security.md
- **[REL-END-TO-END-BUDGET-ARITHMETIC] End-to-end budget arithmetic is written down** — The client timeout exceeds the proxy worst case (one upstream signal created per inbound request and shared by every attempt and retry delay) plus proxy overhead, and the documented arithmetic matches the configured values.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `docs/security.md`, `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [1], [3], project: docs/security.md
- **[REL-SSR-FETCHES-BOUNDED] SSR fetches are bounded by the client budget** — Data fetched during server-side rendering runs under a timeout no longer than the client budget, so a slow upstream cannot hold a rendered document beyond that budget, because Nuxt waits for server-side data handlers before rendering (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/pages/**/*.vue`, `app/stores/**` · Src: [9], [3]
- **[REL-TIMEOUT-RUNTIME-BEHAVIOUR] Upstream delay ends in a bounded error** — With the upstream delayed beyond the proxy timeout, a proxy call answers the documented upstream-timeout error within the documented tolerance of that timeout and the client lane ends in error before the client budget, with no endless pending state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], project: docs/security.md

## 2. Retries & backoff

- **[REL-IDEMPOTENT-ONLY-RETRIES] Only idempotent calls retry** — Only idempotent-method upstream calls (GET and HEAD) retry, and every other method resolves to zero retries, because a custom retry value makes the fetch client retry every method (verified: ofetch 1.5).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [2], [13], project: docs/security.md
- **[REL-RETRY-POLICY-REAL-METHOD] Retry policy follows the method actually sent** — Every proxy handler derives the retry policy and the upstream call from the same method value, so the policy cannot diverge from the method sent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/api/goat-it-api/**` · Src: [2], project: docs/security.md
- **[REL-NO-RETRY-AMPLIFICATION] Only one layer retries a hop** — Browser calls to the proxy disable client-side retries, because the fetch client retries GET once by default and stacks with the proxy retries (verified: ofetch 1.5); otherwise the stacked attempt count per user action is a documented decision.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/repositories/goat-it-api/**`, `app/stores/**` · Src: [1], [3], [13]
- **[REL-BACKOFF-WITH-JITTER] Retry delays back off** — Retry delays are non-zero and grow between attempts with randomized jitter, or a fixed delay is a documented choice bounded by the retry count, because the fetch client's default retry delay is zero (verified: ofetch 1.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/goat-it-api.constants.ts` · Src: [1], [3], [13]
- **[REL-RETRY-PREDICATE-TRANSIENT-ONLY] Retries fire only on transient failures** — Retries fire only on network errors and transient statuses, other client errors and schema contract failures are terminal, and an upstream rate-limit answer is never retried before its Retry-After delay, because the fetch client's default retry statuses include conflict and rate-limit answers (verified: ofetch 1.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [1], [4], [13]
- **[REL-NO-RETRY-AFTER-ABORT] Aborted calls are not retried** — Calls aborted by a client disconnect, a superseding request or a timeout settle immediately, and no retry starts a new attempt on an already-aborted signal.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**`, `app/composables/core/useAsyncAction/**` · Src: [3], [4]

## 3. Cancellation & latest-wins

- **[REL-DISCONNECT-ABORTS-UPSTREAM] Client disconnect aborts the upstream call** — The upstream signal aborts when the inbound response closes before it was fully sent, freeing the upstream call, and a request whose response was already sent is never aborted.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-fetch-options/**` · Src: [3], project: docs/security.md
- **[REL-SIGNAL-FORWARDED-END-TO-END] The abort signal is forwarded end to end** — Every repository method forwards the request signal unchanged to the fetch, and every store or composable action forwards the signal it receives from its async lane, so no network call inside a lane drops the signal.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/repositories/goat-it-api/**`, `app/stores/**` · Src: [3], project: docs/architecture.md §4.4
- **[REL-LATEST-WINS-LANE] Overlapping executions go through one latest-wins lane** — Overlapping executions of one operation go through a single shared latest-wins mechanism that aborts the previous request and clears its timer before starting the next, and no hand-rolled request id or abort-controller bookkeeping exists outside it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/core/useAsyncAction/**`, `app/stores/**`, `app/composables/domain/**` · Src: [3], project: docs/architecture.md §4.2
- **[REL-SEPARATE-LANES-INDEPENDENT-OPS] Independent operations use separate lanes** — Operations that may legitimately run concurrently (for example a random batch and a lookup by identifiers) use distinct lane instances, so one never cancels the other.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**` · Src: project: docs/architecture.md §4.3
- **[REL-SUPERSEDED-SILENT-NOOP] A superseded result is a silent no-op** — A superseded result writes no fetch status and no state and calls no error handler, and callers narrow on the superseded flag before surfacing an error, so a cancellation never produces a toast or an error log.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/**`, `app/stores/**`, `shared/types/async-result.types.ts` · Src: [3], project: docs/architecture.md §4.3
- **[REL-TIMEOUT-DISTINCT-FROM-SUPERSEDE] A timeout is an error and a supersede is not** — A lane timeout resolves as a failure (error status, error handler called), distinct from a supersede abort, and no code treats the two reasons as the same outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/core/useAsyncAction/**` · Src: [1], project: docs/architecture.md §4.2
- **[REL-ASYNC-DATA-HONOURS-SIGNAL] Data-fetching handlers honour the signal** — Every Nuxt data-fetching handler forwards the signal it receives to its fetch or its own work, so cancel-dedupe, clearing and timeout abort the request, and a re-triggerable keyed fetch chooses its dedupe mode deliberately and never treats retained data as fresh after it is re-enabled (verified: nuxt 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**/*.vue` · Src: [9]
- **[REL-CANCELLATION-RUNTIME-BEHAVIOUR] Rapid re-triggering cancels the previous request** — Rapidly re-triggering an action (changing settings, restarting a game, navigating away) shows the previous proxy request as cancelled in the browser network log, and only the latest response reaches the UI.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [9]

## 4. Graceful degradation

- **[REL-FAILURE-NEVER-EMPTY-OR-SUCCESS] A failure is never rendered as empty data or success** — Stores apply only successful results, a failed or unparsable response leaves existing state untouched and the lane in error, and no repository, store or handler converts a failure into an empty collection, a default object or a success status.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/repositories/goat-it-api/**`, `app/stores/**`, `server/api/goat-it-api/**` · Src: [5], [12], project: docs/architecture.md §4.3
- **[REL-PROXY-FAILURE-STATUSES] Upstream failures map to the error contract** — Upstream failures (upstream 5xx, authentication refusal, redirect, network failure, contract drift, timeout) map to the documented error contract, each with its documented error code, and the proxy never answers 200 with an empty or partial body after an upstream failure.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-error/**` · Src: [5], project: docs/security.md
- **[REL-RETRY-AFTER-PROPAGATION] Retry-After reaches the client** — An upstream rate-limit answer keeps its status and forwards its Retry-After value in the documented error contract, and every 429 or 503 the proxy emits itself carries a Retry-After header, so clients back off instead of retrying immediately.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-error/**`, `server/middleware/02-api-rate-limit.middleware.ts` · Src: [3], project: docs/security.md
- **[REL-DEGRADATION-MATRIX-DOCUMENTED] The degradation matrix is documented** — The project docs map each dependency failure (upstream 5xx, timeout, contract drift, rate limit, client offline) to its HTTP status and error code; the expected system behaviour and detection for the same failures belong to the operations category.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md`, `docs/security.md` · Src: [5], [8], project: docs/operations.md
- **[REL-PARTIAL-BATCH-POLICY-EXPLICIT] The partial-batch policy is explicit** — When an upstream batch contains an item that fails validation, the documented policy applies (whole-batch rejection, or dropping invalid items with a warning log), and items are never silently truncated.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-validation/**` · Src: [5], project: docs/security.md
- **[REL-PERSISTENT-FAILURE-COOLDOWN] Persistent upstream failure trips a cooldown** — Repeated upstream failures trip a bounded cooldown (circuit breaker or short negative cache) instead of producing one upstream call per user retry, or the absence is a documented decision that names the rate limiter as the bound.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**` · Src: [1], [3], project: docs/operations.md
- **[REL-NON-CRITICAL-DEPENDENCY-ISOLATION] Error-reporting failure never fails a request** — A failure of the error-reporting transport never fails a request, a server render or a client action, because error reporting never throws into the request path; logger failures belong to the operations category.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/logging/**`, `server/plugins/error-logging/**` · Src: [5], project: docs/operations.md
- **[REL-UPSTREAM-OUTAGE-DRILL] The app survives an upstream outage** — With the upstream stopped or failing, the home and game pages still render successfully and show an error state, proxy calls answer the documented upstream-error contract, and the web process stays live on its liveness endpoint.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], project: docs/operations.md
- **[REL-KILL-SWITCH] Upstream-dependent features have a kill switch** — Upstream-dependent features can be disabled through a runtime configuration variable without a rebuild and the variable is documented in the environment example file, or the absence of a kill switch is a recorded decision.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `envs/.env.example`, `server/utils/runtime-config/**` · Src: [3], [8]

## 5. Limits at boundaries

- **[REL-PROXY-CLAMPS-PAGE-SIZE] The proxy clamps the page size** — Every proxy route that forwards a page-size limit clamps it to a named maximum, so a client cannot request an unbounded upstream page.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/api/goat-it-api/**`, `server/utils/goat-it-api/helpers/goat-it-api-find-query-limit/**` · Src: [3], [14]
- **[REL-CAPS-ALIGNED-WITH-UPSTREAM-SCHEMA] Proxy caps fit the upstream schema** — Each proxy page-size cap is at most the maximum the matching query schema of the shared schemas package accepts, so a clamped request never fails upstream validation.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/constants/goat-it-api.constants.ts` · Src: [14]
- **[REL-BOUNDED-REQUEST-ARRAYS] Request arrays are bounded** — Every array a proxy route accepts (for example identifier lists and exclusion lists) is bounded by a maximum in its validation schema before any upstream call, and a request over the bound fails with the documented invalid-request error.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/api/goat-it-api/**`, `server/utils/goat-it-api/helpers/goat-it-api-validation/**` · Src: [3], [14], project: docs/security.md
- **[REL-EXCLUSION-LIST-FITS-BODY-GUARD] The exclusion list fits the body guard** — The client caps the exclusion list it sends with a named maximum, so the worst-case payload stays under the request body guard and within the upstream array maximum, and a long session never exceeds the body limit.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionFeed/**` · Src: [6], project: docs/security.md
- **[REL-SESSION-COLLECTIONS-CAPPED] Session-growing collections are capped** — Every client collection that grows during a session (for example a question buffer, an answer history or an identifier list) has a named maximum enforced on insert, so a long session cannot grow requests or state without bound.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/**`, `app/composables/domain/**` · Src: [3], [6]
- **[REL-RESPONSE-ARRAYS-BOUNDED] Response arrays are bounded** — Shared domain schemas used by repositories bound every array, top-level and nested, with a named maximum (nested ones reuse constants of the shared schemas package), so an oversized proxy response fails validation instead of flooding the UI.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**` · Src: [14]

## 6. Upstream contract compatibility

- **[REL-ADDITIVE-DRIFT-TOLERATED] Additive drift is tolerated and other drift is rejected** — Upstream responses go through one validation helper: when every issue is an unrecognized key, the keys are stripped from a clone and the payload is re-parsed with a schema-drift warning, and any other issue becomes the documented upstream error.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `server/utils/goat-it-api/helpers/goat-it-api-validation/**`, `server/api/goat-it-api/**` · Src: [14], project: docs/security.md
- **[REL-UNKNOWN-KEY-POLICY-DELIBERATE] The unknown-key policy is deliberate per boundary** — Each schema boundary chooses its unknown-key policy on purpose (strip, reject or pass through, with an extension keeping the base policy), and domain schemas extending strict upstream DTOs accept exactly the keys the proxy mappers emit (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**` · Src: [14]
- **[REL-NO-SILENT-FALLBACKS-TRANSPORTED-DATA] Transported data has no silent fallbacks** — Schemas that parse upstream DTOs or proxy responses never use a silent fallback, which returns a default instead of failing and hides contract drift; fallbacks are reserved for persisted client preferences (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/schemas/**`, `server/utils/goat-it-api/**` · Src: [14]
- **[REL-DRIFT-OBSERVABLE] Contract drift is observable** — Every tolerated drift logs the stripped paths at warning level and every rejected drift logs the failing issue paths before answering `502`, so an upstream contract change is visible before users report it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/**` · Src: [5], project: docs/operations.md
- **[REL-NEW-ENUM-VALUES-HANDLED] New upstream enum values are handled** — The behaviour when the upstream adds an enum value (for example a question category, a difficulty or a locale) is decided and documented (whole-batch `502` or a mapped fallback), and a unit spec of the validation path covers it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/**`, `shared/schemas/**` · Src: [5], [14], project: docs/operations.md
- **[REL-SCHEMA-PACKAGE-PINNED] The schemas package is pinned** — The manifest pins the shared schemas package to an exact version or a range that admits a single version and the lockfile resolves it, so contract changes arrive only through a reviewed upgrade backed by a documented procedure.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `package.json`, `pnpm-lock.yaml` · Src: [7], [14]

## 7. Capacity & load

- **[REL-RATE-LIMIT-SIZED-FOR-PLAY] The rate limit covers legitimate play** — The per-client request budget covers the heaviest legitimate flow documented in the decision doc (including prefetch, client retries and several players behind one NAT address) with documented headroom.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/security.md`, `server/middleware/02-api-rate-limit.middleware.ts` · Src: [6], project: docs/security.md
- **[REL-LOAD-TEST-BREAKING-POINT] Load has been tested to the breaking point** — Server-rendered pages and the proxy routes have been load-tested to their breaking point on the production host size, and the sustainable request rate, p95 latency and failure mode are recorded.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [3], [6]
- **[REL-OVERLOAD-SHEDS-LOAD] Overload sheds load** — At the documented overload factor over expected peak traffic the app answers 429 or 503 and recovers when load drops, without a crash or restart loop.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [3], [5], project: docs/operations.md
- **[REL-SOAK-STABILITY] Latency and errors stay flat under soak** — A session of at least the documented soak duration at steady load keeps latency and error rate flat, with no unbounded growth of prefetch buffers or history.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [6], project: docs/operations.md
- **[REL-UPSTREAM-QUOTA-HEADROOM] Upstream quota has headroom** — Peak proxy request rate times upstream attempts per request times instance count stays below the Goat It API quota or rate limit, and the figure is written down.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [6], [8]

## 8. Platinum aims

- **[REL-AIM-RETRY-BUDGET] Retries are capped by a shared retry budget** — Beyond the per-request retry count, the proxy limits retries across requests with a shared budget, so a persistent upstream failure cannot multiply load by the per-request attempt count.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `server/utils/goat-it-api/**` · Src: [1], [3]
- **[REL-AIM-LOAD-BASELINE-REPEATABLE] Capacity baseline is compared after changes** — The sustainable request rate recorded by the load test is re-measured after changes to the request path and compared with the recorded baseline, so capacity regressions are detected.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [3], [6]

## Sources

[1] AWS Builders' Library — Timeouts, retries, and backoff with jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — fetched 2026-10-31 (published 2019-12-05)
[2] AWS Builders' Library — Making retries safe with idempotent APIs — https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — fetched 2026-10-31 (online article)
[3] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
[4] Mercari Production Readiness Checklist — Smart retries — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/smart-retries.md — fetched 2026-10-31 (repo master)
[5] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-10-31 (repo master)
[6] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-10-31 (repo master)
[7] Mercari Production Readiness Checklist — Pre-production checklist — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md — fetched 2026-10-31 (repo master)
[8] Google SRE Book, Appendix E — Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (2017)
[9] Nuxt 4.x — useAsyncData API — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[10] Nuxt 4.x — useFetch API — https://nuxt.com/docs/4.x/api/composables/use-fetch — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[12] Nuxt 4.x — Error Handling — https://nuxt.com/docs/4.x/getting-started/error-handling — fetched 2026-10-31 (nuxt 4.6)
[13] ofetch v1 — README (retry, retryDelay, timeout defaults) — https://github.com/unjs/ofetch/blob/v1/README.md — fetched 2026-10-31 (library ofetch 1.5)
[14] Zod — Defining schemas (objects, `.extend()`, `.catch()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (docs v4.6, library zod 4.6)
