# REL — Reliability & resilience

How the API behaves when a dependency is slow, failing or overloaded: graceful shutdown on termination signals and the
platform stop grace, explicit timeout bounds and retry posture at the dependency boundary, database resilience and what
readiness reports when the database is down, failure modes and error containment (sanitized uncaught failures,
deterministic status mapping, truthful write outcomes and documented multi-operation guarantees), concurrency and races
on natural keys and concurrent modifications, and bounded resource use (page sizes, request arrays, document structure,
request size and measured capacity).

**Decision doc:** `docs/operations.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** alerting, log shipping and runbooks → OPS · rate-limiting abuse and the request-body guard → SEC · schema integrity and migrations → DATA · domain invariants → LOGIC · index design and query-performance tuning → PERF · probe design and HEALTHCHECK semantics → OPS

## Contents

- [1. Graceful shutdown & lifecycle](#1-graceful-shutdown--lifecycle)
- [2. Timeouts & retries](#2-timeouts--retries)
- [3. MongoDB resilience](#3-mongodb-resilience)
- [4. Failure modes & error containment](#4-failure-modes--error-containment)
- [5. Concurrency & races](#5-concurrency--races)
- [6. Bounded resource use](#6-bounded-resource-use)
- [Sources](#sources)

## 1. Graceful shutdown & lifecycle

- **[REL-TERMINATION-SIGNALS-SHUTDOWN-LIFECYCLE] Termination signals run the shutdown lifecycle** — Termination signals trigger the application shutdown lifecycle so open database connections close before the process exits.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/server/**`, `src/infrastructure/database/**` · Src: [7], project: docs/operations.md
- **[REL-SIGNALS-HANDLED-PLATFORM] Signals are handled by the platform** — Process termination signals are handled only by the platform stop sequence, and application code registers no custom signal handler.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/**`, `Dockerfile` · Src: [14], project: docs/operations.md
- **[REL-SHUTDOWN-ACTIVE-REQUESTS-SETTLE] In-flight requests settle on shutdown** — Once shutdown begins the server accepts no new connections, settles active in-flight requests before exit (completing them or following the documented termination contract) within the documented platform stop grace, completes the shutdown lifecycle and exits; the audit verifies the outcome of requests that were active when shutdown began.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**` · Src: [7], [14], project: docs/operations.md
- **[REL-STARTUP-CONNECTION-LIFECYCLE-OBSERVABLE] Startup and connection lifecycle is observable** — Application logs record startup completion and database connection lifecycle transitions, making listening endpoints and connection loss observable.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/server/**`, `src/infrastructure/database/providers/**` · Src: [6]
- **[REL-STOP-GRACE-DOCUMENTED] Stop grace is documented** — The operations guide records the platform default stop grace period, how a deployment changes it outside the repository and which container health directives leave it unchanged.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [14], project: docs/operations.md

## 2. Timeouts & retries

- **[REL-CONNECTION-TIMEOUTS-EXPLICIT] Connection timeouts are explicit** — Database connection bounds, retry delay and retry attempts are configured explicitly rather than inherited from driver defaults, matching the documented data-model contract.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/database/constants/**`, `src/infrastructure/database/providers/**` · Src: [9], [1], project: docs/data-model.md
- **[REL-EVERY-NETWORK-HOP-EXPLICIT-TIMEOUT] Every network hop has an explicit timeout bound** — Each inbound request, database socket operation and outbound HTTP call enforces an explicitly configured timeout matching the documented operations bounds.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: high · Look: `src/infrastructure/api/server/**`, `src/infrastructure/database/**`, `docs/operations.md` · Src: [12], [9], project: docs/operations.md
- **[REL-SINGLE-RETRY-LAYER] A single retry layer exists** — Database connection retries are the only retry layer; application code never re-executes a failed operation in a loop or on a timer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**` · Src: [1], [9]
- **[REL-OUTBOUND-CALLS-BOUNDED] Outbound calls are bounded** — Every outbound HTTP request an application path issues is bounded by an explicit timeout rather than a library default.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**` · Src: [1]
- **[REL-RETRIES-NEVER-REISSUE-WRITES] Retries never re-issue writes** — No retry path re-issues a non-idempotent write; a failed write surfaces once with its mapped status.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/application/use-cases/**` · Src: [2], [9]
- **[REL-RETRY-BACKOFF-BOUNDED] Retry backoff is bounded** — Connection retry delay, retry count and operation-level server-selection timeout follow the documented data-model bounds, bounding failures to reach or select a server.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/constants/**` · Src: [1], project: docs/data-model.md

## 3. MongoDB resilience

- **[REL-CONNECTION-LOSS-VISIBLE-LOGS] Connection loss is visible in logs** — Database connection establishment and loss are logged as distinct lifecycle events before dependent requests fail.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/providers/**` · Src: [6], project: docs/data-model.md
- **[REL-DISCONNECTED-OPERATION-BUFFERING-DELIBERATE] Disconnected-operation buffering is deliberate** — The buffering posture for operations issued while disconnected is an explicit configuration choice that matches the documented data-model contract (verified: mongoose 9.11.4).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/database/**`, `docs/operations.md` · Src: [9], [10], project: docs/data-model.md
- **[REL-DATABASE-TOPOLOGY-POSTURE-DOCUMENTED] Database topology posture is documented** — Database connection configuration matches the documented single-node deployment topology and availability assumptions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/**`, `docs/data-model.md` · Src: [9], project: docs/data-model.md
- **[REL-READINESS-REFLECTS-DATABASE-AVAILABILITY] Readiness reflects database availability** — The readiness endpoint answers 503 when the database is unavailable while the liveness endpoint keeps answering 200, distinguishing a database outage from a dead process (verified: @nestjs/terminus 12.1.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/health/**`, `src/app/controllers/**` · Src: [8], [13], project: docs/operations.md
- **[REL-HEALTH-STATUS-CONTRACT-EXPLICIT] Health status contract is explicit** — Health endpoint responses match the documented status contract for healthy and unhealthy states, verified by acceptance coverage.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/**`, `tests/acceptance/features/**` · Src: [8], project: docs/operations.md
- **[REL-DATABASE-OUTAGE-DRILL-PASSES] Database outage drill passes** — With the database unavailable, readiness answers 503 with the sanitized body, liveness answers 200, business endpoints fail with the generic 500 and the process stays alive until the database returns.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [4], project: docs/operations.md

## 4. Failure modes & error containment

- **[REL-UNCAUGHT-FAILURES-SANITIZED-PATH] Uncaught failures share one sanitized path** — Every uncaught failure follows the documented containment path: clients receive only the generic sanitized 500 body and server logs carry only the documented non-request-derived error identity.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/filters/global-exception/**` · Src: [4], project: docs/security.md
- **[REL-DOMAIN-ERRORS-MAP-DETERMINISTICALLY] Domain errors map deterministically** — Every domain error maps to exactly one documented client-actionable status, and any intentional 500 mapping is recorded and locked by tests.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: medium · Look: `src/app/filters/global-exception/**`, `src/contexts/*/domain/errors/**` · Src: [4], project: docs/architecture.md §7.4, project: AGENTS.md
- **[REL-AMBIGUOUS-WRITE-OUTCOMES-EXPLICIT] Ambiguous write outcomes surface explicitly** — Committed writes never report success when their outcome cannot be confirmed: a failed read-back surfaces an explicit failure, and the documented domain guidance records the operation as possibly applied and non-idempotent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/persistence/mongoose/repository/**` · Src: [4], project: docs/domain-logic.md
- **[REL-MULTI-OPERATION-ATOMICITY-ACCURATE] Multi-operation atomicity is stated accurately** — Multi-operation writes document their actual atomicity guarantee, with no multi-operation path claimed as atomic when only per-document atomicity holds.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [4], project: docs/architecture.md §5.5, project: docs/data-model.md
- **[REL-PERSISTENCE-FAILURES-EXPLICIT-OUTCOMES] Persistence failures map to explicit outcomes** — Unique-constraint conflicts map to the documented conflict response, and every other persistence failure surfaces as a logged 500 rather than being swallowed or reported as success.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/constants/**` · Src: [9], project: docs/domain-logic.md
- **[REL-DEPENDENCY-DEGRADATION-MATRIX-COMPLETE] Dependency degradation matrix is complete** — The operations guide maps every dependency failure mode to the HTTP status, user-visible effect and detection signal the implementation produces.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `docs/operations.md` · Src: [4], project: docs/operations.md

## 5. Concurrency & races

- **[REL-NATURAL-KEY-UNIQUENESS-RACE-SAFE] Natural-key uniqueness is race-safe** — Concurrent creations sharing a natural key cannot both succeed; the losing write receives the documented conflict response.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/application/use-cases/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/constants/**` · Src: [11], project: docs/domain-logic.md
- **[REL-CONCURRENT-PARTIAL-MODIFICATIONS-MERGE] Concurrent partial modifications merge** — Concurrent partial modifications of different fields merge rather than overwrite one another, matching the documented data-model semantics.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/helpers/**` · Src: project: docs/data-model.md
- **[REL-INVARIANT-WRITE-ATOMICITY-EXPLICIT] Invariant-critical write atomicity is explicit** — Every invariant-critical write either enforces its invariant atomically or is documented as best-effort with its tracked limitation; no non-atomic path claims atomicity.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**` · Src: [4], project: docs/architecture.md §5.5, project: docs/domain-logic.md
- **[REL-CROSS-CONTEXT-RACE-BEST-EFFORT] Cross-context race is best-effort by decision** — The documented cross-context consistency race is recorded as best-effort by decision and has test coverage asserting that outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/use-cases/archive-question-theme/**`, `docs/architecture.md` · Src: project: docs/architecture.md §5.5
- **[REL-DUPLICATE-ASSIGNMENTS-RACE-CONTAINED] Duplicate assignments are race-contained** — The duplicate-assignment invariant is enforced atomically or recorded as a documented best-effort limitation.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/question/application/use-cases/question-theme-assignment/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [11], project: docs/domain-logic.md
- **[REL-CRITICAL-RACES-MATCHING-COVERAGE] Critical races have matching coverage** — Every race the domain documentation treats as correctness-critical has test coverage asserting its documented outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**`, `src/contexts/**` · Src: project: docs/architecture.md §5.5

## 6. Bounded resource use

- **[REL-LIST-PAGE-SIZES-BOUNDED] List page sizes are bounded** — Every list endpoint enforces the documented maximum page size, or records its unlimited behavior as a known limitation with a revisit trigger.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/shared/application/dto/zod/validators/limit/**`, `docs/performance.md` · Src: [5], project: docs/performance.md
- **[REL-RANDOM-RESULT-SIZES-BOUNDED] Random result sizes are bounded** — Every random-result endpoint enforces the documented size bounds before querying.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [5], project: docs/performance.md
- **[REL-REQUEST-ARRAY-FILTERS-BOUNDED] Request array filters are bounded** — Every request array filter is bounded by the documented maximum before query execution.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/**`, `src/shared/application/dto/zod/validators/array/**` · Src: [5], project: docs/performance.md
- **[REL-DOCUMENTS-STRUCTURALLY-BOUNDED] Documents stay structurally bounded** — Persisted documents and response payloads stay within the documented structural bounds.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/domain/constants/**`, `src/shared/application/dto/zod/validators/localization/**` · Src: [5], project: docs/performance.md, project: docs/domain-logic.md
- **[REL-REQUEST-SIZE-EXPLICITLY-BOUNDED] Request size is explicitly bounded** — The API enforces an explicitly configured request-size limit matching the documented security bound rather than relying on a runtime default (verified: fastify 5.12.8).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/api/server/**`, `docs/security.md` · Src: [12], project: docs/security.md
- **[REL-LOAD-CAPACITY-MEASURED-BREAKING-POINT] Load capacity is measured at the breaking point** — The API has a recorded load test on the production topology establishing its breaking point, sustainable requests per second and p95 latency.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: medium · Src: [5], [3]

## Sources

[1] AWS Builders' Library — Timeouts, retries, and backoff with jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — fetched 2026-11-04 (published 2019-12-05)
[2] AWS Builders' Library — Making retries safe with idempotent APIs — https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — fetched 2026-11-04 (online article)
[3] Google SRE Book, Ch.22 — Addressing Cascading Failures — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-11-04 (2017)
[4] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-11-04 (repo master)
[5] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-11-04 (repo master)
[6] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-11-04 (repo master)
[7] NestJS — Lifecycle events — https://docs.nestjs.com/fundamentals/lifecycle-events — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/core 12.3.2)
[8] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[9] Mongoose — Connections — https://mongoosejs.com/docs/connections.html — fetched 2026-11-04 (current docs; library mongoose 9.11.4)
[10] Mongoose — Connection API — https://mongoosejs.com/docs/api/connection.html — fetched 2026-11-04 (current docs; library mongoose 9.11.4)
[11] MongoDB — Unique indexes — https://www.mongodb.com/docs/manual/core/index-unique/ — fetched 2026-11-04 (current docs)
[12] Fastify — Server options — https://fastify.dev/docs/latest/Reference/Server/ — fetched 2026-11-04 (docs v5.12; library fastify 5.12.8)
[13] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[14] Docker — docker container stop — https://docs.docker.com/reference/cli/docker/container/stop/ — fetched 2026-11-04 (current docs)
