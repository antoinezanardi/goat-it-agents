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
- [6. Server performance](#6-server-performance)
- [Sources](#sources)

## 1. Indexes

- **[PERF-COMPOUND-INDEX-GAPS-DOCUMENTED] Compound-index gaps remain documented** — Any query filtering beyond its indexed path is recorded as a documented performance limitation, and a compound index is added only when that path becomes a measured bottleneck.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: [5], [9], project: docs/performance.md

## 2. Query efficiency

- **[PERF-BOUNDED-LIST-READS-LIMIT-FIRST] List reads limit before resolving references** — List reads apply filters, ordering and the page limit before resolving referenced data, so the join changes neither the matched set nor the page size, preserve the requested sort order afterward, and never load an unfiltered collection into the application for slicing.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [5], [13], project: docs/performance.md, project: docs/data-model.md
- **[PERF-SORTS-DETERMINISTIC-NO-LEFTOVER-FIELDS] Sorts preserve deterministic order without leftover fields** — Documented semantic sorts compute priority in memory and leave no temporary sort field behind, while plain-field sorts order deterministically with a tiebreaker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/domain/constants/**`, `src/contexts/**/infrastructure/persistence/mongoose/constants/**` · Src: [6], [13], project: docs/performance.md, project: docs/data-model.md
- **[PERF-RANDOM-READS-ELIGIBILITY-FILTERED-BOUNDED] Random reads are eligibility-filtered and bounded before sampling** — The random-read pipeline applies the documented eligibility predicate and request filters, samples the documented bounded size before resolving references, never returns an ineligible document, and enforces the documented sample range.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [3], project: docs/performance.md, project: docs/data-model.md
- **[PERF-STATS-SINGLE-AGGREGATION-CALL] Stats are computed in one aggregation per call** — Each stats operation computes all requested breakdowns in one database aggregation without per-bucket queries or client-side grouping.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [4], project: docs/performance.md
- **[PERF-THEME-READS-POINT-RANGE-QUERIES] Theme reads remain point and range queries** — Theme reads remain point or range queries using the shared sort contract for list, single-record, batch and unique-key lookups.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/**` · Src: [8], project: docs/performance.md
- **[PERF-LIVE-COUNTS-REFERENCE-INDEX] Live counts use the documented reference index** — The live-count query is served by the documented reference-path index and applies the documented eligibility predicate.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [10], [11], project: docs/performance.md
- **[PERF-COMPLETENESS-FILTERS-INDEXABLE-EXCEPTIONS] Completeness filters stay indexable outside documented exceptions** — The dynamic completeness condition is confined to the documented document shapes that require it; theme reads and the random endpoint use the documented static or single-locale indexable forms.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**` · Src: [7], project: docs/performance.md

## 3. N+1 avoidance

- **[PERF-LIST-READS-SINGLE-JOIN] List reads resolve references once per query** — List reads resolve referenced entities with a single join per query, never one lookup per item.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [5], project: docs/performance.md
- **[PERF-CREATION-VALIDATES-IDS-ONE-BATCH] Creation validates referenced IDs in one batch call** — Creation validates every referenced entity identifier in one batch lookup, never one query per referenced identifier.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/application/use-cases/get-question-themes-by-ids-or-throw/**`, `src/contexts/question/application/use-cases/create-question/**` · Src: [8], project: docs/performance.md
- **[PERF-STATS-RELATED-COUNTS-ONE-JOIN] Stats count related records once per call** — Stats count active related records with a single join per stats call, never one count per referenced entity.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [5], project: docs/performance.md
- **[PERF-NO-ITEM-QUERIES-USECASE-MAPPER] No per-item queries occur in use cases or mappers** — No use case or mapper issues per-item queries; the only extra round trip is the documented read-after-write exception on write operations.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/**`, `src/contexts/question-theme/application/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [1], project: docs/performance.md

## 4. Pagination and bounds

- **[PERF-LIMIT-PARSING-DEFAULT-MINIMUM] Limit parsing applies the documented default and minimum** — List limit parsing coerces a non-negative integer and applies the documented default and minimum limits, including the documented default when the limit is omitted.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/zod/validators/limit/**` · Src: [2], project: docs/performance.md
- **[PERF-DEFAULT-SORTS-SHARED-DEFINITION] Default sorts come from one shared definition** — Each resource's default sort field and direction, with a deterministic tiebreaker, come from the shared sort defaults and match the documented contract.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/application/dto/shared/constants/**`, `src/contexts/question-theme/application/dto/shared/constants/**`, `src/shared/application/dto/zod/validators/sort/**` · Src: [2], project: docs/performance.md

## 5. Payload size and shape

- **[PERF-PERSISTED-DOCUMENTS-STRUCTURALLY-BOUNDED] Persisted documents are structurally bounded** — Every persisted document and response payload stays within the documented collection, string-length and localization limits.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/domain/constants/**`, `src/shared/application/dto/zod/validators/localization/**`, `src/contexts/*/domain/constants/**` · Src: [2], [12], project: docs/performance.md, project: docs/domain-logic.md
- **[PERF-RESPONSE-HYDRATION-NO-IO-BOUNDED] Response hydration performs no I/O and stays bounded** — A response embeds only the documented number of referenced snapshots, mappers perform no I/O while mapping, and response size is bounded by the stored document rather than an extra fetch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/application/mappers/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [2], project: docs/performance.md
- **[PERF-AUDIENCE-RESPONSES-DOCUMENTED-PAYLOAD-SHAPE] Audience responses expose only their documented payload shape** — Each API audience receives its documented localized payload shape, and neither audience's response leaks fields belonging to the other.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/mappers/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [2], project: docs/performance.md, project: docs/i18n.md
- **[PERF-REFERENCED-DOCUMENTS-NO-SUBCOLLECTIONS] Referenced documents embed no sub-collections** — A referenced document stores only its own fields and timestamps, with no embedded sub-collections.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [2], project: docs/performance.md

## 6. Server performance

- **[PERF-SERVER-CACHES-BOUNDED] In-process caches never grow with requests** — In-process caches such as resolved configuration are initialized once per process and never grow with request input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/**` · Src: [1], project: docs/performance.md

## Sources

[1] Optimize Time to First Byte (web.dev): https://web.dev/articles/optimize-ttfb (fetched 2026-11-04)
[2] Performance budgets 101 (web.dev): https://web.dev/articles/performance-budgets-101 (fetched 2026-11-04)
[3] MongoDB — $sample (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/sample/ (fetched 2026-11-04)
[4] MongoDB — $facet (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/facet/ (fetched 2026-11-04)
[5] MongoDB — $lookup (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/ (fetched 2026-11-04)
[6] MongoDB — $indexOfArray (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/indexOfArray/ (fetched 2026-11-04)
[7] MongoDB — $expr (query): https://www.mongodb.com/docs/manual/reference/operator/query/expr/ (fetched 2026-11-04)
[8] Mongoose — Schemas (guide): https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[9] MongoDB — Indexes: https://www.mongodb.com/docs/manual/indexes/ (fetched 2026-11-04)
[10] MongoDB — db.collection.countDocuments(): https://www.mongodb.com/docs/manual/reference/method/db.collection.countDocuments/ (fetched 2026-11-04)
[11] MongoDB — $elemMatch (query): https://www.mongodb.com/docs/manual/reference/operator/query/elemMatch/ (fetched 2026-11-04)
[12] Mercari Production Readiness Checklist — Capacity planning — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/capacity-planning.md — fetched 2026-11-04 (repo master)
[13] MongoDB — Aggregation Pipeline: https://www.mongodb.com/docs/manual/core/aggregation-pipeline/ (fetched 2026-11-04)
