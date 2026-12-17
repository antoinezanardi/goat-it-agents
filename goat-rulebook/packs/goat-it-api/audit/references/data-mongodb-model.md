# DATA — MongoDB collections, schemas, indexes, pipelines, migrations

Conformance of the repository's persisted data model to its documented data-model guide: collection naming and ownership, schema correctness, index coverage and posture, reference integrity, aggregation pipeline semantics, persistence contracts and mappers, migrations and schema evolution, and the database connection and write-atomicity model. The bar is the documented model: persistence code implements what the guide records, and only the documented limitations, migration gap and recorded decisions are accepted divergences.

**Decision doc:** `docs/data-model.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** query performance tuning and execution plans → PERF · HTTP DTO shapes and status codes → API · domain rules and invariants → LOGIC · container runtime and deployment configuration → PLAT

## Contents

- [1. Collection inventory and naming](#1-collection-inventory-and-naming)
- [2. Schema definition correctness](#2-schema-definition-correctness)
- [3. Indexes](#3-indexes)
- [4. References and integrity](#4-references-and-integrity)
- [5. Aggregation pipelines](#5-aggregation-pipelines)
- [6. Persistence contracts and mappers](#6-persistence-contracts-and-mappers)
- [7. Migrations and schema evolution](#7-migrations-and-schema-evolution)
- [8. Connection and transactions](#8-connection-and-transactions)
- [Sources](#sources)

## 1. Collection inventory and naming

- **[DATA-COLLECTION-INVENTORY-NAMING-CONTRACT] Every collection matches the documented inventory and published naming contract** — Every persisted collection name comes from the owning context's published persistence contract and is reused by schemas, repositories and pipelines rather than repeated as a literal; the persisted collection set matches the documented data-model inventory, and any change updates that inventory in the same change.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/contracts/persistence/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/infrastructure/persistence/mongoose/repository/**` · Src: [1], [10], project: docs/data-model.md
- **[DATA-STRAY-SHADOW-COLLECTIONS-ABSENT] No stray, shadow or generated collections** — No schema, repository, script or container definition creates a collection outside the documented inventory; a new persisted concept requires an approved design and a published constant.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/**`, `scripts/**`, `docker/**` · Src: [1], project: docs/data-model.md
- **[DATA-COLLECTION-NAME-CASING] Collection names keep one documented casing** — Persisted collection names use the documented casing, while domain and code symbols keep their own casing; the mapping occurs only at the persistence boundary and is recorded in the data-model guide.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/**/contracts/persistence/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [1], project: docs/data-model.md
- **[DATA-COLLECTION-SINGLE-OWNING-CONTEXT] Each collection has exactly one owning context** — The schema, repository and token for a collection are registered only in its owning context's persistence module; no other context re-registers, mutates or owns the same collection.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/*.module.ts`, `src/app/app.module.ts` · Src: [10], project: docs/architecture.md §6.2

## 2. Schema definition correctness

