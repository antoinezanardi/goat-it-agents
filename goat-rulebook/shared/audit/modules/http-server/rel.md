# REL — http-server module

## Graceful shutdown & lifecycle

- **[REL-SIGNALS-HANDLED-PLATFORM] Signals are handled by the platform** — Process termination signals are handled only by the platform or framework stop sequence, and application code registers no custom signal handler.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], project: @decision

## Timeouts & end-to-end budget

- **[REL-HOP-TIMEOUT-INVENTORY] Every network hop has a named timeout** — Every network hop (inbound request, client to server, database socket operation, outbound HTTP call, readiness probe) enforces an explicitly configured, named timeout matching its documented value, no hop relies on a library default, and a change adding a hop adds its timeout.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [3], [17], [18], project: @decision

## Retries & backoff

- **[REL-IDEMPOTENT-ONLY-RETRIES] Only idempotent calls retry** — Only idempotent operations retry (for HTTP, GET and HEAD) and every other method resolves to zero retries, including through client-library retry settings; no retry path re-issues a non-idempotent write, and a failed write surfaces once with its mapped status.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [4], [5], [18], project: @decision
- **[REL-NO-RETRY-AMPLIFICATION] Only one layer retries a hop** — Each hop is retried by at most one documented layer: no other layer (client-library defaults, application loops or timers) re-executes a failed operation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [6], [5], [18], project: @decision
- **[REL-BACKOFF-WITH-JITTER] Retry delays are bounded and back off** — Retry count and delays follow documented bounds; delays are non-zero and grow between attempts with randomized jitter, or a fixed delay is a documented choice bounded by the retry count.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [6], [5], project: @decision
- **[REL-RETRY-PREDICATE-TRANSIENT-ONLY] Retries fire only on transient failures** — Retries fire only on network errors and transient statuses, other client errors and schema contract failures are terminal, and a rate-limit answer is never retried before its Retry-After delay, including under client-library default retry statuses.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [7], [5]
- **[REL-NO-RETRY-AFTER-ABORT] Aborted calls are not retried** — Calls aborted by a client disconnect, a superseding request or a timeout settle immediately, and no retry starts a new attempt on an already-aborted signal.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [7]
- **[REL-AIM-RETRY-BUDGET] Retries are capped by a shared retry budget** — Beyond the per-request retry count, the service limits retries across requests with a shared budget, so a persistent dependency failure cannot multiply load by the per-request attempt count.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [2], [6]

## Graceful degradation

- **[REL-FAILURE-NEVER-EMPTY-OR-SUCCESS] A failure is never rendered as empty data or success** — Only successful results are applied: a failed or unparsable response leaves existing state untouched and is reported as an error, and no layer converts a failure into an empty collection, a default object or a success status.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [8], [9], project: @decision
- **[REL-RETRY-AFTER-PROPAGATION] Retry-After reaches the client** — A throttled request answers 429 with the shared error envelope and the documented rate-limited error code, never a 500, an empty body or a silent drop; a dependency rate-limit answer keeps its status and forwards its Retry-After value, and every 429 or 503 the service emits carries a Retry-After header in seconds.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], [15], [16], [20], project: @decision
- **[REL-DEGRADATION-MATRIX-DOCUMENTED] The degradation matrix is documented** — The project docs map each dependency failure mode to the HTTP status, error code and user-visible effect the implementation produces; the expected system behaviour and detection for the same failures belong to the operations category.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8], [10], project: @decision
- **[REL-PERSISTENT-FAILURE-COOLDOWN] Persistent dependency failure trips a cooldown** — Repeated dependency failures trip a bounded cooldown (circuit breaker or short negative cache) instead of producing one dependency call per client retry, or the absence is a documented decision that names the rate limiter as the bound.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [2], [6], project: @decision
- **[REL-KILL-SWITCH] Dependency-backed features have a kill switch** — Features that depend on an external service can be disabled through a runtime configuration variable without a rebuild and the variable is documented in the environment example file, or the absence of a kill switch is a recorded decision.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], [10], project: @decision
- **[REL-UPSTREAM-OUTAGE-DRILL] The service survives a dependency outage** — With a critical dependency stopped or failing, liveness keeps answering `200`, readiness answers `503` with the sanitized body, calls needing the dependency answer the documented sanitized error contract, served pages still render with an error state and the process stays alive until the dependency returns.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [8], project: @decision
- **[REL-HEALTH-STATUS-CONTRACT-EXPLICIT] Health status contract is explicit** — Health endpoint responses match the documented status contract for healthy and unhealthy states, verified by acceptance coverage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [11], project: @decision

