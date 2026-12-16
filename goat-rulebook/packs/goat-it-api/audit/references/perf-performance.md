# PERF — Performance

Scope: query and response performance of the API — index coverage and index policy, query and aggregation efficiency, avoidance of per-item access, pagination and input bounds, response payload size and shape, and HTTP caching posture.

The professional bar: every read path is bounded and served by the intended index or aggregation, the documented limitations are the only tolerated divergences from the index and query policy, and every response declares a caching policy that matches its variance.

**Decision doc:** `docs/performance.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** Mongo schema definition → DATA · timeouts/retries → REL · rate limiting → SEC

## Contents

- [1. Indexes](#1-indexes)
- [2. Query efficiency](#2-query-efficiency)
- [3. N+1 avoidance](#3-n1-avoidance)
- [4. Pagination and bounds](#4-pagination-and-bounds)
- [5. Payload size and shape](#5-payload-size-and-shape)
- [6. Caching posture](#6-caching-posture)
- [Sources](#sources)

## 1. Indexes

- **[PERF-UNIQUE-NATURAL-KEYS-CONFLICT-MAPPED] Unique natural keys are enforced and map duplicate errors** — Every natural key the domain requires unique carries a unique index, and a duplicate-key error maps to the domain conflict.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**`, `src/shared/infrastructure/persistence/mongoose/constants/**` · Src: [9], project: docs/performance.md
- **[PERF-REFERENCE-PATHS-OWNER-DECLARED-INDEXES] Reference paths are served by owner-declared indexes** — Every cross-collection reference path is served by an owner-declared index that leads the joins and counts using it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: [9], [15], project: docs/performance.md
- **[PERF-INDEXES-EXERCISED-QUERY-PATHS-ONLY] Indexes cover only exercised query paths** — Every index targets a filterable or sortable field exercised by a request contract and appears in the documented index inventory; no speculative or redundant index is declared.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question/application/dto/**` · Src: [11], project: docs/performance.md
- **[PERF-COMPOUND-INDEX-GAPS-DOCUMENTED] Compound-index gaps remain documented** — Any query filtering beyond its indexed path is recorded as a documented performance limitation, and a compound index is added only when that path becomes a measured bottleneck.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: [6], [11], project: docs/performance.md
- **[PERF-INDEX-SETS-MATCH-INVENTORY] Index sets match the documented inventory** — Each collection's index set matches the documented index inventory; adding or removing an index updates that inventory in the same change.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [11], project: docs/performance.md

## 2. Query efficiency

- **[PERF-BOUNDED-LIST-READS-LIMIT-FIRST] Bounded list reads limit before resolving references** — Bounded list reads apply filters, ordering and the page limit before resolving referenced data, preserve the requested sort order afterward, and never load an unfiltered collection into the application for slicing; unbounded list reads keep the documented limitation.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [6], project: docs/performance.md
- **[PERF-SORTS-DETERMINISTIC-NO-LEFTOVER-FIELDS] Sorts preserve deterministic order without leftover fields** — Documented semantic sorts compute priority in memory and leave no temporary sort field behind, while plain-field sorts order deterministically with a tiebreaker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/domain/constants/**` · Src: [7], project: docs/performance.md
- **[PERF-RANDOM-READS-ELIGIBILITY-FILTERED-BOUNDED] Random reads are eligibility-filtered and bounded before sampling** — The random-read pipeline applies the documented eligibility predicate and request filters, samples the documented bounded size before resolving references, never returns an ineligible document, and enforces the documented sample range.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [4], project: docs/performance.md
- **[PERF-STATS-SINGLE-AGGREGATION-CALL] Stats are computed in one aggregation per call** — Each stats operation computes all requested breakdowns in one database aggregation without per-bucket queries or client-side grouping.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [5], project: docs/performance.md
- **[PERF-THEME-READS-POINT-RANGE-QUERIES] Theme reads remain point and range queries** — Theme reads remain point or range queries using the shared sort contract for list, single-record, batch and unique-key lookups.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**` · Src: [10], project: docs/performance.md
- **[PERF-LIVE-COUNTS-REFERENCE-INDEX] Live counts use the documented reference index** — The live-count query is served by the documented reference-path index and applies the documented eligibility predicate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [14], [15], project: docs/performance.md
- **[PERF-COMPLETENESS-FILTERS-INDEXABLE-EXCEPTIONS] Completeness filters stay indexable outside documented exceptions** — The dynamic completeness condition is confined to the documented document shapes that require it; theme reads and the random endpoint use the documented static or single-locale indexable forms.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**` · Src: [8], project: docs/performance.md

## 3. N+1 avoidance

- **[PERF-LIST-READS-SINGLE-JOIN] List reads resolve references once per query** — List reads resolve referenced entities with a single join per query, never one lookup per item.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [6], project: docs/performance.md
- **[PERF-CREATION-VALIDATES-IDS-ONE-BATCH] Creation validates referenced IDs in one batch call** — Creation validates every referenced entity identifier in one batch lookup, never one query per referenced identifier.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/use-cases/get-question-themes-by-ids-or-throw/**`, `src/contexts/question/application/use-cases/create-question/**` · Src: [10], project: docs/performance.md
- **[PERF-STATS-RELATED-COUNTS-ONE-JOIN] Stats count related records once per call** — Stats count active related records with a single join per stats call, never one count per referenced entity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [6], project: docs/performance.md
- **[PERF-NO-ITEM-QUERIES-USECASE-MAPPER] No per-item queries occur in use cases or mappers** — No use case or mapper issues per-item queries; the only extra round trip is the documented read-after-write exception on write operations.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/**`, `src/contexts/question-theme/application/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [1], project: docs/performance.md

## 4. Pagination and bounds

- **[PERF-LIMIT-PARSING-DEFAULT-MINIMUM] Limit parsing applies the documented default and minimum** — List limit parsing coerces a non-negative integer and applies the documented default and minimum limits, including the documented default when the limit is omitted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/limit/**` · Src: [2], project: docs/performance.md
- **[PERF-UNLIMITED-LIST-REQUESTS-NO-RESTRICTION] Unlimited list requests apply no limit restriction** — A limit value the documented contract defines as unlimited applies no database limit restriction and never produces a zero-result query.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/rules/limit/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [10], project: docs/performance.md
- **[PERF-LIST-PAGINATION-DOCUMENTED-CONTRACT] List pagination matches the documented contract** — Every list endpoint uses only the pagination parameters and mechanisms documented in its request contract; no undocumented or inconsistent pagination parameter is accepted on any find contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/types/find/**`, `src/shared/application/mappers/find-all-query-dto/**`, `src/contexts/question/application/dto/**`, `src/contexts/question-theme/application/dto/**` · Src: [2], project: docs/performance.md
- **[PERF-LIST-ENDPOINTS-SERVER-SIDE-BOUND] Every list endpoint enforces a server-side bound** — Every list endpoint is bounded by cursor pagination or an explicit server-side maximum enforced in the request contract rather than by client cooperation.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `src/shared/application/dto/zod/validators/limit/**`, `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**` · Src: [2], project: docs/performance.md
- **[PERF-RANDOM-LIMIT-BOUNDED-BEFORE-SAMPLING] Random-read limit is bounded before sampling** — The random endpoint enforces the documented minimum, maximum and default limit before sampling.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [2], project: docs/performance.md
- **[PERF-ID-FILTERS-VALUE-BOUNDS] ID filters enforce the documented value bounds** — Every ID filter accepts only the documented minimum-to-maximum number of unique values.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/shared/constants/**` · Src: [2], project: docs/performance.md
- **[PERF-EXCLUSION-FILTERS-VALUE-BOUNDS] Exclusion filters enforce the documented value bounds** — Every exclusion filter accepts only the documented minimum-to-maximum number of unique values.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [2], project: docs/performance.md
- **[PERF-DEFAULT-SORTS-SHARED-DEFINITION] Default sorts come from one shared definition** — Each resource's default sort field and direction, with a deterministic tiebreaker, come from the shared sort defaults and match the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/application/dto/shared/constants/**`, `src/contexts/question-theme/application/dto/shared/constants/**`, `src/shared/application/dto/zod/validators/sort/**` · Src: [2], project: docs/performance.md

## 5. Payload size and shape

- **[PERF-PERSISTED-DOCUMENTS-STRUCTURALLY-BOUNDED] Persisted documents are structurally bounded** — Every persisted document is bounded by the documented collection, string-length and localization limits.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/domain/constants/**`, `src/shared/application/dto/zod/validators/localization/**` · Src: [2], project: docs/performance.md
- **[PERF-RESPONSE-HYDRATION-NO-IO-BOUNDED] Response hydration performs no I/O and stays bounded** — A response embeds only the documented number of referenced snapshots, mappers perform no I/O while mapping, and response size is bounded by the stored document rather than an extra fetch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/mappers/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [2], project: docs/performance.md
- **[PERF-AUDIENCE-RESPONSES-DOCUMENTED-PAYLOAD-SHAPE] Audience responses expose only their documented payload shape** — Each API audience receives its documented localized payload shape, and neither audience's response leaks fields belonging to the other.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/mappers/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [2], project: docs/performance.md, project: docs/i18n.md
- **[PERF-RESPONSE-CONTRACTS-REJECT-UNDOCUMENTED-FIELDS] Response contracts reject undocumented fields** — Response contracts permit only documented fields, so no internal or persistence-only field reaches a response.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/question/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [16], project: docs/performance.md, project: docs/architecture.md §7.1
- **[PERF-REFERENCED-DOCUMENTS-NO-SUBCOLLECTIONS] Referenced documents embed no sub-collections** — A referenced document stores only its own fields and timestamps, with no embedded sub-collections.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [2], project: docs/performance.md

## 6. Caching posture

- **[PERF-HEALTH-ENDPOINT-NO-STORE-CACHE] Health endpoint sends no-store** — The health endpoint sets `Cache-Control: no-store` through the shared cache constant, so probes never observe a stale response.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/health/controllers/**`, `src/infrastructure/api/health/constants/**` · Src: [3], [12], project: docs/performance.md
- **[PERF-VARYING-RESPONSES-EXPLICIT-CACHE-POLICY] Varying API responses declare an explicit cache policy** — Every API response that varies by request headers or identity declares an explicit cache policy: authenticated responses use `private` or `no-store` (`Vary` alone never satisfies this check), other varying responses declare the documented `Vary` fields with an explicit policy, and the health endpoint remains `no-store`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**`, `src/infrastructure/api/server/**` · Src: [3], [13], project: docs/performance.md
- **[PERF-CACHING-DOCUMENTED-BEFORE-INTRODUCTION] Caching is documented before it is introduced** — Response caching is documented with its variance keys before it is introduced, and the health endpoint remains `no-store`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/http/controllers/**`, `src/infrastructure/api/server/**` · Src: [3], project: docs/performance.md
- **[PERF-STATIC-ASSETS-NEVER-IMMUTABLE-MUTABLE-URL] Static assets are never served as immutable at mutable URLs** — Static asset responses either keep a stable URL with revalidated caching, or change their URL when content changes before receiving long-lived cache headers; no mutable URL is served as immutable.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/app/app.module.ts`, `public/**` · Src: [3], [12]
- **[PERF-INPROCESS-CACHES-INITIALIZED-BOUNDED] In-process caches are initialized once and bounded** — In-process caches such as resolved configuration are initialized once per process and never grow with request input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/**` · Src: [1], project: docs/performance.md
- **[PERF-P75-RESPONSE-TIME-800MS] API p75 response time stays within 800 ms** — Production p75 server response time for the paged list and by-id endpoints stays at or below 800 ms.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], project: docs/performance.md

## Sources

[1] Optimize Time to First Byte (web.dev): https://web.dev/articles/optimize-ttfb (fetched 2026-11-04)
[2] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[3] Prevent unnecessary network requests with the HTTP Cache (web.dev): https://web.dev/articles/http-cache (fetched 2026-11-04)
[4] MongoDB — $sample (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/sample/ (fetched 2026-11-04)
[5] MongoDB — $facet (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/facet/ (fetched 2026-11-04)
[6] MongoDB — $lookup (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/ (fetched 2026-11-04)
[7] MongoDB — $indexOfArray (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/indexOfArray/ (fetched 2026-11-04)
[8] MongoDB — $expr (query): https://www.mongodb.com/docs/manual/reference/operator/query/expr/ (fetched 2026-11-04)
[9] MongoDB — Unique Indexes: https://www.mongodb.com/docs/manual/core/index-unique/ (fetched 2026-11-04)
[10] Mongoose — Schemas (guide): https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[11] MongoDB — Indexes: https://www.mongodb.com/docs/manual/indexes/ (fetched 2026-11-04)
[12] NestJS — Controllers: https://docs.nestjs.com/controllers (fetched 2026-11-04)
[13] Fastify — Reply: https://fastify.dev/docs/latest/Reference/Reply/ (fetched 2026-11-04)
[14] MongoDB — db.collection.countDocuments(): https://www.mongodb.com/docs/manual/reference/method/db.collection.countDocuments/ (fetched 2026-11-04)
[15] MongoDB — $elemMatch (query): https://www.mongodb.com/docs/manual/reference/operator/query/elemMatch/ (fetched 2026-11-04)
[16] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
