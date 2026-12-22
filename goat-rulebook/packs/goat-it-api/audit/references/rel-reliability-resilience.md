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

- [1. Timeouts & end-to-end budget](#1-timeouts--end-to-end-budget)
- [2. MongoDB resilience](#2-mongodb-resilience)
- [3. Graceful degradation](#3-graceful-degradation)
- [4. Concurrency & races](#4-concurrency--races)
- [5. Limits at boundaries](#5-limits-at-boundaries)
- [6. Retries & backoff](#6-retries--backoff)
- [Sources](#sources)

## 1. Timeouts & end-to-end budget

- **[REL-CONNECTION-TIMEOUTS-EXPLICIT] Connection timeouts are explicit** — Database connection bounds, connection timeout, server-selection timeout, retry delay and retry attempts are configured explicitly rather than inherited from driver defaults, matching the documented data-model contract and bounding failures to reach or select a server.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/database/constants/**`, `src/infrastructure/database/providers/**`, `src/infrastructure/database/**`, `src/infrastructure/api/config/schemas/**` · Src: [6], [1], [11], [12], project: docs/data-model.md, project: docs/architecture.md

## 2. MongoDB resilience

- **[REL-CONNECTION-LOSS-VISIBLE-LOGS] Connection loss is visible in logs** — Startup completion with its listening endpoints and database connection establishment and loss are logged through the framework logger as distinct lifecycle events, connection loss before dependent requests fail.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/providers/**`, `src/infrastructure/database/**`, `src/infrastructure/api/server/**` · Src: [4], project: docs/data-model.md, project: docs/architecture.md
- **[REL-DISCONNECTED-OPERATION-BUFFERING-DELIBERATE] Disconnected-operation buffering is deliberate** — The buffering posture for operations issued while disconnected is an explicit configuration choice that matches the documented data-model contract (verified: mongoose 9.11.4).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/infrastructure/database/**`, `docs/operations.md` · Src: [6], [7], project: docs/data-model.md
- **[REL-DATABASE-TOPOLOGY-POSTURE-DOCUMENTED] Database topology posture is documented** — Database connection configuration matches the documented single-node deployment topology and availability assumptions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/**`, `docs/data-model.md` · Src: [6], project: docs/data-model.md
- **[REL-READINESS-REFLECTS-DATABASE-AVAILABILITY] Readiness reflects database availability** — The readiness endpoint checks the database ping and the documentation endpoint and answers 503 when the database is unavailable while the liveness endpoint keeps answering 200, distinguishing a database outage from a dead process (verified: @nestjs/terminus 12.1.0).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/infrastructure/api/health/**`, `src/app/controllers/**` · Src: [5], [8], project: docs/operations.md

## 3. Graceful degradation

- **[REL-AMBIGUOUS-WRITE-OUTCOMES-EXPLICIT] Ambiguous write outcomes surface explicitly** — Committed writes never report success when their outcome cannot be confirmed: a failed read-back surfaces an explicit failure, and the documented domain guidance records the operation as possibly applied and non-idempotent.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `src/contexts/*/infrastructure/persistence/mongoose/repository/**` · Src: [2], project: docs/domain-logic.md
- **[REL-MULTI-OPERATION-ATOMICITY-ACCURATE] Multi-operation atomicity is stated accurately** — Every multi-operation or assignment write documents its actual atomicity guarantee and any tracked limitation: an ordered multi-operation batch is atomic per operation but not per batch, a single conditional update or update pipeline is atomic per document, and no path claims atomicity it does not hold.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [2], [10], project: docs/architecture.md §5.5, project: docs/data-model.md
- **[REL-PERSISTENCE-FAILURES-EXPLICIT-OUTCOMES] Persistence failures map to explicit outcomes** — Unique-constraint conflicts map to the documented conflict response, and every other persistence failure surfaces as a logged 500 rather than being swallowed or reported as success.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/constants/**` · Src: [6], project: docs/domain-logic.md

## 4. Concurrency & races

- **[REL-CONCURRENT-PARTIAL-MODIFICATIONS-MERGE] Concurrent partial modifications merge** — Concurrent partial modifications of different fields merge rather than overwrite one another, matching the documented data-model semantics.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/*/infrastructure/persistence/mongoose/repository/**`, `src/shared/infrastructure/persistence/mongoose/helpers/**` · Src: project: docs/data-model.md
- **[REL-INVARIANT-WRITE-ATOMICITY-EXPLICIT] Invariant-critical write atomicity is explicit** — Every invariant-critical write, bounded-array and duplicate-assignment invariants included, either enforces its invariant atomically (a single-document update being atomic per document and a multi-operation batch never assumed atomic) or is documented as best-effort with its tracked limitation; no non-atomic path claims atomicity.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/application/use-cases/question-theme-assignment/**`, `src/contexts/question/domain/rules/**` · Src: [2], [13], [14], [15], project: docs/architecture.md §5.5, project: docs/domain-logic.md
- **[REL-CROSS-CONTEXT-RACE-BEST-EFFORT] Cross-context race is best-effort by decision** — The documented cross-context consistency race is recorded as best-effort by decision and has test coverage asserting that outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/use-cases/archive-question-theme/**`, `docs/architecture.md` · Src: project: docs/architecture.md §5.5
- **[REL-CRITICAL-RACES-MATCHING-COVERAGE] Critical races have matching coverage** — Every race the domain documentation treats as correctness-critical has test coverage asserting its documented outcome.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**`, `src/contexts/**` · Src: project: docs/architecture.md §5.5

## 5. Limits at boundaries

- **[REL-RANDOM-RESULT-SIZES-BOUNDED] Random result sizes are bounded** — Every random-result endpoint enforces the documented minimum, maximum and default size before querying or sampling.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [3], [9], project: docs/performance.md

## 6. Retries & backoff

- **[REL-CONNECTION-RETRY-ONLY-LAYER] Connection retries are the only retry layer** — Database connection retries are the only retry layer; application code never re-executes a failed operation in a loop or on a timer.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**` · Src: [1], [6]

## Sources

[1] AWS Builders' Library — Timeouts, retries, and backoff with jitter — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — fetched 2026-11-04 (published 2019-12-05)
[2] Mercari Production Readiness Checklist — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-11-04 (repo master)
[3] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-11-04 (repo master)
[4] Mercari Production Readiness Checklist — Container log format — https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/container-log-format.md — fetched 2026-11-04 (repo master)
[5] NestJS — Healthchecks (Terminus) — https://docs.nestjs.com/recipes/terminus — fetched 2026-11-04 (docs for NestJS 12; library @nestjs/terminus 12.1.0)
[6] Mongoose — Connections — https://mongoosejs.com/docs/connections.html — fetched 2026-11-04 (current docs; library mongoose 9.11.4)
[7] Mongoose — Connection API — https://mongoosejs.com/docs/api/connection.html — fetched 2026-11-04 (current docs; library mongoose 9.11.4)
[8] AWS Builders' Library — Implementing health checks — https://aws.amazon.com/builders-library/implementing-health-checks/ — fetched 2026-11-04 (undated article)
[9] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[10] Mongoose — Model.bulkWrite(): https://mongoosejs.com/docs/api/model.html#Model_bulkWrite (fetched 2026-11-04)
[11] NestJS — MongoDB: https://docs.nestjs.com/techniques/mongodb (fetched 2026-11-04)
[12] Mongoose — Migrating from 8.x to 9.x: https://mongoosejs.com/docs/migrating_to_9.html (fetched 2026-11-04)
[13] MongoDB — Unique indexes — https://www.mongodb.com/docs/manual/core/index-unique/ — fetched 2026-11-04 (current docs)
[14] MongoDB — Atomicity and Transactions: https://www.mongodb.com/docs/manual/core/write-operations-atomicity/ (fetched 2026-11-04)
[15] MongoDB — Transactions: https://www.mongodb.com/docs/manual/core/transactions/ (fetched 2026-11-04)