## Limits at boundaries

- **[REL-LIST-PAGE-SIZES-BOUNDED] List page sizes have an enforced named maximum** — Every list endpoint and every route forwarding a page size applies a named maximum server-side rather than by client cooperation, so no client obtains an unbounded page.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [12], [13], [6], [14], [19], project: @decision

## Capacity & load

- **[REL-RATE-LIMIT-SIZED-FOR-USE] The rate limit covers legitimate use** — The per-client request budget covers the heaviest legitimate flow documented in the decision doc (including prefetch, client retries and several users behind one NAT address) with documented headroom.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [12], project: @decision
- **[REL-LOAD-TEST-BREAKING-POINT] Load has been tested to the breaking point** — The service routes and served pages have a recorded load test on the production topology and host size establishing the breaking point, sustainable requests per second, p95 latency and failure mode.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [12], [6]
- **[REL-OVERLOAD-SHEDS-LOAD] Overload sheds load** — At the documented overload factor over expected peak traffic the service answers 429 or 503 and recovers when load drops, without a crash or restart loop.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [6], [8], project: @decision
- **[REL-SOAK-STABILITY] Latency and errors stay flat under soak** — A session of at least the documented soak duration at steady load keeps latency and error rate flat, with no unbounded growth of memory, buffers or histories.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [6], [12], project: @decision
- **[REL-UPSTREAM-QUOTA-HEADROOM] Upstream quota has headroom** — Peak request rate times upstream attempts per request times instance count stays below each upstream dependency's quota, connection or rate limit, and the figure is written down.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [12], [10]
- **[REL-AIM-LOAD-BASELINE-REPEATABLE] Capacity baseline is compared after changes** — The sustainable request rate recorded by the load test is re-measured after changes to the request path and compared with the recorded baseline, so capacity regressions are detected.
  Evidence: `manual` · Diff: ✗ · Severity: low · Src: [6], [12]

## Sources

[1] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
[2] AWS Builders' Library — Timeouts, retries, and backoff with jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — fetched 2026-11-04 (published 2019-12-05)
[3] Nuxt 4.x — useAsyncData API — https://nuxt.com/docs/4.x/api/composables/use-async-data — fetched 2026-10-31 (nuxt 4.6, docs v4.6)
[4] AWS Builders' Library — Making retries safe with idempotent APIs — https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — fetched 2026-11-04 (online article)
[5] ofetch v1 — README (retry, retryDelay, timeout defaults) — https://github.com/unjs/ofetch/blob/v1/README.md — fetched 2026-10-31 (library ofetch 1.5.1)
[6] Google SRE Book, Ch. 22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (2017)
[7] Mercari Production Readiness Checklist — Smart retries — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/smart-retries.md — fetched 2026-10-31 (repo master)
[8] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-10-31 (repo master)
[9] Nuxt 4.x — Error Handling — https://nuxt.com/docs/4.x/getting-started/error-handling — fetched 2026-10-31 (nuxt 4.6)
[10] Google SRE Book, Appendix E — Launch Coordination Checklist — https://sre.google/sre-book/launch-checklist/ — fetched 2026-10-31 (2017)
[11] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[12] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-11-04 (repo master)
[13] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[14] Zod — Defining schemas (objects, `.extend()`, `.catch()`) — https://github.com/colinhacks/zod/blob/v4.6.5/packages/docs/content/api.mdx — fetched 2026-10-31 (docs v4.6, library zod 4.6)
[15] NestJS Rate Limiting — https://docs.nestjs.com/security/rate-limiting (fetched 2026-11-04; NestJS 12 docs)
[16] OWASP REST Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html (fetched 2026-11-04)
[17] Fastify — Server options — https://fastify.dev/docs/latest/Reference/Server/ — fetched 2026-11-04 (docs v5.12; library fastify 5.12.8)
[18] Mongoose — Connections — https://mongoosejs.com/docs/connections.html — fetched 2026-11-04 (current docs; library mongoose 9.11.4)
[19] Mongoose — Schemas (guide): https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[20] OWASP Denial of Service Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html — fetched 2026-10-31 (current)