- **[DATA-SCHEMA-MIRRORS-DOMAIN-ENTITY] Every document schema mirrors its domain entity and documented inventory** — Every document schema declares the same field properties as its domain entity and matches the documented field-level inventory; any schema/entity divergence is a finding.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/domain/types/**` · Src: [1], [10], project: docs/data-model.md
- **[DATA-VALUE-BOUNDS-DOMAIN-CONSTANTS] Value sets and bounds come from domain constants** — Every value set, default, minimum and maximum used by a schema is imported from domain constants or a published persistence contract; no schema re-declares a value list, status default or collection name by hand.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/domain/constants/**`, `src/contexts/**/contracts/persistence/**` · Src: [10], project: docs/architecture.md §8.1
- **[DATA-LOCALIZED-SUBDOCUMENTS-SHARED-SCHEMAS] Localized subdocuments use the shared schemas** — Every localized text or text-array field uses the shared localization sub-schemas, exposes exactly the documented locale set as optional entries, and stores no subdocument identifier or timestamp.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/schemas/localized-text/**`, `src/shared/infrastructure/persistence/mongoose/schemas/localized-texts/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [10], [11], project: docs/data-model.md
- **[DATA-SCHEMA-OPTIONS-CENTRALIZED] Schema options are centralized** — Top-level schemas and subdocuments use the documented shared option sets; no schema silently overrides those defaults.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/constants/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [10], project: docs/data-model.md
- **[DATA-SCHEMA-STRICT-MODE-ENABLED] Schema strict mode stays enabled** — Schemas retain the documented strict-mode behavior with no schema disabling strictness and no write path bypassing schema enforcement, so unknown fields in a write are dropped or rejected.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/infrastructure/persistence/mongoose/repository/**` · Src: [10], project: docs/data-model.md
- **[DATA-SCHEMA-BOUNDS-SINGLE-SOURCE] Schema bounds, value sets and defaults come from one source** — Every schema bound, value set and default is imported from its domain or contract source and agrees with the request DTO; a one-sided change is a finding, and the documented inventories are the reference.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/application/dto/**`, `src/contexts/**/domain/constants/**` · Src: [10], project: docs/api-contract.md
- **[DATA-OPTIONAL-FIELDS-ABSENT] Optional fields are absent, never null** — Omitted optional values are stored as absent, never as null; the optional-field inventory follows the documented data-model reference.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/shared/infrastructure/persistence/mongoose/schemas/**` · Src: [10], project: docs/data-model.md
- **[DATA-SCHEMA-PLACEMENT-CONVENTION] Schema files follow the documented placement convention** — Each schema lives in the documented plural schema directory, one class per file with its compiled schema constant exported beside it, and nested sub-schemas live in their own documented subfolder rather than inline in the parent file.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/shared/infrastructure/persistence/mongoose/schemas/**` · Src: [10], project: docs/architecture.md §8.1

## 3. Indexes

- **[DATA-NATURAL-KEY-UNIQUE-INDEX] Natural-key uniqueness is enforced by a unique index** — Every natural key the domain requires unique declares a unique index, and duplicate-key failures are translated to the owning domain's conflict error rather than surfacing as a raw server error; the unique-key inventory is the documented data-model reference.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**`, `src/shared/infrastructure/persistence/mongoose/constants/**` · Src: [2], [3], project: docs/data-model.md
- **[DATA-REFERENCE-PATHS-INDEXED] Reference paths are indexed** — Every cross-collection reference path is covered by an index the owning context declares, either on the path itself or as the leading key of a compound index, and the documented index inventory is the reference.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: [2], project: docs/data-model.md
- **[DATA-SPECULATIVE-DUPLICATE-INDEX-ABSENT] No speculative or duplicate index exists** — Beyond the implicit identifier index and the indexes justified by an exercised query path and recorded in the documentation, no compound, sparse, partial, TTL, text, wildcard or duplicate index is declared; a new index names its query path and is recorded in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [2], project: docs/data-model.md
- **[DATA-INDEX-INVENTORY-MATCH] The declared index set matches the documented inventory** — The documented index inventory lists every declared index with its collection, path and uniqueness, and no declared index is missing from the inventory or invented by it.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [2], project: docs/data-model.md
- **[DATA-INDEX-BUILD-POSTURE-EXPLICIT] Index build posture is explicit** — Index creation relies on the ODM's startup index build for ordinary indexes, with no explicit synchronization step; a versioned migration may build a replacement index before dropping the superseded one, and production index drift is recorded as a documented operational gap.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `migrations/**`, `scripts/**` · Src: [2], [10], project: docs/data-model.md

## 4. References and integrity

- **[DATA-REFERENCE-TYPED-ID-MODEL-TARGET] Cross-collection references are typed ids with an explicit model target** — Every reference field is a required identifier of the persistence identifier type; a string reference names the registered model rather than the collection and is added only where population is used; the reference inventory is recorded in the data-model guide.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question-theme/contracts/persistence/**` · Src: [10], [11], project: docs/architecture.md §5.4
- **[DATA-REFERENCES-SINGLE-DIRECTIONAL-DERIVED] References stay single-directional and derived** — A referenced document stores no back-reference, count or denormalized usage of its referrers; usage is derived at query time from one source of truth with no dual write.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [1], project: docs/data-model.md
- **[DATA-BOUNDED-ARRAY-INVARIANT-GUARANTEE] Bounded-array invariants state their documented guarantee** — For every bounded-array invariant, the schema validator documents the bound, the write path enforces it at read-check time, each single-document update is atomic per document, and a multi-operation bulk write is not assumed batch-atomic; any concurrency gap is recorded in the domain guide.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/domain/rules/**` · Src: [9], [8], project: docs/architecture.md §5.5
- **[DATA-REFERENCE-EXISTENCE-APPLICATION-ENFORCED] Referenced-document existence is application-enforced on writes** — Every write that references another document validates its existence and eligibility through the provider context's published surface before writing; no database foreign key is assumed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question-theme/application/use-cases/**`, `src/contexts/question/domain/rules/**` · Src: [9], [10], project: docs/architecture.md §5.5
- **[DATA-ARCHIVE-PROTECTION-LIVE-REFERRERS] Archive protection counts live referrers** — Archiving a referenced document is refused while any live referrer exists; the count uses the documented eligibility predicate so terminal states do not block archiving.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question-theme/application/use-cases/archive-question-theme/**` · Src: [1], project: docs/data-model.md, project: docs/architecture.md §5.4
- **[DATA-REFERENCED-DOCUMENTS-VALIDATED-WRITES] Referenced documents are validated on every write path** — Creation and assignment both refuse an ineligible referenced document through the published surface, and the rule is owned by the writing context rather than duplicated in persistence.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/use-cases/**`, `src/contexts/question/domain/rules/**`, `src/contexts/question-theme/domain/rules/**` · Src: [1], project: docs/architecture.md §5.3
- **[DATA-CROSS-CONTEXT-PUBLISHED-CONTRACTS] Cross-context persistence uses published contracts** — The cross-context stats join and any cross-context read consume the published collection and field-name contracts; no cross-context pipeline hardcodes another context's collection name, status value or nested field.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/contracts/persistence/**`, `src/contexts/question-theme/contracts/persistence/**` · Src: [5], project: docs/architecture.md §5.4

## 5. Aggregation pipelines

- **[DATA-CROSS-COLLECTION-JOIN-CARDINALITY] Cross-collection joins preserve parent cardinality** — A read that joins a referenced document follows the documented cardinality-preserving join shape and deterministic sort; no parent is duplicated or dropped by the join.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [5], [13], project: docs/data-model.md
- **[DATA-LIST-QUERY-STAGE-ORDER] List query stages follow the documented order** — Bounded list reads execute the documented filter, sort, limit, join and final-sort order so the join changes neither the matched set nor the returned page size; unbounded reads follow the documented unbounded order, and no post-join stage alters the match set or page size.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [13], project: docs/data-model.md
- **[DATA-RANDOM-READ-ELIGIBILITY-BOUNDED] Random reads are eligibility-filtered and bounded** — The random read pipeline applies the documented eligibility predicate and request filters, samples the documented bounded size before the join, never returns an ineligible document, and rejects sample sizes outside the documented range.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/application/dto/find-random-questions-body/**` · Src: [6], project: docs/data-model.md
- **[DATA-STATS-FACET-DOCUMENTED-DIMENSIONS] Every stats facet covers its documented dimensions** — The stats facet produces every dimension recorded in the stats contract, counts terminal-state rows only in their own state, and maps empty buckets to zero or an empty record rather than undefined.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question/infrastructure/persistence/mongoose/types/**` · Src: [7], project: docs/data-model.md
- **[DATA-STATS-FACETS-ELIGIBLE-ZERO-DEFAULT] Stats facets count only eligible documents and default to zero** — The stats join applies the documented eligibility predicate on the referenced side, defaults missing counts to zero, and returns the documented rows and counts.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**` · Src: [5], [7], project: docs/data-model.md
- **[DATA-SEMANTIC-SORT-COMPUTED-PRIORITY] Semantic sorts apply and remove a computed priority** — Semantic sorts defined by the data-model guide rank through a computed priority, apply one sort and remove the helper; plain sorts use a direct sort with the documented tiebreaker.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/**/infrastructure/persistence/mongoose/constants/**` · Src: [13], project: docs/data-model.md
- **[DATA-PIPELINES-TYPED-CENTRALIZED-COMPOSABLE] Pipelines are typed, centralized and composable** — Every aggregation pipeline is a standalone typed pipeline module; repositories compose those arrays rather than embedding ad-hoc stages inline, and no pipeline imports application or HTTP code.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/**/infrastructure/persistence/mongoose/types/**` · Src: [13], project: docs/architecture.md §8.1

## 6. Persistence contracts and mappers

- **[DATA-DOCUMENT-INSERT-TYPES-DERIVED] Document and insert types are derived, not duplicated** — Document types derive from the schema with the ODM's hydrated-document type, insert payloads derive from the model or document type, and no hand-written interface duplicates a schema shape.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/types/**`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [10], [12], project: docs/data-model.md
- **[DATA-PERSISTENCE-TYPES-DOMAIN-ISOLATED] Persistence types never leak into domain, application or HTTP** — Repository ports return domain entities or domain stats, mappers return domain types, and no ODM document, identifier type, schema class or aggregate type appears in domain, application or HTTP DTO shapes.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/**/domain/repositories/**`, `src/contexts/**/application/**`, `src/contexts/**/infrastructure/persistence/mongoose/mappers/**` · Src: [10], project: docs/architecture.md §4.1
- **[DATA-INSERT-PAYLOAD-MAPPER-CONVERSION] Insert-payload mappers convert every boundary type** — Every contract field is converted to its persistence representation — identifier type, array or embedded subdocument — before creation; no repository passes a raw DTO or domain entity to the ODM.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/mappers/**`, `src/contexts/**/infrastructure/persistence/mongoose/repository/**` · Src: [10], [12], project: docs/data-model.md
- **[DATA-PATCH-WRITES-PRESERVE-OMITTED] Patch writes preserve omitted fields** — PATCH writes preserve omitted fields: absent payload keys are never written as null and untouched array elements keep their values.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/**/infrastructure/persistence/mongoose/repository/**` · Src: [9], [10], project: docs/data-model.md
- **[DATA-PUBLISHED-PERSISTENCE-MAPPERS-PURE] Published persistence mappers stay pure** — A published persistence shape and its mapper import no ODM types, map fields one-to-one, and are consumed by the other context instead of importing the owner's schema.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/contracts/persistence/**`, `src/contexts/question/infrastructure/persistence/mongoose/mappers/**` · Src: [10], project: docs/architecture.md §5.4

## 7. Migrations and schema evolution

- **[DATA-VERSIONED-REVERSIBLE-TESTED-MIGRATIONS] Schema changes follow a versioned, reversible and tested migration procedure** — A non-interactive migration runner and versioned migrations exist; the documented read-only preview reports pending migrations without mutating state; every schema change follows the documented backfill, compatibility and consumer procedure; every migration has a working rollback; and the documented CI test proves recorded-migration skipping, replay idempotency and rollback against a disposable database; a documented absence is a GAP, not a pass.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: medium · Look: `package.json`, `migrations/**`, `configs/migrations/**`, `scripts/ci/migrations/**`, `scripts/checks/migrations/**`, `Dockerfile`, `src/contexts/**/infrastructure/persistence/mongoose/schemas/**` · Src: [4], [15], project: docs/migrations.md
- **[DATA-SCHEMA-EVOLUTION-BACKWARD-COMPATIBLE] Schema evolution stays backward-compatible by default** — New fields are optional or carry a documented default, a new required field ships only with a backfill plan, and a removed field is first made optional and left unread for a deprecation window; no code path silently transforms existing documents.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/**/infrastructure/persistence/mongoose/schemas/**`, `src/contexts/**/infrastructure/persistence/mongoose/mappers/**` · Src: [4], project: docs/data-model.md

## 8. Connection and transactions

- **[DATA-SINGLE-BOUNDED-DATABASE-CONNECTION] One bounded database connection is configured** — The database module registers a single asynchronous ODM connection built from validated settings with the documented selection and connection timeouts and bounded retries; no repository opens an ad-hoc second connection; connection limits and timeouts follow the documented data-model settings.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/database/**`, `src/infrastructure/api/config/schemas/**` · Src: [10], [14], project: docs/data-model.md
- **[DATA-MULTI-DOCUMENT-TRANSACTIONS-UNREQUIRED] Multi-document transactions are not required by the documented data model** — Related data is embedded in its owning document, so assignment writes are single-document atomic and no multi-document transaction is used; any invariant spanning documents requires an explicit transaction design and recorded decision.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**`, `src/contexts/question/infrastructure/persistence/mongoose/schemas/**` · Src: [8], [9], project: docs/architecture.md §5.5

## Sources

[1] MongoDB — Data Modeling: https://www.mongodb.com/docs/manual/data-modeling/ (fetched 2026-11-04)
[2] MongoDB — Indexes: https://www.mongodb.com/docs/manual/indexes/ (fetched 2026-11-04)
[3] MongoDB — Unique Indexes: https://www.mongodb.com/docs/manual/core/index-unique/ (fetched 2026-11-04)
[4] MongoDB — Schema Validation: https://www.mongodb.com/docs/manual/core/schema-validation/ (fetched 2026-11-04)
[5] MongoDB — $lookup (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/ (fetched 2026-11-04)
[6] MongoDB — $sample (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/sample/ (fetched 2026-11-04)
[7] MongoDB — $facet (aggregation): https://www.mongodb.com/docs/manual/reference/operator/aggregation/facet/ (fetched 2026-11-04)
[8] MongoDB — Transactions: https://www.mongodb.com/docs/manual/core/transactions/ (fetched 2026-11-04)
[9] MongoDB — Atomicity and Transactions: https://www.mongodb.com/docs/manual/core/write-operations-atomicity/ (fetched 2026-11-04)
[10] Mongoose — Schemas: https://mongoosejs.com/docs/guide.html (fetched 2026-11-04)
[11] Mongoose — Subdocuments: https://mongoosejs.com/docs/subdocs.html (fetched 2026-11-04)
[12] Mongoose — Model: https://mongoosejs.com/docs/api/model.html (fetched 2026-11-04)
[13] MongoDB — Aggregation Pipeline: https://www.mongodb.com/docs/manual/core/aggregation-pipeline/ (fetched 2026-11-04)
[14] Mongoose — Connections: https://mongoosejs.com/docs/connections.html (fetched 2026-11-04)
[15] migrate-mongo — https://github.com/seppevs/migrate-mongo — fetched 2026-12-04 (v14.0.7)
